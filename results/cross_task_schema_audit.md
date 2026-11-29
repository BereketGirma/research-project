# Cross-task schema audit

This audit uses the official v2 release bundles and ARB's `target_gold_files`,
`given_files`, and corpus-baseline logic. The two new releases were inspected
before adapting the experiment; no existing edit2ripple output was changed.

| Property | edit2ripple | trace2code | code2test |
|---|---|---|---|
| Query signal | `query.intent` + `query.anchor_diff` | `query.command`, `query.failure_excerpt`, `query.run_strategy`, `query.source_type` | `query.pr_title`, `query.pr_body`, plus `query.changed_file` or `query.changed_file_summary` and `query.implementation_files` |
| Gold labels | `gold.files` | `gold.root_cause_files` (ARB fallback: `related_tests`) | `gold.related_tests` |
| Given files | `query.anchor_file`, also represented by `gold.given_files` | None declared | None declared |
| Files excluded | Anchor/given file | None | None; implementation paths are query evidence, not declared given files |
| Corpus matching key | `(repo, base_commit)` | `(repo, base_commit)` | `(repo, base_commit)` |
| Matching corpus | `data/corpus/v2_edit2ripple/<owner>__<repo>/<commit>.chunks.jsonl` | `data/corpus/v2_trace2code/<owner>__<repo>/<commit>.chunks.jsonl` | `data/corpus/v2_code2test/<owner>__<repo>/<commit>.chunks.jsonl` |
| Evaluation level | File | File | File |
| Release size | 58 tasks | 101 tasks | 106 tasks |

## Methodological decisions

- Retrieval documents remain `path + symbol + chunk text` for all methods.
- Query values are joined in the fixed order shown above. The same resulting
  query string is supplied to BM25 and semantic retrieval, and hybrid consumes
  their file rankings. `implementation_file_count` is omitted because it is
  derived metadata rather than retrieval content.
- trace2code and code2test use all corpus files as candidates. ARB's v2 schemas
  contain no `gold.given_files` for these releases, and ARB's corpus evaluator
  likewise does not infer exclusions from paths mentioned in a query.
- Gold paths are evaluated at file level. Chunk rankings are deduplicated by
  retaining the highest-scoring chunk for each path.
- The exact repository snapshot is selected by both `repo` and `base_commit`;
  a run fails rather than silently skipping a missing or mismatched snapshot.

## Release inspection

The official releases contain 101 trace2code samples across 98 corpus
snapshots (356,074 chunks) and 106 code2test samples across 100 snapshots
(4,262,573 chunks). Both use `samples.jsonl`; their common gold records also
contain supporting and distractor annotations, but those are not treated as
file-retrieval targets in this controlled comparison.
