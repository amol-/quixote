"""Read/CPU overlap must not double-count concurrent workers or crossing spans."""
import json
from pathlib import Path
import tempfile
from analyze import trace_summary

with tempfile.TemporaryDirectory() as directory:
    path = Path(directory) / 'trace.json'
    events = [dict(name=name, ts=start, dur=end-start, args={'bytes': size})
              for name, start, end, size in [('cpu', 0, 5, 0), ('cpu', 3, 8, 0),
                  ('read', 2, 6, 20), ('read', 10, 12, 10)]]
    path.write_text(json.dumps({'traceEvents': events}))
    result = trace_summary(path)
    assert result['cpu_wall_us'] == 8 and result['cpu_task_us'] == 10
    assert result['read_wall_us'] == 6 and result['read_cpu_overlap_us'] == 4
    assert result['read_overlap_fraction'] == 2/3
    assert result['read_calls'] == 2 and result['read_bytes'] == 30
    path.write_text(json.dumps({'traceEvents': []}))
    assert trace_summary(path)['read_overlap_fraction'] is None
print('trace analysis: overlapping workers and empty traces passed')
