# Retrieval-method behavior by task type

Unique wins credit a method only when it alone has the best task score; all two- or three-way best ties are counted in the tie column.

## Winner counts

| Task type | Metric | BM25 | Semantic | Hybrid | Ties |
|---|---|---:|---:|---:|---:|
| edit2ripple | Recall@5 | 3 | 4 | 1 | 50 |
| edit2ripple | Recall@10 | 4 | 3 | 2 | 49 |
| edit2ripple | MRR | 9 | 9 | 3 | 37 |
| trace2code | Recall@5 | 17 | 6 | 2 | 76 |
| trace2code | Recall@10 | 9 | 2 | 0 | 90 |
| trace2code | MRR | 32 | 14 | 7 | 48 |
| code2test | Recall@5 | 5 | 4 | 1 | 96 |
| code2test | Recall@10 | 6 | 10 | 0 | 90 |
| code2test | MRR | 13 | 27 | 6 | 60 |

## Concrete task evidence

### edit2ripple

- **Observed evidence — BM25 over semantic:** `85fc8542cd9f38c6414a851e` has BM25/semantic/hybrid Recall@10 of 1.000/0.000/1.000 and RR of 1.000/0.000/1.000. Query-to-gold-path token overlap: `models`.
- **Observed evidence — Semantic over BM25:** `9a326250f0d9b6336a9cf026` has BM25/semantic/hybrid Recall@10 of 0.000/1.000/1.000 and RR of 0.000/0.500/0.200. Query-to-gold-path token overlap: `utils`.
- **Observed evidence — hybrid promotion:** `bbcbbc2c59c7bfe7fbe781a9` has Recall@5 BM25/semantic/hybrid = 0.000/0.000/1.000. RRF did not retrieve a file absent from both input top-10 lists; it promoted consensus/complementary candidates within those lists.
- **Observed evidence — shared failures:** 14 tasks have Recall@10 = 0 for all three methods.

### trace2code

- **Observed evidence — BM25 over semantic:** `ddc4c4966436317b69c8484b` has BM25/semantic/hybrid Recall@10 of 1.000/0.000/1.000 and RR of 1.000/0.000/0.500. Query-to-gold-path token overlap: `none`.
- **Observed evidence — Semantic over BM25:** `d4149b3f568dfe275250b62e` has BM25/semantic/hybrid Recall@10 of 0.000/1.000/1.000 and RR of 0.000/0.500/0.333. Query-to-gold-path token overlap: `caddyauth, caddyhttp, modules`.
- **Observed evidence — hybrid promotion:** `94882daee852885df4f04f6e` has Recall@5 BM25/semantic/hybrid = 0.000/0.000/1.000. RRF did not retrieve a file absent from both input top-10 lists; it promoted consensus/complementary candidates within those lists.
- **Observed evidence — shared failures:** 36 tasks have Recall@10 = 0 for all three methods.

### code2test

- **Observed evidence — BM25 over semantic:** `23a2b9be96f7a7fd29d64e25` has BM25/semantic/hybrid Recall@10 of 1.000/0.000/1.000 and RR of 0.500/0.000/0.250. Query-to-gold-path token overlap: `cli, serve`.
- **Observed evidence — Semantic over BM25:** `d7a097e10a28d74d388f9a1c` has BM25/semantic/hybrid Recall@10 of 0.000/1.000/1.000 and RR of 0.000/1.000/0.250. Query-to-gold-path token overlap: `auth, test`.
- **Observed evidence — hybrid promotion:** `1bb413019cf24674eb1c59b1` has Recall@5 BM25/semantic/hybrid = 0.000/0.000/1.000. RRF did not retrieve a file absent from both input top-10 lists; it promoted consensus/complementary candidates within those lists.
- **Observed evidence — shared failures:** 52 tasks have Recall@10 = 0 for all three methods.

## Cautious interpretation

Exact identifiers and path terms are directly measurable in individual queries, but their presence does not isolate a causal effect. Semantic wins can also retain lexical overlap, while a lack of path-token overlap does not establish that file contents use different vocabulary. Hybrid gains reflect rank fusion over the same two top-10 inputs, not new evidence. These patterns should therefore be read as hypotheses supported by task examples, not universal task-type rules.
