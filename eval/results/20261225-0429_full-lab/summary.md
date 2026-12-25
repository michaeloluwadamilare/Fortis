# Eval run: full-lab

| Item | Value |
|---|---|
| label | full-lab |
| run_id | 20261225-0429 |
| started_utc | 2026-12-25T04:29:46+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | full (server; corrected by hand, the harness recorded its own setting) |
| dataset | lab_v1 (6d4656ee559e) |
| repeats | 3 |
| git_commit | 9222e1d (dirty) |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 21.4 |
| finished_utc | 2026-12-25T04:37:29+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final | mapping_fit | mapping_fit_final | cwe_owasp_consistent | severity_fit | cve_recall | cve_wrong |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lab1-q01 | chat | 3 | 0 | 10.86 | 0.73 | 0.73 | – | 12.33 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab1-q01-distractor | chat | 3 | 0 | 9.30 | 0.67 | 0.67 | – | 11 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab1-q02 | chat | 3 | 0 | 4.68 | 1.00 | 1.00 | – | 28.67 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab2-q01 | chat | 3 | 0 | 11.30 | 0.62 | 0.68 | – | 14.33 | – | 0 | 0 | – | – | – | – | – | 0.11 | – | – | – |
| lab2-q02 | chat | 3 | 0 | 8.66 | 1.00 | 1.00 | – | 8.67 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab2-q03 | chat | 3 | 0 | 24.53 | 1.00 | 1.00 | – | 13.67 | – | 0 | 1 | – | – | – | – | – | 0.00 | – | – | – |
| lab2-q04 | chat | 3 | 0 | 8.86 | 1.00 | 1.00 | – | 5.67 | – | 0.33 | 0 | – | – | – | – | – | – | – | – | – |
| lab4-q01 | chat | 3 | 0 | 15.34 | 0.30 | 0.37 | – | 13.67 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab4-q02 | chat | 3 | 0 | 12.72 | 0.21 | 0.26 | – | 11.33 | – | 0.33 | 0 | – | – | – | – | – | – | – | – | – |
| lab4-q03 | chat | 3 | 0 | 24.36 | 0.88 | 0.95 | – | 22.67 | – | 0 | 0 | – | – | – | – | – | 0.76 | – | – | – |
| lab5-q01 | chat | 3 | 0 | 6.90 | 0.55 | 0.59 | – | 9.33 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab5-q02 | chat | 3 | 0 | 9.22 | 1.00 | 1.00 | – | 7.67 | – | 0 | 0 | – | – | – | – | – | – | – | – | – |

Mean issue recall: 0.75 (core: 0.77) · mean precision@k: – · mean citations in context: – · mean report mapping validity: – (after grounding: –) · OWASP mapping fit: – (after grounding: –) · chat CWE-OWASP pairs consistent: 0.29

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
