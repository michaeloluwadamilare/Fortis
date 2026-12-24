# Eval run: enh3b-no-index-whole-doc

| Item | Value |
|---|---|
| label | enh3b-no-index-whole-doc |
| run_id | 20261224-0108 |
| started_utc | 2026-12-24T01:08:15+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | lab_v1 (f3c4031ab5db) |
| repeats | 3 |
| git_commit | fbdb336 |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 2.2 |
| finished_utc | 2026-12-24T01:17:24+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lab1-q01 | chat | 3 | 0 | 8.55 | 0.67 | 0.67 | 0.19 | 12.33 | 1.00 | 0 | 0 | – | – | – |
| lab1-q01-distractor | chat | 3 | 0 | 9.35 | 0.64 | 0.64 | 0.19 | 9.67 | 1.00 | 0 | 0 | – | – | – |
| lab1-q02 | chat | 3 | 0 | 4.63 | 1.00 | 1.00 | 0.95 | 28 | 1.00 | 0 | 0 | – | – | – |
| lab2-q01 | chat | 3 | 0 | 14.56 | 0.65 | 0.71 | – | 18.67 | 1.00 | 0 | 0 | – | – | – |
| lab2-q02 | chat | 3 | 0 | 9.53 | 1.00 | 1.00 | – | 14 | 1.00 | 0 | 0 | – | – | – |
| lab2-q03 | chat | 3 | 0 | 20.53 | 1.00 | 1.00 | – | 18 | 0.98 | 0.33 | 0 | – | – | – |
| lab2-q04 | chat | 3 | 0 | 8.41 | 1.00 | 1.00 | 0.41 | 8.33 | 1.00 | 0 | 0 | – | – | – |
| lab3-r01 | report | 3 | 0 | 13.63 | 0.62 | 0.68 | – | – | – | – | 0 | 9.67 | 1.00 | 1.00 |
| lab3-r02 | report | 3 | 0 | 9.83 | 0.81 | 0.87 | – | – | – | – | 0 | 7.67 | 0.96 | 1.00 |
| lab3-r03 | report | 3 | 0 | 14.98 | 0.86 | 0.92 | – | – | – | – | 0 | 11 | 1.00 | 1.00 |
| lab4-q01 | chat | 3 | 0 | 11.18 | 0.12 | 0.15 | – | 3.33 | 0.69 | 0.33 | 0 | – | – | – |
| lab4-q02 | chat | 3 | 0 | 10.09 | 0.18 | 0.22 | – | 2.33 | 1.00 | 0 | 0 | – | – | – |
| lab4-q03 | chat | 3 | 0 | 24.41 | 0.86 | 0.92 | 0.17 | 25.67 | 0.97 | 0.67 | 1 | – | – | – |
| lab5-q01 | chat | 3 | 0 | 6.41 | 0.52 | 0.56 | – | 13.33 | 1.00 | 0 | 0 | – | – | – |
| lab5-q02 | chat | 3 | 0 | 12.12 | 1.00 | 1.00 | – | 8.33 | 1.00 | 0 | 0 | – | – | – |

Mean issue recall: 0.73 (core: 0.76) · mean precision@k: 0.38 · mean citations in context: 0.97 · mean report mapping validity: 0.99 (after grounding: 1.00)

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
