"""Exercise real oneTBB TLS cleanup and an unrelated pthread destructor."""
import csv
import json
import os
from pathlib import Path
import subprocess
import sys

library, helper, output = map(Path, sys.argv[1:])
for name, enabled in (("disabled", False), ("enabled", True)):
    path = output / (name + ".csv")
    environment = os.environ | {"LD_PRELOAD": str(library)}
    environment.pop("QUIXOTE_TLS_TRACE", None)
    if enabled:
        environment["QUIXOTE_TLS_TRACE"] = str(path)
    run = subprocess.run([str(helper)], env=environment, capture_output=True,
                         text=True, check=True, timeout=30)
    result = json.loads(run.stdout)
    assert result["tasks"] == result["foreign_destructors"] == 1
    assert result["return_forwarded"]
    if not enabled:
        assert not path.exists()
        continue
    with path.open() as source:
        rows = list(csv.DictReader(source))
    caller = [row for row in rows if int(row["tid"]) == result["tid"]]
    assert len(caller) == 1, "external caller TLS callback missing or duplicated"
    row = caller[0]
    assert int(row["end_ns"]) > int(row["begin_ns"]) > 0
    assert int(row["cpu_ns"]) > 0 and int(row["dtor_offset"], 16) > 0
    print(json.dumps({"result": result, "caller_tls": row}))
