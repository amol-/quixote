import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys

import pytest


@pytest.fixture
def recording(tmp_path):
    labels = ['begin', 'queries-complete', 'validated-held', 'released-results']
    mark = 1 << 63
    events = [(mark, 0, 0, 0, 0), (10, 1, 64, 0, 100),
              (mark, 1, 0, 0, 0), (10, 1, 4096, 0, 200),
              (12, 1, 200, 0, 0), (mark, 2, 0, 0, 0),
              (12, 1, 100, 0, 0), (mark, 3, 0, 0, 0)]
    (tmp_path / 'one.events').write_bytes(
        struct.pack('<8sQQ', b'QHEAP001', len(events), 0) +
        b''.join(struct.pack('<5Q', *event) for event in events))
    (tmp_path / 'one.meta.json').write_text(json.dumps({'labels': labels}))
    (tmp_path / 'one.json').write_text(json.dumps({
        'returncode': 0, 'stderr': '',
        'stdout': json.dumps({'result_sum': 47, 'cpu_s': .1, 'long_elapsed_s': .1})}))
    (tmp_path / 'recipe.json').write_text(json.dumps({'heap': {'captures': [{
        'name': 'one', 'prefix': str(tmp_path / 'one'), 'variant': 'plain',
        'expect': {'result_sum': 47}}]}}))
    return tmp_path


def run_report(directory, *args):
    return subprocess.run([
        'uv', 'run', '--no-project', '--python', sys.executable, 'python',
        str(Path(__file__).with_name('report.py')), str(directory), *args],
        capture_output=True, text=True, timeout=20)


def test_report_observes_held_release_and_excludes_validation(recording):
    result = run_report(recording)
    assert result.returncode == 0, result.stderr
    row = json.loads(result.stdout)['captures'][0]
    assert row['peak_lower'] == row['peak_upper'] == 64
    assert row['held_lower'] == row['held_upper'] == 64
    assert row['released_lower'] == row['released_upper'] == 0


def test_report_rejects_wrong_query_result(recording):
    path = recording / 'one.json'
    receipt = json.loads(path.read_text())
    receipt['stdout'] = json.dumps({'result_sum': 48, 'cpu_s': .1, 'long_elapsed_s': .1})
    path.write_text(json.dumps(receipt))
    result = run_report(recording)
    assert result.returncode != 0
    assert 'result_sum' in result.stderr


def test_report_requires_release_boundary(recording):
    path = recording / 'one.meta.json'
    metadata = json.loads(path.read_text())
    metadata['labels'][-1] = 'other-boundary'
    path.write_text(json.dumps(metadata))
    result = run_report(recording)
    assert result.returncode != 0
    assert 'released-results' in result.stderr


def test_report_pairs_conservative_memory_bounds(recording):
    for suffix in ['.events', '.meta.json', '.json']:
        shutil.copyfile(recording / ('one' + suffix), recording / ('page' + suffix))
    path = recording / 'page.events'
    data = bytearray(path.read_bytes())
    struct.pack_into('<Q', data, 24 + 40 + 16, 256)
    path.write_bytes(data)
    path = recording / 'recipe.json'
    plan = json.loads(path.read_text())
    candidate = plan['heap']['captures'][0]
    candidate.update(series=0, block=0)
    control = candidate | {'name': 'page', 'prefix': str(recording / 'page'), 'variant': 'page'}
    plan['heap'].update(captures=[candidate, control], candidates=['plain'], controls=['page'])
    path.write_text(json.dumps(plan))
    result = run_report(recording)
    assert result.returncode == 0, result.stderr
    comparison = json.loads(result.stdout)['comparisons'][0]
    assert comparison['median_reduction'] == 4
    assert comparison['pairs_at_least_2x'] == comparison['pairs'] == 1


def test_report_accepts_separate_corrected_plan_without_overwriting_original(recording):
    path = recording / 'recipe.json'
    corrected = recording / 'corrected-plan.json'
    shutil.copyfile(path, corrected)
    wrong = json.loads(path.read_text())
    wrong['heap']['captures'][0]['expect']['result_sum'] = 48
    path.write_text(json.dumps(wrong))
    result = run_report(recording, '--plan', str(corrected))
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)['captures'][0]['peak_upper'] == 64
    assert json.loads(path.read_text())['heap']['captures'][0]['expect']['result_sum'] == 48


def test_report_replays_relocated_capture(recording):
    moved = recording.parent / (recording.name + '-moved')
    shutil.copytree(recording, moved)
    (recording / 'one.events').unlink()
    result = run_report(moved)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)['captures'][0]['peak_upper'] == 64


def test_report_selects_one_capture_before_the_next_is_recorded(recording):
    path = recording / 'recipe.json'
    plan = json.loads(path.read_text())
    candidate = plan['heap']['captures'][0]
    candidate.update(series=0, block=0)
    plan['heap'].update(captures=[candidate, candidate | {'name': 'page', 'variant': 'page'}],
                        candidates=['plain'], controls=['page'])
    path.write_text(json.dumps(plan))
    result = run_report(recording, '--capture', 'one')
    assert result.returncode == 0, result.stderr
    measured = json.loads(result.stdout)
    assert [row['name'] for row in measured['captures']] == ['one']
    assert measured['captures'][0]['peak_upper'] == 64
    assert measured['comparisons'] == []


def test_report_replays_archived_data_after_raw_capture_is_removed(recording):
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))
    from experiment import freeze
    archives = recording / 'archives'
    archives.mkdir()
    files = ['one.json', 'one.events', 'one.meta.json']
    freeze(recording, files, archives / 'one.tar.zst')
    for name in files:
        (recording / name).unlink()
    result = run_report(recording, '--archives', str(archives))
    assert result.returncode == 0, result.stderr
    row = json.loads(result.stdout)['captures'][0]
    assert row['peak_lower'] == row['peak_upper'] == 64
    assert row['held_upper'] == 64 and row['released_upper'] == 0


def test_report_checks_the_declared_short_arrival_schedule(recording):
    path = recording / 'recipe.json'
    plan = json.loads(path.read_text())
    plan['heap']['captures'][0]['shorts'] = {
        'count': 2, 'start_us': 10, 'period_us': 20, 'all_overlap': True}
    path.write_text(json.dumps(plan))
    path = recording / 'one.json'
    receipt = json.loads(path.read_text())
    values = json.loads(receipt['stdout'])
    values['short_samples'] = [
        {'scheduled_us': 10, 'submitted_s': .00001, 'completed_s': .00002, 'during_long': True},
        {'scheduled_us': 999, 'submitted_s': .001, 'completed_s': .002, 'during_long': True}]
    receipt['stdout'] = json.dumps(values)
    path.write_text(json.dumps(receipt))
    result = run_report(recording)
    assert result.returncode != 0
    assert 'short arrival schedule differs' in result.stderr
