# Eval run: fin-enh8-current

| Item | Value |
|---|---|
| label | fin-enh8-current |
| run_id | 20261224-1800 |
| started_utc | 2026-12-24T18:00:48+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | fintech_v1 (b99276212c77) |
| repeats | 3 |
| git_commit | 32c84da (dirty) |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 2.2 |
| finished_utc | 2026-12-24T18:06:26+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final | mapping_fit | mapping_fit_final | cwe_owasp_consistent |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fin-q01 | chat | 3 | 0 | 10.28 | 0.53 | 0.55 | – | 8.67 | 0.96 | 0.33 | 0 | – | – | – | – | – | 0.75 |
| fin-q02 | chat | 3 | 0 | 19.07 | 0.51 | 0.61 | – | 20.67 | 0.90 | 2 | 0 | – | – | – | – | – | 0.51 |
| fin-q03 | chat | 3 | 0 | 10.57 | 0.64 | 0.62 | – | 14.67 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| fin-q04 | chat | 3 | 0 | 11.81 | 0.79 | 0.79 | – | 5.67 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| fin-q05 | chat | 3 | 0 | 8.81 | 0.04 | 0.04 | – | 4.67 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| fin-q06 | chat | 3 | 0 | 13.37 | 0.29 | 0.29 | – | 12.67 | 0.41 | 7 | 1 | – | – | – | – | – | – |
| fin-q07 | chat | 3 | 0 | 12.12 | 0.41 | 0.45 | – | 4.33 | 0.81 | 0 | 0 | – | – | – | – | – | – |
| fin-r01 | report | 3 | 0 | 13.61 | 0.44 | 0.49 | – | – | – | – | 0 | 8.67 | 1.00 | 1.00 | – | – | – |
| fin-r02 | report | 3 | 0 | 10.17 | 0.44 | 0.52 | – | – | – | – | 0 | 7.33 | 1.00 | 1.00 | – | – | – |

Mean issue recall: 0.45 (core: 0.48) · mean precision@k: – · mean citations in context: 0.87 · mean report mapping validity: 1.00 (after grounding: 1.00) · OWASP mapping fit: – (after grounding: –) · chat CWE-OWASP pairs consistent: 0.63

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
