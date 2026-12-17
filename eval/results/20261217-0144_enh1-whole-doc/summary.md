# Eval run: enh1-whole-doc

| Item | Value |
|---|---|
| label | enh1-whole-doc |
| run_id | 20261217-0144 |
| started_utc | 2026-12-17T01:44:48+00:00 |
| model | Qwen3.5-4B-Q4_K_M.gguf |
| rag_level | standard |
| dataset | lab_v1 (f3c4031ab5db) |
| repeats | 3 |
| git_commit | 7bc8e2b |
| hardware | {'vram_gb': 15.9, 'ram_gb': 63.3, 'backend_wheel': 'cuda'} |
| warmup_s | 0.6 |
| finished_utc | 2026-12-17T01:46:21+00:00 |

| case_id | type | runs | errors | latency_s | issue_recall | issue_recall_core | precision_at_k | citations | citations_in_context | citations_not_in_corpus | truncated | findings | mapping_valid |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lab4-q01 | chat | 3 | 0 | 14.67 | 0.18 | 0.22 | – | 12.33 | 0.05 | 5.67 | 3 | – | – |
| lab4-q02 | chat | 3 | 0 | 14.56 | 0.18 | 0.22 | – | 15.67 | 0.09 | 5.67 | 2 | – | – |

Mean issue recall: 0.18 (core: 0.22) · mean precision@k: – · mean citations in context: 0.07 · mean report mapping validity: –

Automatic scores only. `issue_recall` matches expected issues by keyword, so check answers by hand (summary.csv has columns for that). `truncated` is a heuristic.
