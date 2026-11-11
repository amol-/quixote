"""Observe real page-source read advice without changing query results."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import pyarrow as pa
import pyarrow.parquet as pq

probe = sys.argv[1]
with tempfile.TemporaryDirectory(prefix="read-advice-") as directory:
    root = Path(directory)
    fixture = root / "two-groups.parquet"
    table = pa.Table.from_arrays(
        [pa.array([1, 600, 3, 5, 512, 7]), pa.array([10, 30, 40, 50, 10, 70])],
        schema=pa.schema([pa.field("x", pa.int64(), nullable=False),
                          pa.field("y", pa.int64(), nullable=False)]))
    pq.write_table(table, fixture, row_group_size=3, compression="NONE",
                   use_dictionary=False, data_page_version="1.0")
    base = [probe, f"--path={fixture}", "--collect-only=true", "--iterations=1",
            "--clients=1", "--cpu=1", "--io=1", "--contexts=1"]
    for source in ["stock", "page"]:
        for mode in ["default", "on", "off"]:
            for cold in [False, True]:
                destination = root / "unwarmed.parquet"
                args = [*base, f"--source={source}", f"--read-advice={mode}"]
                if cold:
                    args.append(f"--cold-copy={destination}")
                run = subprocess.run(args, capture_output=True, text=True, timeout=30)
                assert run.returncode == 0, run.stderr
                result = json.loads(run.stdout)
                assert result["result_sum"] == 186 and result["rows"] == 6, result
                assert result["result_rows"] == 1 and result["result_nulls"] == 0, result
                assert result["source_drained"] == 1 and result["arrow_pool_bytes"] == 0, result
                assert result["read_advice_mode"] == mode, result
                expected = 2 if source == "page" and mode != "default" else 0
                assert result["read_advice_calls"] == expected, result
                assert result["read_advice_ranges"] == expected, result
                assert result["read_advice_forwarded"] == (expected if mode == "on" else 0), result
                assert result["read_advice_errors"] == 0, result
                assert (result["read_advice_bytes"] > 0) == bool(expected), result
                assert result["input_cache"] == ("fresh-uncached-copy" if cold else "warm"), result
                assert not destination.exists(), destination
    for extra in [["--read-advice=maybe"],
                  ["--read-advice=off", "--collect-only=false"]]:
        run = subprocess.run([*base, *extra], capture_output=True, text=True, timeout=30)
        assert run.returncode == 1 and not run.stdout, run
        assert "read-advice" in run.stderr, run.stderr

print("stock/page read advice, literal results, cold cleanup and invalid modes passed")
