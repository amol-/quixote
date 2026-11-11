"""Join native sleep intervals to caller deadlines, resolving exported XML IDs."""
import json
from pathlib import Path
import subprocess
import sys
import pytest


SCRIPT = Path(__file__).resolve().parents[2] / "scripts/caller_trace.py"


def test_native_waits_are_clipped_and_owned_by_the_right_caller(tmp_path):
    (tmp_path / "toc.xml").write_text('<trace-toc><run><info><target><process pid="42" return-exit-status="0"/></target></info></run></trace-toc>')
    (tmp_path / "probe.json").write_text(json.dumps({"short_verified": 1, "short_samples": [{
        "thread_id": 7, "scheduled_us": 1000, "sleep_begin_s": .0001,
        "submitted_s": .0101, "completed_s": .0102}]}))
    (tmp_path / "syscalls.xml").write_text('''<trace-query-result><node><schema name="syscall">
      <col><mnemonic>start</mnemonic></col><col><mnemonic>thread</mnemonic></col>
      <col><mnemonic>call</mnemonic></col><col><mnemonic>duration</mnemonic></col>
      <col><mnemonic>process</mnemonic></col></schema>
      <row><start-time>100000</start-time><thread id="t"><tid>7</tid></thread>
      <syscall id="c">BSC_semwait_signal</syscall><duration>10000000</duration>
      <process id="p"><pid>42</pid></process></row>
      <row><start-time>0</start-time><thread><tid>7</tid></thread><syscall ref="c"/>
      <duration>999999999</duration><process><pid>43</pid></process></row>
      </node></trace-query-result>''')
    (tmp_path / "states.xml").write_text('''<trace-query-result><node><schema name="thread-state">
      <col><mnemonic>start</mnemonic></col><col><mnemonic>thread</mnemonic></col>
      <col><mnemonic>state</mnemonic></col><col><mnemonic>duration</mnemonic></col>
      <col><mnemonic>process</mnemonic></col></schema>
      <row><start-time>0</start-time><thread id="t"><tid>7</tid></thread>
      <thread-state>Blocked</thread-state><duration>10050000</duration><process id="p"><pid>42</pid></process></row>
      <row><start-time>10050000</start-time><thread ref="t"/><thread-state>Runnable</thread-state>
      <duration>40000</duration><process ref="p"/></row>
      <row><start-time>10090000</start-time><thread ref="t"/><thread-state>Running</thread-state>
      <duration>110000</duration><process ref="p"/></row>
      <row><start-time>0</start-time><thread><tid>8</tid></thread><thread-state>Runnable</thread-state>
      <duration>999999999</duration><process ref="p"/></row>
      </node></trace-query-result>''')
    command = ["uv", "run", "--no-project", "--python", sys.executable, "python", str(SCRIPT), str(tmp_path)]
    result = subprocess.run(command, capture_output=True, text=True, timeout=20)
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    caller = report["callers"][0]
    assert caller["thread_id"] == 7 and caller["sleep_calls"] == 1
    assert caller["state_us"] == {"Blocked": 9950, "Runnable": 40, "Running": 10}
    assert caller["blocked_past_requested_us"] == 9050
    assert caller["arrival_lag_us"] == 9100
    assert report["summary"] == {"callers": 1, "arrival_lag_p99_us": 9100,
        "blocked_past_requested_p99_us": 9050, "runnable_or_preempted_p99_us": 40,
        "max_abs_unaccounted_us": 0}
    # A missing XML reference must fail instead of losing waiting time silently.
    path = tmp_path / "states.xml"
    path.write_text(path.read_text().replace('ref="t"', 'ref="missing"'))
    bad = subprocess.run(command, capture_output=True, text=True, timeout=20)
    assert bad.returncode != 0 and "reference" in bad.stderr


