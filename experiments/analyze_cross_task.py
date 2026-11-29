#!/usr/bin/env python3
"""Validate and analyze aligned retrieval results across three ARB task types."""

from __future__ import annotations

import csv
import html
import json
import os
import re
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import wilcoxon

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from tasks import adapt_task
from retrieval.semantic import DEFAULT_MODEL_REVISION

RESULTS = Path(os.environ.get("RESULTS_DIR", ROOT / "results"))
DATA_ROOT = Path(os.environ.get("DATA_ROOT", ROOT / "data"))
TASKS = ("edit2ripple", "trace2code", "code2test")
METHODS = ("bm25", "semantic", "hybrid")
DISPLAY = {"bm25": "BM25", "semantic": "Semantic", "hybrid": "Hybrid RRF"}
EXPECTED = {"edit2ripple": 58, "trace2code": 101, "code2test": 106}
METRICS = ("recall_at_5", "recall_at_10", "reciprocal_rank")
METRIC_NAMES = {"recall_at_5": "Recall@5", "recall_at_10": "Recall@10", "reciprocal_rank": "MRR"}
COLORS = {"bm25": "#3B6FB6", "semantic": "#D97732", "hybrid": "#4D9349", "tie": "#777777"}


def result_path(task: str, method: str) -> Path:
    if task == "edit2ripple":
        return RESULTS / f"{method}_edit2ripple_all.csv"
    return RESULTS / f"{task}_{method}_all.csv"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def sample_path(task: str) -> Path:
    filename = "edit2ripple.jsonl" if task == "edit2ripple" else "samples.jsonl"
    return DATA_ROOT / f"benchmark/v2_{task}" / filename


def load() -> tuple[dict[str, dict[str, list[dict[str, str]]]], dict[str, dict[str, dict[str, Any]]]]:
    data: dict[str, dict[str, list[dict[str, str]]]] = {}
    samples: dict[str, dict[str, dict[str, Any]]] = {}
    for task in TASKS:
        data[task] = {method: read_csv(result_path(task, method)) for method in METHODS}
        if {len(rows) for rows in data[task].values()} != {EXPECTED[task]}:
            raise ValueError(f"{task}: every method must contain exactly {EXPECTED[task]} rows")
        for index in range(EXPECTED[task]):
            ids = {data[task][method][index]["task_id"] for method in METHODS}
            if len(ids) != 1:
                raise ValueError(f"{task}: task alignment mismatch at row {index + 1}")
        raw = read_jsonl(sample_path(task))
        if len(raw) != EXPECTED[task]:
            raise ValueError(f"{task}: benchmark count differs from expected release size")
        samples[task] = {str(item["id"]): item for item in raw}
        if set(samples[task]) != {row["task_id"] for row in data[task]["bm25"]}:
            raise ValueError(f"{task}: result IDs do not exactly match benchmark IDs")
    return data, samples


def means(rows: list[dict[str, str]]) -> dict[str, float]:
    return {metric: float(np.mean([float(row[metric]) for row in rows])) for metric in METRICS}


def winner(values: dict[str, float]) -> str:
    best = max(values.values())
    names = [method for method, value in values.items() if value == best]
    return names[0] if len(names) == 1 else "tie"


def win_counts(method_rows: dict[str, list[dict[str, str]]]) -> dict[str, Counter[str]]:
    counts = {metric: Counter() for metric in METRICS}
    for index in range(len(method_rows["bm25"])):
        for metric in METRICS:
            values = {method: float(method_rows[method][index][metric]) for method in METHODS}
            counts[metric][winner(values)] += 1
    return counts


