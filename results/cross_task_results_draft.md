# Cross-task Results and Discussion draft

## Motivation

Evaluating multiple Agent Retrieval Bench task types tests whether conclusions from anchored change-impact retrieval persist when the query and target relationship changes.

## Experimental Setup

The study evaluates 58 v2_edit2ripple, 101 v2_trace2code, and 106 v2_code2test tasks. BM25, `sentence-transformers/all-MiniLM-L6-v2` cosine retrieval, and file-level RRF (`k=60`, input depth 10) share snapshot matching, path/symbol/text documents, file deduplication, and Recall@5, Recall@10, and MRR evaluation. Query adapters use only fields exposed by each release; only edit2ripple excludes an explicitly given anchor file.

## Aggregate Results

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

## Task-Type Differences

- In **edit2ripple**, the aggregate leaders were Recall@5 (Hybrid RRF), Recall@10 (Hybrid RRF), MRR (Hybrid RRF).
- In **trace2code**, the aggregate leaders were Recall@5 (BM25), Recall@10 (BM25), MRR (BM25).
- In **code2test**, the aggregate leaders were Recall@5 (Hybrid RRF), Recall@10 (Semantic), MRR (Semantic).

The results therefore permit a direct test of whether method ordering is stable across task types. Any change in ordering is evidence of task-associated variation in this benchmark, but not proof that task semantics alone caused it because repository mix, query schema, and corpus scale also differ.

## Statistical Results

- edit2ripple: Semantic vs Hybrid RRF for MRR remained significant after Holm correction (adjusted p=0.03734); the mean difference favored Hybrid RRF.
- trace2code: BM25 vs Semantic for Recall@10 remained significant after Holm correction (adjusted p=0.005537); the mean difference favored BM25.
- trace2code: Semantic vs Hybrid RRF for Recall@10 remained significant after Holm correction (adjusted p=0.002345); the mean difference favored Hybrid RRF.
- code2test: BM25 vs Hybrid RRF for Recall@5 remained significant after Holm correction (adjusted p=0.02949); the mean difference favored Hybrid RRF.
- code2test: BM25 vs Hybrid RRF for Recall@10 remained significant after Holm correction (adjusted p=0.02215); the mean difference favored Hybrid RRF.
- code2test: BM25 vs Hybrid RRF for MRR remained significant after Holm correction (adjusted p=0.04526); the mean difference favored Hybrid RRF.

Non-significant comparisons are not evidence of equivalence. Wilcoxon results are interpreted cautiously because the metrics are discrete and contain many ties.

## Failure Analysis

edit2ripple failures often present as indirect ripple relationships; trace2code can separate the visible failure surface from the root-cause implementation; code2test can separate implementation terminology and layout from regression-test naming. These are recurring possible explanations grounded in representative failures, not verified causal labels.

## Interpretation

The cross-task aggregate rankings and paired results indicate whether retrieval effectiveness is associated with software-engineering task type in these releases. Hybrid behavior should be interpreted as rank promotion over lexical and semantic candidates, not as retrieval from an independent evidence source.

## Limitations

All tasks come from one benchmark family; only three retrieval approaches and one semantic model are evaluated; task type is confounded with repository composition and corpus size; the hybrid uses truncated top-10 inputs; and no downstream LLM generation has yet been measured.
