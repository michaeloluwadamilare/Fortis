# Eval run: llama8b-lab

| Item | Value |
|---|---|
| label | llama8b-lab |
| run_id | 20261225-0530 |
| started_utc | 2026-12-25T05:30:49+00:00 |
| model | Llama-3.1-8B-Instruct-Q3_K_M.gguf, n_ctx 12288 (loaded via FORTIS_MODEL_PATH; corrected by hand, the server reported the app's selection) |
| rag_level | standard |
| dataset | lab_v1 (6d4656ee559e) |
| repeats | 3 |
| git_commit | 7ef0dd7 |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 3.2 |
| finished_utc | 2026-12-25T05:40:01+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final | mapping_fit | mapping_fit_final | cwe_owasp_consistent | severity_fit | cve_recall | cve_wrong |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lab1-q01 | chat | 3 | 0 | 3.02 | 0.21 | 0.21 | 0.13 | 4.33 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab1-q01-distractor | chat | 3 | 0 | 4.01 | 0.15 | 0.15 | 0.13 | 4.33 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab1-q02 | chat | 3 | 0 | 8.04 | 0.71 | 0.71 | 0.95 | 29.33 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab2-q01 | chat | 3 | 0 | 5.41 | 0.24 | 0.26 | – | 5.67 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab2-q02 | chat | 3 | 0 | 2.39 | 1.00 | 1.00 | – | 1.67 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab2-q03 | chat | 3 | 0 | 98.44 | 0.92 | 0.92 | – | 4 | 1.00 | 0 | 3 | – | – | – | – | – | – | – | – | – |
| lab2-q04 | chat | 3 | 0 | 4.10 | 0.83 | 0.83 | 0.41 | 4 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab3-r01 | report | 3 | 0 | 7.53 | 0.35 | 0.38 | – | – | – | – | 0 | 6.67 | 1.00 | 1.00 | – | – | – | 1.00 | – | – |
| lab3-r02 | report | 3 | 0 | 4.80 | 0.29 | 0.31 | – | – | – | – | 0 | 4 | 1.00 | 1.00 | – | – | – | 1.00 | – | – |
| lab3-r03 | report | 3 | 0 | 11.33 | 0.55 | 0.59 | – | – | – | – | 0 | 7 | 1.00 | 1.00 | 0.95 | 0.95 | – | 0.00 | – | – |
| lab4-q01 | chat | 3 | 0 | 8.87 | 0.15 | 0.18 | – | 11.33 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab4-q02 | chat | 3 | 0 | 5.91 | 0.09 | 0.11 | – | 8.67 | 0.97 | 0.33 | 0 | – | – | – | – | – | – | – | – | – |
| lab4-q03 | chat | 3 | 0 | 7.85 | 0.71 | 0.77 | 0.21 | 13 | 1.00 | 0 | 1 | – | – | – | – | – | – | – | – | – |
| lab5-q01 | chat | 3 | 0 | 4.44 | 0.29 | 0.32 | – | 4 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab5-q02 | chat | 3 | 0 | 4.24 | 1.00 | 1.00 | – | 3 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |

Mean issue recall: 0.50 (core: 0.52) · mean precision@k: 0.37 · mean citations in context: 1.00 · mean report mapping validity: 1.00 (after grounding: 1.00) · OWASP mapping fit: 0.95 (after grounding: 0.95) · chat CWE-OWASP pairs consistent: –

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
