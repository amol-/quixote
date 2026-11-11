"""Exercise mixed writer controls through their real CLI and independent readback."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

with tempfile.TemporaryDirectory(prefix="mixed-probe-", dir=Path.cwd()) as directory:
    for engine in ("arrow-batch", "arrow-batch-delta"):
        for nullable in (0, 1):
            result = subprocess.run(
                [sys.argv[1], engine, "4096", "1", "2", str(nullable), "zstd", directory, "1"],
                capture_output=True, text=True,
            )
            assert result.returncode == 0, (engine, nullable, result.stderr)
            report = json.loads(result.stdout)
            assert report["engine"] == engine and report["iterations"] == 2
            assert report["short_verified"] == 128 and report["short_result_sum"] == 2016
            assert report["delta_pages" if engine.endswith("delta") else "plain_pages"] == 2
            assert report["plain_pages" if engine.endswith("delta") else "delta_pages"] == 0
            samples = report["short_samples"]
            assert len(samples) == 128
            for index, sample in enumerate(samples):
                assert sample["scheduled_us"] == 100000 + index * 2000
                assert sample["completed_s"] >= sample["submitted_s"] >= sample["scheduled_us"] / 1e6
            assert not list(Path(directory).iterdir()), "probe left its output directory behind"

print("mixed writer: Arrow controls verified files, 128 short sums and cleanup")
