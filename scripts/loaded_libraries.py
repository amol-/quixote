"""Observe loaded image paths for Linux/macOS artifact qualification."""
import ctypes
import os
from pathlib import Path
import sys


def loaded_libraries():
    if sys.platform == "linux":
        paths = set()
        for line in Path("/proc/self/maps").read_text().splitlines():
            fields = line.split(maxsplit=5)
            if len(fields) == 6 and fields[5].startswith("/"):
                paths.add(fields[5].removesuffix(" (deleted)"))
        return sorted(paths)
    if sys.platform == "darwin":
        library = ctypes.CDLL(None)
        count = library._dyld_image_count
        count.argtypes = []
        count.restype = ctypes.c_uint32
        name = library._dyld_get_image_name
        name.argtypes = [ctypes.c_uint32]
        name.restype = ctypes.c_char_p
        return sorted({os.fsdecode(path) for index in range(count()) if (path := name(index))})
    raise RuntimeError("loaded-library qualification requires Linux or macOS")
