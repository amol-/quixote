"""Qualify the cache policy through real reads and process I/O accounting."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    binary = Path(sys.argv[1]).resolve()
    root = Path(sys.argv[2]).resolve()
    with tempfile.TemporaryDirectory(prefix="io-cache-", dir=root) as directory:
        fixture = Path(directory) / "data.bin"
        result = subprocess.run([binary, "--fixture", fixture], capture_output=True, text=True,
                                timeout=30)
        print(result.stdout, end="", flush=True)
        assert result.returncode == 0, result.stderr
        data = json.loads(result.stdout)
        assert data["bytes"] == 65536 and data["same_bytes"]
        assert data["checksum"] == "2216012086724862757", "unexpected fixture bytes"
        assert data["buffer_page_offset"] == 0
        assert len(data["unwarmed"]) == 2
        assert all(read["storage_read_bytes"] > 0 for read in data["unwarmed"]), (
            "unwarmed reads did not reach storage", data["unwarmed"])
        assert data["warm"]["storage_read_bytes"] == 0, data["warm"]
        assert len(data["after_warm"]) == 2
        assert not fixture.exists(), "calibration left its fixture behind"
        existing = fixture.with_name("existing.bin")
        existing.write_bytes(b"preserve existing data")
        for path, message in [
                (Path(directory) / "missing" / "data.bin", "open"),
                (existing, "open"),
                (Path(directory), "open")]:
            result = subprocess.run([binary, "--fixture", path], capture_output=True, text=True,
                                    timeout=30)
            assert result.returncode != 0 and not result.stdout, result
            assert "io_cache_probe:" in result.stderr, result.stderr
            assert message in result.stderr, result.stderr
        assert existing.read_bytes() == b"preserve existing data"
    print("io cache: bytes, storage reads and invalid inputs passed")


if __name__ == "__main__":
    main()
