"""Canonical literal prefilters must narrow candidates without changing regex results."""
from __future__ import annotations

from types import SimpleNamespace
import xml.etree.ElementTree as ET

import pytest
from memoket_kite.core.algebra import execute_plan

from app.database.kb import search
from app.database.kb.tokenize import word_grep
from app.database.kite.kite_memory import UserMemory, _GrepIndex


@pytest.fixture()
def memory():
    memory = UserMemory('fictional-canonical-index')
    root = ET.fromstring(memory.ensure().read_text())
    timeline = root.find('timeline')
    sources = [('note-composed', 'La réunion fictive Maple.'),
               ('note-decomposed', 'La re\u0301union fictive Maple.'),
               ('md-imported', 'La réunion importée fictive.'),
               ('note-distractor', 'The fictional union uses amber labels.')]
    sources += [(f'note-background-{i}', 'A fictional archive holds blue envelopes.') for i in range(1200)]
    for unit, text in sources:
        session = ET.SubElement(timeline, 'session', id=unit, date='2026-12-01', title='Fictional index fixture', dur='1m')
        ET.SubElement(session, 'line', id=unit + '-L1', who='user').text = text
        ET.SubElement(session, 'fact', id=unit + '-F1', t='2026-12-01', kind='decision', conf='high', topics='work', src=unit + '-L1').text = text
    ET.ElementTree(root).write(memory.path, encoding='utf-8', xml_declaration=True)
    memory.invalidate()
    return memory


def test_canonical_candidate_filter_narrows_both_spellings_within_scope(memory):
    store, vocab = memory._index('notes')
    queries = search.plan(memory, 'réunion', vocab)
    screened = memory._prescreen(store, queries)
    assert screened[0]['where']['units'] == ['note-composed', 'note-decomposed']
    baseline = execute_plan(store, vocab, {'queries': queries}, budget=1600)[0]
    indexed = execute_plan(store, vocab, {'queries': screened}, budget=1600)[0]
    assert {r['id'] for r in indexed} == {r['id'] for r in baseline} == {'note-composed-F1', 'note-decomposed-F1'}


def test_absent_canonical_word_does_not_scan_the_library(memory):
    store, vocab = memory._index('notes')
    screened = memory._prescreen(store, search.plan(memory, 'évaluation', vocab))
    assert screened[0]['where']['units'] == ['__memoket_no_unit__']
    assert execute_plan(store, vocab, {'queries': screened}, budget=1600)[0] == []


@pytest.mark.parametrize('pattern', ['r.*union', '(?:ré|re)union', 'réunion|union', '(?i:réunion)', r'r[ée]union'])
def test_general_regexes_remain_unrestricted(memory, pattern):
    store, _ = memory._index('notes')
    query = {'select': 'facts', 'where': {'grep': pattern}, 'pipe': [{'op': 'head', 'n': 20}]}
    assert memory._prescreen(store, [query]) == [query]


@pytest.mark.parametrize('lines', [False, True])
@pytest.mark.parametrize('literal, text', [('réunion', 're\u0301union'), ('café-review', 'cafe\u0301-review'), ('İé', 'Ié'), ('ıé', 'Ié'), ('aé', 'aE\u0301'), ('cafe', 'cafe\u0301'), ('café', 'café\u0323'), ('aí', 'a\u0131\u0301'), ('aí', 'a\u0130\u0301'), ('a\uac00', 'a\u1100\u1161\u11a8'), ('aΐ', 'a\u0345\u0308\u0301')])
def test_candidate_index_keeps_regex_case_and_canonical_matches(literal, text, lines):
    import re
    assert re.search(word_grep(literal), text, re.I)
    record = SimpleNamespace(unit='note-target', text=text)
    store = SimpleNamespace(facts={'f': record}, lines={'l': record})
    assert _GrepIndex(store).units_for(word_grep(literal), lines=lines) == frozenset({'note-target'})
