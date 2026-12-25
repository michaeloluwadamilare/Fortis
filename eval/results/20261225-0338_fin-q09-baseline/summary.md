# Eval run: fin-q09-baseline

| Item | Value |
|---|---|
| label | fin-q09-baseline |
| run_id | 20261225-0338 |
| started_utc | 2026-12-25T03:38:19+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | fintech_v1 (89f89038cbc1) |
| repeats | 3 |
| git_commit | 898d233 (dirty) |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 8.4 |
| finished_utc | 2026-12-25T03:39:08+00:00 |
| rescored | 2026-12-25T04:00:32+00:00 with fintech_v1 (ae0b4f5b79ce) |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final | mapping_fit | mapping_fit_final | cwe_owasp_consistent | cve_recall | cve_wrong |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fin-q09 | chat | 3 | 0 | 13.30 | 0.70 | 0.62 | – | 6.33 | – | 0.33 | 0 | – | – | – | – | – | – | – | – |

Mean issue recall: 0.70 (core: 0.62) · mean precision@k: – · mean citations in context: – · mean report mapping validity: – (after grounding: –) · OWASP mapping fit: – (after grounding: –) · chat CWE-OWASP pairs consistent: –

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
