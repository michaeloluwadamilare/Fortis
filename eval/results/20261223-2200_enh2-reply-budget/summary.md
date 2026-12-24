# Eval run: enh2-reply-budget

| Item | Value |
|---|---|
| label | enh2-reply-budget |
| run_id | 20261223-2200 |
| started_utc | 2026-12-23T22:00:53+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | lab_v1 (f3c4031ab5db) |
| repeats | 3 |
| git_commit | 849a709 |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 2.2 |
| finished_utc | 2026-12-23T22:11:08+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lab1-q01 | chat | 3 | 0 | 10.84 | 0.39 | 0.39 | 0.00 | 12.33 | 0.39 | 6.33 | 1 | – | – |
| lab1-q01-distractor | chat | 3 | 0 | 14.71 | 0.73 | 0.73 | 0.00 | 21.33 | 0.11 | 11 | 0 | – | – |
| lab1-q02 | chat | 3 | 0 | 5.37 | 0.96 | 0.96 | 0.25 | 7.67 | 0.41 | 0 | 0 | – | – |
| lab2-q01 | chat | 3 | 0 | 17.33 | 0.68 | 0.74 | – | 10.33 | 0.10 | 2.33 | 0 | – | – |
| lab2-q02 | chat | 3 | 0 | 11.10 | 1.00 | 1.00 | – | 8.33 | 0.10 | 1 | 0 | – | – |
| lab2-q03 | chat | 3 | 0 | 19.40 | 1.00 | 1.00 | – | 11 | 0.19 | 3 | 0 | – | – |
| lab2-q04 | chat | 3 | 0 | 9.26 | 1.00 | 1.00 | 0.25 | 10 | 0.21 | 2.67 | 0 | – | – |
| lab3-r01 | report | 3 | 0 | 14.60 | 0.71 | 0.77 | – | – | – | – | 0 | 10.33 | 0.97 |
| lab3-r02 | report | 3 | 0 | 11.08 | 0.91 | 0.95 | – | – | – | – | 0 | 9.33 | 0.89 |
| lab3-r03 | report | 3 | 0 | 13.21 | 0.79 | 0.85 | – | – | – | – | 0 | 11.33 | 0.03 |
| lab4-q01 | chat | 3 | 0 | 16.13 | 0.18 | 0.22 | – | 12.67 | 0.07 | 6 | 0 | – | – |
| lab4-q02 | chat | 3 | 0 | 13.86 | 0.27 | 0.33 | – | 7.67 | 0.05 | 3.33 | 0 | – | – |
| lab4-q03 | chat | 3 | 0 | 22.59 | 0.79 | 0.85 | 0.00 | 16.33 | 0.24 | 5 | 0 | – | – |
| lab5-q01 | chat | 3 | 0 | 8.27 | 0.53 | 0.58 | – | 4 | 0.36 | 0 | 0 | – | – |
| lab5-q02 | chat | 3 | 0 | 8.55 | 1.00 | 1.00 | – | 4.67 | 0.42 | 0.33 | 0 | – | – |

Mean issue recall: 0.73 (core: 0.76) · mean precision@k: 0.10 · mean citations in context: 0.22 · mean report mapping validity: 0.63

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
