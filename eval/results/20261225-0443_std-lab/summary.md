# Eval run: std-lab

| Item | Value |
|---|---|
| label | std-lab |
| run_id | 20261225-0443 |
| started_utc | 2026-12-25T04:43:45+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | lab_v1 (6d4656ee559e) |
| repeats | 3 |
| git_commit | 9222e1d (dirty) |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 2.1 |
| finished_utc | 2026-12-25T04:50:14+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final | mapping_fit | mapping_fit_final | cwe_owasp_consistent | severity_fit | cve_recall | cve_wrong |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lab1-q01 | chat | 3 | 0 | 8.63 | 0.82 | 0.82 | – | 9.33 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab1-q01-distractor | chat | 3 | 0 | 9.72 | 0.55 | 0.55 | – | 7.67 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab1-q02 | chat | 3 | 0 | 4.60 | 1.00 | 1.00 | – | 28 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab2-q01 | chat | 3 | 0 | 12.61 | 0.62 | 0.68 | – | 13 | – | 0 | 0 | – | – | – | – | – | 0.50 | – | – | – |
| lab2-q02 | chat | 3 | 0 | 8.20 | 1.00 | 1.00 | – | 8.67 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab2-q03 | chat | 3 | 0 | 16.75 | 1.00 | 1.00 | – | 14.33 | – | 0.33 | 0 | – | – | – | – | – | 0.75 | – | – | – |
| lab2-q04 | chat | 3 | 0 | 8.13 | 1.00 | 1.00 | – | 6.33 | – | 0.33 | 0 | – | – | – | – | – | – | – | – | – |
| lab4-q01 | chat | 3 | 0 | 12.97 | 0.27 | 0.33 | – | 6.33 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab4-q02 | chat | 3 | 0 | 13.03 | 0.27 | 0.33 | – | 7 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab4-q03 | chat | 3 | 0 | 18.79 | 0.83 | 0.90 | – | 16.33 | – | 0 | 0 | – | – | – | – | – | 0.70 | – | – | – |
| lab5-q01 | chat | 3 | 0 | 5.97 | 0.63 | 0.68 | – | 6.33 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab5-q02 | chat | 3 | 0 | 9.13 | 1.00 | 1.00 | – | 6.67 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |

Mean issue recall: 0.75 (core: 0.77) · mean precision@k: – · mean citations in context: – · mean report mapping validity: – (after grounding: –) · OWASP mapping fit: – (after grounding: –) · chat CWE-OWASP pairs consistent: 0.65

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
