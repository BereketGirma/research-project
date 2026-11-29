#!/usr/bin/env python3
"""Run one retrieval method on an adapted ARB task release."""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
from collections import OrderedDict
from pathlib import Path
from typing import Any, Iterable

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
for path in (PROJECT_ROOT, SRC_ROOT):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from experiments.run_bm25 import corpus_path, read_jsonl, validate_corpus
from retrieval.bm25 import evaluate_ranking, rank_files as rank_bm25, searchable_text
from retrieval.hybrid import DEFAULT_RRF_K, reciprocal_rank_fusion
from retrieval.semantic import (
    DEFAULT_MODEL_NAME,
    DEFAULT_MODEL_REVISION,
    load_model,
    rank_files as rank_semantic,
)
from tasks import RetrievalTask, adapt_task

DATA_ROOT = Path(os.environ.get("DATA_ROOT", PROJECT_ROOT / "data"))
RESULTS_ROOT = Path(os.environ.get("RESULTS_DIR", PROJECT_ROOT / "results"))
CSV_COLUMNS = (
    "task_id",
    "task_type",
    "repo",
    "base_commit",
    "anchor_file",
    "query_text",
    "excluded_files",
    "gold_files",
    "top_10_files",
    "recall_at_5",
    "recall_at_10",
    "reciprocal_rank",
    "model",
    "model_revision",
    "rrf_k",
)


def defaults(task_type: str, method: str, limit: int | None) -> tuple[Path, Path, Path]:
    release = f"v2_{task_type}"
    benchmark = DATA_ROOT / "benchmark" / release / "samples.jsonl"
    corpus = DATA_ROOT / "corpus" / release
    suffix = "first10" if limit == 10 else "all"
    output = RESULTS_ROOT / ("validation" if limit == 10 else "") / f"{task_type}_{method}_{suffix}.csv"
    return benchmark, corpus, output


def row_for(
    task: RetrievalTask,
    top_files: list[str],
    *,
    model: str = "",
    model_revision: str = "",
    rrf_k: str = "",
) -> dict[str, Any]:
    metrics = evaluate_ranking(task.gold_files, top_files)
    anchor = task.excluded_files[0] if task.task_type == "edit2ripple" and task.excluded_files else ""
    return {
        "task_id": task.task_id,
        "task_type": task.task_type,
        "repo": task.repo,
        "base_commit": task.base_commit,
        "anchor_file": anchor,
        "query_text": task.query_text,
        "excluded_files": json.dumps(task.excluded_files, ensure_ascii=False),
        "gold_files": json.dumps(task.gold_files, ensure_ascii=False),
        "top_10_files": json.dumps(top_files, ensure_ascii=False),
        "recall_at_5": metrics.recall_at_5,
        "recall_at_10": metrics.recall_at_10,
        "reciprocal_rank": metrics.reciprocal_rank,
        "model": model,
        "model_revision": model_revision,
        "rrf_k": rrf_k,
    }


