"""Adapter for anchored edit-to-ripple tasks."""

from __future__ import annotations

from typing import Any

from tasks import RetrievalTask, _require_common


def adapt(sample: dict[str, Any]) -> RetrievalTask:
    task_id, repo, base_commit = _require_common(sample, "edit2ripple")
    query = sample.get("query") or {}
    gold = sample.get("gold") or {}
    query_text = "\n".join(str(query.get(key) or "") for key in ("intent", "anchor_diff"))
    excluded = [str(path) for path in gold.get("given_files") or [] if path]
    anchor = str(query.get("anchor_file") or "")
    if anchor and anchor not in excluded:
        excluded.append(anchor)
    return RetrievalTask(
        task_id,
        "edit2ripple",
        repo,
        base_commit,
        query_text,
        tuple(excluded),
        tuple(str(path) for path in gold.get("files") or [] if path),
    )
