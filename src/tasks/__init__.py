"""Task adapters for the Agent Retrieval Bench releases used in this study."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class RetrievalTask:
    """The task fields shared by every retrieval experiment."""

    task_id: str
    task_type: str
    repo: str
    base_commit: str
    query_text: str
    excluded_files: tuple[str, ...]
    gold_files: tuple[str, ...]


def _require_common(sample: dict[str, Any], task_type: str) -> tuple[str, str, str]:
    task_id = str(sample.get("id") or sample.get("task_id") or "")
    repo = str(sample.get("repo") or "")
    base_commit = str(sample.get("base_commit") or "")
    if not task_id or not repo or not base_commit:
        raise ValueError(f"{task_type} sample is missing id, repo, or base_commit")
    return task_id, repo, base_commit


def adapt_task(sample: dict[str, Any], task_type: str | None = None) -> RetrievalTask:
    """Dispatch a raw benchmark sample to its task-specific adapter."""

    resolved = str(task_type or sample.get("task_type") or "").removeprefix("v2_")
    adapters: dict[str, Callable[[dict[str, Any]], RetrievalTask]]
    from tasks.code2test import adapt as adapt_code2test
    from tasks.edit2ripple import adapt as adapt_edit2ripple
    from tasks.trace2code import adapt as adapt_trace2code

    adapters = {
        "edit2ripple": adapt_edit2ripple,
        "trace2code": adapt_trace2code,
        "code2test": adapt_code2test,
    }
    if resolved not in adapters:
        raise ValueError(f"Unsupported task type: {resolved!r}")
    task = adapters[resolved](sample)
    if not task.query_text.strip():
        raise ValueError(f"Task {task.task_id!r} has an empty retrieval query")
    if not task.gold_files:
        raise ValueError(f"Task {task.task_id!r} has no evaluation gold files")
    return task


__all__ = ["RetrievalTask", "adapt_task"]
