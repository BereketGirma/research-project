# Agent Retrieval Bench data

This directory contains the exact Agent Retrieval Bench v2 releases used in
the retrieval experiments:

| Release | Tasks | Corpus chunks |
|---|---:|---:|
| `v2_edit2ripple` | 58 | 1,186,092 |
| `v2_trace2code` | 101 | 356,074 |
| `v2_code2test` | 106 | 4,262,573 |

The files were copied from the official `agent-retrieval-bench` release data.
Each tracked `data/benchmark/<release>/manifest.json` records the release
schema, source benchmark, task count, repository counts, and corpus coverage.

## Version-control policy

Benchmark JSONL files and manifests are tracked because they define the study
samples and gold labels. The chunk corpora under `data/corpus/` total several
gigabytes and are intentionally ignored by Git. They must still exist locally
to reproduce retrieval runs.

Expected local layout:

```text
data/
├── benchmark/
│   ├── v2_edit2ripple/
│   ├── v2_trace2code/
│   └── v2_code2test/
└── corpus/
    ├── v2_edit2ripple/
    ├── v2_trace2code/
    └── v2_code2test/
```

The experiment runners match each task to a corpus snapshot using the exact
`(repo, base_commit)` pair and fail visibly if the required snapshot is absent
or inconsistent.
