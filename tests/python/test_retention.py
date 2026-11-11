from pathlib import Path
import subprocess
import sys
import pytest


@pytest.mark.parametrize("consumer", ["list", "pyarrow", "polars"])
def test_retained_output_exceeds_both_limits(consumer):
    child = subprocess.run([sys.executable, str(Path(__file__).with_name("retention_child.py")), consumer],
                           text=True, capture_output=True, timeout=20)
    assert child.returncode == 0, child.stdout + child.stderr
    assert child.stdout.strip() == "RETAINED_VALUES_AND_ACCOUNTING_OK"
    assert "leaked" not in child.stderr
