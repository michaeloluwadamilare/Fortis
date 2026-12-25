# Eval run: fin-enh9-api-attack

| Item | Value |
|---|---|
| label | fin-enh9-api-attack |
| run_id | 20261224-1813 |
| started_utc | 2026-12-24T18:13:17+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | fintech_v1 (b99276212c77) |
| repeats | 3 |
| git_commit | 32c84da (dirty) |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 2.2 |
| finished_utc | 2026-12-24T18:18:34+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final | mapping_fit | mapping_fit_final | cwe_owasp_consistent |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fin-q01 | chat | 3 | 0 | 8.02 | 0.47 | 0.55 | – | 5.33 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| fin-q02 | chat | 3 | 0 | 17.21 | 0.54 | 0.58 | – | 14.67 | 0.98 | 0.33 | 0 | – | – | – | – | – | 0.66 |
| fin-q03 | chat | 3 | 0 | 9.75 | 0.52 | 0.50 | – | 5 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| fin-q04 | chat | 3 | 0 | 12.23 | 0.76 | 0.76 | – | 5 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| fin-q05 | chat | 3 | 0 | 8.71 | 0.59 | 0.67 | – | 1 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| fin-q06 | chat | 3 | 0 | 13.88 | 0.71 | 0.71 | – | 9 | 0.80 | 1.67 | 0 | – | – | – | – | – | – |
| fin-q07 | chat | 3 | 0 | 11.18 | 0.37 | 0.41 | – | 0.67 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| fin-r01 | report | 3 | 0 | 11.49 | 0.39 | 0.46 | – | – | – | – | 0 | 7.33 | 1.00 | 1.00 | – | – | – |
| fin-r02 | report | 3 | 0 | 10.24 | 0.49 | 0.58 | – | – | – | – | 0 | 7.33 | 1.00 | 1.00 | – | – | – |

Mean issue recall: 0.54 (core: 0.58) · mean precision@k: – · mean citations in context: 0.97 · mean report mapping validity: 1.00 (after grounding: 1.00) · OWASP mapping fit: – (after grounding: –) · chat CWE-OWASP pairs consistent: 0.66

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
