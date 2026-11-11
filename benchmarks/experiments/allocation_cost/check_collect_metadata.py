"""Require collection to avoid the schema allocations still needed by streams."""
import json
import subprocess
import sys

result = subprocess.run([sys.argv[1]], check=True, text=True, capture_output=True, timeout=30)
rows = [json.loads(line) for line in result.stdout.splitlines()]
assert len(rows) == 4, rows
for fields in (1, 64):
    selected = {row["mode"]: row for row in rows if row["fields"] == fields}
    assert set(selected) == {"collect", "stream"}, selected
    for row in selected.values():
        assert row["verified"] == len(row["samples"]) == 32, row
    for counter in ("calls", "bytes"):
        collected = [sample[counter] for sample in selected["collect"]["samples"]]
        streamed = [sample[counter] for sample in selected["stream"]["samples"]]
        assert max(collected) < min(streamed), (fields, counter, collected, streamed)
    print(f"{fields} fields: collection uses fewer caller allocations and requested bytes")
