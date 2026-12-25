# Eval run: sev-fin-before

| Item | Value |
|---|---|
| label | sev-fin-before |
| run_id | 20261225-0416 |
| started_utc | 2026-12-25T04:16:37+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | fintech_v1 (cb7070496f43) |
| repeats | 3 |
| git_commit | 9222e1d (dirty) |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 0.7 |
| finished_utc | 2026-12-25T04:18:30+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final | mapping_fit | mapping_fit_final | cwe_owasp_consistent | severity_fit | cve_recall | cve_wrong |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fin-r01 | report | 3 | 0 | 20.08 | 0.37 | 0.40 | – | – | – | – | 0 | 8.33 | 1.00 | 1.00 | – | – | – | 0.77 | – | – |
| fin-r02 | report | 3 | 0 | 17.17 | 0.51 | 0.61 | – | – | – | – | 0 | 7.33 | 1.00 | 1.00 | – | – | – | 0.64 | – | – |

Mean issue recall: 0.44 (core: 0.51) · mean precision@k: – · mean citations in context: – · mean report mapping validity: 1.00 (after grounding: 1.00) · OWASP mapping fit: – (after grounding: –) · chat CWE-OWASP pairs consistent: –

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
