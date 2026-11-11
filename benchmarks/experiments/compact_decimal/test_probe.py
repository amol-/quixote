"""The writer timing driver must actually use and verify decimal input/output."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

with tempfile.TemporaryDirectory(prefix="decimal-probe-", dir=Path.cwd()) as directory:
    for engine in ("plain", "tbb", "arrow", "arrow-delta"):
        for precision in (9, 18):
            for pattern in ("ramp", "noise"):
                result = subprocess.run(
                    [sys.argv[1], engine, "1027", "1", "2", "1", "zstd", directory,
                     pattern, str(precision)], capture_output=True, text=True)
                assert result.returncode == 0, result.stderr
                report = json.loads(result.stdout)
                assert report["decimal_precision"] == precision
                assert report["rows"] == 1027 and report["file_bytes"] > 0
                assert report["physical_type"] in ("INT32", "INT64", "FIXED_LEN_BYTE_ARRAY")
                if engine in ("plain", "tbb") and len(sys.argv) > 2:
                    expected = ("FIXED_LEN_BYTE_ARRAY" if sys.argv[2] == "wide" else
                                "INT32" if precision == 9 else "INT64")
                    assert report["physical_type"] == expected, report
                assert report["plain_pages"] + report["delta_pages"] > 0
                assert report["wall_s"] > 0 and report["cpu_s"] > 0
                if engine == "arrow-delta":
                    assert report["plain_pages"] == 0
                    assert report["physical_type"] == ("INT32" if precision == 9 else "INT64")
    for precision in ("0", "39"):
        result = subprocess.run([sys.argv[1], "plain", "1", "1", "1", "1", "zstd",
                                 directory, "ramp", precision], capture_output=True, text=True)
        assert result.returncode != 0 and "invalid writer probe arguments" in result.stderr
print("decimal writer probe: independent schema/value/null and encoding checks passed")
