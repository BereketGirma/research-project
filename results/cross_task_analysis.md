# Cross-task retrieval analysis

> Results are descriptive for these three ARB v2 releases; task type is confounded with repository mix and query schema.

## Aggregate comparison

| Task type | Method | Recall@5 | Recall@10 | MRR |
|---|---|---:|---:|---:|
| edit2ripple | BM25 | 0.3980 | 0.5158 | 0.4197 |
| edit2ripple | Semantic | 0.3420 | 0.5086 | 0.3278 |
| edit2ripple | Hybrid RRF | 0.4555 | 0.5761 | 0.4706 |
| trace2code | BM25 | 0.3597 | 0.5066 | 0.1989 |
| trace2code | Semantic | 0.2228 | 0.3152 | 0.1292 |
| trace2code | Hybrid RRF | 0.2904 | 0.4884 | 0.1846 |
| code2test | BM25 | 0.1384 | 0.2500 | 0.0985 |
| code2test | Semantic | 0.2311 | 0.3607 | 0.1628 |
| code2test | Hybrid RRF | 0.2437 | 0.3538 | 0.1377 |

## Method ranking by task type

- **edit2ripple:** Recall@5: Hybrid RRF; Recall@10: Hybrid RRF; MRR: Hybrid RRF.
- **trace2code:** Recall@5: BM25; Recall@10: BM25; MRR: BM25.
- **code2test:** Recall@5: Hybrid RRF; Recall@10: Semantic; MRR: Semantic.

The aggregate ordering is not assumed to generalize beyond these releases. Differences in query evidence, corpus scale, repository composition, and gold-label role all change together with task type.
