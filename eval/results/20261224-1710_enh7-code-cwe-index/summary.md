# Eval run: enh7-code-cwe-index

| Item | Value |
|---|---|
| label | enh7-code-cwe-index |
| run_id | 20261224-1710 |
| started_utc | 2026-12-24T17:10:19+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | lab_v1 (986187f665f8) |
| repeats | 3 |
| git_commit | a185d29 (dirty) |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 2.2 |
| finished_utc | 2026-12-24T17:18:43+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final | mapping_fit | mapping_fit_final | cwe_owasp_consistent |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lab1-q01 | chat | 3 | 0 | 9.45 | 0.55 | 0.55 | 0.13 | 12 | 1.00 | 0 | 0 | – | – | – | – | – | 0.77 |
| lab1-q01-distractor | chat | 3 | 0 | 9.73 | 0.67 | 0.67 | 0.13 | 9.33 | 1.00 | 0 | 0 | – | – | – | – | – | 0.75 |
| lab1-q02 | chat | 3 | 0 | 5.01 | 1.00 | 1.00 | 0.98 | 32.33 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab2-q01 | chat | 3 | 0 | 12.52 | 0.62 | 0.68 | – | 13 | 1.00 | 0 | 0 | – | – | – | – | – | 0.50 |
| lab2-q02 | chat | 3 | 0 | 7.58 | 1.00 | 1.00 | – | 8.33 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab2-q03 | chat | 3 | 0 | 15.84 | 1.00 | 1.00 | – | 8.33 | 1.00 | 0 | 0 | – | – | – | – | – | 0.33 |
| lab2-q04 | chat | 3 | 0 | 8.31 | 1.00 | 1.00 | 0.88 | 4.67 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab3-r01 | report | 3 | 0 | 13.84 | 0.64 | 0.70 | – | – | – | – | 0 | 9.33 | 1.00 | 1.00 | – | – | – |
| lab3-r02 | report | 3 | 0 | 12.52 | 0.81 | 0.87 | – | – | – | – | 0 | 9.67 | 1.00 | 1.00 | – | – | – |
| lab3-r03 | report | 3 | 0 | 13.56 | 0.81 | 0.87 | – | – | – | – | 0 | 10.67 | 1.00 | 1.00 | 0.91 | 0.97 | – |
| lab4-q01 | chat | 3 | 0 | 12.23 | 0.27 | 0.33 | – | 7.67 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab4-q02 | chat | 3 | 0 | 12.19 | 0.15 | 0.18 | – | 9.33 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab4-q03 | chat | 3 | 0 | 18.14 | 0.88 | 0.95 | 0.37 | 19 | 0.98 | 0.33 | 0 | – | – | – | – | – | 0.82 |
| lab5-q01 | chat | 3 | 0 | 5.90 | 0.60 | 0.62 | – | 11 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab5-q02 | chat | 3 | 0 | 8.31 | 1.00 | 1.00 | – | 9 | 0.97 | 0.33 | 0 | – | – | – | – | – | – |

Mean issue recall: 0.73 (core: 0.76) · mean precision@k: 0.50 · mean citations in context: 1.00 · mean report mapping validity: 1.00 (after grounding: 1.00) · OWASP mapping fit: 0.91 (after grounding: 0.97) · chat CWE-OWASP pairs consistent: 0.63

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
