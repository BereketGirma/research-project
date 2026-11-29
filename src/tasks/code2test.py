"""Adapter for implementation-change-to-regression-test tasks."""

from __future__ import annotations

from typing import Any

from tasks import RetrievalTask, _require_common


def _text(value: Any) -> str:
    if isinstance(value, list):
        return "\n".join(str(item) for item in value if item)
    return str(value or "")


def adapt(sample: dict[str, Any]) -> RetrievalTask:
    task_id, repo, base_commit = _require_common(sample, "code2test")
    query = sample.get("query") or {}
    gold = sample.get("gold") or {}
    # implementation_file_count is derived metadata, not query content. The
    # paths and summary themselves are retained, along with the PR text.
    query_text = "\n".join(
        _text(query.get(key))
        for key in (
            "pr_title",
            "pr_body",
            "changed_file",
            "changed_file_summary",
            "implementation_files",
        )
    )
    return RetrievalTask(
        task_id,
        "code2test",
        repo,
        base_commit,
        query_text,
        (),
        tuple(str(path) for path in gold.get("related_tests") or [] if path),
    )
