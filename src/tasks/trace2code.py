"""Adapter for failure-trace-to-root-cause-code tasks."""

from __future__ import annotations

from typing import Any

from tasks import RetrievalTask, _require_common


def adapt(sample: dict[str, Any]) -> RetrievalTask:
    task_id, repo, base_commit = _require_common(sample, "trace2code")
    query = sample.get("query") or {}
    gold = sample.get("gold") or {}
    # Preserve every exposed failure-query signal, in a fixed order shared by
    # BM25 and semantic retrieval. No file is declared as given by this release.
    query_text = "\n".join(
        str(query.get(key) or "")
        for key in ("command", "failure_excerpt", "run_strategy", "source_type")
    )
    root_cause_files = gold.get("root_cause_files") or gold.get("related_tests") or []
    return RetrievalTask(
        task_id,
        "trace2code",
        repo,
        base_commit,
        query_text,
        (),
        tuple(str(path) for path in root_cause_files if path),
    )
