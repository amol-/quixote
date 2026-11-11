"""Check the prepared 64-row query through the maintained benchmark CLI."""
import json
import math
import subprocess
import sys


for engine in ("plain", "tbb", "acero"):
    for nullable in (0, 1):
        result = subprocess.run(
            [sys.argv[1], "short", engine, "130", "1", str(nullable)],
            capture_output=True, text=True, timeout=30,
        )
        assert result.returncode == 0, (engine, nullable, result.stderr)
        report = json.loads(result.stdout)
        assert report["mode"] == "prepared-short" and report["engine"] == engine
        assert report["rows"] == 64 and report["workers"] == 1
        assert report["iterations"] == report["verified"] == 130
        assert report["nullable"] == nullable and report["retention_window"] == 128
        assert report["result_sum"] == 2016
        for field in ("wall_s", "cpu_s", "outer_wall_s", "outer_cpu_s"):
            assert math.isfinite(report[field]) and report[field] > 0, report
        assert report["outer_wall_s"] >= report["wall_s"]
        assert report["outer_cpu_s"] >= report["cpu_s"]
        if engine != "acero":
            assert report["working_bytes"] == report["reserved_bytes"] == report["held_bytes"] == 0

for arguments in (
    ["short", "plain", "0", "1", "0"],
    ["short", "plain", "130", "0", "0"],
    ["short", "plain", "130", "1", "2"],
    ["short", "plain", "-1", "1", "0"],
    ["short", "plain", "130x", "1", "0"],
    ["short", "unknown", "130", "1", "0"],
):
    result = subprocess.run([sys.argv[1], *arguments], capture_output=True, text=True, timeout=30)
    assert result.returncode != 0 and result.stderr and not result.stdout, arguments

print("prepared short probe: 130 sums per engine/nullability, retention and cleanup verified")
