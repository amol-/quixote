"""The CMake development build owns test-only native fixtures."""
import os
import sys
from pathlib import Path

sys.path.insert(0, os.environ.get("QUIXOTE_TEST_EXTENSION_DIR", str(Path(__file__).resolve().parents[2] / "build" / "dev")))
