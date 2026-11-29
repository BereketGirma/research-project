# Reproducing the retrieval study with Docker

This container reproduces the BM25, semantic, and hybrid RRF experiments for
the three Agent Retrieval Bench v2 task types reported in the paper:

- `v2_edit2ripple` (58 tasks)
- `v2_trace2code` (101 tasks)
- `v2_code2test` (106 tasks)

The image pins Python dependencies in `requirements.lock` and installs the
CPU-only PyTorch wheel from PyTorch's official package index. Semantic retrieval
uses `sentence-transformers/all-MiniLM-L6-v2` at model revision
`1110a243fdf4706b3f48f1d95db1a4f5529b4d41`. ARB release archives are checked
against SHA-256 digests before extraction.

## Prerequisites

- Docker with the Compose plugin
- Approximately 10 GB of free disk space for release archives, extracted
  corpora, the container image, and the Hugging Face model cache
- Internet access for the initial image build, dataset download, and model
  download

The semantic stage is CPU-only by default and may take several hours depending
on the host. Stages are separate so interrupted work can be resumed.

## Build and test

```bash
docker compose build
docker compose run --rm research scripts/reproduce.sh data
docker compose run --rm research scripts/reproduce.sh test
```

The data command downloads only the three releases used in the study. It
verifies the published checksums and extracts benchmark and corpus files into
the host's `data/` directory.

## Run the experiment in stages

```bash
docker compose run --rm research scripts/reproduce.sh bm25
docker compose run --rm research scripts/reproduce.sh semantic
docker compose run --rm research scripts/reproduce.sh hybrid
docker compose run --rm research scripts/reproduce.sh analyze
docker compose run --rm research scripts/reproduce.sh verify
```

Generated files are written to `results/reproduction/`, leaving the committed
paper results unchanged. The final command compares all 27 aggregate metrics
against `results/cross_task_retrieval_summary.csv` with a default tolerance of
`1e-12`.

To run every stage sequentially:

```bash
docker compose run --rm research scripts/reproduce.sh all
```

The semantic runners checkpoint trace2code and code2test results. Re-running
the semantic stage with the same mounted `results/reproduction/` directory
continues completed cross-task work instead of silently skipping tasks.

## Mounted state

| Host path or volume | Container path | Purpose |
|---|---|---|
| `./data` | `/workspace/data` | Benchmarks, release archives, and corpora |
| `./results` | `/workspace/results` | Published and reproduced outputs |
| `huggingface-cache` | `/cache/huggingface` | Pinned sentence-transformer files |

The container records the semantic model name and revision in newly generated
semantic CSV and summary files. Retrieval remains file-level, uses the same
task adapters and query construction for all methods, excludes only explicitly
given files, and uses RRF with fixed `k=60`.

## Paper artifact information

For an archival release, cite the repository tag or commit used for the paper,
the three benchmark manifests under `data/benchmark/`, and the container image
image ID printed by:

```bash
docker image inspect arb-retrieval-study:paper \
  --format '{{.Id}}'
```

If the image is pushed to a registry, also record its registry digest. A tagged
source commit plus `Dockerfile` and `requirements.lock` remains the portable
build specification.
