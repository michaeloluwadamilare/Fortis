# Baseline configuration (Stage 2)

Every baseline and enhancement run uses this configuration, so results can be compared. Any change to it means re-running the baseline.

| Item | Value |
|---|---|
| Decided | 2026-12-14 |
| Machine | Windows 11, Intel Core Ultra 7 265, NVIDIA RTX 5080 16 GB (see TROUBLESHOOTING.md, Environment) |
| Model | Qwen3.5 4B, tier `4b` (`unsloth/Qwen3.5-4B-GGUF`, `q4_k_m`), all layers on GPU |
| Context | `n_ctx` 8192 (tier default) |
| `RAG_LEVEL` | `standard` (hybrid BM25 + embeddings, no reranker) |
| Role | General |
| Interface | Headless API, `python -m server.app --port 8757` |

## Why Qwen3.5 4B

- **Representative:** it's the app's documented default tier ("recommended default"), so the baseline measures what most users get. It needs 3.5 GB of VRAM or 16 GB of RAM, not a high-end GPU.
- **Not the hardware suggestion:** with 16 GB of VRAM, `engine/hardware.py` suggests `8b-llama` for chat. That was used for run 04 and Q01, but it isn't one of the app's Qwen tiers and needs more hardware than most users have.
- **Rejected:** Qwen3.5 9B (better quality, but not representative of typical hardware); Llama-3.1-8B (already downloaded, but not a documented default).

## Comparison model

At the final evaluation only, the full eval is also run once with **Llama-3.1-8B** (tier `8b-llama`, what the app suggests for this GPU). It answers whether the enhancements on 4B help more than simply switching to a larger model.

## Earlier runs (not part of the baseline)

| Run | Model | Platform | Use |
|---|---|---|---|
| 01–03 | Qwen2.5-Coder 1.5B, CPU | macOS | Stage 1 history |
| 04, Q01 | Llama-3.1-8B, GPU | Windows | Model comparison, to be re-run on Qwen3.5 4B |

## Final evaluation (2026-12-25)

The baseline configuration above, on the real store (`%APPDATA%\Fortis`), server restarted on commit 01bb73e, 3 repeats per case. Runs `20261225-0506_final-lab` and `20261225-0514_final-fin`. Baselines: `20261216-2349_baseline` (lab, original code `ebdf8f4`) and `20261225-0331_fin-cve-baseline` + `20261225-0338_fin-q09-baseline` (fintech; the original code `ebdf8f4` served from a worktree with its own data folder, the harness at `898d233`). Both baselines were re-scored with the current datasets before comparing; their recall didn't change.

| Measure | Lab baseline | Lab final | Fintech baseline | Fintech final |
|---|---|---|---|---|
| Core issue recall (mean of cases) | 0.74 | 0.77 | 0.48 | 0.69 |
| Report mapping validity | 0.66 | 1.00 | 0.48 | 1.00 |
| OWASP mapping fit (lab3-r03) | 0.00 | 0.91 (1.00 after grounding) | – | – |
| Citations found in retrieved context | 0.21 | 0.99 | – | 0.99 |
| Precision@k (framework retrieval) | 0.10 | 0.49 | – | – |
| Expected CVEs cited (fin-q08) | – | – | 0.08 | 0.87 |
| Wrong or invented CVE IDs per answer (fin-q08) | – | – | 17 (median 5) | 0 |
| Report severity fit (Issue 44) | – | 0.89 | – | 0.67 |
| Errors / cut-off replies | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Mean latency, chat / report | 11.7 s / 13.1 s | 10.5 s / 13.5 s | 11.6 s / 12.0 s | 12.6 s / 11.2 s |

Per case, core recall:

