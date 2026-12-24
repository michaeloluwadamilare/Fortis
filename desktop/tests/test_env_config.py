import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _run_with_env_file(tmp_path, env_lines, code):
    # a copy, so the .env sits where core/config.py looks for it
    (tmp_path / "core").mkdir()
    (tmp_path / "engine").mkdir()
    shutil.copy(os.path.join(ROOT, "core", "config.py"), tmp_path / "core" / "config.py")
    shutil.copy(os.path.join(ROOT, "engine", "__init__.py"), tmp_path / "engine" / "__init__.py")
    (tmp_path / ".env").write_text("\n".join(env_lines) + "\n", encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.startswith("FORTIS_") and k not in ("DB_PATH", "UPLOAD_DIR")}
    result = subprocess.run([sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True, text=True, timeout=60)
    assert result.returncode == 0, result.stderr
    return result.stdout.strip().splitlines()


def test_env_file_backend_applies_when_engine_is_imported_first(tmp_path):
    out = _run_with_env_file(tmp_path, ["FORTIS_LLM_BACKEND=stub"], "import engine; print(engine.get_backend())")
    assert out == ["stub"]


def test_paths_from_env_file_expand_home(tmp_path):
    out = _run_with_env_file(
        tmp_path,
        ["FORTIS_DATA_DIR=~/fortis-data", "DB_PATH=~/fortis.sqlite3"],
        "import core.config as c; print(c.DATA_DIR); print(c.settings.models_dir); print(c.settings.db_path)",
    )
    home = os.path.expanduser("~")
    assert out == [
        os.path.join(home, "fortis-data"),
        os.path.join(home, "fortis-data", "models"),
        os.path.join(home, "fortis.sqlite3"),
    ]
