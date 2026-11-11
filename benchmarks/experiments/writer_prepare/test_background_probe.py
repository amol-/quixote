"""Removing timed writes must retain all original short arrivals and values."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


with tempfile.TemporaryDirectory(prefix="writer-background-", dir=Path.cwd()) as directory:
    for engine in ("plain", "tbb", "arrow-batch", "arrow-batch-delta"):
        for nullable in (0, 1):
            result = subprocess.run(
                [sys.argv[1], engine, "4096", "1", "2", str(nullable), "zstd", directory, "1"],
                env=os.environ | {"QUIXOTE_WRITER_BACKGROUND": "0"},
                capture_output=True, text=True, timeout=30,
            )
            assert result.returncode == 0, result.stderr
            report = json.loads(result.stdout)
            assert report["iterations"] == 0 and report["requested_iterations"] == 2
            assert report["warmup_writes"] == 1 and report["short_verified"] == 128
            assert report["short_result_sum"] == 2016
            assert len(report["short_samples"]) == 128
            for index, sample in enumerate(report["short_samples"]):
                assert sample["scheduled_us"] == 100000 + index * 2000
                assert sample["completed_s"] >= sample["submitted_s"] >= sample["scheduled_us"] / 1e6
                assert not sample["during_long"]
            assert not list(Path(directory).iterdir()), "probe left output files behind"
    for flag in ("2", "-1", "off"):
        result = subprocess.run(
            [sys.argv[1], "plain", "4096", "1", "2", "0", "zstd", directory, "1"],
            env=os.environ | {"QUIXOTE_WRITER_BACKGROUND": flag},
            capture_output=True, text=True, timeout=30,
        )
        assert result.returncode != 0 and "QUIXOTE_WRITER_BACKGROUND" in result.stderr

print("writer background control: all original short arrivals and literal sums verified")
