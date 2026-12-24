import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRIPT = os.path.join(ROOT, "engine", "check_engine.py")


def test_check_model_is_tracked():
    assert os.path.getsize(os.path.join(ROOT, "engine", "engine-check.gguf")) < 100_000


def test_installed_engine_runs_the_check_model():
    pytest.importorskip("llama_cpp")
    result = subprocess.run([sys.executable, SCRIPT], capture_output=True, text=True, timeout=120)
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.strip() in ("cpu", "gpu")
