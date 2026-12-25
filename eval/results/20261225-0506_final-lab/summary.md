# Eval run: final-lab

| Item | Value |
|---|---|
| label | final-lab |
| run_id | 20261225-0506 |
| started_utc | 2026-12-25T05:06:24+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | lab_v1 (6d4656ee559e) |
| repeats | 3 |
| git_commit | 01bb73e |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 2.2 |
| finished_utc | 2026-12-25T05:14:50+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final | mapping_fit | mapping_fit_final | cwe_owasp_consistent | severity_fit | cve_recall | cve_wrong |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lab1-q01 | chat | 3 | 0 | 8.62 | 0.82 | 0.82 | 0.13 | 9.33 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab1-q01-distractor | chat | 3 | 0 | 9.67 | 0.55 | 0.55 | 0.13 | 7.67 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab1-q02 | chat | 3 | 0 | 4.60 | 1.00 | 1.00 | 0.95 | 28 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab2-q01 | chat | 3 | 0 | 12.59 | 0.62 | 0.68 | – | 13 | 1.00 | 0 | 0 | – | – | – | – | – | 0.50 | – | – | – |
| lab2-q02 | chat | 3 | 0 | 8.19 | 1.00 | 1.00 | – | 8.67 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab2-q03 | chat | 3 | 0 | 16.84 | 1.00 | 1.00 | – | 14.33 | 0.98 | 0.33 | 0 | – | – | – | – | – | 0.75 | – | – | – |
| lab2-q04 | chat | 3 | 0 | 8.18 | 1.00 | 1.00 | 0.88 | 6.33 | 0.95 | 0.33 | 0 | – | – | – | – | – | – | – | – | – |
| lab3-r01 | report | 3 | 0 | 14.11 | 0.64 | 0.70 | – | – | – | – | 0 | 9.67 | 1.00 | 1.00 | – | – | – | 0.88 | – | – |
| lab3-r02 | report | 3 | 0 | 12.14 | 0.74 | 0.80 | – | – | – | – | 0 | 9.33 | 1.00 | 1.00 | – | – | – | 1.00 | – | – |
| lab3-r03 | report | 3 | 0 | 14.11 | 0.81 | 0.87 | – | – | – | – | 0 | 11.33 | 1.00 | 1.00 | 0.91 | 1.00 | – | 0.80 | – | – |
| lab4-q01 | chat | 3 | 0 | 12.21 | 0.27 | 0.33 | – | 7.67 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab4-q02 | chat | 3 | 0 | 12.19 | 0.15 | 0.18 | – | 9.33 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab4-q03 | chat | 3 | 0 | 18.18 | 0.88 | 0.95 | 0.37 | 19 | 0.98 | 0.33 | 0 | – | – | – | – | – | 0.82 | – | – | – |
| lab5-q01 | chat | 3 | 0 | 5.89 | 0.60 | 0.62 | – | 11 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab5-q02 | chat | 3 | 0 | 8.31 | 1.00 | 1.00 | – | 9 | 0.97 | 0.33 | 0 | – | – | – | – | – | – | – | – | – |

Mean issue recall: 0.74 (core: 0.77) · mean precision@k: 0.49 · mean citations in context: 0.99 · mean report mapping validity: 1.00 (after grounding: 1.00) · OWASP mapping fit: 0.91 (after grounding: 1.00) · chat CWE-OWASP pairs consistent: 0.69

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
