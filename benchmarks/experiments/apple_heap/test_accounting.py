import pytest
from accounting import replay, AccountingError
MARK=1<<63

def test_transient_peak_and_alias_release():
 events=[(MARK,0,0,0,0),(10,1,65536,0,100),(MARK,1,0,0,0),(10,1,65536,0,200),(12,1,200,0,0),(MARK,2,0,0,0),(MARK,3,0,0,0),(12,1,100,0,0),(MARK,4,0,0,0)]
 r=replay(events,['begin','owned','transient-released','first-owner-released','final-owner-released'],{100})
 assert r['peak_bytes_lower']==r['peak_bytes_upper']==131072
 assert [v['live_bytes_lower'] for v in r['snapshots']]==[0,65536,65536,65536,0]
 assert [v['watched_lower'][100] for v in r['snapshots']]==[0,65536,65536,65536,0]

def test_realloc_success_failure_and_preexisting_frees():
 r=replay([(12,1,999,0,0),(10,1,64,0,100),(14,1,100,128,100),(14,1,100,256,0),(MARK,0,0,0,0),(14,1,100,32,200),(12,1,200,0,0),(MARK,1,0,0,0)],['failed-resize','released'])
 assert r['peak_bytes_lower']==r['peak_bytes_upper']==128
 assert [v['live_bytes_lower'] for v in r['snapshots']]==[128,0]
 assert r['untracked_frees']==1
 assert r['failed_allocations']==1

@pytest.mark.parametrize('events',[
 [(16,0,64,0,100)],
 [(MARK,9,0,0,0)],
])
def test_ambiguous_or_unknown_events_fail(events):
 with pytest.raises(AccountingError):replay(events,['begin'])

def test_query_peak_excludes_later_validation():
 r=replay([(10,1,64,0,100),(MARK,0,0,0,0),(10,1,4096,0,200),(12,1,200,0,0),(MARK,1,0,0,0)],['queries-complete','validated-held'])
 assert r['peak_bytes_lower']==r['peak_bytes_upper']==64
 assert r['all_phase_peak_lower']==r['all_phase_peak_upper']==4160
 assert [v['live_bytes_lower'] for v in r['snapshots']]==[64,64]

@pytest.mark.parametrize('payload',[b'',b'QHEAP001'+(1).to_bytes(8,'little')+(1).to_bytes(8,'little')+bytes(40),b'QHEAP001'+(2).to_bytes(8,'little')+bytes(8)+bytes(40)])
def test_incomplete_captures_fail(tmp_path,payload):
 import json
 from accounting import analyze
 prefix=tmp_path/'capture'
 prefix.with_suffix('.meta.json').write_text(json.dumps({'labels':[]}))
 prefix.with_suffix('.events').write_bytes(payload)
 with pytest.raises(AccountingError):analyze(prefix)

def test_reused_address_before_older_realloc_reports_bounds():
 r=replay([(10,1,12,0,100),(10,1,4,0,100),(14,1,100,236,200),(MARK,0,0,0,0),(12,1,100,0,0),(12,1,200,0,0),(MARK,1,0,0,0)],['overlap','released'],{100})
 assert (r['peak_bytes_lower'],r['peak_bytes_upper'])==(240,248)
 assert r['snapshots'][0]['watched_lower'][100]==4
 assert r['snapshots'][0]['watched_upper'][100]==12
 assert r['snapshots'][1]['live_bytes_lower']==r['snapshots'][1]['live_bytes_upper']==0
 assert r['ambiguous_allocations']==1

def test_several_reused_generations_remain_bounded_until_all_release():
 r=replay([(10,1,100,0,100),(10,1,10,0,100),(10,1,1,0,100),(14,1,100,1000,200),(14,1,100,2000,300),(12,1,100,0,0),(12,1,200,0,0),(12,1,300,0,0)],[])
 assert (r['peak_bytes_lower'],r['peak_bytes_upper'])==(3001,3100)
 assert r['live_bytes_lower']==r['live_bytes_upper']==0

@pytest.mark.parametrize('events',[
 [(10,1,12,0,100),(10,1,4,0,100),(14,1,100,236,200),(12,1,100,0,0),(12,1,200,0,0)],
 [(10,1,100,0,100),(10,1,10,0,100),(10,1,1,0,100),(14,1,100,1000,200),(14,1,100,2000,300),(12,1,100,0,0)],
 [(10,1,1,0,100),(10,1,2,0,100),(10,1,20,0,200),(14,1,100,3,100),(12,1,100,0,0),(14,1,200,1,100)],
])
def test_bounds_cover_exhaustive_generation_assignments(events):
 # Enumerate every address-generation choice, independently of the size-pool bounds.
 worlds=[({},0)]
 for end,(kind,zone,old,size,result) in enumerate(events):
  following=[]
  for owned,peak in worlds:
   choices=list(owned.get(old,())) if kind&4 else [None]
   if not choices:choices=[None]
   for token in choices:
    next_owned={p:set(v) for p,v in owned.items()}
    if token is not None:
     next_owned[old].remove(token)
     if not next_owned[old]:del next_owned[old]
    if kind&2:next_owned.setdefault(result,set()).add((end,size if kind&4 else old))
    total=sum(n for values in next_owned.values() for _,n in values)
    following.append((next_owned,max(peak,total)))
  worlds=following
  measured=replay(events[:end+1],[])
  totals=[sum(n for values in owned.values() for _,n in values) for owned,_ in worlds]
  assert measured['live_bytes_lower']<=min(totals)<=max(totals)<=measured['live_bytes_upper']
  assert measured['peak_bytes_lower']<=min(p for _,p in worlds)<=max(p for _,p in worlds)<=measured['peak_bytes_upper']
