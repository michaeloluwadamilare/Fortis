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
