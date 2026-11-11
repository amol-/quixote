"""A real mixed writer run must produce complete, caller-aligned task evidence."""
import json
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))
from experiment import execute
from task_trace import replay


with tempfile.TemporaryDirectory(prefix='writer-task-contract-', dir=Path.cwd()) as directory:
    root = Path(directory)
    for engine, nullable in [('plain', 0), ('tbb', 1)]:
        destination = root / engine
        destination.mkdir()
        record = execute([sys.argv[1], engine, '4096', '1', '2', str(nullable),
                          'zstd', directory, '1'], directory,
                         {'QUIXOTE_TASK_TRACE_DIR': str(destination),
                          'QUIXOTE_TASK_TRACE_DETAIL': 'tasks'}, 60)
        assert record['returncode'] == 0 and not record['stderr'], record
        result = json.loads(record['stdout'])
        assert result['iterations'] == 2 and result['short_verified'] == 128
        assert result['short_result_sum'] == 2016
        traces = list(destination.glob('*.csv'))
        assert len(traces) == 1, 'requested task trace was not produced'
        receipt = destination / 'receipt.json'
        receipt.write_text(json.dumps(record))
        report = replay(traces[0], receipt)
        assert len(report['short_queries']) == 128
        phases = {q['index']: q for q in report['query_phases'] if q['short']}
        for index, sample in enumerate(result['short_samples']):
            assert 0 < sample['clock_sync_begin_ns'] <= sample['clock_sync_end_ns'] < phases[index]['events']['query_create']
            assert sample['thread_id'] == phases[index]['query_create_thread_id']
        assert sum(row['short'] is False for row in report['query_phases']) == 2
        assert all(row['cpu_tasks'] >= 1 and row['io_tasks'] == 0
                   for row in report['short_queries'])
        assert report['short_us']['output_export_wait_us']['count'] == 128, (
            'collection handoff lacks runtime-lock acquisition evidence')
        assert report['short_us']['output_export_locked_us']['count'] == 128
        assert all(0 <= row['output_export_wait_us'] + row['output_export_locked_us']
                   <= row['output_handoff_us'] + .001 for row in report['short_queries'])

    disabled = root / 'disabled'
    disabled.mkdir()
    record = execute([sys.argv[1], 'plain', '4096', '1', '2', '0', 'zstd',
                      str(disabled), '1'], str(disabled),
                     {'QUIXOTE_TASK_TRACE_DIR': '', 'QUIXOTE_TASK_TRACE_DETAIL': 'tasks'}, 60)
    assert record['returncode'] == 0 and not record['stderr'], record
    assert json.loads(record['stdout'])['short_result_sum'] == 2016
    assert not list(disabled.iterdir()), 'disabled recording left trace/output files'

    unsupported = root / 'unsupported'
    unsupported.mkdir()
    record = execute([sys.argv[1], 'arrow-batch', '4096', '1', '2', '0', 'zstd',
                      str(unsupported), '1'], str(unsupported),
                     {'QUIXOTE_TASK_TRACE_DIR': str(unsupported)}, 60)
    assert record['returncode'] != 0
    assert 'task recording requires a Quixote backend' in record['stderr']

print('mixed writer task evidence: timed writes and all 128 callers replay exactly')
