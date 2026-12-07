"""Compare lexical recall and latency on fictional Unicode queries without models."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import statistics
import sys
import tempfile
import time
import xml.etree.ElementTree as ET

DATASET = Path(__file__).with_name('fixtures') / 'unicode_retrieval.json'


def seed(memory, dataset, background):
    root = ET.fromstring(memory.ensure().read_text())
    timeline = root.find('timeline')
    facts = dataset['facts'] + [
        {'unit': f'note-background-{i}', 'text': f'Fictional archive shelf {i} holds amber envelopes.'}
        for i in range(background)
    ]
    for item in facts:
        unit = item['unit']
        session = ET.SubElement(timeline, 'session', id=unit, date='2026-12-01', title='Fictional lexical fixture', dur='1m')
        ET.SubElement(session, 'line', id=unit + '-L1', who='user').text = item['text']
        ET.SubElement(session, 'fact', id=unit + '-F1', t='2026-12-01', kind='decision', conf='high', topics='work', src=unit + '-L1').text = item['text']
    ET.ElementTree(root).write(memory.path, encoding='utf-8', xml_declaration=True)
    memory.invalidate()


def evaluate(memory, dataset, iterations):
    results = []
    for case in dataset['cases']:
        def recall():
            return memory.recall(case['query'], limit=3, scope=case['scope'], evidence=True)[0]
        started = time.perf_counter()
        rows = recall()
        first_ms = (time.perf_counter() - started) * 1000
        timings = []
        for _ in range(iterations):
            started = time.perf_counter()
            recall()
            timings.append((time.perf_counter() - started) * 1000)
        ids = [row['id'] for row in rows]
        wanted = set(case['relevant_ids'])
        results.append({**case, 'returned_ids': ids, 'hit': bool(wanted & set(ids)),
                        'mrr': next((1 / (i + 1) for i, fid in enumerate(ids) if fid in wanted), 0),
                        'precision': len(wanted & set(ids)) / len(ids) if ids else 0,
                        'abstains': not ids, 'first_ms': round(first_ms, 3), 'timings': timings})
    groups = {}
    for group in dict.fromkeys(row['group'] for row in results):
        subset = [row for row in results if row['group'] == group]
        timings = sorted(t for row in subset for t in row['timings'])
        groups[group] = {'cases': len(subset), 'hit_rate': statistics.mean(row['hit'] for row in subset),
                         'mrr': statistics.mean(row['mrr'] for row in subset),
                         'precision': statistics.mean(row['precision'] for row in subset),
                         'abstention_rate': statistics.mean(row['abstains'] for row in subset),
                         'warm_p50_ms': round(statistics.median(timings), 3),
                         'warm_p95_ms': round(timings[max(0, int(len(timings) * .95 + .999) - 1)], 3)}
    for row in results:
        del row['timings']
    return {'groups': groups, 'cases': results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--backend', type=Path, default=Path(__file__).resolve().parents[1] / 'backend')
    parser.add_argument('--iterations', type=int, default=10)
    parser.add_argument('--background', type=int, default=1000)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if not 1 <= args.iterations <= 100 or not 0 <= args.background <= 10000:
        parser.error('iterations must be 1..100 and background 0..10000')
    sys.path.insert(0, str(args.backend.resolve()))
    dataset = json.loads(DATASET.read_text())
    with tempfile.TemporaryDirectory(prefix='memoket-unicode-eval-') as temporary:
        os.environ.update(KITE_DATA_DIR=temporary, MEMOKET_SKIP_TOPIC_SETTLE='1', LLM_API_KEY='fictional-evaluation', LLM_BASE_URL='http://127.0.0.1:9/v1')
        from app.database.kite.kite_memory import UserMemory
        memory = UserMemory('fictional-unicode')
        seed(memory, dataset, args.background)
        results = {'facts': len(dataset['facts']) + args.background, 'provider_calls': 0,
                   'iterations_per_case': args.iterations, **evaluate(memory, dataset, args.iterations),
                   'limits': 'Fixed synthetic lexical cases. Evaluation terms were not used to tune code. Paraphrase probes test a known limitation, not acceptance. No stemming, translation, embedding or general multilingual quality claim. First timings include per-scope construction; warm timings are host-specific.'}
        memory.invalidate()
    output = json.dumps(results, indent=2, ensure_ascii=True) + '\n'
    if args.output:
        args.output.write_text(output)
    print(output, end='')


if __name__ == '__main__':
    main()
