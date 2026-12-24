"""Rebuilds engine-check.gguf, the 47 KB random model used by check_engine.py.

Needs the gguf package (pip install gguf), which Fortis does not otherwise use:
    python engine/make_engine_check_model.py engine/engine-check.gguf
"""
import sys, numpy as np, gguf
out = sys.argv[1]
rng = np.random.default_rng(0)
V, E, F, H = 16, 32, 64, 2
w = gguf.GGUFWriter(out, "llama")
w.add_name("fortis-engine-check")
w.add_context_length(512); w.add_embedding_length(E); w.add_block_count(1); w.add_feed_forward_length(F)
w.add_head_count(H); w.add_head_count_kv(H); w.add_rope_dimension_count(E // H); w.add_layer_norm_rms_eps(1e-5)
w.add_file_type(0)
w.add_tokenizer_model("llama")
toks = ["<unk>", "<s>", "</s>"] + [f"\u2581t{i}" for i in range(V - 3)]
w.add_token_list(toks); w.add_token_scores([0.0] * V); w.add_token_types([2, 3, 3] + [1] * (V - 3))
w.add_bos_token_id(1); w.add_eos_token_id(2); w.add_unk_token_id(0)
t = lambda *s: (rng.standard_normal(s) * 0.02).astype(np.float32)
w.add_tensor("token_embd.weight", t(V, E)); w.add_tensor("output_norm.weight", np.ones(E, np.float32)); w.add_tensor("output.weight", t(V, E))
w.add_tensor("blk.0.attn_norm.weight", np.ones(E, np.float32)); w.add_tensor("blk.0.ffn_norm.weight", np.ones(E, np.float32))
for n in ("attn_q", "attn_k", "attn_v", "attn_output"): w.add_tensor(f"blk.0.{n}.weight", t(E, E))
w.add_tensor("blk.0.ffn_gate.weight", t(F, E)); w.add_tensor("blk.0.ffn_up.weight", t(F, E)); w.add_tensor("blk.0.ffn_down.weight", t(E, F))
w.write_header_to_file(); w.write_kv_data_to_file(); w.write_tensors_to_file(); w.close()
