"""Replay a native calibration capture and its shared-runner execution receipt."""
from pathlib import Path
import json
import sys
prefix=Path(sys.argv[1])
from accounting import analyze,replay
record=json.loads(Path(sys.argv[2]).read_text());assert record['returncode']==0;
pointers=json.loads(record['stdout']);result=analyze(prefix,set(pointers['addresses']+pointers['workers'])-{0});by={s['label']:s for s in result['snapshots']};a=pointers['addresses']
assert result['peak_bytes_upper'] < result['metadata']['recorder_storage_bytes'], 'recorder storage entered the measured heap'
for label,index in [('quixote-owned',0),('quixote-held-alias',0),('quixote-first-release',0),('pmr-owned',2),('arrow-owned',3),('arrow-first-release',3),('calloc-owned',4),('aligned-owned',6)]:assert by[label]['watched_lower'][a[index]]==65536,(label,by[label])
for label,index in [('quixote-final-release',0),('pmr-released',2),('arrow-final-release',3),('raw-released',5),('aligned-released',6)]:assert by[label]['watched_lower'][a[index]]==0,(label,by[label])
assert by['realloc-grown']['watched_lower'][a[5]]==131072
import struct,itertools
raw=Path(str(prefix)+".events").read_bytes();end=by['quixote-transient-released']['event']
transient=replay(itertools.islice(struct.iter_unpack('<5Q',raw[24:]),end+1),result['metadata']['labels'],{a[0],a[1]})
assert transient['peak_bytes_lower']>=131072 and transient['peak_bytes_upper']>max(s['live_bytes_upper'] for s in transient['snapshots'])
assert by['quixote-transient-released']['watched_lower'][a[1]]==0
result['transient_subphase']=transient

assert result['peak_bytes_upper']>=4*65536 and result['peak_bytes_upper']>max(s['live_bytes_upper'] for s in result['snapshots'])
assert all(by['after-workers']['watched_lower'][p]==0 for p in pointers['workers'])
assert result['peak_bytes_lower']==result['peak_bytes_upper'] and result['max_ambiguity_width']==0
Path(str(prefix)+"-analysis.json").write_text(json.dumps(result,indent=2)+"\n")
print('Native Quixote/Arrow aliases, PMR, transient/concurrent peaks and realloc account correctly; peak',result['peak_bytes_upper'],'bytes; events',result['event_count'],flush=True)
