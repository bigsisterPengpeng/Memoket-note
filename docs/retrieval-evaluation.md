# Source-scoped memory retrieval

The source selector beside the draft applies to keyword recall, subject-cluster
expansion and the writing agent's memory tools. `All (excluding screen)` keeps
screen activity out; `Screen activity only` opts into that source explicitly.

Source selection now happens before candidate limits, ranking, pagination and
cluster expansion. KITE builds a cached, read-only view containing the selected
source units. Its normal loader rebuilds posting lists and lexical statistics;
compiled session queries and their stage bindings execute against that same
view. Known topic and entity labels remain valid query anchors even when other
sources repeat them heavily. Generic prose terms retain full-corpus frequency
checks to avoid widening a query to unrelated subjects. The persisted codebook
and full-library browser are unchanged. Changing or removing a source invalidates these views along with the full index.

This is a writing-material filter, not an access-control boundary. Explicitly
provided document content, selected tray material and existing citations are
separate inputs. Library browsing and explicit fact/source-ID inspection can
still show every source, so existing citations can be verified after changing the discovery
filter.

## Reproduce the synthetic comparison

From the repository root, using the backend's installed dependencies:

```sh
backend/.venv/bin/python scripts/evaluate_retrieval.py
```

To compare another checkout without modifying it:

```sh
backend/.venv/bin/python scripts/evaluate_retrieval.py \
  --backend /path/to/baseline/backend --output /tmp/baseline-retrieval.json
```

The script creates and removes its own temporary library. It does not call a
model, read an installed desktop profile or need an account. The independently
authored dataset contains 144 source-linked facts across eight fictional library
pilots, with notes, Markdown imports, meeting records and screen activity. Forty
query/scope cases deliberately put stronger out-of-scope matches ahead of the
wanted material. Follow-up facts test useful expansion beyond an exact keyword.
An unmatched query checks abstention.

## October 30, 2026 result

Compared with revision `7962fe8` on the same macOS arm64 host, using ten warm
repetitions per case:

| Metric | Previous | Source-scoped retrieval |
|---|---:|---:|
| Direct recall: queries with a relevant result | 20% | 100% |
| Direct recall: mean reciprocal rank | 0.20 | 1.00 |
| Cluster expansion: queries with no out-of-scope result | 20% | 100% |
| Cluster expansion: mean precision of returned facts | 44% | 100% |
| Direct recall: warm p95 | 1.40 ms | 1.14 ms |
| Cluster expansion: warm p95 | 1.94 ms | 1.38 ms |

Direct recall already removed out-of-scope rows at the end, so it appeared
compliant while returning no useful facts in four of five scopes. Expansion
could find a valid seed and then add facts from excluded sources. The new view
fixes both paths. Regression tests also cover a pool with 820 stronger excluded
facts, raw-line fallback, scoped counts and pagination, source inspection,
compiled two-stage queries, empty scopes and source deletion.

These are targeted regression results, not a general relevance benchmark, a
semantic-search comparison or a writing-quality score. Return limits bound
recall when a scope has more relevant facts than available slots. Timing is a
local observation rather than an SLA; view construction and tokenizer startup
make the first query more expensive. No vector service or dependency was added.

## Unicode lexical queries — December 7, 2026

Word queries retain accented Latin, Greek and Cyrillic letters instead of
extracting ASCII fragments. For example, `réunion` no longer becomes `union`.
Word-hit boundaries recognize Unicode letters; existing Han dictionary/n-gram
retrieval, source selection, citation identifiers and query/result caps remain.
Short alphabetic words share the English evidence threshold, and displayed
matched terms contain only the matched words.

Queries and lexical comparisons use NFC. Generated grep alternatives also match
composed/decomposed source spellings, including `réunion` and `réunion`.
Persisted facts, original source lines and codebook bytes are unchanged. Those
alternatives use the executor's conservative regex path, which can cost more
than the narrow literal index. This adds no dependency, model call or service.

Reproduce both revisions with the same script and fixture:

