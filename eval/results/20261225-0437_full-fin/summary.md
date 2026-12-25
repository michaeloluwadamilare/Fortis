# Eval run: full-fin

| Item | Value |
|---|---|
| label | full-fin |
| run_id | 20261225-0437 |
| started_utc | 2026-12-25T04:37:30+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | full (server; corrected by hand, the harness recorded its own setting) |
| dataset | fintech_v1 (cb7070496f43) |
| repeats | 3 |
| git_commit | 9222e1d (dirty) |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 0.8 |
| finished_utc | 2026-12-25T04:43:08+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final | mapping_fit | mapping_fit_final | cwe_owasp_consistent | severity_fit | cve_recall | cve_wrong |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fin-q01 | chat | 3 | 0 | 11.35 | 0.47 | 0.39 | – | 5.67 | – | 0 | 0 | – | – | – | – | – | 0.83 | – | – | – |
| fin-q02 | chat | 3 | 0 | 15.54 | 0.54 | 0.58 | – | 14.67 | – | 0.33 | 0 | – | – | – | – | – | 0.72 | – | – | – |
| fin-q03 | chat | 3 | 0 | 11.79 | 0.52 | 0.71 | – | 10 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| fin-q04 | chat | 3 | 0 | 12.78 | 0.94 | 0.94 | – | 2.67 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| fin-q05 | chat | 3 | 0 | 7.60 | 0.44 | 0.50 | – | 2.33 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| fin-q06 | chat | 3 | 0 | 10.03 | 0.62 | 0.62 | – | 15.67 | – | 0.33 | 0 | – | – | – | – | – | – | – | – | – |
| fin-q07 | chat | 3 | 0 | 15.45 | 0.51 | 0.58 | – | 2.67 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| fin-q08 | chat | 3 | 0 | 16.34 | 0.95 | 0.95 | – | 10.33 | – | 1 | 0 | – | – | – | – | – | 0.00 | – | 0.95 | 0 |
| fin-q09 | chat | 3 | 0 | 11.11 | 1.00 | 1.00 | – | 7.33 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |

Mean issue recall: 0.67 (core: 0.70) · mean precision@k: – · mean citations in context: – · mean report mapping validity: – (after grounding: –) · OWASP mapping fit: – (after grounding: –) · chat CWE-OWASP pairs consistent: 0.52

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