@pytest.fixture
def query_capture(tmp_path):
    (tmp_path / "toc.xml").write_text('<trace-toc><run><info><target><process pid="42" return-exit-status="0"/></target></info></run></trace-toc>')
    (tmp_path / "probe.json").write_text(json.dumps({"short_verified": 2, "short_samples": [
        {"thread_id": 7, "clock_sync_begin_ns": 1000000, "clock_sync_end_ns": 1000100,
         "submitted_s": .01, "completed_s": .01008},
        {"thread_id": 8, "clock_sync_begin_ns": 2000000, "clock_sync_end_ns": 2000100,
         "submitted_s": .02, "completed_s": .02006}]}))
    (tmp_path / "syscalls.xml").write_text('''<trace-query-result><node><schema name="syscall">
      <col><mnemonic>start</mnemonic></col><col><mnemonic>thread</mnemonic></col>
      <col><mnemonic>call</mnemonic></col><col><mnemonic>duration</mnemonic></col>
      <col><mnemonic>process</mnemonic></col></schema>
      <row><start-time>100000</start-time><thread id="t"><tid>7</tid></thread>
      <syscall id="c">BSC_getrusage</syscall><duration>60</duration>
      <process id="p"><pid>42</pid></process></row>
      <row><start-time>1100000</start-time><thread><tid>8</tid></thread>
      <syscall ref="c"/><duration>80</duration><process ref="p"/></row>
      <row><start-time>120000</start-time><thread ref="t"/>
      <syscall>BSC_psynch_mutexwait</syscall><duration>30000</duration><process ref="p"/></row>
      <row><start-time>0</start-time><thread ref="t"/><syscall ref="c"/>
      <duration>999999999</duration><process><pid>43</pid></process></row>
      </node></trace-query-result>''')
    (tmp_path / "states.xml").write_text('''<trace-query-result><node><schema name="thread-state">
      <col><mnemonic>start</mnemonic></col><col><mnemonic>thread</mnemonic></col>
      <col><mnemonic>state</mnemonic></col><col><mnemonic>duration</mnemonic></col>
      <col><mnemonic>process</mnemonic></col></schema>
      <row><start-time>100000</start-time><thread id="t"><tid>7</tid></thread>
      <thread-state>Blocked</thread-state><duration>50000</duration><process id="p"><pid>42</pid></process></row>
      <row><start-time>150000</start-time><thread ref="t"/><thread-state>Runnable</thread-state>
      <duration>10000</duration><process ref="p"/></row>
      <row><start-time>160000</start-time><thread ref="t"/><thread-state>Running</thread-state>
      <duration>20000</duration><process ref="p"/></row>
      <row><start-time>1100000</start-time><thread><tid>8</tid></thread><thread-state>Running</thread-state>
      <duration>80000</duration><process ref="p"/></row>
      <row><start-time>0</start-time><thread ref="t"/><thread-state>Blocked</thread-state>
      <duration>999999999</duration><process><pid>43</pid></process></row>
      </node></trace-query-result>''')
    (tmp_path / "queries.json").write_text(json.dumps({"metadata": {"pid": 42},
        "short_queries": [
            {"index": 0, "query_id": 1, "caller_thread_id": 7, "query_done_thread_id": 7, "actual_latency_us": 80},
            {"index": 1, "query_id": 2, "caller_thread_id": 8, "query_done_thread_id": 9, "actual_latency_us": 60}],
        "query_phases": [
            {"query_id": 1, "events": {"query_create": 1010010, "query_done": 1019010,
                "wait_begin": 1020010, "wait_ready": 1070010, "wait_return": 1075010}},
            {"query_id": 2, "events": {"query_create": 2010010, "query_done": 2060010,
                "wait_begin": 2020010, "wait_ready": 2070010, "wait_return": 2075010}}]}))
    return tmp_path


def test_query_phases_use_calibrated_native_states(query_capture):
    result = subprocess.run(["uv", "run", "--no-project", "--python", sys.executable,
        "python", str(SCRIPT), str(query_capture), "--queries", str(query_capture / "queries.json")],
        capture_output=True, text=True, timeout=20)
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert report["clock"] == {"offset_lower_ns": 900000, "offset_upper_ns": 900020,
        "offset_ns": 900010, "anchor_count": 2, "classification_error_bound_us": .04}
    wait = report["callers"][0]["phases"]["wait"]
    assert wait["duration_us"] == 50 and wait["unaccounted_us"] == 0
    assert wait["state_us"] == {"Blocked": 30, "Runnable": 10, "Running": 10}
    assert report["callers"][1]["phases"]["wait"]["state_us"] == {"Running": 50}
    assert [c["done_on_caller"] for c in report["callers"]] == [True, False]
    assert report["actual_p99_index"] == 0


def test_query_phase_reports_the_native_wait_call(query_capture):
    result = subprocess.run(["uv", "run", "--no-project", "--python", sys.executable,
        "python", str(SCRIPT), str(query_capture), "--queries", str(query_capture / "queries.json")],
        capture_output=True, text=True, timeout=20)
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert report["callers"][0]["phases"]["wait"]["syscall_us"] == {"BSC_psynch_mutexwait": 30}
    assert report["callers"][1]["phases"]["wait"]["syscall_us"] == {}


@pytest.mark.parametrize("file,before,after,diagnostic", [
    ("queries.json", '"pid": 42', '"pid": 43', "process"),
    ("probe.json", '2000000', '2002000', "clock"),
    ("probe.json", '"clock_sync_begin_ns": 2000000, "clock_sync_end_ns": 2000100',
     '"clock_sync_begin_ns": 2002000, "clock_sync_end_ns": 2002100', "inconsistent"),
    ("syscalls.xml", 'BSC_getrusage', 'BSC_semwait_signal', "anchor"),
    ("states.xml", '<duration>50000</duration>', '<duration>60000</duration>', "overlap"),
])
def test_query_state_join_rejects_false_attribution(query_capture, file, before, after, diagnostic):
    path = query_capture / file
    path.write_text(path.read_text().replace(before, after))
    result = subprocess.run(["uv", "run", "--no-project", "--python", sys.executable,
        "python", str(SCRIPT), str(query_capture), "--queries", str(query_capture / "queries.json")],
        capture_output=True, text=True, timeout=20)
    assert result.returncode != 0 and diagnostic in result.stderr, result.stderr


def test_query_state_gaps_remain_unaccounted(query_capture):
    path = query_capture / "states.xml"
    path.write_text(path.read_text().replace('<duration>50000</duration>', '<duration>45000</duration>'))
    result = subprocess.run(["uv", "run", "--no-project", "--python", sys.executable,
        "python", str(SCRIPT), str(query_capture), "--queries", str(query_capture / "queries.json")],
        capture_output=True, text=True, timeout=20)
    assert result.returncode == 0, result.stderr
    wait = json.loads(result.stdout)["callers"][0]["phases"]["wait"]
    assert wait["state_us"] == {"Blocked": 25, "Runnable": 10, "Running": 10}
    assert wait["unaccounted_us"] == 5
