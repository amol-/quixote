import json,struct,sys,mmap
from pathlib import Path
from collections import Counter
MARK=1<<63
class AccountingError(ValueError):pass

def replay(events,labels,watched=()):
 # Within an ambiguous address episode, any still-live generation can have
 # one of the sizes observed since the last time that address had no owner.
 live={};low=high=peak_low=peak_high=all_low=all_high=0;peak_event=-1;query_phase=True
 allocations=frees=untracked=failed=reallocs=ambiguous=width=0;snapshots=[];seen=set()
 def bounds(entry):
  sizes,count=entry
  return sum(sizes[:count]),sum(sizes[-count:])
 def release(pointer):
  nonlocal low,high,frees,untracked
  if not pointer:return
  if pointer not in live:untracked+=1;return
  sizes,count=live[pointer];a,b=bounds((sizes,count));low-=a;high-=b;count-=1;frees+=1
  if count:
   live[pointer]=(sizes,count);a,b=bounds((sizes,count));low+=a;high+=b
  else:del live[pointer]
 for index,(kind,a,b,c,result) in enumerate(events):
  if kind==MARK:
   if a>=len(labels) or a in seen or b or c or result:raise AccountingError('invalid phase marker')
   seen.add(a);label=labels[a]
   snapshots.append(dict(label=label,event=index,live_bytes_lower=low,live_bytes_upper=high,live_allocations=sum(n for _,n in live.values()),watched_lower={p:bounds(live[p])[0] if p in live else 0 for p in watched},watched_upper={p:bounds(live[p])[1] if p in live else 0 for p in watched}))
   if label=='queries-complete':query_phase=False
   continue
  if kind & ~(2|4|8|64) or not kind&8 or not kind&6:raise AccountingError('unsupported allocator event')
  allocate=bool(kind&2);free=bool(kind&4)
  if allocate and not result:failed+=1;continue
  if free:release(b)
  if allocate:
   size=c if free else b
   if result in live:
    ambiguous+=1;sizes,count=live[result];a,bound=bounds((sizes,count));low-=a;high-=bound
    from bisect import insort
    insort(sizes,size);live[result]=(sizes,count+1)
   else:live[result]=([size],1)
   a,bound=bounds(live[result]);low+=a;high+=bound;allocations+=1;reallocs+=free
  if query_phase:
   peak_low=max(peak_low,low)
   if high>peak_high:peak_high=high;peak_event=index
  all_low=max(all_low,low);all_high=max(all_high,high);width=max(width,high-low)
 return dict(peak_bytes_lower=peak_low,peak_bytes_upper=peak_high,peak_event=peak_event,all_phase_peak_lower=all_low,all_phase_peak_upper=all_high,live_bytes_lower=low,live_bytes_upper=high,live_allocations=sum(n for _,n in live.values()),allocations=allocations,frees=frees,reallocations=reallocs,untracked_frees=untracked,failed_allocations=failed,ambiguous_allocations=ambiguous,max_ambiguity_width=width,snapshots=snapshots)

def analyze(prefix,watched=()):
 prefix=Path(prefix);meta=json.loads(Path(str(prefix)+'.meta.json').read_text());path=Path(str(prefix)+'.events')
 if path.stat().st_size<24:raise AccountingError('truncated event header')
 with path.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as data:
  if len(data)<24:raise AccountingError('truncated event header')
  magic,count,dropped=struct.unpack_from('<8sQQ',data)
  if magic!=b'QHEAP001' or dropped or len(data)!=24+40*count:raise AccountingError('incomplete event capture')
  events=(struct.unpack_from('<5Q',data,24+40*i) for i in range(count))
  result=replay(events,meta['labels'],watched)
 result.update(metadata=meta,event_count=count,scope='Native allocator requested-byte lifetimes. VM, allocator caches/rounding, stacks, executable mappings and recorder storage are excluded; profiling timings are not acceptance.')
 return result
if __name__=='__main__':
 p=Path(sys.argv[1]);out=analyze(p);p.with_suffix('.analysis.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
