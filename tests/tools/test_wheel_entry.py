"""A release check must reject an editable/source import before changing state."""
from pathlib import Path
import subprocess
import sys


def test_repaired_wheel_check_rejects_source_import(tmp_path):
    root = Path(__file__).resolve().parents[2]
    result = subprocess.run([
        "uv", "run", "--no-project", "--python", sys.executable, "python", "-I",
        str(root / "tests/wheel/run.py"),
    ], cwd=tmp_path, capture_output=True, text=True, timeout=30)
    assert result.returncode != 0
    assert "wheel imports from the source checkout" in result.stderr
    assert not (tmp_path / "tests").exists()
