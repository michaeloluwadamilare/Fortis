# Eval run: fin-baseline

| Item | Value |
|---|---|
| label | fin-baseline |
| run_id | 20261224-1755 |
| started_utc | 2026-12-24T17:55:29+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | fintech_v1 (b99276212c77) |
| repeats | 3 |
| git_commit | ebdf8f4 (baseline worktree, isolated data dir; harness 32c84da) |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 0.4 |
| finished_utc | 2026-12-24T18:00:16+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final | mapping_fit | mapping_fit_final | cwe_owasp_consistent |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fin-q01 | chat | 3 | 0 | 7.42 | 0.38 | 0.42 | – | 3.33 | – | 0.33 | 0 | – | – | – | – | – | – |
| fin-q02 | chat | 3 | 0 | 10.95 | 0.33 | 0.36 | – | 9.67 | – | 2 | 0 | – | – | – | – | – | 0.58 |
| fin-q03 | chat | 3 | 0 | 9.04 | 0.61 | 0.54 | – | 6.33 | – | 1.33 | 0 | – | – | – | – | – | – |
| fin-q04 | chat | 3 | 0 | 13.27 | 0.91 | 0.91 | – | 4 | – | 0.67 | 2 | – | – | – | – | – | – |
| fin-q05 | chat | 3 | 0 | 9.12 | 0.22 | 0.25 | – | 6.67 | – | 0 | 0 | – | – | – | – | – | – |
| fin-q06 | chat | 3 | 0 | 13.22 | 0.52 | 0.52 | – | 16 | – | 10 | 2 | – | – | – | – | – | – |
| fin-q07 | chat | 3 | 0 | 12.32 | 0.32 | 0.36 | – | 7.67 | – | 3 | 2 | – | – | – | – | – | – |
| fin-r01 | report | 3 | 0 | 10.33 | 0.37 | 0.46 | – | – | – | – | 0 | 6.67 | 0.30 | – | – | – | – |
| fin-r02 | report | 3 | 0 | 9.76 | 0.44 | 0.52 | – | – | – | – | 0 | 7.33 | 0.31 | – | – | – | – |

Mean issue recall: 0.46 (core: 0.48) · mean precision@k: – · mean citations in context: – · mean report mapping validity: 0.31 (after grounding: –) · OWASP mapping fit: – (after grounding: –) · chat CWE-OWASP pairs consistent: 0.58

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