def write_rows(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    os.replace(temporary, path)


def read_rows(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        return []
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def summarize(rows: list[dict[str, Any]], elapsed: float, **metadata: Any) -> dict[str, Any]:
    count = len(rows)
    if not count:
        raise ValueError("No task rows were produced")
    return {
        "total_tasks_evaluated": count,
        "mean_recall_at_5": sum(float(row["recall_at_5"]) for row in rows) / count,
        "mean_recall_at_10": sum(float(row["recall_at_10"]) for row in rows) / count,
        "mrr": sum(float(row["reciprocal_rank"]) for row in rows) / count,
        "elapsed_seconds": elapsed,
        **metadata,
    }


def encode_with_previous_snapshot_cache(
    chunks: list[dict[str, Any]],
    model: Any,
    batch_size: int,
    previous: dict[str, np.ndarray[Any, Any]],
) -> tuple[np.ndarray[Any, Any], dict[str, np.ndarray[Any, Any]], int]:
    """Reuse vectors only for byte-identical prior or duplicate documents."""

    documents = [searchable_text(chunk) for chunk in chunks]
    missing = list(dict.fromkeys(document for document in documents if document not in previous))
    encoded: dict[str, np.ndarray[Any, Any]] = {}
    if missing:
        vectors = np.asarray(model.encode(
            missing,
            batch_size=batch_size,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        ))
        encoded = dict(zip(missing, vectors))
    current = {document: previous.get(document, encoded.get(document)) for document in dict.fromkeys(documents)}
    if any(vector is None for vector in current.values()):
        raise RuntimeError("Embedding cache failed to resolve a document")
    matrix = np.stack([current[document] for document in documents])
    return matrix, current, len(documents) - len(missing)


def run_base(
    method: str,
    task_type: str,
    benchmark: Path,
    corpus_dir: Path,
    output: Path,
    limit: int | None,
    batch_size: int,
    device: str,
    resume: bool,
) -> dict[str, Any]:
    started = time.perf_counter()
    samples = list(read_jsonl(benchmark))
    if limit is not None:
        samples = samples[:limit]
    tasks = [adapt_task(sample, task_type) for sample in samples]
    if not tasks:
        raise ValueError(f"No tasks found in {benchmark}")
    partial = output.with_suffix(output.suffix + ".partial")
    if output.exists() and not resume:
        raise FileExistsError(f"Refusing to overwrite existing result: {output}")
    existing = read_rows(output if output.exists() else partial) if resume else []
    completed = {row["task_id"] for row in existing}
    rows_by_id: dict[str, dict[str, Any]] = {row["task_id"]: row for row in existing}

    model = load_model(DEFAULT_MODEL_NAME, device=device) if method == "semantic" else None
    groups: OrderedDict[Path, list[tuple[dict[str, Any], RetrievalTask]]] = OrderedDict()
    for sample, task in zip(samples, tasks):
        if task.task_id not in completed:
            groups.setdefault(corpus_path(corpus_dir, sample), []).append((sample, task))

    cached_repo = ""
    previous_embeddings: dict[str, np.ndarray[Any, Any]] = {}
    reused_total = 0
    encoded_total = 0
    for number, (chunks_path, group) in enumerate(groups.items(), start=1):
        if not chunks_path.is_file():
            raise FileNotFoundError(f"Corpus not found: {chunks_path}")
        chunks = list(read_jsonl(chunks_path))
        if not chunks:
            raise ValueError(f"Corpus is empty: {chunks_path}")
        validate_corpus(chunks, group[0][0], chunks_path)
        print(f"{method}: snapshot {number}/{len(groups)} ({len(chunks):,} chunks)", flush=True)
        if model is not None:
            repo = group[0][1].repo
            if repo != cached_repo:
                cached_repo = repo
                previous_embeddings = {}
            embeddings, previous_embeddings, reused = encode_with_previous_snapshot_cache(
                chunks, model, batch_size, previous_embeddings
            )
            reused_total += reused
            encoded_total += len(chunks) - reused
            print(f"semantic cache: reused_exact={reused:,}, encoded={len(chunks)-reused:,}", flush=True)
        else:
            embeddings = None
        for sample, task in group:
            if method == "bm25":
                ranked = rank_bm25(
                    sample,
                    chunks,
                    top_k=10,
                    query_text=task.query_text,
                    excluded_files=task.excluded_files,
                )
            else:
                ranked = rank_semantic(
                    sample,
                    chunks,
                    model,
                    top_k=10,
                    batch_size=batch_size,
                    chunk_embeddings=embeddings,
                    query_text=task.query_text,
                    excluded_files=task.excluded_files,
                )
            rows_by_id[task.task_id] = row_for(
                task,
                [result.path for result in ranked],
                model=DEFAULT_MODEL_NAME if method == "semantic" else "",
                model_revision=DEFAULT_MODEL_REVISION if method == "semantic" else "",
            )
            ordered = [rows_by_id[item.task_id] for item in tasks if item.task_id in rows_by_id]
            write_rows(partial, ordered)

    rows = [rows_by_id[task.task_id] for task in tasks]
    write_rows(output, rows)
    if partial.exists():
        partial.unlink()
    return summarize(
        rows,
        time.perf_counter() - started,
        task_type=task_type,
        method=method,
        model=DEFAULT_MODEL_NAME if method == "semantic" else None,
        model_revision=DEFAULT_MODEL_REVISION if method == "semantic" else None,
        device=device if method == "semantic" else None,
        chunks_encoded=encoded_total if method == "semantic" else None,
        chunk_vectors_reused_by_exact_document_match=reused_total if method == "semantic" else None,
    )


def run_hybrid(bm25_path: Path, semantic_path: Path, output: Path, resume: bool) -> dict[str, Any]:
    started = time.perf_counter()
    if output.exists() and not resume:
        raise FileExistsError(f"Refusing to overwrite existing result: {output}")
    bm25_rows = read_rows(bm25_path)
    semantic_rows = read_rows(semantic_path)
    if not bm25_rows or len(bm25_rows) != len(semantic_rows):
        raise ValueError("BM25 and semantic inputs must have the same non-zero task count")
    rows = []
    for bm25, semantic in zip(bm25_rows, semantic_rows):
        for field in ("task_id", "task_type", "repo", "base_commit", "query_text", "excluded_files", "gold_files"):
            if bm25[field] != semantic[field]:
                raise ValueError(f"Input mismatch for {field} at task {bm25['task_id']}")
        fused = reciprocal_rank_fusion(
            json.loads(bm25["top_10_files"]),
            json.loads(semantic["top_10_files"]),
            top_k=10,
            rrf_k=DEFAULT_RRF_K,
        )
        task = RetrievalTask(
            bm25["task_id"], bm25["task_type"], bm25["repo"], bm25["base_commit"],
            bm25["query_text"], tuple(json.loads(bm25["excluded_files"])), tuple(json.loads(bm25["gold_files"])),
        )
        rows.append(row_for(task, [item.path for item in fused], rrf_k=str(DEFAULT_RRF_K)))
    write_rows(output, rows)
    return summarize(
        rows,
        time.perf_counter() - started,
        task_type=rows[0]["task_type"],
        method="hybrid",
        fusion="file_level_reciprocal_rank_fusion",
        rrf_k=DEFAULT_RRF_K,
        input_depth=10,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task_type", choices=("trace2code", "code2test"))
    parser.add_argument("method", choices=("bm25", "semantic", "hybrid"))
    parser.add_argument("--benchmark", type=Path)
    parser.add_argument("--corpus-dir", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--bm25", type=Path)
    parser.add_argument("--semantic", type=Path)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--device", default="cpu", choices=("cpu", "mps"))
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    default_benchmark, default_corpus, default_output = defaults(args.task_type, args.method, args.limit)
    output = args.output or default_output
    if args.method == "hybrid":
        suffix = "first10" if args.limit == 10 else "all"
        directory = RESULTS_ROOT / ("validation" if args.limit == 10 else "")
        summary = run_hybrid(
            args.bm25 or directory / f"{args.task_type}_bm25_{suffix}.csv",
            args.semantic or directory / f"{args.task_type}_semantic_{suffix}.csv",
            output,
            args.resume,
        )
    else:
        summary = run_base(
            args.method,
            args.task_type,
            args.benchmark or default_benchmark,
            args.corpus_dir or default_corpus,
            output,
            args.limit,
            args.batch_size,
            args.device,
            args.resume,
        )
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
