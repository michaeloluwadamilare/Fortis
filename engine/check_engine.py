"""Setup check for the llama.cpp engine.

Importing llama_cpp and initialising the backend both succeed even when the CPU
library uses instructions this CPU lacks; the crash only comes when a model runs.
So this loads a 47 KB random model (engine-check.gguf) and evaluates a few tokens.

Prints "gpu" or "cpu" and exits 0 when the engine works, exits 3 on an illegal
instruction (e.g. an AVX-512 build on a CPU without AVX-512), and exits 1 otherwise.
"""
import os
import sys

MODEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "engine-check.gguf")
_ILLEGAL_INSTRUCTION = -1073741795  # 0xC000001D as a signed Windows error code


def main() -> int:
    try:
        import llama_cpp
        from llama_cpp import Llama

        llm = Llama(model_path=MODEL, n_ctx=64, n_gpu_layers=99 if "--gpu" in sys.argv else 0, verbose=False)
        llm.eval([1, 3, 4, 5])
    except OSError as e:
        if getattr(e, "winerror", None) == _ILLEGAL_INSTRUCTION:
            print("illegal-instruction")
            return 3
        print(f"error: {e}")
        return 1
    except Exception as e:
        print(f"error: {e}")
        return 1
    print("gpu" if llama_cpp.llama_supports_gpu_offload() else "cpu")
    return 0


if __name__ == "__main__":
    sys.exit(main())
