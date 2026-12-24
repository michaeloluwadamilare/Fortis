# Eval run: enh3f-report-severity-diagrams

| Item | Value |
|---|---|
| label | enh3f-report-severity-diagrams |
| run_id | 20261224-0341 |
| started_utc | 2026-12-24T03:41:20+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | lab_v1 (f3c4031ab5db) |
| repeats | 3 |
| git_commit | c652044 (dirty) |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 2.2 |
| finished_utc | 2026-12-24T03:50:01+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lab1-q01 | chat | 3 | 0 | 10.24 | 0.76 | 0.76 | 0.13 | 17.67 | 1.00 | 0 | 0 | – | – | – |
| lab1-q01-distractor | chat | 3 | 0 | 9.09 | 0.79 | 0.79 | 0.13 | 10.67 | 1.00 | 0 | 0 | – | – | – |
| lab1-q02 | chat | 3 | 0 | 4.57 | 1.00 | 1.00 | 0.95 | 28 | 1.00 | 0 | 0 | – | – | – |
| lab2-q01 | chat | 3 | 0 | 11.32 | 0.67 | 0.73 | – | 13.67 | 1.00 | 0 | 0 | – | – | – |
| lab2-q02 | chat | 3 | 0 | 10.06 | 1.00 | 1.00 | – | 13.33 | 0.97 | 0.33 | 0 | – | – | – |
| lab2-q03 | chat | 3 | 0 | 15.46 | 1.00 | 1.00 | – | 17 | 1.00 | 0 | 0 | – | – | – |
| lab2-q04 | chat | 3 | 0 | 8.65 | 1.00 | 1.00 | 0.63 | 5.67 | 1.00 | 0 | 0 | – | – | – |
| lab3-r01 | report | 2 | 1 | 16.82 | 0.60 | 0.66 | – | – | – | – | 0 | 10.50 | 1.00 | 1.00 |
| lab3-r02 | report | 3 | 0 | 12.06 | 0.81 | 0.87 | – | – | – | – | 0 | 9.33 | 1.00 | 1.00 |
| lab3-r03 | report | 3 | 0 | 13.78 | 0.88 | 0.95 | – | – | – | – | 0 | 11.33 | 1.00 | 1.00 |
| lab4-q01 | chat | 3 | 0 | 11.22 | 0.12 | 0.15 | – | 3.33 | 0.69 | 0.33 | 0 | – | – | – |
| lab4-q02 | chat | 3 | 0 | 10.16 | 0.18 | 0.22 | – | 2.33 | 1.00 | 0 | 0 | – | – | – |
| lab4-q03 | chat | 3 | 0 | 21.70 | 0.81 | 0.87 | 0.32 | 23 | 0.97 | 0.67 | 0 | – | – | – |
| lab5-q01 | chat | 3 | 0 | 5.55 | 0.56 | 0.61 | – | 8.33 | 1.00 | 0 | 0 | – | – | – |
| lab5-q02 | chat | 3 | 0 | 7.20 | 1.00 | 1.00 | – | 10 | 0.98 | 0 | 0 | – | – | – |

Mean issue recall: 0.74 (core: 0.77) · mean precision@k: 0.43 · mean citations in context: 0.97 · mean report mapping validity: 1.00 (after grounding: 1.00)

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
