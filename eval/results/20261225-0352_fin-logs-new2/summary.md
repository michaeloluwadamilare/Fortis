# Eval run: fin-logs-new2

| Item | Value |
|---|---|
| label | fin-logs-new2 |
| run_id | 20261225-0352 |
| started_utc | 2026-12-25T03:52:51+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | fintech_v1 (89f89038cbc1) |
| repeats | 3 |
| git_commit | 898d233 (dirty) |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 2.2 |
| finished_utc | 2026-12-25T03:59:26+00:00 |
| rescored | 2026-12-25T04:00:33+00:00 with fintech_v1 (ae0b4f5b79ce) |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final | mapping_fit | mapping_fit_final | cwe_owasp_consistent | cve_recall | cve_wrong |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fin-q01 | chat | 3 | 0 | 8.03 | 0.47 | 0.55 | – | 5.33 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – |
| fin-q02 | chat | 3 | 0 | 17.13 | 0.54 | 0.58 | – | 14.67 | 0.98 | 0.33 | 0 | – | – | – | – | – | 0.66 | – | – |
| fin-q03 | chat | 3 | 0 | 10.13 | 0.52 | 0.54 | – | 7.33 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – |
| fin-q04 | chat | 3 | 0 | 12.61 | 0.94 | 0.94 | – | 1.67 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – |
| fin-q05 | chat | 3 | 0 | 8.71 | 0.59 | 0.67 | – | 1 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – |
| fin-q06 | chat | 3 | 0 | 9.81 | 0.71 | 0.71 | – | 15 | 0.91 | 1.33 | 0 | – | – | – | – | – | – | – | – |
| fin-q07 | chat | 3 | 0 | 14.32 | 0.43 | 0.46 | – | 1 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – |
| fin-r01 | report | 3 | 0 | 11.91 | 0.36 | 0.40 | – | – | – | – | 0 | 8 | 1.00 | 1.00 | – | – | – | – | – |
| fin-r02 | report | 3 | 0 | 9.89 | 0.49 | 0.55 | – | – | – | – | 0 | 7.33 | 1.00 | 1.00 | – | – | – | – | – |
| fin-q08 | chat | 3 | 0 | 13.31 | 0.91 | 0.92 | – | 14 | 0.93 | 1.67 | 0 | – | – | – | – | – | – | 0.90 | 0 |
| fin-q09 | chat | 3 | 0 | 12.47 | 0.97 | 0.96 | – | 9.67 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – |

Mean issue recall: 0.63 (core: 0.66) · mean precision@k: – · mean citations in context: 0.98 · mean report mapping validity: 1.00 (after grounding: 1.00) · OWASP mapping fit: – (after grounding: –) · chat CWE-OWASP pairs consistent: 0.66

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
