# Eval run: enh3d-severity-diagrams

| Item | Value |
|---|---|
| label | enh3d-severity-diagrams |
| run_id | 20261224-0305 |
| started_utc | 2026-12-24T03:05:16+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | lab_v1 (f3c4031ab5db) |
| repeats | 3 |
| git_commit | c652044 (dirty) |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 2.3 |
| finished_utc | 2026-12-24T03:12:51+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lab1-q01 | chat | 3 | 0 | 9.89 | 0.76 | 0.76 | 0.13 | 10.33 | 1.00 | 0 | 0 | – | – | – |
| lab1-q01-distractor | chat | 3 | 0 | 6.93 | 0.30 | 0.30 | 0.13 | 6 | 1.00 | 0 | 0 | – | – | – |
| lab1-q02 | chat | 3 | 0 | 4.02 | 1.00 | 1.00 | 0.95 | 23.67 | 1.00 | 0 | 0 | – | – | – |
| lab2-q01 | chat | 3 | 0 | 10.56 | 0.64 | 0.70 | – | 10 | 1.00 | 0 | 0 | – | – | – |
| lab2-q02 | chat | 3 | 0 | 3.64 | 1.00 | 1.00 | – | 4.33 | 1.00 | 0 | 0 | – | – | – |
| lab2-q03 | chat | 3 | 0 | 11.21 | 1.00 | 1.00 | – | 14.67 | 1.00 | 0 | 0 | – | – | – |
| lab2-q04 | chat | 3 | 0 | 5.89 | 1.00 | 1.00 | 0.63 | 5 | 0.95 | 0 | 0 | – | – | – |
| lab3-r01 | report | 3 | 0 | 18.97 | 0.72 | 0.79 | – | – | – | – | 0 | 12.33 | 1.00 | 1.00 |
| lab3-r02 | report | 3 | 0 | 11.66 | 0.83 | 0.90 | – | – | – | – | 0 | 8.33 | 0.96 | 0.96 |
| lab3-r03 | report | 3 | 0 | 13.63 | 0.88 | 0.95 | – | – | – | – | 0 | 11.67 | 1.00 | 1.00 |
| lab4-q01 | chat | 3 | 0 | 10.38 | 0.21 | 0.26 | – | 2 | 0.89 | 0.33 | 0 | – | – | – |
| lab4-q02 | chat | 3 | 0 | 7.76 | 0.21 | 0.26 | – | 2.67 | 0.89 | 0.33 | 0 | – | – | – |
| lab4-q03 | chat | 3 | 0 | 19.89 | 0.88 | 0.95 | 0.32 | 19 | 0.86 | 2.67 | 0 | – | – | – |
| lab5-q01 | chat | 3 | 0 | 4.60 | 0.53 | 0.58 | – | 6.33 | 1.00 | 0 | 0 | – | – | – |
| lab5-q02 | chat | 3 | 0 | 7.92 | 1.00 | 1.00 | – | 7.33 | 1.00 | 0 | 0 | – | – | – |

Mean issue recall: 0.73 (core: 0.76) · mean precision@k: 0.43 · mean citations in context: 0.97 · mean report mapping validity: 0.99 (after grounding: 0.99)

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
