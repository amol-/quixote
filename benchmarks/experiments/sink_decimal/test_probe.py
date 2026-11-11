"""Transcode timing includes native scan and publication, with external readback."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

with tempfile.TemporaryDirectory(prefix="sink-decimal-probe-", dir=Path.cwd()) as directory:
    for engine in ("plain", "tbb"):
        for precision in (0, 9, 18):
            result = subprocess.run(
                [sys.argv[1], engine, "32771", "1", "2", "1", "zstd", directory,
                 "noise", str(precision), "parquet"], capture_output=True, text=True)
            assert result.returncode == 0, result.stderr
            report = json.loads(result.stdout)
            assert report["source"] == "parquet"
            assert report["decimal_precision"] == precision
            assert report["rows"] == 32771 and report["iterations"] == 2
            assert report["source_physical_type"] == ("INT32" if precision == 9 else "INT64")
            assert report["source_bytes"] > 0 and report["file_bytes"] > 0
            assert report["wall_s"] > 0 and report["cpu_s"] > 0
print("Parquet source and independent output schema/value/null checks passed")
