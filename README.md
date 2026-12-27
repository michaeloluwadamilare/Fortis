<img width="410" height="153" alt="ChatGPT Image Sep 21, 2026, 07_58_18 AM" src="https://github.com/user-attachments/assets/8c417fd3-1622-4879-a2e4-f0bfe9040d3e" />



# AI Cybersecurity Advisor — Desktop (Fortis)

[![tests](https://github.com/michaeloluwadamilare/Fortis/actions/workflows/tests.yml/badge.svg)](https://github.com/michaeloluwadamilare/Fortis/actions/workflows/tests.yml)

A fully local cybersecurity advisory **desktop app**. Upload any document
(policy, config, code, log, architecture doc) and get a structured security
analysis grounded in a bundled framework library (NIST CSF, NIST 800-53,
OWASP Top 10, OWASP API Security Top 10, CIS Controls, MITRE ATT&CK, CWE,
ISO 27001, PCI DSS, SOC 2, GDPR, HIPAA), downloadable as DOCX, PPTX, or PDF.

No Docker. No cloud APIs. One script, one window. All data stays on the
machine (`%APPDATA%\Fortis` on Windows, `~/.local/share/Fortis` elsewhere) —
models, vector store, uploads, reports, engagement store, and chat history.

## This fork: Fortis for API and fintech SOC teams

This fork adapts Fortis to a SOC team that looks after payment and partner
APIs: OpenAPI specs, API gateway configs, service code, dependency
inventories and access logs. Every change was measured against a baseline
of the original code.

**Demo video:** *link to be added*

What it adds:

- **Evaluation harness** ([eval/](eval/README.md)): a lab set and a fintech
  API set, scored automatically for issue recall, grounded citations,
  framework mapping validity, severity and CVE accuracy.
- **API grounding:** the OWASP API Security Top 10 (2023) in the framework
  library, and framework IDs in answers checked against that library.
- **Known CVEs for component versions:** a bundled NVD snapshot; Fortis finds
  package versions in uploaded documents and lists only the CVEs whose
  affected range includes them (`core/cve.py`).
- **Access-log analyser:** counts and orders auth failures, OTP guessing, ID
  enumeration, payment bursts, large exports and injection attempts before
  the model reads the log, so answers use exact numbers (`core/loganalysis.py`).
- **Reliability fixes:** replies fitted to the context window, a repetition
  guard, report validation and one severity scale, and a recovery for a
  Chroma index error. Each problem found is written up in
  [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md).

## Results

Qwen3.5 4B on an RTX 5080, `RAG_LEVEL=standard`, 3 runs per case. Details,
per-case results and caveats are in [docs/BASELINE.md](docs/BASELINE.md).

| Measure | Lab set: baseline → now | Fintech API set: baseline → now |
|---|---|---|
| Core issue recall | 0.74 → 0.77 | 0.48 → 0.69 |
| Report framework mappings valid | 0.66 → 1.00 | 0.48 → 1.00 |
| Cited IDs found in the retrieved context | 0.21 → 0.99 | – → 0.99 |
| Expected CVEs cited (dependency question) | – | 0.08 → 0.87 |
| Wrong or invented CVE IDs per answer | – | 17 → 0 |
| Held-out access log question | – | 0.62 → 1.00 |

The fintech set was written for this theme and used during development, so
it favours these changes; the access-log question is held out. On the same
sets, Llama-3.1-8B scored 0.52 and 0.45, so the enhanced 4B default stays.

## Quick start

```powershell
# Windows
powershell -ExecutionPolicy Bypass -File setup.ps1
```
```bash
# macOS / Linux
bash setup.sh
```

Then in the app: **⚙ Model** → pick a tier (a suggestion is pre-marked for
your hardware; the ~2.7 GB download happens once) → **+ New engagement** →
attach a document (📎) → chat.

## Model tiers (Qwen3.5, llama.cpp GGUF, auto-suggested by hardware)

| Tier | Size | Runs on |
|---|---|---|
| 0.8B | ~1.0 GB | anything |
| 2B | ~2.7 GB | 8 GB RAM |
| 4B *(default)* | ~2.7 GB | 4 GB+ VRAM or 16 GB RAM |
| 9B | ~6.6 GB | 8 GB+ VRAM |

## RAG modes

Retrieval quality is tiered via `RAG_LEVEL` (see `.env.example`):

- **basic** — dense embeddings only (the original behavior).
- **standard** *(default)* — adds hybrid BM25+RRF keyword retrieval, chunk
  enrichment headers, and heuristic query condensation. Pure Python, no
  model — runs on any hardware.
- **full** — adds LLM query condensation and cross-encoder reranking;
  reranking auto-disables below 8 GB RAM. On the eval sets it didn't raise
  recall and added 0.4–1.5 s per question, so `standard` stays the default.

## Architecture

```
┌──────────────────────────────────────────────┐
│ desktop/app.py    pywebview native window    │
│   └── server/app.py   FastAPI (127.0.0.1)    │
│         ├── /api/*      UI: model mgmt, etc. │
│         ├── core routers: engagements,       │
│         │   upload, chat, report             │
│         └── server/static  chat UI           │
├──────────────────────────────────────────────┤
│ engine/  llama.cpp GGUF runtime              │
│          model tiers + download manager      │
│          hardware detection                  │
├──────────────────────────────────────────────┤
│ core/    ingestion · ChromaDB · embeddings   │
│          RAG + persona · map-reduce analysis │
│          DOCX/PPTX/PDF renderers · SQLite    │
│          (engagements + chat history)        │
└──────────────────────────────────────────────┘
```

- `core/` is the battle-tested RAG backend, reused as a library (same API,
  same report schema, same offline test suite - run with 'python -m pytest desktop/tests/'.
- `engine/` replaces Ollama with in-process llama.cpp; models are Qwen3.5
  Q4_K_M GGUFs pulled from Hugging Face with resume support.
- `server/` adds the UI-facing API (model picker, slash commands) and the
  chat interface (streaming, markdown tables, engagement sidebar, report
  generation from chat).

## Engagements

Documents, chat grounding, chat history, and reports are scoped to a
persistent **engagement** (a client + a piece of work). Create/switch/close
them with sidebar buttons or slash commands (`/new-engagement Client ::
Name`, `/engagements`, `/use <id>`, `/whoami`, `/close-engagement`,
`/report [docx|pptx|pdf]`).

Everything survives restarts — including the conversation: chat turns are
stored per engagement (newest 500) and restored automatically when you
reopen the app or switch back. **Clear chat** (top bar) deletes the saved
transcript for the active engagement; uploaded documents and reports are
kept. Asking for a report in chat ("generate a pdf report") generates the
real file into the reports folder and replies with a download link. A
question in the same message ("Is Telnet enabled? Also generate a pdf
report.") is answered first, then the report is generated.

## Headless / server mode

```powershell
# Windows
.\.venv\Scripts\python.exe -m server.app --port 8757
```
```bash
# macOS / Linux
.venv/bin/python -m server.app --port 8757
```

The same UI is then at http://127.0.0.1:8757.

## Evaluation

With the server running, in a second terminal:

```powershell
# Windows
.\.venv\Scripts\python.exe -m eval.run_eval --label my-run --repeats 3
.\.venv\Scripts\python.exe -m eval.run_eval --dataset eval\datasets\fintech_v1.json --label my-fin-run --repeats 3
```
```bash
# macOS / Linux
.venv/bin/python -m eval.run_eval --label my-run --repeats 3
.venv/bin/python -m eval.run_eval --dataset eval/datasets/fintech_v1.json --label my-fin-run --repeats 3
```

Each run writes `eval/results/<time>_<label>/` with every answer, its
context and the scores. Options and metrics are in [eval/README.md](eval/README.md).

## What this is / isn't

- IS: a document- and config-review advisor that maps findings to
  recognized frameworks and produces consultant-style deliverables.
- ISN'T: a malware sandbox, network scanner, or PCAP deep-inspection tool.
  The persona says so if asked.

Privacy: everything — models, documents, chat history, reports — stays in
`%APPDATA%\Fortis` (or `~/.local/share/Fortis`). No document, question or
answer leaves the machine, and there is no telemetry. Network use: models
are downloaded from Hugging Face once, and at each start the embedding
library asks Hugging Face whether its model has a newer version (no content
is sent). Set `HF_HUB_OFFLINE=1` after the first run to stop that check; the
cached models still load. The CVE data is bundled;
`core/frameworks/fetch_nvd.py` refreshes it from NVD only when run by hand.

## Repo layout

```
fortis/
├── setup.ps1 / setup.sh       # one-command setup + launch
├── core/                      # RAG backend (lib): ingestion, Chroma, RAG,
│   │                          # map-reduce analysis, report renderers,
│   │                          # report intent, engagement/chat store
│   ├── frameworks/            # NIST/OWASP/CIS/… seed corpus + PDF loader
│   └── reports/               # docx/pptx/pdf renderers + schema
├── engine/                    # llama.cpp runtime, GGUF tiers, hw detection
├── server/                    # FastAPI app, UI API, static chat UI
├── desktop/app.py             # pywebview launcher
├── desktop/tests/             # offline integration suite (no GPU/network)
├── eval/                      # eval harness, datasets and saved results
├── docs/                      # baseline, results, troubleshooting log
└── training/                  # workshop guides + lab docs
```
