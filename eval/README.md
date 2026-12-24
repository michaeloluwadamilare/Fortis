# Evaluation harness

Sends a dataset of questions and report requests to the Fortis headless API, records each answer with its retrieved context and latency, and scores it automatically. The baseline configuration is in [docs/BASELINE.md](../docs/BASELINE.md).

## Run

```powershell
# 1. Start the server (no desktop window), with the baseline model selected
.\.venv\Scripts\python.exe -m server.app --port 8757

# 2. In a second terminal
.\.venv\Scripts\python.exe -m eval.run_eval --label baseline --repeats 3
```

Useful options: `--cases lab1-q01,lab2-q01`, `--skip-reports`, `--keep-engagements` (to inspect them in the app), `--no-retrieval`.

Each fixture (a set of sample documents) gets a fresh engagement, deleted afterwards. A warm-up message loads the model so it isn't counted in the first case's latency.

## Output

`eval/results/<timestamp>_<label>/`:
- `results.json`: every answer, the retrieved context, findings and per-run scores
- `summary.csv`: one row per case, with empty columns for manual scoring
- `summary.md`: run metadata (model, `RAG_LEVEL`, git commit, dataset hash) and the score table

## Metrics

| Metric | Meaning |
|---|---|
| `issue_recall` | Share of the case's expected issues the answer (or report) mentions, matched by keyword patterns |
| `issue_recall_core` | The same, leaving out issues marked `"severity": "low"` in the dataset |
| `precision_at_k` | Share of retrieved framework chunks from the framework(s) the question names |
| `citations_in_context` | Share of control IDs cited in the answer that appear in the retrieved context |
| `citations_not_in_corpus` | Cited IDs that don't exist in the Fortis framework corpus |
| `truncated` | Replies that look cut off (heuristic) |
| `mapping_valid` | Reports: share of findings whose framework + control ID exists in the corpus, as the model wrote them |
| `mapping_valid_final` | Reports: the same after the engine re-maps unknown IDs (`core/grounding.py`); `–` for runs before it |
| `mapping_fit` | Reports: share of OWASP-mapped findings, matched to an expected issue by title (else description), whose category is the one the issue's `owasp` list gives (from OWASP 2025's CWE mapping) |
| `mapping_fit_final` | Reports: the same after grounding |
| `cwe_owasp_consistent` | Chat: in each block (split at blank lines, headings and table rows) that cites OWASP 2025 IDs and CWEs, share of CWEs whose OWASP category (`core/frameworks/owasp_top10_cwe.json`) is among the IDs cited |
| `latency_s` | Wall-clock time of the API call |

Limits: keyword matching can't judge correctness, so check answers by hand. `mapping_valid` checks that a control exists, not that it fits the finding; `mapping_fit` checks fit, but only for OWASP and for findings whose title or description names an expected issue, and `cwe_owasp_consistent` is a heuristic that can pair a CWE with the wrong ID in a block. Retrieval is reproduced in the harness process with the same code and data, not captured from the server.

## Dataset

`datasets/lab_v1.json`: 15 cases from `training/01-lab-exercises.md` (Labs 1–5), made single-turn so runs are repeatable, with ground truth for `firewall-config.txt` (13 issues), `iam-policy.json` (9) and `vulnerable-app.py` (13). Ground truth for `large-policy-document.txt` is still to do.

The scoring functions are tested offline in `desktop/tests/test_eval_scoring.py`.
