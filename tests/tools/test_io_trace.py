"""Read accounting must distinguish transferred bytes from unique file ranges."""
import json
from pathlib import Path
import subprocess
import sys

import pytest


ANALYZER = Path(__file__).resolve().parents[2] / "scripts/io_trace.py"


def analyze(prefix, *options):
    return subprocess.run(["uv", "run", "--no-project", "--python", sys.executable,
                           "python", str(ANALYZER), str(prefix), *map(str, options)],
                          capture_output=True, text=True, timeout=30)


def test_repeated_and_overlapping_reads_are_not_unique_bytes(tmp_path):
    (tmp_path / "reads.11").write_text(
        'pread64(3, ""..., 4, 0) = 4\n'
        'pread64(3, ""..., 4, 0) = 4\n'
        'pread64(3, ""..., 4, 2) = 2\n')
    (tmp_path / "reads.12").write_text(
        'pread64(5, ""..., 4, 4) = 4\n'
        'pread64(5, ""..., 4, 12) = 4\n'
        'pread64(5, "", 4, 8) = 0\n'
        'pread64(5, 0x1234, 4, 8) = -1 EIO (Input/output error)\n')
    (tmp_path / "reads.13").write_text("")
    result = analyze(tmp_path / "reads")
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert report["calls"] == 7
    assert report["requested_bytes"] == 28
    assert report["returned_bytes"] == 18
    assert report["unique_returned_bytes"] == 12
    assert report["short_reads"] == 2
    assert report["errors"] == {"EIO": 1}
    assert report["request_sizes"] == {"4": 7}
    assert report["threads"]["11"]["returned_bytes"] == 10
    assert report["threads"]["12"]["returned_bytes"] == 8


def test_available_prefix_then_blocking_continuation(tmp_path):
    (tmp_path / "reads.11").write_text(
        'preadv2(3, [{iov_base=""..., iov_len=8}], 1, 4, RWF_NOWAIT) = 3\n'
        'preadv2(3, [{iov_base=0x1234, iov_len=5}], 1, 7, RWF_NOWAIT) = -1 EAGAIN (Resource temporarily unavailable)\n')
    (tmp_path / "reads.12").write_text('pread64(3, ""..., 5, 7) = 5\n')
    result = analyze(tmp_path / "reads")
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert report["calls"] == 3
    assert report["syscalls"] == {"preadv2": 2, "pread64": 1}
    assert report["requested_bytes"] == 18
    assert report["returned_bytes"] == report["unique_returned_bytes"] == 8
    assert report["short_reads"] == 1
    assert report["errors"] == {"EAGAIN": 1}
    assert report["threads"]["11"]["returned_bytes"] == 3
    assert report["threads"]["12"]["returned_bytes"] == 5


@pytest.mark.parametrize("line", [
    'pread64(3, ""..., 4, 0 <unfinished ...>\n',
    'pread64(3, ""..., 4, 0) = 8\n',
    'pread64(3, ""..., 4, -1) = 4\n',
    'read(3, ""..., 4) = 4\n',
    'pread64(3, ""..., 4, 0) = 4',
    'preadv2(3, [{iov_base=""..., iov_len=4}], 1, 0, RWF_NOWAIT) = 8\n',
    'preadv2(3, [{iov_base=""..., iov_len=4}], 2, 0, RWF_NOWAIT) = 4\n',
    'preadv2(3, [...], 1, 0, RWF_NOWAIT) = 4\n',
])
def test_invalid_capture_does_not_report_partial_counts(tmp_path, line):
    (tmp_path / "reads.11").write_text(line)
    result = analyze(tmp_path / "reads")
    assert result.returncode != 0
    assert "invalid read record" in result.stderr
    assert result.stdout == ""


def test_absent_or_empty_trace_is_not_zero_io(tmp_path):
    for empty in (False, True):
        if empty:
            (tmp_path / "reads.11").write_text("")
        result = analyze(tmp_path / "reads")
        assert result.returncode != 0 and "no read calls" in result.stderr


def test_request_export_preserves_offsets_order_and_duplicates(tmp_path):
    (tmp_path / "reads.11").write_text(
        'pread64(3, ""..., 4, 8) = 4\n'
        'pread64(3, ""..., 4, 8) = 4\n')
    (tmp_path / "reads.12").write_text(
        'preadv2(5, [{iov_base=""..., iov_len=3}], 1, 2, RWF_NOWAIT) = 3\n')
    output = tmp_path / "requests.tsv"
    result = analyze(tmp_path / "reads", "--requests", output)
    assert result.returncode == 0, result.stderr
    assert output.read_text() == "8\t4\n8\t4\n2\t3\n"
    assert json.loads(result.stdout)["returned_bytes"] == 11


@pytest.mark.parametrize("line", [
    'pread64(3, ""..., 4, 0) = 2\n',
    'pread64(3, 0x1234, 4, 0) = -1 EIO (Input/output error)\n',
    'pread64(3, ""..., 4, 0) = 4\ninvalid\n',
])
def test_request_export_rejects_incomplete_capture_without_output(tmp_path, line):
    (tmp_path / "reads.11").write_text(line)
    output = tmp_path / "requests.tsv"
    result = analyze(tmp_path / "reads", "--requests", output)
    assert result.returncode != 0 and result.stdout == ""
    assert not output.exists()


def test_request_export_does_not_overwrite_evidence(tmp_path):
    (tmp_path / "reads.11").write_text('pread64(3, ""..., 4, 0) = 4\n')
    output = tmp_path / "requests.tsv"
    output.write_text("previous evidence\n")
    result = analyze(tmp_path / "reads", "--requests", output)
    assert result.returncode != 0 and result.stdout == ""
    assert output.read_text() == "previous evidence\n"
