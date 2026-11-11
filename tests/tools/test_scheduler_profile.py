"""Exercise the actual Linux profiling recipe's result validator."""
import json
from pathlib import Path
from string import Template
import subprocess
import sys
import tomllib

import pytest


@pytest.mark.skipif(sys.platform != "linux", reason="Linux profiling recipe")
@pytest.mark.parametrize("case,empty", [
    ("matched-plain", False), ("parent-plain", False),
    ("parent-tbb", False), ("matched-tbb", False), ("parent-plain", True),
])
def test_profile_validator_checks_every_receipt(tmp_path, case, empty):
    recipe = Path(__file__).resolve().parents[2] / "benchmarks/experiments/scheduler_cost/profile-linux.toml"
    steps = tomllib.loads(recipe.read_text())["check"]
    validator = next(step for step in steps if step["name"] == "query-results")
    command = [Template(arg).substitute(output=str(tmp_path)) for arg in validator["argv"]]
    result = dict(result_rows=1, result_sum=1609564160, completed_queries=512,
                  validated_clients=4, short_verified=128,
                  short_submitted_during_long=128, short_result_sum=1571840,
                  working_bytes=0, held_bytes=13860, cpu_threads=5,
                  io_threads=3, contexts=8)
    for name in ("matched-plain", "parent-plain", "parent-tbb", "matched-tbb"):
        (tmp_path / f"{name}.json").write_text(json.dumps(
            dict(returncode=0, stdout=json.dumps(result))))
    good = subprocess.run(command, capture_output=True, text=True, timeout=10)
    assert good.returncode == 0, good.stderr

    result["working_bytes"] = 1
    (tmp_path / f"{case}.json").write_text("" if empty else json.dumps(
        dict(returncode=0, stdout=json.dumps(result))))
    bad = subprocess.run(command, capture_output=True, text=True, timeout=10)
    assert bad.returncode != 0