```sh
backend/.venv/bin/python scripts/evaluate_unicode_retrieval.py --iterations 100
backend/.venv/bin/python scripts/evaluate_unicode_retrieval.py \
  --backend /path/to/baseline/backend --iterations 100 --output /tmp/baseline.json
```

The fixed fixture has 15 fictional source-linked facts and 1,000 background
facts. It contains four development cases, six evaluation cases, four controls,
six negatives and three paraphrase probes. Relevant IDs are hand-authored in
`scripts/fixtures/unicode_retrieval.json`. The groups were fixed before the
implementation; they are diagnostic fixtures, not a blind or statistical
held-out study. Regression tests separately cover both evidence modes, raw
source preservation, source selection, public API and writing-tool integration.

| Metric | 0.1.11 | 0.1.12 |
|---|---:|---:|
| Evaluation lexical hit rate | 66.7% | 100.0% |
| Evaluation mean reciprocal rank | 0.583 | 1.000 |
| Evaluation returned precision | 58.3% | 100.0% |
| Control hit rate | 100.0% | 100.0% |
| Negative-query abstention | 66.7% | 100.0% |
| Evaluation warm p95 | 0.103 ms | 0.370 ms |
| Negative-query warm p95 | 0.196 ms | 1.136 ms |
| Paraphrase hit rate | 0.0% | 0.0% |

Measurements use 100 warm repetitions per case on one macOS arm64 host, with
both revisions run sequentially. Each case also records its first-query timing;
the first case of a scope includes index/view construction. These figures are
observations, not an SLA. The 40-case source-filter regression benchmark still
returns only allowed sources with a relevant direct hit in every case.

All three paraphrases still fail to retrieve the intended fact. This is lexical
recall: it does not provide stemming, translation or semantic similarity. Full
Unicode word breaking, language-specific casing, non-Han script segmentation
and comprehensive language quality are not established by these fixtures. The
existing long-ASCII compacted-text fallback is preserved and can still return
partial-word matches. A vector or multilingual semantic service would require
its own measured relevance/latency comparison and explicit optional dependency.

## Canonical literal prefilter — December 14, 2026

The canonical accent patterns introduced in 0.1.12 previously bypassed candidate
narrowing and scanned each selected fact. The existing bigram index now recognizes
only patterns that round-trip exactly through the canonical literal emitter.
Arbitrary regexes still use the original executor path.

Candidate keys use decomposed, case-folded text with marks removed and conservative
I-variant folding. This deliberately admits extra candidates. The final regex
still checks the untouched source, so accent distinctions remain in the results.
Whole-text NFC was rejected during review: composition/reordering can hide raw
substring matches at a match boundary. Regressions cover trailing marks, accented
I variants, Greek forms, Hangul prefixes, and both facts and source lines.

The index retains original source blobs, its existing bounded query caches and
the eight-unit narrowing cap. No second normalized corpus is retained. The
literal decoder cache is bounded to 4,096 patterns. Index construction remains
linear in source length; changes to the source rebuild the same index.

The existing 23-query fixture was run sequentially against 0.1.12 and 0.1.13 at
two sizes, with 100 warm repetitions per case. Every returned ID and its order
matched the baseline. Positive lexical hit/precision and negative abstention
remain unchanged; all three paraphrase probes still miss.

| Facts | Metric | 0.1.12 | 0.1.13 |
|---:|---|---:|---:|
| 1,015 | Evaluation warm p95 | 0.370 ms | 0.097 ms |
| 1,015 | Negative-query warm p95 | 1.098 ms | 0.204 ms |
| 1,015 | First notes-scope query | 129.983 ms | 127.480 ms |
| 10,015 | Evaluation warm p95 | 3.182 ms | 0.095 ms |
| 10,015 | Negative-query warm p95 | 10.494 ms | 1.130 ms |
| 10,015 | First notes-scope query | 561.282 ms | 550.430 ms |

Reproduce the larger comparison using the prior section's revision-selection
command and `--background 10000 --iterations 100`. All figures are local macOS
arm64 observations, not an SLA or a live-workload benchmark. First-query timing
includes index construction. Selective canonical queries benefit most; broad
matches above the narrowing cap still take the original path. This is a
performance change, with no semantic-search or general language-quality claim.
