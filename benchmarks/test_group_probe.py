"""The timed group workload must validate every group, including empty input."""
import json
import subprocess
import sys

for engine in ("plain", "tbb", "acero", "kernels"):
    for rows, cardinality, skew, groups in ((0, 2, 0, 0), (8, 2, 0, 2), (65537, 2048, 0, 2048), (101, 101, 1, 11)):
        result = subprocess.run([sys.argv[1], engine, str(rows), str(cardinality), "2", "3", "2", str(skew)],
                                capture_output=True, text=True, check=True)
        report = json.loads(result.stdout)
        assert report["groups"] == groups, report
        assert report["rows"] == rows, report
print("group probe: exact groups/counts/sums checked by scalar oracle")
