"""Check the installed wheel and the libraries its real runtime loads."""
import ctypes
import ctypes.util
import hashlib
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import pyarrow
import pyarrow.parquet
import quixote as qe
import quixote._native as native

dist, environment, expected_tbb = map(Path, sys.argv[1:])
wheels = list(dist.glob("*.whl"))
assert len(wheels) == 1, wheels
extension = Path(native.__file__).resolve()
assert extension.is_relative_to(environment.resolve()), extension
with ZipFile(wheels[0]) as wheel:
    assert extension.read_bytes() == wheel.read("quixote/" + extension.name)
with qe.Runtime(cpu_executor="tbb"):
    paths = {Path(path).resolve() for path in ctypes.util.dllist()}
    tbb = {path for path in paths if path.name.startswith("libtbb.")}
    assert tbb == {expected_tbb.resolve()}, f"loaded TBB differs: {tbb}"
    arrow = {path for path in paths if path.name.startswith(("libarrow.", "libparquet."))}
    assert len(arrow) == 2 and all(
        path.parent == Path(pyarrow.__file__).resolve().parent for path in arrow), arrow
    library = ctypes.CDLL(str(next(iter(tbb))))
    library.TBB_runtime_version.restype = ctypes.c_char_p
    print(json.dumps({"extension": str(extension), "wheel": str(wheels[0]),
                      "extension_sha256": hashlib.sha256(extension.read_bytes()).hexdigest(),
                      "tbb": sorted(map(str, tbb)), "arrow": sorted(map(str, arrow)),
                      "tbb_version": library.TBB_runtime_version().decode(),
                      "tbb_interface": library.TBB_runtime_interface_version()}))
