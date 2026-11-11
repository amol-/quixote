"""Dependency probes must observe a library actually loaded by this process."""
import ctypes
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys


def test_observes_new_library_with_spaces_in_path(tmp_path):
    root = Path(__file__).resolve().parents[2]
    loaded = runpy.run_path(str(root / "scripts/loaded_libraries.py"))["loaded_libraries"]
    source = tmp_path / "probe.c"
    source.write_text("int quixote_probe(void) { return 7; }\n")
    library = tmp_path / ("new library.dylib" if sys.platform == "darwin" else "new library.so")
    assert str(library) not in loaded()
    cache = shutil.which("ccache") or str(root / "prefix/ccache/ccache")
    command = [str(cache), "cc", "-dynamiclib" if sys.platform == "darwin" else "-shared",
               "-fPIC", str(source), "-o", str(library)]
    if sys.platform == "linux":
        command += ["-B" + str(root / "prefix/mold/bin"), "-fuse-ld=mold"]
    subprocess.run(command, check=True, env=os.environ | {"CCACHE_MAXSIZE": "8GiB"})
    owner = ctypes.CDLL(str(library))
    assert owner.quixote_probe() == 7
    assert str(library) in loaded()
