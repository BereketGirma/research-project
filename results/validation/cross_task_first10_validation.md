# First-10 cross-task validation

The first ten trace2code and code2test tasks were evaluated before either full
run. Every output was checked for exact `(repo, base_commit)` corpus matching,
the adapter-defined query, file-level deduplication, gold-file identity,
excluded-file handling, and recomputed metrics. No task was skipped.

| Task type | Method | Tasks | Recall@5 | Recall@10 | MRR |
|---|---|---:|---:|---:|---:|
| trace2code | BM25 | 10 | 0.4500 | 0.5000 | 0.2067 |
| trace2code | Semantic | 10 | 0.2500 | 0.2500 | 0.1333 |
| trace2code | Hybrid RRF | 10 | 0.3500 | 0.6000 | 0.1611 |
| code2test | BM25 | 10 | 0.1000 | 0.3000 | 0.0792 |
| code2test | Semantic | 10 | 0.1500 | 0.3900 | 0.1236 |
| code2test | Hybrid RRF | 10 | 0.1500 | 0.2000 | 0.1167 |

The semantic document cache was separately rerun on both first-10 subsets.
All 20 cached top-10 rankings and metrics exactly matched the original CPU,
batch-size-64 validation outputs. The cache reuses a vector only for an exact
`path + symbol + text` document string; changed documents are re-encoded.