def write_summaries(data: dict[str, dict[str, list[dict[str, str]]]]) -> dict[str, dict[str, dict[str, float]]]:
    summary = {task: {method: means(data[task][method]) for method in METHODS} for task in TASKS}
    for task in ("trace2code", "code2test"):
        payload = {
            "benchmark": f"Agent Retrieval Bench v2_{task}",
            "total_tasks_evaluated": EXPECTED[task],
            "methods": {
                method: {
                    "recall_at_5": summary[task][method]["recall_at_5"],
                    "recall_at_10": summary[task][method]["recall_at_10"],
                    "mrr": summary[task][method]["reciprocal_rank"],
                }
                for method in METHODS
            },
            "semantic_model": "sentence-transformers/all-MiniLM-L6-v2",
            "semantic_model_revision": DEFAULT_MODEL_REVISION,
            "hybrid": {"method": "file_level_reciprocal_rank_fusion", "rrf_k": 60, "input_depth": 10},
        }
        (RESULTS / f"{task}_summary.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    rows = []
    for task in TASKS:
        for method in METHODS:
            value = summary[task][method]
            rows.append({
                "task_type": task, "method": DISPLAY[method],
                "recall_at_5": value["recall_at_5"], "recall_at_10": value["recall_at_10"],
                "mrr": value["reciprocal_rank"], "tasks": EXPECTED[task],
            })
    with (RESULTS / "cross_task_retrieval_summary.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys()); writer.writeheader(); writer.writerows(rows)
    return summary


def table(summary: dict[str, dict[str, dict[str, float]]]) -> list[str]:
    lines = ["| Task type | Method | Recall@5 | Recall@10 | MRR |", "|---|---|---:|---:|---:|"]
    for task in TASKS:
        for method in METHODS:
            v = summary[task][method]
            lines.append(f"| {task} | {DISPLAY[method]} | {v['recall_at_5']:.4f} | {v['recall_at_10']:.4f} | {v['reciprocal_rank']:.4f} |")
    return lines


def write_analysis(data: dict[str, dict[str, list[dict[str, str]]]], summary: dict[str, dict[str, dict[str, float]]]) -> None:
    lines = ["# Cross-task retrieval analysis", "", "> Results are descriptive for these three ARB v2 releases; task type is confounded with repository mix and query schema.", "", "## Aggregate comparison", "", *table(summary), "", "## Method ranking by task type", ""]
    for task in TASKS:
        bests = []
        for metric in METRICS:
            vals = {m: summary[task][m][metric] for m in METHODS}
            bests.append(f"{METRIC_NAMES[metric]}: {DISPLAY[winner(vals)] if winner(vals) != 'tie' else 'tie'}")
        lines.append(f"- **{task}:** " + "; ".join(bests) + ".")
    lines += ["", "The aggregate ordering is not assumed to generalize beyond these releases. Differences in query evidence, corpus scale, repository composition, and gold-label role all change together with task type.", ""]
    (RESULTS / "cross_task_analysis.md").write_text("\n".join(lines), encoding="utf-8")


def token_set(text: str) -> set[str]:
    return {token.lower() for token in re.findall(r"[A-Za-z0-9]+", text) if len(token) > 2}


def example_score(rows: dict[str, list[dict[str, str]]], index: int, a: str, b: str) -> float:
    return sum(float(rows[a][index][m]) - float(rows[b][index][m]) for m in METRICS)


def write_behavior(data: dict[str, dict[str, list[dict[str, str]]]], samples: dict[str, dict[str, dict[str, Any]]], summary: dict[str, dict[str, dict[str, float]]]) -> None:
    lines = ["# Retrieval-method behavior by task type", "", "Unique wins credit a method only when it alone has the best task score; all two- or three-way best ties are counted in the tie column.", "", "## Winner counts", "", "| Task type | Metric | BM25 | Semantic | Hybrid | Ties |", "|---|---|---:|---:|---:|---:|"]
    for task in TASKS:
        counts = win_counts(data[task])
        for metric in METRICS:
            c = counts[metric]
            lines.append(f"| {task} | {METRIC_NAMES[metric]} | {c['bm25']} | {c['semantic']} | {c['hybrid']} | {c['tie']} |")
    lines += ["", "## Concrete task evidence", ""]
    for task in TASKS:
        rows = data[task]
        lines.append(f"### {task}"); lines.append("")
        for a, b, label in (("bm25", "semantic", "BM25 over semantic"), ("semantic", "bm25", "Semantic over BM25")):
            candidates = [i for i in range(len(rows[a])) if example_score(rows, i, a, b) > 0]
            if not candidates: continue
            i = max(candidates, key=lambda x: example_score(rows, x, a, b))
            raw = samples[task][rows[a][i]["task_id"]]; adapted = adapt_task(raw, task)
            overlap = sorted(token_set(adapted.query_text) & token_set(" ".join(adapted.gold_files)))
            lines.append(f"- **Observed evidence — {label}:** `{adapted.task_id}` has BM25/semantic/hybrid Recall@10 of " + "/".join(f"{float(rows[m][i]['recall_at_10']):.3f}" for m in METHODS) + f" and RR of " + "/".join(f"{float(rows[m][i]['reciprocal_rank']):.3f}" for m in METHODS) + f". Query-to-gold-path token overlap: `{', '.join(overlap) if overlap else 'none'}`.")
        recovery = [i for i in range(len(rows["hybrid"])) if float(rows["hybrid"][i]["recall_at_5"]) > max(float(rows["bm25"][i]["recall_at_5"]), float(rows["semantic"][i]["recall_at_5"]))]
        if recovery:
            i = recovery[0]
            lines.append(f"- **Observed evidence — hybrid promotion:** `{rows['hybrid'][i]['task_id']}` has Recall@5 BM25/semantic/hybrid = " + "/".join(f"{float(rows[m][i]['recall_at_5']):.3f}" for m in METHODS) + ". RRF did not retrieve a file absent from both input top-10 lists; it promoted consensus/complementary candidates within those lists.")
        failed = [i for i in range(len(rows["bm25"])) if all(float(rows[m][i]["recall_at_10"]) == 0 for m in METHODS)]
        lines.append(f"- **Observed evidence — shared failures:** {len(failed)} tasks have Recall@10 = 0 for all three methods.")
        lines.append("")
    lines += ["## Cautious interpretation", "", "Exact identifiers and path terms are directly measurable in individual queries, but their presence does not isolate a causal effect. Semantic wins can also retain lexical overlap, while a lack of path-token overlap does not establish that file contents use different vocabulary. Hybrid gains reflect rank fusion over the same two top-10 inputs, not new evidence. These patterns should therefore be read as hypotheses supported by task examples, not universal task-type rules.", ""]
    (RESULTS / "cross_task_method_behavior.md").write_text("\n".join(lines), encoding="utf-8")


def holm(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=values.__getitem__); out = [0.0] * len(values); running = 0.0
    for rank, index in enumerate(order):
        running = max(running, min(1.0, (len(values) - rank) * values[index])); out[index] = running
    return out


def write_stats(data: dict[str, dict[str, list[dict[str, str]]]]) -> list[dict[str, Any]]:
    output = []
    for task in TASKS:
        family = []
        for a, b in combinations(METHODS, 2):
            for metric in METRICS:
                va = np.array([float(x[metric]) for x in data[task][a]]); vb = np.array([float(x[metric]) for x in data[task][b]])
                diff = va - vb; nonzero = diff[diff != 0]
                if len(nonzero):
                    test = wilcoxon(va, vb, zero_method="wilcox", alternative="two-sided", method="approx")
                    stat, p = float(test.statistic), float(test.pvalue)
                else: stat, p = "", ""
                family.append({"task_type": task, "method_a": DISPLAY[a], "method_b": DISPLAY[b], "metric": METRIC_NAMES[metric], "n_pairs": len(diff), "n_nonzero_pairs": len(nonzero), "mean_difference_a_minus_b": float(np.mean(diff)), "statistic": stat, "p_value": p, "holm_adjusted_p_value": "", "significant_after_holm_0_05": "not_applicable" if p == "" else False, "a_wins": int(sum(diff > 0)), "b_wins": int(sum(diff < 0)), "ties": int(sum(diff == 0))})
        applicable = [i for i, row in enumerate(family) if row["p_value"] != ""]
        for i, adjusted in zip(applicable, holm([float(family[i]["p_value"]) for i in applicable])):
            family[i]["holm_adjusted_p_value"] = adjusted; family[i]["significant_after_holm_0_05"] = adjusted < .05
        output.extend(family)
    with (RESULTS / "cross_task_statistical_analysis.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=output[0].keys()); writer.writeheader(); writer.writerows(output)
    lines = ["# Cross-task paired statistical analysis", "", "Within each task type, the nine pairwise method-by-metric tests form one Holm-correction family. Tests are two-sided Wilcoxon signed-rank tests (`zero_method=wilcox`, asymptotic p-values); zero differences are excluded. α = 0.05 is applied to Holm-adjusted p-values. Discrete metrics, ties, and possible asymmetry of nonzero differences warrant cautious interpretation.", "", "| Task type | Comparison | Metric | Mean Δ (A−B) | W | Raw p | Holm p | Nonzero / n | Significant after Holm |", "|---|---|---|---:|---:|---:|---:|---:|---|"]
    for row in output:
        fmt = lambda x: "N/A" if x == "" else f"{float(x):.6g}"
        lines.append(f"| {row['task_type']} | {row['method_a']} vs {row['method_b']} | {row['metric']} | {row['mean_difference_a_minus_b']:.4f} | {fmt(row['statistic'])} | {fmt(row['p_value'])} | {fmt(row['holm_adjusted_p_value'])} | {row['n_nonzero_pairs']} / {row['n_pairs']} | {row['significant_after_holm_0_05']} |")
    (RESULTS / "cross_task_statistical_analysis.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return output


def short(text: str, limit: int = 220) -> str:
    clean = " ".join(text.split()); return clean if len(clean) <= limit else clean[:limit - 1] + "…"


def write_failures(data: dict[str, dict[str, list[dict[str, str]]]], samples: dict[str, dict[str, dict[str, Any]]]) -> None:
    lines = ["# Cross-task failure analysis", "", "Cases are selected mechanically by lowest mean Recall@10 across methods, then lowest mean RR. Explanations are explicitly hypotheses, not verified causes.", ""]
    for task in TASKS:
        rows = data[task]
        order = sorted(range(EXPECTED[task]), key=lambda i: (sum(float(rows[m][i]["recall_at_10"]) for m in METHODS), sum(float(rows[m][i]["reciprocal_rank"]) for m in METHODS), rows["bm25"][i]["task_id"]))[:3]
        lines += [f"## {task}", ""]
        for i in order:
            task_id = rows["bm25"][i]["task_id"]; adapted = adapt_task(samples[task][task_id], task)
            likely = {"edit2ripple": "Possible indirect ripple or cross-module relationship not expressed strongly in the anchored edit.", "trace2code": "Possible trace-to-implementation vocabulary gap or a generic failure surface that does not name the root-cause file.", "code2test": "Possible implementation-to-test naming or directory-structure gap; test targets may describe behavior differently from the change summary."}[task]
            lines += [f"### `{task_id}`", "", f"- Repository: `{adapted.repo}`", f"- Given/anchor files: `{', '.join(adapted.excluded_files) if adapted.excluded_files else 'none'}`", f"- Query summary: {short(adapted.query_text)}", f"- Gold files: `{', '.join(adapted.gold_files)}`"]
            for method in METHODS:
                top = json.loads(rows[method][i]["top_10_files"])
                lines.append(f"- {DISPLAY[method]} top results: `{', '.join(top)}`")
            lines += [f"- **Possible explanation:** {likely}", ""]
    lines += ["## Recurring candidate failure patterns", "", "- **edit2ripple:** indirect or cross-module impact can be weakly represented in the anchor diff.", "- **trace2code:** the observed failure location can differ from the root-cause implementation location, especially when traces are generic or dominated by test frames.", "- **code2test:** implementation descriptions and regression-test paths can use different naming and directory conventions; large repositories also create many plausible test distractors.", "- **Across tasks:** broad signals, multiple gold files, and file-level targets represented by only a few relevant chunks can reduce both recall and early rank.", "", "These categories are supported by the selected examples as plausible recurring descriptions; confirming causal mechanisms would require targeted query/document ablations or dependency-aware analysis.", ""]
    (RESULTS / "cross_task_failure_analysis.md").write_text("\n".join(lines), encoding="utf-8")


def svg_grouped(path: Path, title: str, ylabel: str, values: dict[str, dict[str, float]], y_max: float, series: tuple[str, ...] = METHODS) -> None:
    width, height, left, right, top, bottom = 900, 540, 90, 30, 70, 90; pw, ph = width-left-right, height-top-bottom
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">', '<rect width="100%" height="100%" fill="white"/>', '<style>text{font-family:Arial,sans-serif;fill:#222}.t{font-size:21px;font-weight:600}.l{font-size:13px}.v{font-size:11px;font-weight:600}.g{stroke:#ddd}.a{stroke:#333}</style>', f'<text x="{width/2}" y="32" text-anchor="middle" class="t">{html.escape(title)}</text>']
    for step in range(6):
        val=y_max*step/5; y=top+ph*(1-step/5); parts += [f'<line x1="{left}" y1="{y}" x2="{width-right}" y2="{y}" class="g"/>', f'<text x="{left-10}" y="{y+4}" text-anchor="end" class="l">{val:.2f}</text>']
    group=pw/len(TASKS); bar=group*(.66/len(series))
    for ti, task in enumerate(TASKS):
        for mi, method in enumerate(series):
            val=values[task][method]; x=left+ti*group+group*.13+mi*bar; y=top+ph*(1-val/y_max)
            parts += [f'<rect x="{x}" y="{y}" width="{bar*.82}" height="{top+ph-y}" fill="{COLORS[method]}"/>', f'<text x="{x+bar*.41}" y="{y-5}" text-anchor="middle" class="v">{val:.3f}</text>']
        parts.append(f'<text x="{left+(ti+.5)*group}" y="{top+ph+28}" text-anchor="middle" class="l">{task}</text>')
    parts += [f'<text x="22" y="{top+ph/2}" text-anchor="middle" class="l" transform="rotate(-90 22 {top+ph/2})">{html.escape(ylabel)}</text>']
    x=left
    for method in series:
        label = DISPLAY.get(method, "Tied best")
        parts += [f'<rect x="{x}" y="{height-30}" width="13" height="13" fill="{COLORS[method]}"/>', f'<text x="{x+19}" y="{height-19}" class="l">{label}</text>']; x += 170
    parts.append('</svg>'); path.write_text("\n".join(parts)+"\n", encoding="utf-8")


def write_figures(data: dict[str, dict[str, list[dict[str, str]]]], summary: dict[str, dict[str, dict[str, float]]]) -> None:
    directory = RESULTS / "figures/cross_task"; directory.mkdir(parents=True, exist_ok=True)
    for metric, filename in (("recall_at_5", "recall_at_5_by_task_and_method.svg"), ("recall_at_10", "recall_at_10_by_task_and_method.svg"), ("reciprocal_rank", "mrr_by_task_and_method.svg")):
        svg_grouped(directory/filename, f"{METRIC_NAMES[metric]} by task type and retrieval method", f"Mean {METRIC_NAMES[metric]}", {t:{m:summary[t][m][metric] for m in METHODS} for t in TASKS}, 1.0)
    counts = {t: win_counts(data[t])["reciprocal_rank"] for t in TASKS}
    svg_grouped(directory/"unique_mrr_winner_counts_by_task.svg", "Unique reciprocal-rank winners by task type", "Tasks", {t:{m:float(counts[t][m]) for m in METHODS} for t in TASKS}, float(max(EXPECTED.values())))
    all_counts = {}
    for task in TASKS:
        by_metric = win_counts(data[task])
        all_counts[task] = {
            key: float(sum(by_metric[metric][key] for metric in METRICS))
            for key in (*METHODS, "tie")
        }
    svg_grouped(
        directory/"method_winner_counts_by_task.svg",
        "Unique method wins and tied-best outcomes by task type",
        "Task-metric outcomes across three metrics",
        all_counts,
        float(max(EXPECTED.values()) * len(METRICS)),
        (*METHODS, "tie"),
    )


def write_draft(summary: dict[str, dict[str, dict[str, float]]], stats: list[dict[str, Any]], data: dict[str, dict[str, list[dict[str, str]]]]) -> None:
    significant = [r for r in stats if r["significant_after_holm_0_05"] is True]
    lines = ["# Cross-task Results and Discussion draft", "", "## Motivation", "", "Evaluating multiple Agent Retrieval Bench task types tests whether conclusions from anchored change-impact retrieval persist when the query and target relationship changes.", "", "## Experimental Setup", "", "The study evaluates 58 v2_edit2ripple, 101 v2_trace2code, and 106 v2_code2test tasks. BM25, `sentence-transformers/all-MiniLM-L6-v2` cosine retrieval, and file-level RRF (`k=60`, input depth 10) share snapshot matching, path/symbol/text documents, file deduplication, and Recall@5, Recall@10, and MRR evaluation. Query adapters use only fields exposed by each release; only edit2ripple excludes an explicitly given anchor file.", "", "## Aggregate Results", "", *table(summary), "", "## Task-Type Differences", ""]
    for task in TASKS:
        winners=[]
        for metric in METRICS:
            vals={m:summary[task][m][metric] for m in METHODS}; w=winner(vals); winners.append(f"{METRIC_NAMES[metric]} ({DISPLAY[w] if w!='tie' else 'tie'})")
        lines.append(f"- In **{task}**, the aggregate leaders were " + ", ".join(winners) + ".")
    lines += ["", "The results therefore permit a direct test of whether method ordering is stable across task types. Any change in ordering is evidence of task-associated variation in this benchmark, but not proof that task semantics alone caused it because repository mix, query schema, and corpus scale also differ.", "", "## Statistical Results", ""]
    if significant:
        for r in significant:
            direction = r["method_a"] if float(r["mean_difference_a_minus_b"]) > 0 else r["method_b"]
            lines.append(f"- {r['task_type']}: {r['method_a']} vs {r['method_b']} for {r['metric']} remained significant after Holm correction (adjusted p={float(r['holm_adjusted_p_value']):.4g}); the mean difference favored {direction}.")
    else: lines.append("No paired comparison remained significant after within-task Holm correction.")
    lines += ["", "Non-significant comparisons are not evidence of equivalence. Wilcoxon results are interpreted cautiously because the metrics are discrete and contain many ties.", "", "## Failure Analysis", "", "edit2ripple failures often present as indirect ripple relationships; trace2code can separate the visible failure surface from the root-cause implementation; code2test can separate implementation terminology and layout from regression-test naming. These are recurring possible explanations grounded in representative failures, not verified causal labels.", "", "## Interpretation", "", "The cross-task aggregate rankings and paired results indicate whether retrieval effectiveness is associated with software-engineering task type in these releases. Hybrid behavior should be interpreted as rank promotion over lexical and semantic candidates, not as retrieval from an independent evidence source.", "", "## Limitations", "", "All tasks come from one benchmark family; only three retrieval approaches and one semantic model are evaluated; task type is confounded with repository composition and corpus size; the hybrid uses truncated top-10 inputs; and no downstream LLM generation has yet been measured.", ""]
    (RESULTS / "cross_task_results_draft.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    data, samples = load(); summary = write_summaries(data); write_analysis(data, summary); write_behavior(data, samples, summary); stats = write_stats(data); write_failures(data, samples); write_figures(data, summary); write_draft(summary, stats, data)
    print("Generated cross-task summaries, analyses, statistics, failures, figures, and draft.")


if __name__ == "__main__":
    main()
