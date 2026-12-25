# Eval run: llama8b-fin

| Item | Value |
|---|---|
| label | llama8b-fin |
| run_id | 20261225-0540 |
| started_utc | 2026-12-25T05:40:02+00:00 |
| model | Llama-3.1-8B-Instruct-Q3_K_M.gguf, n_ctx 12288 (loaded via FORTIS_MODEL_PATH; corrected by hand, the server reported the app's selection) |
| rag_level | standard |
| dataset | fintech_v1 (cb7070496f43) |
| repeats | 3 |
| git_commit | 7ef0dd7 |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 0.8 |
| finished_utc | 2026-12-25T05:48:17+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final | mapping_fit | mapping_fit_final | cwe_owasp_consistent | severity_fit | cve_recall | cve_wrong |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fin-q01 | chat | 3 | 0 | 4.65 | 0.33 | 0.39 | – | 0.67 | 0.00 | 0.67 | 0 | – | – | – | – | – | – | – | – | – |
| fin-q02 | chat | 3 | 0 | 5.22 | 0.33 | 0.30 | – | 5 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| fin-q03 | chat | 3 | 0 | 41.45 | 0.27 | 0.38 | – | 1.33 | 1.00 | 0 | 1 | – | – | – | – | – | – | – | – | – |
| fin-q04 | chat | 3 | 0 | 5.58 | 0.39 | 0.39 | – | 2.33 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| fin-q05 | chat | 3 | 0 | 7.53 | 0.93 | 0.92 | – | 0 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| fin-q06 | chat | 3 | 0 | 4.47 | 0.19 | 0.19 | – | 5.33 | 1.00 | 0 | 1 | – | – | – | – | – | – | – | – | – |
| fin-q07 | chat | 3 | 0 | 28.37 | 0.25 | 0.31 | – | 28.33 | 0.87 | 9.33 | 1 | – | – | – | – | – | – | – | – | – |
| fin-r01 | report | 3 | 0 | 4.92 | 0.14 | 0.14 | – | – | – | – | 0 | 3.67 | 1.00 | 1.00 | – | – | – | 0.00 | – | – |
| fin-r02 | report | 3 | 0 | 4.76 | 0.20 | 0.24 | – | – | – | – | 0 | 3.67 | 1.00 | 1.00 | – | – | – | 0.58 | – | – |
| fin-q08 | chat | 3 | 0 | 47.85 | 0.88 | 0.87 | – | 89 | 1.00 | 3.67 | 1 | – | – | – | – | – | – | – | 0.87 | 0 |
| fin-q09 | chat | 3 | 0 | 7.46 | 0.63 | 0.79 | – | 11.33 | 1.00 | 0 | 0 | – | – | – | – | – | 0.83 | – | – | – |

Mean issue recall: 0.41 (core: 0.45) · mean precision@k: – · mean citations in context: 0.86 · mean report mapping validity: 1.00 (after grounding: 1.00) · OWASP mapping fit: – (after grounding: –) · chat CWE-OWASP pairs consistent: 0.83

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
