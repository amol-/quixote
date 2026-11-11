# Installation

The candidate distribution is `quixote-engine`, imported as `quixote`. It is not
published on PyPI yet. Install a supplied candidate wheel in an
isolated environment; `uv pip install quixote` would select an unrelated web
framework. Do not install both distributions in the same environment.

## Python wheel

```sh
uv venv .venv --python 3.14
uv pip install --python .venv/bin/python /path/to/quixote-candidate.whl
uv run --no-project --python .venv/bin/python python -I -c 'import quixote; print(quixote.__version__)'
```

Use the wheel's actual filename in place of the example path. No compiler is
needed. The candidate matrix covers regular CPython 3.11–3.14:

| Platform | Candidate target | Execution qualification |
| --- | --- | --- |
| Linux x86-64 | manylinux 2.28 | Repaired wheels tested in glibc 2.28 |
| Apple Silicon | macOS 14.0+ arm64 | Repaired wheels tested natively on macOS 26.6.2 |

The Apple floor follows required libc++ runtime symbols; execution on macOS 14
itself has not been tested. Windows, Linux ARM, Intel Mac, free-threaded Python
and Python 3.15 are not qualified. These are development candidates, not a final
alpha release. Hosted release CI and final artifact qualification remain pending.

For the Python quickstart, add the optional consumer:

```sh
uv pip install --python .venv/bin/python pyarrow==26.0.0
```

Polars 2.0.0 is also tested as a consumer. Neither library supplies execution
kernels to Quixote.

## C++ SDK

Use a supplied SDK prefix with CMake 3.28+, Ninja and a C++20 toolchain. The
libraries are PIC static archives; build the application with a compatible C++
standard library. There is no stable C++ ABI promise during the experimental phase.
The core needs the platform's C/C++ runtimes and threads, not libarrow or Python.

To build/install an SDK from a source distribution:

```sh
cmake -S . -B build/sdk -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DQUIXOTE_BUILD_PARQUET=ON -DBUILD_TESTING=OFF
cmake --build build/sdk --parallel 4
cmake --install build/sdk --prefix "$PWD/prefix" --component Development
```

Apple source builds default to macOS 14 and reject lower targets. Parquet carries
its private static Zstd/Thrift implementation; no external codec prefix is needed.
Follow the [C++ quickstart](cpp.md) to consume the installed prefix.

## Optional native components

The standard wheel uses the plain CPU pool. Shared oneTBB is a separate native
build choice (`QUIXOTE_BUILD_TBB=ON`), not a required wheel dependency. Request
CMake component `tbb` and link `Quixote::tbb`; Python builds that enable it accept
`Runtime(cpu_executor="tbb")`.

The official Arrow C++ adapter is another separate choice
(`QUIXOTE_BUILD_ARROW_ADAPTER=ON`). Request CMake component `arrow_adapter` and
link `Quixote::arrow`. It requires an official Arrow SDK. Arrow C Data/C Stream
interchange works without this adapter.