| Case | Baseline | Final | | Case | Baseline | Final |
|---|---|---|---|---|---|---|
| lab1-q01 | 0.39 | 0.82 | | fin-q01 | 0.48 | 0.61 |
| lab1-q01-distractor | 0.73 | 0.55 | | fin-q02 | 0.48 | 0.67 |
| lab1-q02 | 0.96 | 1.00 | | fin-q03 | 0.58 | 0.75 |
| lab2-q01 | 0.71 | 0.68 | | fin-q04 | 0.91 | 0.94 |
| lab2-q02–q04 | 1.00 | 1.00 | | fin-q05 | 0.25 | 0.50 |
| lab3-r01 (report) | 0.64 | 0.70 | | fin-q06 | 0.43 | 0.62 |
| lab3-r02 (report) | 0.92 | 0.80 | | fin-q07 | 0.34 | 0.43 |
| lab3-r03 (report) | 0.82 | 0.87 | | fin-r01 (report) | 0.42 | 0.53 |
| lab4-q01 | 0.33 | 0.33 | | fin-r02 (report) | 0.64 | 0.61 |
| lab4-q02 | 0.30 | 0.18 | | fin-q08 (CVEs) | 0.13 | 0.90 |
| lab4-q03 | 0.67 | 0.95 | | fin-q09 (held-out log) | 0.62 | 1.00 |
| lab5-q01 | 0.58 | 0.62 | | | | |
| lab5-q02 | 1.00 | 1.00 | | | | |

Reading these:

- The lab mean moves little because 6 of its 15 cases were already at or near 1.00. The gains there are in grounding: citations that are really in the retrieved context (0.21 → 0.99) and report mappings that are valid (0.66 → 1.00). Three lab cases dropped (lab1-q01-distractor, lab3-r02, lab4-q02). Answers vary between runs because the engine sets no sampling seed, so a change of about 0.1 on one case over 3 runs is within that spread.
- The fintech set was written for this project's theme, and its cases were used while building the enhancements, so it favours them. fin-q09 and its log were written before the log analyser's rules were tested on them and weren't used to tune the analyser.
- `citations_not_in_corpus` is 3.67 on fin-q08 and these aren't invented: they are CWE IDs (CWE-120, CWE-400 and others) that NVD tags on the CVEs, which the CVE block prints. The scorer only checks citations against the framework corpus.

## Comparison model: Llama-3.1-8B (2026-12-25)

The same code (7ef0dd7 plus the status fix below) and both eval sets, 3 repeats, with `Llama-3.1-8B-Instruct-Q3_K_M.gguf` loaded through `FORTIS_MODEL_PATH` and `FORTIS_N_CTX=12288`, which is what choosing the `8b-llama` tier sets. It ran on a separate server with its own new data folder, so the user's store and model choice weren't touched. Runs `20261225-0530_llama8b-lab` and `20261225-0540_llama8b-fin`. Qwen3.5 4B scored the same on a new data folder earlier that day (`20261225-0443_std-lab` 0.77, `20261225-0450_std-fin` 0.71), so the store doesn't explain the gap.

| Measure | Qwen3.5 4B (final) | Llama-3.1-8B |
|---|---|---|
| Lab core issue recall | 0.77 | 0.52 |
| Fintech core issue recall | 0.69 | 0.45 |
| Report findings per report (lab / fintech) | 10.1 / 8.0 | 5.9 / 3.7 |
| Report mapping validity | 1.00 | 1.00 |
| Citations found in retrieved context (lab / fintech) | 0.99 / 0.99 | 1.00 / 0.86 |
| Expected CVEs cited (fin-q08) | 0.87 | 0.87 |
| Cut-off replies | 0 of 78 | 6 of 78 |
| Median chat latency (lab / fintech) | 9.7 s / 12.6 s | 4.8 s / 5.8 s |

- Llama answers faster and shorter. Its chat answers are generic more often (lab1-q01: an OWASP list without the app's own issues, core recall 0.21 against 0.82), and its reports list about half as many findings.
- All three of its lab2-q03 answers (four documents) ran to about 36,000 characters and stopped at the context limit, as did one answer each on fin-q03, fin-q07 and fin-q08.
- The grounding works the same for both models: mapping validity is 1.00 and CVE recall 0.87 for both, because those come from Fortis's checks and the CVE list, not from the model.
- **Answer to the question above:** on this hardware the enhanced 4B default is better than switching to the larger model the app suggests for a 16 GB GPU. The default stays Qwen3.5 4B.
- **Found on the way:** the server reported the app's chosen model instead of the one loaded through `FORTIS_MODEL_PATH`, so the harness (and the app's "Active file" line) named Qwen for these runs. The status now reports the loaded path; the two run folders were corrected by hand.
