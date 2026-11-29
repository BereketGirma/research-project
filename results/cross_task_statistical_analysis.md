# Cross-task paired statistical analysis

Within each task type, the nine pairwise method-by-metric tests form one Holm-correction family. Tests are two-sided Wilcoxon signed-rank tests (`zero_method=wilcox`, asymptotic p-values); zero differences are excluded. α = 0.05 is applied to Holm-adjusted p-values. Discrete metrics, ties, and possible asymmetry of nonzero differences warrant cautious interpretation.

| Task type | Comparison | Metric | Mean Δ (A−B) | W | Raw p | Holm p | Nonzero / n | Significant after Holm |
|---|---|---|---:|---:|---:|---:|---:|---|
| edit2ripple | BM25 vs Semantic | Recall@5 | 0.0560 | 137 | 0.481098 | 0.962195 | 25 / 58 | False |
| edit2ripple | BM25 vs Semantic | Recall@10 | 0.0072 | 94 | 0.96733 | 0.96733 | 19 / 58 | False |
| edit2ripple | BM25 vs Semantic | MRR | 0.0920 | 255.5 | 0.147302 | 0.908643 | 37 / 58 | False |
| edit2ripple | BM25 vs Hybrid RRF | Recall@5 | -0.0575 | 16.5 | 0.243946 | 0.908643 | 10 / 58 | False |
| edit2ripple | BM25 vs Hybrid RRF | Recall@10 | -0.0603 | 22.5 | 0.191389 | 0.908643 | 12 / 58 | False |
| edit2ripple | BM25 vs Hybrid RRF | MRR | -0.0509 | 120.5 | 0.162108 | 0.908643 | 26 / 58 | False |
| edit2ripple | Semantic vs Hybrid RRF | Recall@5 | -0.1135 | 40.5 | 0.0465426 | 0.37234 | 18 / 58 | False |
| edit2ripple | Semantic vs Hybrid RRF | Recall@10 | -0.0675 | 28.5 | 0.129806 | 0.908643 | 14 / 58 | False |
| edit2ripple | Semantic vs Hybrid RRF | MRR | -0.1429 | 85 | 0.0041493 | 0.0373437 | 29 / 58 | True |
| trace2code | BM25 vs Semantic | Recall@5 | 0.1370 | 206.5 | 0.0131482 | 0.0788891 | 38 / 101 | False |
| trace2code | BM25 vs Semantic | Recall@10 | 0.1914 | 171 | 0.000692139 | 0.00553711 | 40 / 101 | True |
| trace2code | BM25 vs Semantic | MRR | 0.0697 | 642 | 0.0188769 | 0.0943843 | 62 / 101 | False |
| trace2code | BM25 vs Hybrid RRF | Recall@5 | 0.0693 | 103.5 | 0.167629 | 0.502888 | 24 / 101 | False |
| trace2code | BM25 vs Hybrid RRF | Recall@10 | 0.0182 | 64 | 0.540089 | 1 | 17 / 101 | False |
| trace2code | BM25 vs Hybrid RRF | MRR | 0.0143 | 704 | 0.58001 | 1 | 55 / 101 | False |
| trace2code | Semantic vs Hybrid RRF | Recall@5 | -0.0677 | 51 | 0.0652172 | 0.260869 | 19 / 101 | False |
| trace2code | Semantic vs Hybrid RRF | Recall@10 | -0.1733 | 33 | 0.000260518 | 0.00234466 | 25 / 101 | True |
| trace2code | Semantic vs Hybrid RRF | MRR | -0.0554 | 392.5 | 0.0111451 | 0.0780156 | 51 / 101 | False |
| code2test | BM25 vs Semantic | Recall@5 | -0.0928 | 119 | 0.0146953 | 0.0881717 | 30 / 106 | False |
| code2test | BM25 vs Semantic | Recall@10 | -0.1107 | 195.5 | 0.0150841 | 0.0881717 | 37 / 106 | False |
| code2test | BM25 vs Semantic | MRR | -0.0643 | 395.5 | 0.0307857 | 0.123143 | 49 / 106 | False |
| code2test | BM25 vs Hybrid RRF | Recall@5 | -0.1053 | 32 | 0.00368682 | 0.0294946 | 20 / 106 | True |
| code2test | BM25 vs Hybrid RRF | Recall@10 | -0.1038 | 31.5 | 0.0024607 | 0.0221463 | 21 / 106 | True |
| code2test | BM25 vs Hybrid RRF | MRR | -0.0392 | 195 | 0.00646632 | 0.0452642 | 39 / 106 | True |
| code2test | Semantic vs Hybrid RRF | Recall@5 | -0.0126 | 36 | 0.809128 | 1 | 12 / 106 | False |
| code2test | Semantic vs Hybrid RRF | Recall@10 | 0.0069 | 87.5 | 0.758756 | 1 | 19 / 106 | False |
| code2test | Semantic vs Hybrid RRF | MRR | 0.0251 | 473.5 | 0.463955 | 1 | 46 / 106 | False |
