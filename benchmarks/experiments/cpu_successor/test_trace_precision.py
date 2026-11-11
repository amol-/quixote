"""Real nested spans must remain contained after diagnostic serialization."""
from decimal import Decimal
import json
import os
import subprocess


def test_nested_spans_survive_serialization(tmp_path):
    output = tmp_path / "trace.json"
    subprocess.run([os.environ["QUIXOTE_TRACE_PRECISION_FIXTURE"], str(output)], check=True)
    events = json.loads(output.read_text(), parse_float=Decimal)["traceEvents"]
    assert len(events) == 257
    for read, parent in zip(events[1::2], events[2::2], strict=True):
        assert (read["name"], parent["name"]) == ("read", "io")
        assert parent["ts"] <= read["ts"]
        assert read["ts"] + read["dur"] <= parent["ts"] + parent["dur"]
        assert (parent["ts"], read["ts"]) == (1000004, 1000016)
