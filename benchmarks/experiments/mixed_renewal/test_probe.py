"""Qualify the frozen mixed frontend against the selected installed SDK."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

with tempfile.TemporaryDirectory(prefix="matched-mixed-", dir=Path.cwd()) as directory:
    for engine in ("plain", "tbb"):
        for nullable in (0, 1):
            result = subprocess.run(
                [sys.argv[1], engine, "4096", "1", "2", str(nullable), "zstd", directory, "1"],
                capture_output=True, text=True, timeout=20)
            assert result.returncode == 0, result.stderr
            report = json.loads(result.stdout)
            assert report["engine"] == engine and report["iterations"] == 2
            assert report["file_bytes"] > 0 and report["long_wall_s"] > 0
            assert len(report["short_samples"]) == 128
            for index, sample in enumerate(report["short_samples"]):
                assert sample["scheduled_us"] == 100000 + 2000 * index
                assert sample["completed_s"] >= sample["submitted_s"] >= sample["scheduled_us"] / 1e6
            assert not list(Path(directory).iterdir())
print("frozen frontend: files, 128 retained sums, one-worker progress and cleanup passed")
