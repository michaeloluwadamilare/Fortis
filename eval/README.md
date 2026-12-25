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
- `summary.md`: run metadata (model, `RAG_LEVEL`, git commit, dataset hash) and the score table. `RAG_LEVEL` is read from the harness's own environment, so set it the same as the server's.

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
| `cve_recall` | Chat cases with `expected_cves`: share of those CVE IDs the answer cites |
| `cve_wrong` | The same cases: CVE IDs cited that aren't expected (wrong for that version, or invented), per answer |
| `severity_fit` | Reports: share of findings, matched to an expected issue with a `rubric_severity`, rated at that severity (`core/severity.py`) |
| `cwe_owasp_consistent` | Chat: in each block (split at blank lines, headings and table rows) that cites OWASP 2025 IDs and CWEs, share of CWEs whose OWASP category (`core/frameworks/owasp_top10_cwe.json`) is among the IDs cited |
| `latency_s` | Wall-clock time of the API call |

Limits: keyword matching can't judge correctness, so check answers by hand. `mapping_valid` checks that a control exists, not that it fits the finding; `mapping_fit` checks fit, but only for OWASP and for findings whose title or description names an expected issue, and `cwe_owasp_consistent` is a heuristic that can pair a CWE with the wrong ID in a block. Retrieval is reproduced in the harness process with the same code and data, not captured from the server.

## Dataset

`datasets/lab_v1.json`: 15 cases from `training/01-lab-exercises.md` (Labs 1–5), made single-turn so runs are repeatable, with ground truth for `firewall-config.txt` (13 issues), `iam-policy.json` (9) and `vulnerable-app.py` (13). Ground truth for `large-policy-document.txt` is still to do.

`datasets/fintech_v1.json`: 11 cases for API and fintech SOC work on a fictional payments API, LedgerLoop (`training/sample-lab-docs/fintech/`):

| Document | What it is | Expected issues (low severity) |
|---|---|---|
| `payments-api-openapi.yaml` | OpenAPI 3 spec | 15 (4): BOLA, mass assignment, card data in responses, unauthenticated admin and debug endpoints, OTP with no attempt limit, SSRF webhook, legacy v1, no idempotency key |
| `transfer-service.py` | Flask transfer service | 13 (2): JWT signature off, hard-coded live key, balance race (double spend), BOLA on transfers, SQL injection, card numbers in logs, SSRF, unsigned webhook |
| `api-gateway.conf` | nginx edge config | 11 (3): TLS 1.0, HTTP with no redirect, CORS `*` with credentials, no rate limit, Authorization header logged, open `/admin` and `/metrics` |
| `api-access.log` | 48 gateway log lines | 11: credential stuffing, OTP guessing, account takeover, BOLA enumeration, bulk export, role set to admin, mule transfers, unauthenticated refund, SSRF to cloud metadata, plus a containment check |
| `dependency-inventory.txt` | Component versions (nginx, OpenSSL, 10 Python packages) | 14: the 13 CVEs NVD lists for these versions (2 low, CVSS medium) and PyYAML being fed uploaded files; `requests`, `jinja2` and `cryptography` are pinned at fixed versions, so a CVE cited for them counts as wrong |
| `partner-portal-access.log` | 43 lines, nginx combined format (held out) | 10 (2): password spraying from five rotating addresses, the compromised `treasury` account, IDOR on invoice UUIDs, sqlmap SQL injection with a UNION dump, path traversal reading `/etc/passwd` and `.env`, plus containment |

Cases: a review of each document (general and code roles), mapping the spec to the OWASP API Security Top 10 (grc), ATT&CK techniques from the log (cti), all four original documents at once, reports on spec + gateway and on the service, known CVEs in the inventory (`fin-q08`), and triage of the partner portal log (`fin-q09`).

`fin-q09` is held out: its log and expected issues were written before the log analyser (`core/loganalysis.py`), in a different log format and with attacks the first log doesn't have, and the analyser was not tuned on it. It checks that the analyser's rules aren't fitted to `api-access.log`. The `api_top10` and `attack_logs` sets score which category or technique IDs the answer names.

```powershell
.\.venv\Scripts\python.exe -m eval.run_eval --dataset eval/datasets/fintech_v1.json --label X --repeats 3
```

The patterns were checked against the 45 answers of a lab run, which are about other documents: anything matching ordinary words ("structured", "legacy", "exfiltration", the OWASP web category "Security Misconfiguration") was tied to evidence from these documents. What still matches there is a real class the lab documents also have (SQL injection, hard-coded secrets, SSRF).

To compare against older code without touching your own data, run that commit from a `git worktree` with its own `FORTIS_DATA_DIR` on another port, and give the harness the same `FORTIS_DATA_DIR` so it finds the reports. Copy the git-ignored `.llama-cuda-ok` into the worktree, or the old server runs on the CPU.

The scoring functions are tested offline in `desktop/tests/test_eval_scoring.py`.
