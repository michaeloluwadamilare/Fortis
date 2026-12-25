# Eval run: sev-lab-after

| Item | Value |
|---|---|
| label | sev-lab-after |
| run_id | 20261225-0412 |
| started_utc | 2026-12-25T04:12:14+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | lab_v1 (6d4656ee559e) |
| repeats | 3 |
| git_commit | 9222e1d (dirty) |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 2.7 |
| finished_utc | 2026-12-25T04:17:20+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final | mapping_fit | mapping_fit_final | cwe_owasp_consistent | severity_fit | cve_recall | cve_wrong |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lab3-r01 | report | 3 | 0 | 39.93 | 0.65 | 0.71 | – | – | – | – | 0 | 11.33 | 1.00 | 1.00 | – | – | – | 0.81 | – | – |
| lab3-r02 | report | 3 | 0 | 32.50 | 0.79 | 0.85 | – | – | – | – | 0 | 9.67 | 1.00 | 1.00 | – | – | – | 1.00 | – | – |
| lab3-r03 | report | 3 | 0 | 28.35 | 0.88 | 0.95 | – | – | – | – | 0 | 12.33 | 1.00 | 1.00 | 0.91 | 1.00 | – | 0.80 | – | – |

Mean issue recall: 0.77 (core: 0.84) · mean precision@k: – · mean citations in context: – · mean report mapping validity: 1.00 (after grounding: 1.00) · OWASP mapping fit: 0.91 (after grounding: 1.00) · chat CWE-OWASP pairs consistent: –

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
