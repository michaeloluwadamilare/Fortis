# Eval run: enh9b-api-attack-lab-first

| Item | Value |
|---|---|
| label | enh9b-api-attack-lab-first |
| run_id | 20261224-1837 |
| started_utc | 2026-12-24T18:37:09+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | lab_v1 (986187f665f8) |
| repeats | 3 |
| git_commit | 32c84da (dirty) |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 2.1 |
| finished_utc | 2026-12-24T18:45:37+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final | mapping_fit | mapping_fit_final | cwe_owasp_consistent |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lab1-q01 | chat | 3 | 0 | 8.66 | 0.82 | 0.82 | 0.13 | 9.33 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab1-q01-distractor | chat | 3 | 0 | 9.73 | 0.55 | 0.55 | 0.13 | 7.67 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab1-q02 | chat | 3 | 0 | 4.62 | 1.00 | 1.00 | 0.95 | 28 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab2-q01 | chat | 3 | 0 | 12.55 | 0.62 | 0.68 | – | 13 | 1.00 | 0 | 0 | – | – | – | – | – | 0.50 |
| lab2-q02 | chat | 3 | 0 | 8.16 | 1.00 | 1.00 | – | 8.67 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab2-q03 | chat | 3 | 0 | 16.81 | 1.00 | 1.00 | – | 14.33 | 0.98 | 0.33 | 0 | – | – | – | – | – | 0.75 |
| lab2-q04 | chat | 3 | 0 | 8.21 | 1.00 | 1.00 | 0.88 | 6.33 | 0.95 | 0.33 | 0 | – | – | – | – | – | – |
| lab3-r01 | report | 3 | 0 | 14.96 | 0.62 | 0.68 | – | – | – | – | 0 | 10 | 1.00 | 1.00 | – | – | – |
| lab3-r02 | report | 3 | 0 | 12.08 | 0.79 | 0.85 | – | – | – | – | 0 | 9 | 1.00 | 1.00 | – | – | – |
| lab3-r03 | report | 3 | 0 | 13.99 | 0.79 | 0.85 | – | – | – | – | 0 | 11 | 1.00 | 1.00 | 0.90 | 0.96 | – |
| lab4-q01 | chat | 3 | 0 | 12.24 | 0.27 | 0.33 | – | 7.67 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab4-q02 | chat | 3 | 0 | 12.22 | 0.15 | 0.18 | – | 9.33 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab4-q03 | chat | 3 | 0 | 18.14 | 0.88 | 0.95 | 0.37 | 19 | 0.98 | 0.33 | 0 | – | – | – | – | – | 0.82 |
| lab5-q01 | chat | 3 | 0 | 5.89 | 0.60 | 0.62 | – | 11 | 1.00 | 0 | 0 | – | – | – | – | – | – |
| lab5-q02 | chat | 3 | 0 | 8.35 | 1.00 | 1.00 | – | 9 | 0.97 | 0.33 | 0 | – | – | – | – | – | – |

Mean issue recall: 0.74 (core: 0.77) · mean precision@k: 0.49 · mean citations in context: 0.99 · mean report mapping validity: 1.00 (after grounding: 1.00) · OWASP mapping fit: 0.90 (after grounding: 0.96) · chat CWE-OWASP pairs consistent: 0.69

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
