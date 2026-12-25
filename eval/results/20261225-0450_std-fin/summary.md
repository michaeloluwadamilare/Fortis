# Eval run: std-fin

| Item | Value |
|---|---|
| label | std-fin |
| run_id | 20261225-0450 |
| started_utc | 2026-12-25T04:50:15+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | fintech_v1 (cb7070496f43) |
| repeats | 3 |
| git_commit | 9222e1d (dirty) |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 0.4 |
| finished_utc | 2026-12-25T04:55:40+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final | mapping_fit | mapping_fit_final | cwe_owasp_consistent | severity_fit | cve_recall | cve_wrong |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fin-q01 | chat | 3 | 0 | 8.93 | 0.53 | 0.58 | – | 4.33 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| fin-q02 | chat | 3 | 0 | 17.55 | 0.56 | 0.64 | – | 21.33 | – | 0.67 | 0 | – | – | – | – | – | 0.72 | – | – | – |
| fin-q03 | chat | 3 | 0 | 13.12 | 0.61 | 0.75 | – | 9 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| fin-q04 | chat | 3 | 0 | 11.12 | 0.94 | 0.94 | – | 1.33 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| fin-q05 | chat | 3 | 0 | 9.61 | 0.63 | 0.67 | – | 0.33 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| fin-q06 | chat | 3 | 0 | 9.69 | 0.57 | 0.57 | – | 10.33 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| fin-q07 | chat | 3 | 0 | 12.79 | 0.40 | 0.42 | – | 0.33 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| fin-q08 | chat | 3 | 0 | 13.84 | 0.81 | 0.85 | – | 10.33 | – | 0.67 | 0 | – | – | – | – | – | – | – | 0.80 | 0.33 |
| fin-q09 | chat | 3 | 0 | 11.03 | 0.97 | 0.96 | – | 10.33 | – | 0.33 | 0 | – | – | – | – | – | – | – | – | – |

Mean issue recall: 0.67 (core: 0.71) · mean precision@k: – · mean citations in context: – · mean report mapping validity: – (after grounding: –) · OWASP mapping fit: – (after grounding: –) · chat CWE-OWASP pairs consistent: 0.72

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
