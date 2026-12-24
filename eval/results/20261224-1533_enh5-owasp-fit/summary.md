# Eval run: enh5-owasp-fit

| Item | Value |
|---|---|
| label | enh5-owasp-fit |
| run_id | 20261224-1533 |
| started_utc | 2026-12-24T15:33:14+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | lab_v1 (986187f665f8) |
| repeats | 3 |
| git_commit | 75d1e98 (dirty) |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 2.3 |
| finished_utc | 2026-12-24T15:42:28+00:00 |
| rescored | 2026-12-24T15:57:05+00:00 with lab_v1 (986187f665f8) |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final | mapping_fit | mapping_fit_final | cwe_owasp_consistent |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lab1-q01 | chat | 3 | 0 | 9.31 | 0.73 | 0.73 | 0.13 | 10.67 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab1-q01-distractor | chat | 3 | 0 | 9.57 | 0.55 | 0.55 | 0.19 | 7.67 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab1-q02 | chat | 3 | 0 | 4.60 | 1.00 | 1.00 | 0.95 | 28 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab2-q01 | chat | 3 | 0 | 12.58 | 0.62 | 0.68 | – | 13 | 1.00 | 0 | 0 | – | – | – | – | – | 0.50 |
| lab2-q02 | chat | 3 | 0 | 8.14 | 1.00 | 1.00 | – | 8.67 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab2-q03 | chat | 3 | 0 | 18.83 | 1.00 | 1.00 | – | 8.67 | 1.00 | 0 | 1 | – | – | – | – | – | – |
| lab2-q04 | chat | 3 | 0 | 8.33 | 1.00 | 1.00 | 0.88 | 5.33 | 0.93 | 0 | 0 | – | – | – | – | – | – |
| lab3-r01 | report | 3 | 0 | 13.73 | 0.58 | 0.64 | – | – | – | – | 0 | 9.33 | 1.00 | 1.00 | – | – | – |
| lab3-r02 | report | 3 | 0 | 10.28 | 0.81 | 0.87 | – | – | – | – | 0 | 7.33 | 1.00 | 1.00 | – | – | – |
| lab3-r03 | report | 3 | 0 | 14.42 | 0.83 | 0.90 | – | – | – | – | 0 | 10.67 | 1.00 | 1.00 | 0.90 | 0.96 | – |
| lab4-q01 | chat | 3 | 0 | 12.28 | 0.27 | 0.33 | – | 7.67 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab4-q02 | chat | 3 | 0 | 12.21 | 0.15 | 0.18 | – | 9.33 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab4-q03 | chat | 3 | 0 | 26.78 | 0.86 | 0.92 | 0.32 | 24 | 0.88 | 3 | 0 | – | – | – | – | – | 0.70 |
| lab5-q01 | chat | 3 | 0 | 6.46 | 0.56 | 0.61 | – | 9.67 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab5-q02 | chat | 3 | 0 | 8.29 | 1.00 | 1.00 | – | 5.67 | 1.00 | 0 | 0 | – | – | – | – | – | – |

Mean issue recall: 0.73 (core: 0.76) · mean precision@k: 0.49 · mean citations in context: 0.98 · mean report mapping validity: 1.00 (after grounding: 1.00) · OWASP mapping fit: 0.90 (after grounding: 0.96) · chat CWE-OWASP pairs consistent: 0.60

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
