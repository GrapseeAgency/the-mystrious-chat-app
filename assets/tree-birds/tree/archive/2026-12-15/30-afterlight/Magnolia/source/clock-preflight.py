"""CPU-side check of the per-source station masks, not render evidence."""
import json, collections, sys
from pathlib import Path
PARENT='061577bf4fed25ef280e721e75fe1d283b9f5c08badbe226250df0f0574d21b3'
D=Path(sys.argv[1]);count=0;observations=0
records=collections.defaultdict(list)
for p in sorted(D.glob('annual-*.json')):
    b=json.loads(p.read_text());assert b['dependent_parent']==PARENT,p
    for d in b['stations']:records[(p.name[7:9],d['original_carrier'],d['original_index'])].append(d)
for k,rows in records.items():
    masks={};clock={}
    for r in rows:
        y=r['year']-2
        f=r['sampled_on']+1; assert f==r['start'] and r['retire']>f
        days=f-1144-y*365
        assert 0<=y<24 and 313<days<=346
        assert y not in clock,k
        masks[days]=masks.get(days,0)|(1<<y);clock[y]=f
        count+=1
    for y in range(24):
        t=clock.get(y)
        for f0 in (1145+y*365, 1480+y*365, 1509+y*365, t or 1145+y*365, (t-1)if t else 1145+y*365):
            yd=(f0-1145)//365
            day=(f0-1145)%365+1
            model=any((bits>>yd)&1 and day>=d for d,bits in masks.items())
            expected=(t is not None and f0>=t)
            assert (yd==y and model==expected),(k,y,f0,t,masks)
            observations+=1
assert count>0
print(json.dumps(dict(registered_native_poses=count,source_station_keys=len(records),pure_python_clock_cases=observations)))
