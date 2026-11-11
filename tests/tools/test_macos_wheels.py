"""Native wheel inputs must be validated before building or creating output."""
import importlib.util
from pathlib import Path
import sys

import pytest


def test_native_wheel_rejects_missing_interpreter(tmp_path):
    script = Path(__file__).resolve().parents[2] / "scripts/macos_wheels.py"
    spec = importlib.util.spec_from_file_location("macos_wheels", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with pytest.raises(ValueError, match="executable Python"):
        module.validate_pythons([tmp_path / "missing"], "cp314-macosx_arm64")


@pytest.mark.skipif(sys.platform == "darwin", reason="requires a non-Mac interpreter")
def test_native_wheel_rejects_foreign_interpreter():
    script = Path(__file__).resolve().parents[2] / "scripts/macos_wheels.py"
    spec = importlib.util.spec_from_file_location("macos_wheels", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with pytest.raises(ValueError, match="native macOS arm64"):
        module.validate_pythons([Path(sys.executable)], "cp314-macosx_arm64")
