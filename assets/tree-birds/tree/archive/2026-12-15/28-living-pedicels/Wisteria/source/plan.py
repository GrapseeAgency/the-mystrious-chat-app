"""Conservative selection of already visible sharp pedicel corners."""
import json,sys,collections
from pathlib import Path
x=json.loads(Path(sys.argv[1]).read_text())
assert x['master_sha256']=='bbcf1b26f9d49a11f4a0aeac9ba9fb5b95ae613bf4a44c7b26ae806c8f3be0c6'
c=[];excluded=collections.Counter()
for name,p in x['pedicels'].items():
    f=p['form'];opened=float(f['turn_deg']);held=any(v<.5 for _,v in p['edge_clock'])
    if not held:excluded['never shows in the active calendar']+=1;continue
    if not(1.5<min(f['segments_mm']) and opened<130.):excluded['unusually short or tightly doubled stem']+=1;continue
    hero=p['site']=='arm2.side2.shoot1/n6'
    if not hero and opened<24.:excluded['already gently directed']+=1;continue
    c.append(dict(name=name,site=p['site'],axis=p['root'],level=1,turn_deg=opened,hero=hero,source_visible_clock=p['edge_clock']))
c.sort(key=lambda z:(not z['hero'],-z['turn_deg'],z['name']))
count=min(len(c),2200);records=c[:count]
for i,p in enumerate(records):
    if p['hero'] or (i<315 and p['turn_deg']>=48.):p['level']=2
excluded['bounded render pass']+=len(c)-count
assert any(r['hero']for r in records),dict(excluded)
assert len(records)>=150
r={'parent_sha256':x['master_sha256'],'inventory':x['layout'],'compatible_native_pedicels':x['compatible_objects'],'chosen':records,'excluded':dict(excluded),
   'scope':'Strong bends first, with the known native close-up site retained. Underlying topology and clocks are not replaced. The endpoint and shape audit tests actual native evaluation.'}
Path(sys.argv[2]).write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
print('PLAN',len(records),collections.Counter(d['level']for d in records),sum(d['hero']for d in records),dict(excluded),flush=True)
