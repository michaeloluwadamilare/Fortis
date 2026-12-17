# Eval run: baseline

| Item | Value |
|---|---|
| label | baseline |
| run_id | 20261216-2349 |
| started_utc | 2026-12-16T23:49:18+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | lab_v1 (c2da536ca630) |
| repeats | 3 |
| git_commit | ebdf8f4 |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 2.1 |
| finished_utc | 2026-12-16T23:58:43+00:00 |
| rescored | 2026-12-17T00:20:49+00:00 with lab_v1 (f3c4031ab5db) |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lab1-q01 | chat | 3 | 0 | 13.38 | 0.39 | 0.39 | 0.00 | 12.33 | 0.39 | 6.33 | 2 | – | – |
| lab1-q01-distractor | chat | 3 | 0 | 13.36 | 0.73 | 0.73 | 0.00 | 20.33 | 0.09 | 11 | 0 | – | – |
| lab1-q02 | chat | 3 | 0 | 5.71 | 0.96 | 0.96 | 0.25 | 7.67 | 0.41 | 0 | 0 | – | – |
| lab2-q01 | chat | 3 | 0 | 14.07 | 0.65 | 0.71 | – | 7.33 | 0.09 | 1.67 | 2 | – | – |
| lab2-q02 | chat | 3 | 0 | 11.37 | 1.00 | 1.00 | – | 8 | 0.10 | 1 | 1 | – | – |
| lab2-q03 | chat | 3 | 0 | 14.06 | 1.00 | 1.00 | – | 10 | 0.22 | 2.67 | 2 | – | – |
| lab2-q04 | chat | 3 | 0 | 9.88 | 1.00 | 1.00 | 0.25 | 10 | 0.21 | 2.67 | 0 | – | – |
| lab3-r01 | report | 3 | 0 | 13.99 | 0.58 | 0.64 | – | – | – | – | 0 | 9.33 | 0.93 |
| lab3-r02 | report | 3 | 0 | 11.84 | 0.86 | 0.92 | – | – | – | – | 0 | 8.33 | 0.92 |
| lab3-r03 | report | 3 | 0 | 13.59 | 0.76 | 0.82 | – | – | – | – | 0 | 10.67 | 0.13 |
| lab4-q01 | chat | 3 | 0 | 13.35 | 0.27 | 0.33 | – | 12.33 | 0.03 | 5 | 1 | – | – |
| lab4-q02 | chat | 3 | 0 | 13.32 | 0.24 | 0.30 | – | 12.33 | 0.03 | 6 | 2 | – | – |
| lab4-q03 | chat | 3 | 0 | 13.93 | 0.62 | 0.67 | 0.00 | 9.67 | 0.19 | 1.67 | 2 | – | – |
| lab5-q01 | chat | 3 | 0 | 8.86 | 0.53 | 0.58 | – | 4 | 0.36 | 0 | 0 | – | – |
| lab5-q02 | chat | 3 | 0 | 9.10 | 1.00 | 1.00 | – | 4.67 | 0.42 | 0.33 | 0 | – | – |

Mean issue recall: 0.71 (core: 0.74) · mean precision@k: 0.10 · mean citations in context: 0.21 · mean report mapping validity: 0.66

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
