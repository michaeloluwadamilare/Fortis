# Troubleshooting

## Environment

| Item | Value |
|---|---|
| OS | macOS |
| Python | 3.9.6 (system) → 3.12 (Homebrew) |
| Fork | https://github.com/michaeloluwadamilare/Fortis |
| Upstream | https://github.com/kenobicjj/Fortis |

## Run status

| Mode | Command | Result | Evidence |
|---|---|---|---|
| Setup + self-test | `bash setup.sh` | 253 passed | |
| Desktop | `bash setup.sh` | Window opens, chat answers (Qwen3.5 2B) | ![desktop](screenshots/02%20fortis%20window.png) ![chat](screenshots/04%20desktop%20chat%20working.png) |
| Upload + report | Attach `firewall-config.txt`, "generate a PDF report" | PDF with 5 findings, risk High | ![report](screenshots/07%20report%20generated.png) [PDF](screenshots/notionwave-corp-firewall-review_20261211013802_65a06a.pdf) |
| Headless | `.venv/bin/python -m server.app --port 8757` | UI at http://127.0.0.1:8757, chat answers | ![headless](screenshots/05%20browser%20chat%20working.png) |

## Known issues (not yet fixed)

- Header shows "No engagement selected" while the sidebar shows an active engagement.
- 2B model answers contain factual errors (e.g. OWASP Top 10 "three categories", mobile-only "Insecure Data Storage"). To be measured in Stage 2.
- Model status reports `backend_wheel: "cuda"` on an Apple Silicon Mac.
- `.env.example` still lists unused `OLLAMA_*` variables.
- `core/reports/pdf_report.py` passes model text to reportlab unescaped: text inside `<...>` is silently dropped and a stray `<` crashes PDF generation (`paraparser: syntax error`).
- First generated report: every Evidence section is empty, all findings rated High, all mapped to CIS_BENCHMARKS with CIS Controls IDs, Telnet remediation is wrong, and the obvious issues (`admin123`, `snmp_community: public`, `syslog_server: 0.0.0.0`) are not quoted.

## Issues

### 1. `matplotlib>=3.11.2` not found during setup

- **Date:** 2026-12-10
- **Step:** `bash setup.sh`, dependency install
- **Error:** `ERROR: No matching distribution found for matplotlib>=3.11.2`, followed by `[X] Dependency install failed - check internet connection`
- **Cause:** `setup.sh` accepted any Python 3 and used macOS system Python 3.9.6. matplotlib 3.11 requires Python 3.11+, so pip only saw versions up to 3.9.4. The "check internet connection" message was misleading.
- **Fix:** Installed Python 3.12 via Homebrew. Changed `setup.sh` to prefer `python3.13`/`3.12`/`3.11`, reject anything below 3.11, and point to the pip error instead of the network.
- **Commit:** c6b488a
- **Screenshot:** ![setup error](screenshots/01%20matplotlib.png)

### 2. Report tests fail on a fresh machine; test suite corrupts the real model selection

- **Date:** 2026-12-10
- **Step:** `bash setup.sh` self-test, then first chat in the desktop app
- **Error:**
  - First setup run: `10 failed, 229 passed` (report tests: `409 == 400`, "No model is loaded…")
  - Later runs: `239 passed`
  - Desktop chat: every reply is `⚠️ Load failed`, "Check that a model is loaded"
  - `/health`: `Model failed to load: Failed to load model from file: /var/folders/.../T/fortis-test-select-3icrhe8w/Llama-3.1-8B-Q3_K_M-GGUF.gguf`
- **Cause:**
  1. The report tests assume a model is loaded. With no model, Fortis is in stub mode and blocks report generation (HTTP 409), so the tests fail on any machine without a model.
  2. `desktop/tests/conftest.py` isolates the DB, Chroma, uploads and reports, but not the models folder. `test_tiers_roles.py` selects a fake model in a temp folder, and that selection was written to the real `~/.local/share/Fortis/models/active_model.json`.
  3. From then on the tests passed (a model "existed"), but the app tried to load the deleted temp file, so every chat failed.
- **Fix:** In `desktop/tests/conftest.py`:
  - set `FORTIS_DATA_DIR` and `FORTIS_MODELS_DIR` to the test temp folder, so tests never touch real user data
  - add an autouse fixture that treats the backend as real (tests mock the LLM); stub-mode tests still opt in themselves
  - deleted the stale `active_model.json`

  Result: `239 passed` with no model installed (3 runs), and the real models folder stays untouched.
- **Commit:** c6b488a
- **Screenshot:** ![load failed](screenshots/03%20model%20load%20failure.png)

### 3. Report generation fails: `3 validation errors for SecurityReport`

- **Date:** 2026-12-11
- **Step:** Upload `training/sample-lab-docs/firewall-config.txt`, then "Review this firewall config and generate a PDF report"
- **Error:** `findings.0.framework Input should be 'NIST_CSF', 'OWASP_TOP10' or 'CIS_CONTROLS' [type=literal_error, input_value='CIS_BENCHMARKS CIS-8 (CIS Controls v8.1)']` (same for `OWASP_TOP10 A06:2025 (...)` and `NIST_800-53 AC-3 (...)`)
- **Cause:** Two mismatches between the prompt context and the report schema:
  1. Fortis seeds 12 frameworks (`core/frameworks/__init__.py`) and shows all of them to the model as reference controls, but `core/reports/schema.py` only accepted 3. Any finding mapped to e.g. `NIST_800-53` was rejected.
  2. The reference context tags controls as `[FRAMEWORK CONTROL (version)]`. The model copied the whole tag into `framework` instead of splitting it into `framework` + `control_id`.

  One bad field failed validation of the entire report, so no report was produced.
- **Fix:**
  - `core/reports/schema.py`: `FrameworkName` lists all 12 seeded frameworks. A `Finding` validator normalizes model output (`"NIST_800-53 AC-3 (NIST SP 800-53 Rev.5)"` → `NIST_800-53` / `AC-3`); unknown frameworks become `null` instead of rejecting the report.
  - `core/analysis.py`: both report prompts list all 12 names and tell the model to put the control ID in `control_id`.
  - `desktop/tests/test_report_schema.py`: 14 tests, including the three failing inputs and a check that the schema matches `FRAMEWORK_NAMES`.

  Result: `253 passed`.
- **Commit:** 4753980
- **Screenshot:** ![report validation error](screenshots/06%20report%20generatyion%20error.png)

Open problems found after Issue 3 (PDF escaping crash, empty evidence, report quality) are tracked under [Known issues](#known-issues-not-yet-fixed) until fixed.
