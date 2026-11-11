# Private nanoarrow C bundle

Apache Arrow nanoarrow 0.9.0, Apache-2.0. LICENSE.txt and NOTICE.txt are preserved.
The verified release archive hash and generated-file hashes are recorded in
`../provenance.json`.

From the extracted release source, generate with:

```sh
python3 ci/scripts/bundle.py --output-dir <repository>/third_party/nanoarrow --symbol-namespace quixote_na_
```

No `--with-*` extensions are enabled. Keep nanoarrow.c and nanoarrow.h; omit the
unused generated nanoarrow.hpp. Generated code is otherwise unchanged. Public
C Data/C Stream declarations are copied into `include/quixote/c_abi.h` with their
canonical guards. No nanoarrow implementation header is installed publicly.

CMake builds the bundle as a PIC object library, includes it in the interchange
archive, and defines `NANOARROW_DLL=` for the private C and C++ targets. This lets
hidden default visibility apply instead of nanoarrow's default export annotation.
The `quixote_na_` prefix separates bundled symbols from a host's nanoarrow.
