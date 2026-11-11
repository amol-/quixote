"""The release entry point rejects missing inputs before creating build output."""
from pathlib import Path
import subprocess
import sys


def test_missing_sdist_does_not_create_output(tmp_path):
    root = Path(__file__).resolve().parents[2]
    result = subprocess.run([
        "uv", "run", "--no-project", "--python", sys.executable, "python",
        str(root / "scripts/build_wheels.py"), "--sdist", str(tmp_path / "missing.tar.gz"),
        "--output-dir", str(tmp_path / "output"),
    ], cwd=tmp_path, capture_output=True, text=True, timeout=30)
    assert result.returncode == 2
    assert "source distribution" in result.stderr
    assert not (tmp_path / "output").exists()
