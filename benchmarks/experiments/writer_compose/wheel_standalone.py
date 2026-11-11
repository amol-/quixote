"""Exercise an installed TBB-free wheel with and without optional consumers."""
import ctypes.util
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from zipfile import ZipFile

dist, environment, fixture = map(Path, sys.argv[1:4])
mode = sys.argv[4]
assert mode in ("interop", "bare"), mode
if mode == "bare":
    assert importlib.util.find_spec("pyarrow") is None
    assert importlib.util.find_spec("polars") is None
else:
    import pyarrow
    import pyarrow.parquet

import quixote as qe
import quixote._native as native

wheels = list(dist.glob("*.whl"))
assert len(wheels) == 1, wheels
extension = Path(native.__file__).resolve()
assert extension.is_relative_to(environment.resolve()), extension
with ZipFile(wheels[0]) as wheel:
    assert extension.read_bytes() == wheel.read("quixote/" + extension.name)

with qe.Runtime(cpu_threads=1, io_threads=1, memory_limit="4 MiB") as runtime:
    with qe.Session(runtime, query_memory_limit="2 MiB") as session:
        query = session.scan_parquet(str(fixture)).filter(qe.col("x") < 512)
        assert query.collect(max_contexts=1).num_rows == 2
        assert sum(batch.num_rows for batch in query.stream(max_contexts=1)) == 2
    assert runtime.stats()["working_live_bytes"] == 0
    assert runtime.stats()["active_reserved_bytes"] == 0

try:
    with qe.Runtime(cpu_executor="tbb"):
        pass
except NotImplementedError as error:
    assert "built without" in str(error), error
else:
    raise AssertionError("expected a TBB-free wheel")

libraries = {Path(p).resolve() for p in ctypes.util.dllist()}
assert not any(p.name.startswith("libtbb.") for p in libraries), libraries
if mode == "bare":
    assert not any(p.name.startswith(("libarrow", "libparquet", "libthrift", "libzstd"))
                   for p in libraries), libraries
else:
    arrow = {p for p in libraries if p.name.startswith(("libarrow.", "libparquet."))}
    assert len(arrow) == 2 and all(p.parent == Path(pyarrow.__file__).resolve().parent
                                  for p in arrow), arrow
print(json.dumps({"mode": mode, "extension": str(extension), "wheel": str(wheels[0]),
                  "extension_sha256": hashlib.sha256(extension.read_bytes()).hexdigest(),
                  "libraries": sorted(map(str, libraries)), "standalone": True}))
