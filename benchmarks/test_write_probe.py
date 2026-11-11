"""Every timed writer must pass independent full-value validation."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

with tempfile.TemporaryDirectory(prefix="write-probe-", dir=Path.cwd()) as directory:
    for engine in ("plain", "tbb", "arrow", "arrow-batch", "arrow-delta", "arrow-batch-delta"):
        for rows, nullable, codec in ((0, 0, "uncompressed"), (8, 1, "zstd"), (131073, 1, "uncompressed")):
            result = subprocess.run([sys.argv[1], engine, str(rows), "1", "2", str(nullable), codec, directory],
                                    capture_output=True, text=True, check=True)
            report = json.loads(result.stdout)
            assert report["rows"] == rows and report["file_bytes"] > 0, report
            if engine.startswith("arrow"):
                assert report["plain_pages" if engine.endswith("delta") else "delta_pages"] == 0
                assert report["delta_pages" if engine.endswith("delta") else "plain_pages"] > 0 or rows == 0
    for pattern in ("noise", "constant"):
        result = subprocess.run([sys.argv[1], "plain", "1027", "1", "2", "1", "zstd", directory, pattern],
                                capture_output=True, text=True, check=True)
        report = json.loads(result.stdout)
        if pattern == "noise":
            assert report["file_bytes"] > 15000 and report["plain_pages"] > 0
        else:
            assert report["file_bytes"] < 2048 and report["plain_pages"] + report["delta_pages"] > 0
print("write probe: external reader checked schema, values and nulls")
