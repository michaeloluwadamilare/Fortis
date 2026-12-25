# Eval run: enh9-api-attack-lab

| Item | Value |
|---|---|
| label | enh9-api-attack-lab |
| run_id | 20261224-1818 |
| started_utc | 2026-12-24T18:18:36+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | lab_v1 (986187f665f8) |
| repeats | 3 |
| git_commit | 32c84da (dirty) |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 0.3 |
| finished_utc | 2026-12-24T18:27:30+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final | mapping_fit | mapping_fit_final | cwe_owasp_consistent |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lab1-q01 | chat | 3 | 0 | 11.43 | 0.79 | 0.79 | 0.13 | 17.33 | 1.00 | 0 | 0 | – | – | – | – | – | 0.69 |
| lab1-q01-distractor | chat | 3 | 0 | 8.38 | 0.64 | 0.64 | 0.13 | 9 | 1.00 | 0 | 0 | – | – | – | – | – | 0.50 |
| lab1-q02 | chat | 3 | 0 | 5.22 | 1.00 | 1.00 | 0.95 | 28 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab2-q01 | chat | 3 | 0 | 9.57 | 0.69 | 0.74 | – | 8.67 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab2-q02 | chat | 3 | 0 | 9.12 | 1.00 | 1.00 | – | 8.33 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab2-q03 | chat | 3 | 0 | 17.50 | 1.00 | 1.00 | – | 9.67 | 1.00 | 0 | 0 | – | – | – | – | – | 1.00 |
| lab2-q04 | chat | 3 | 0 | 8.95 | 1.00 | 1.00 | 0.88 | 4.33 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab3-r01 | report | 3 | 0 | 15.89 | 0.62 | 0.68 | – | – | – | – | 0 | 10.67 | 0.97 | 0.97 | – | – | – |
| lab3-r02 | report | 3 | 0 | 11.54 | 0.79 | 0.85 | – | – | – | – | 0 | 9 | 1.00 | 1.00 | – | – | – |
| lab3-r03 | report | 3 | 0 | 13.01 | 0.81 | 0.87 | – | – | – | – | 0 | 10.67 | 1.00 | 1.00 | 0.90 | 0.96 | – |
| lab4-q01 | chat | 3 | 0 | 17.37 | 0.33 | 0.41 | – | 15.67 | 0.95 | 0 | 1 | – | – | – | – | – | – |
| lab4-q02 | chat | 3 | 0 | 12.56 | 0.18 | 0.22 | – | 4 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab4-q03 | chat | 3 | 0 | 22.17 | 0.83 | 0.90 | 0.37 | 21.33 | 0.94 | 1.33 | 0 | – | – | – | – | – | 0.92 |
| lab5-q01 | chat | 3 | 0 | 4.46 | 0.49 | 0.54 | – | 7.33 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab5-q02 | chat | 3 | 0 | 8.37 | 1.00 | 1.00 | – | 9 | 1.00 | 0 | 0 | – | – | – | – | – | – |

Mean issue recall: 0.74 (core: 0.78) · mean precision@k: 0.49 · mean citations in context: 0.99 · mean report mapping validity: 0.99 (after grounding: 0.99) · OWASP mapping fit: 0.90 (after grounding: 0.96) · chat CWE-OWASP pairs consistent: 0.78

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
