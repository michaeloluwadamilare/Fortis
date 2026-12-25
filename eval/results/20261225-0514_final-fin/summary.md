# Eval run: final-fin

| Item | Value |
|---|---|
| label | final-fin |
| run_id | 20261225-0514 |
| started_utc | 2026-12-25T05:14:52+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | fintech_v1 (cb7070496f43) |
| repeats | 3 |
| git_commit | 01bb73e |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 0.4 |
| finished_utc | 2026-12-25T05:21:48+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final | mapping_fit | mapping_fit_final | cwe_owasp_consistent | severity_fit | cve_recall | cve_wrong |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fin-q01 | chat | 3 | 0 | 10.11 | 0.53 | 0.61 | – | 4.67 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| fin-q02 | chat | 3 | 0 | 17.98 | 0.61 | 0.67 | – | 20.33 | 0.94 | 0.33 | 0 | – | – | – | – | – | 0.73 | – | – | – |
| fin-q03 | chat | 3 | 0 | 12.16 | 0.67 | 0.75 | – | 7.67 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| fin-q04 | chat | 3 | 0 | 13.04 | 0.94 | 0.94 | – | 2 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| fin-q05 | chat | 3 | 0 | 7.46 | 0.48 | 0.50 | – | 0.67 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| fin-q06 | chat | 3 | 0 | 10.71 | 0.62 | 0.62 | – | 11.33 | 0.97 | 0.33 | 0 | – | – | – | – | – | – | – | – | – |
| fin-q07 | chat | 3 | 0 | 12.56 | 0.41 | 0.43 | – | 0.67 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| fin-r01 | report | 3 | 0 | 12.06 | 0.40 | 0.53 | – | – | – | – | 0 | 8.33 | 1.00 | 1.00 | – | – | – | 0.58 | – | – |
| fin-r02 | report | 3 | 0 | 10.30 | 0.51 | 0.61 | – | – | – | – | 0 | 7.67 | 1.00 | 1.00 | – | – | – | 0.75 | – | – |
| fin-q08 | chat | 3 | 0 | 16.57 | 0.88 | 0.90 | – | 15.67 | 1.00 | 3.67 | 0 | – | – | – | – | – | – | – | 0.87 | 0 |
| fin-q09 | chat | 3 | 0 | 12.86 | 0.97 | 1.00 | – | 7 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |

Mean issue recall: 0.64 (core: 0.69) · mean precision@k: – · mean citations in context: 0.99 · mean report mapping validity: 1.00 (after grounding: 1.00) · OWASP mapping fit: – (after grounding: –) · chat CWE-OWASP pairs consistent: 0.73

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
