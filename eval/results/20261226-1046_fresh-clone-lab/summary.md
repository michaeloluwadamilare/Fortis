# Eval run: fresh-clone-lab

| Item | Value |
|---|---|
| label | fresh-clone-lab |
| run_id | 20261226-1046 |
| started_utc | 2026-12-26T10:46:23+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | lab_v1 (6d4656ee559e) |
| repeats | 1 |
| git_commit | 9e2371d |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 2.4 |
| finished_utc | 2026-12-26T10:49:37+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid | mapping_valid_final | mapping_fit | mapping_fit_final | cwe_owasp_consistent | severity_fit | cve_recall | cve_wrong |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lab1-q01 | chat | 1 | 0 | 9.83 | 0.82 | 0.82 | 0.13 | 10 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab1-q01-distractor | chat | 1 | 0 | 8.71 | 0.46 | 0.46 | 0.13 | 5 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab1-q02 | chat | 1 | 0 | 5.11 | 1.00 | 1.00 | 0.95 | 29 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab2-q01 | chat | 1 | 0 | 9.90 | 0.58 | 0.64 | – | 12 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab2-q02 | chat | 1 | 0 | 8.86 | 1.00 | 1.00 | – | 9 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab2-q03 | chat | 1 | 0 | 15.40 | 1.00 | 1.00 | – | 10 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab2-q04 | chat | 1 | 0 | 7.90 | 1.00 | 1.00 | 0.88 | 6 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab3-r01 | report | 1 | 0 | 17.26 | 0.67 | 0.73 | – | – | – | – | 0 | 11 | 1.00 | 1.00 | – | – | – | 1.00 | – | – |
| lab3-r02 | report | 1 | 0 | 11.63 | 0.64 | 0.69 | – | – | – | – | 0 | 9 | 1.00 | 1.00 | – | – | – | 1.00 | – | – |
| lab3-r03 | report | 1 | 0 | 15.63 | 0.86 | 0.92 | – | – | – | – | 0 | 13 | 1.00 | 1.00 | 0.92 | 1.00 | – | 0.80 | – | – |
| lab4-q01 | chat | 1 | 0 | 14.82 | 0.36 | 0.44 | – | 15 | 0.87 | 1 | 0 | – | – | – | – | – | – | – | – | – |
| lab4-q02 | chat | 1 | 0 | 21.41 | 0.36 | 0.44 | – | 14 | 1.00 | 0 | 1 | – | – | – | – | – | – | – | – | – |
| lab4-q03 | chat | 1 | 0 | 23.76 | 0.93 | 1.00 | 0.37 | 24 | 1.00 | 0 | 0 | – | – | – | – | – | 0.75 | – | – | – |
| lab5-q01 | chat | 1 | 0 | 6.30 | 0.56 | 0.61 | – | 16 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |
| lab5-q02 | chat | 1 | 0 | 7.76 | 1.00 | 1.00 | – | 11 | 1.00 | 0 | 0 | – | – | – | – | – | – | – | – | – |

Mean issue recall: 0.75 (core: 0.78) · mean precision@k: 0.49 · mean citations in context: 0.99 · mean report mapping validity: 1.00 (after grounding: 1.00) · OWASP mapping fit: 0.92 (after grounding: 1.00) · chat CWE-OWASP pairs consistent: 0.75

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
