"""Placement reports exclude process totals and preserve ordered transitions."""
import json
from pathlib import Path
import subprocess
import sys

import pytest


ANALYZER = Path(__file__).resolve().parents[2] / "scripts/pidstat_report.py"


def test_worker_summary_counts_return_moves_and_excludes_process_totals(tmp_path):
    rows = [
        [{"TID": "", "cpu": 200, "system": 180, "cpu_nr": 0},
         {"TID": "10", "cpu": 80, "system": 60, "cpu_nr": 0},
         {"TID": "11", "cpu": 70, "system": 60, "cpu_nr": 8}],
        [{"TID": "", "cpu": 200, "system": 180, "cpu_nr": 0},
         {"TID": "10", "cpu": 60, "system": 40, "cpu_nr": 9},
         {"TID": "11", "cpu": 90, "system": 70, "cpu_nr": 8}],
        [{"TID": "10", "cpu": 70, "system": 50, "cpu_nr": 0},
         {"TID": "11", "cpu": 80, "system": 65, "cpu_nr": 8}],
    ]
    native = {"sysstat": {"hosts": [{"statistics": [
        {"task-cpu-load": r} for r in rows]}]}}
    receipt = tmp_path / "pidstat.json"
    receipt.write_text(json.dumps({"returncode": 0, "stdout": json.dumps(native)}))
    topology = tmp_path / "topology.json"
    topology.write_text(json.dumps({"0": "A", "8": "B", "9": "B"}))
    result = subprocess.run(
        ["uv", "run", "--no-project", "--python", sys.executable, "python",
         str(ANALYZER), str(receipt), "--topology", str(topology), "--workers", "2"],
        capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert report["intervals"] == 3
    assert report["threads"] == [
        {"tid": "11", "samples": 3, "mean_cpu_percent": 80,
         "mean_system_percent": 65, "cpus": [8], "l3_groups": ["B"],
         "sampled_last_cpu_changes": 0, "sampled_last_l3_changes": 0},
        {"tid": "10", "samples": 3, "mean_cpu_percent": 70,
         "mean_system_percent": 50, "cpus": [0, 9], "l3_groups": ["A", "B"],
         "sampled_last_cpu_changes": 2, "sampled_last_l3_changes": 2},
    ]


@pytest.mark.parametrize("record,topology,workers,error", [
    ({"returncode": 1, "stdout": ""}, {}, 1, "pidstat command failed"),
    ({"returncode": 0, "stdout": '{"sysstat":{"hosts":[]}}'}, {}, 1,
     "one host is required"),
    ({"returncode": 0, "stdout": json.dumps({"sysstat": {"hosts": [{"statistics": [
        {"task-cpu-load": [{"TID": "9", "cpu": 50, "system": 40, "cpu_nr": 8}]}]}]}})},
     {"0": "A"}, 1, "no L3 topology for CPU 8"),
    ({"returncode": 0, "stdout": "{}"}, {}, 0, "workers must be positive"),
])
def test_incomplete_observations_do_not_become_a_report(tmp_path, record, topology,
                                                       workers, error):
    receipt = tmp_path / "pidstat.json"
    receipt.write_text(json.dumps(record))
    mapping = tmp_path / "topology.json"
    mapping.write_text(json.dumps(topology))
    result = subprocess.run(
        ["uv", "run", "--no-project", "--python", sys.executable, "python",
         str(ANALYZER), str(receipt), "--topology", str(mapping), "--workers", str(workers)],
        capture_output=True, text=True, timeout=30)
    assert result.returncode != 0
    assert error in result.stderr
    assert not result.stdout
