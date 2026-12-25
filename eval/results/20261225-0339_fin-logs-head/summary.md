# Eval run: fin-logs-head

| Item | Value |
|---|---|
| label | fin-logs-head |
| run_id | 20261225-0339 |
| started_utc | 2026-12-25T03:39:29+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | fintech_v1 (89f89038cbc1) |
| repeats | 3 |
| git_commit | 898d233 (dirty) |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 2.8 |
| finished_utc | 2026-12-25T03:50:20+00:00 |
| rescored | 2026-12-25T04:00:32+00:00 with fintech_v1 (ae0b4f5b79ce) |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final | mapping_fit | mapping_fit_final | cwe_owasp_consistent | cve_recall | cve_wrong |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fin-q01 | chat | 3 | 0 | 12.87 | 0.47 | 0.55 | – | 5.33 | – | 0 | 0 | – | – | – | – | – | – | – | – |
| fin-q02 | chat | 3 | 0 | 28.33 | 0.54 | 0.58 | – | 14.67 | – | 0.33 | 0 | – | – | – | – | – | 0.66 | – | – |
| fin-q03 | chat | 3 | 0 | 16.73 | 0.52 | 0.50 | – | 5 | – | 0 | 0 | – | – | – | – | – | – | – | – |
| fin-q04 | chat | 3 | 0 | 21.40 | 0.76 | 0.76 | – | 5 | – | 0 | 0 | – | – | – | – | – | – | – | – |
| fin-q05 | chat | 3 | 0 | 15.22 | 0.59 | 0.67 | – | 1 | – | 0 | 0 | – | – | – | – | – | – | – | – |
| fin-q06 | chat | 3 | 0 | 24.13 | 0.71 | 0.71 | – | 9 | – | 1.67 | 0 | – | – | – | – | – | – | – | – |
| fin-q07 | chat | 3 | 0 | 19.30 | 0.37 | 0.41 | – | 0.67 | – | 0 | 0 | – | – | – | – | – | – | – | – |
| fin-r01 | report | 3 | 0 | 16.82 | 0.32 | 0.37 | – | – | – | – | 0 | 6.67 | 1.00 | 1.00 | – | – | – | – | – |
| fin-r02 | report | 3 | 0 | 16.88 | 0.44 | 0.48 | – | – | – | – | 0 | 7 | 1.00 | 1.00 | – | – | – | – | – |
| fin-q08 | chat | 3 | 0 | 20.21 | 0.26 | 0.28 | – | 9 | – | 0 | 0 | – | – | – | – | – | 1.00 | 0.20 | 4.33 |
| fin-q09 | chat | 3 | 0 | 23.50 | 0.77 | 0.71 | – | 4.67 | – | 0 | 0 | – | – | – | – | – | – | – | – |

Mean issue recall: 0.52 (core: 0.55) · mean precision@k: – · mean citations in context: – · mean report mapping validity: 1.00 (after grounding: 1.00) · OWASP mapping fit: – (after grounding: –) · chat CWE-OWASP pairs consistent: 0.83

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
