# Eval run: enh4-gap-review

| Item | Value |
|---|---|
| label | enh4-gap-review |
| run_id | 20261224-0509 |
| started_utc | 2026-12-24T05:09:06+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | lab_v1 (f3c4031ab5db) |
| repeats | 3 |
| git_commit | 887e5af (dirty) |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 2.2 |
| finished_utc | 2026-12-24T05:17:47+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lab1-q01 | chat | 3 | 0 | 10.19 | 0.76 | 0.76 | 0.13 | 17.67 | 1.00 | 0 | 0 | – | – | – |
| lab1-q01-distractor | chat | 3 | 0 | 9.16 | 0.79 | 0.79 | 0.13 | 10.67 | 1.00 | 0 | 0 | – | – | – |
| lab1-q02 | chat | 3 | 0 | 4.61 | 1.00 | 1.00 | 0.95 | 28 | 1.00 | 0 | 0 | – | – | – |
| lab2-q01 | chat | 3 | 0 | 11.30 | 0.67 | 0.73 | – | 13.67 | 1.00 | 0 | 0 | – | – | – |
| lab2-q02 | chat | 3 | 0 | 10.03 | 1.00 | 1.00 | – | 13.33 | 0.97 | 0.33 | 0 | – | – | – |
| lab2-q03 | chat | 3 | 0 | 15.46 | 1.00 | 1.00 | – | 17 | 1.00 | 0 | 0 | – | – | – |
| lab2-q04 | chat | 3 | 0 | 8.65 | 1.00 | 1.00 | 0.63 | 5.67 | 1.00 | 0 | 0 | – | – | – |
| lab3-r01 | report | 3 | 0 | 16.05 | 0.64 | 0.70 | – | – | – | – | 0 | 10.67 | 0.97 | 0.97 |
| lab3-r02 | report | 3 | 0 | 12.03 | 0.86 | 0.92 | – | – | – | – | 0 | 9.33 | 1.00 | 1.00 |
| lab3-r03 | report | 3 | 0 | 12.50 | 0.79 | 0.85 | – | – | – | – | 0 | 10.67 | 1.00 | 1.00 |
| lab4-q01 | chat | 3 | 0 | 12.23 | 0.27 | 0.33 | – | 7.67 | 1.00 | 0 | 0 | – | – | – |
| lab4-q02 | chat | 3 | 0 | 12.20 | 0.15 | 0.18 | – | 9.33 | 1.00 | 0 | 0 | – | – | – |
| lab4-q03 | chat | 3 | 0 | 21.73 | 0.81 | 0.87 | 0.32 | 23 | 0.97 | 0.67 | 0 | – | – | – |
| lab5-q01 | chat | 3 | 0 | 5.53 | 0.56 | 0.61 | – | 8.33 | 1.00 | 0 | 0 | – | – | – |
| lab5-q02 | chat | 3 | 0 | 7.12 | 1.00 | 1.00 | – | 10 | 0.98 | 0 | 0 | – | – | – |

Mean issue recall: 0.75 (core: 0.78) · mean precision@k: 0.43 · mean citations in context: 0.99 · mean report mapping validity: 0.99 (after grounding: 0.99)

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
