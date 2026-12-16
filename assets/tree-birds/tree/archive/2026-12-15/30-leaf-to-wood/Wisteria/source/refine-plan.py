"""Retain measured successful local contacts and bound their released curves."""
import json,sys,math
from pathlib import Path
base=json.loads(Path(sys.argv[1]).read_text())
test=json.loads(Path(sys.argv[2]).read_text())
young=json.loads(Path(sys.argv[3]).read_text())
output=Path(sys.argv[4])
assert base['parent_sha256']==young['parent_sha256']==test['parent_sha256']
accepted=[];rejected=list(base['left_alone']);properties=set()
for p in base['edited']:
 v=test['per_site'][p['leaf']+'|'+str(p['blade'])]
 before=sum(x['old_pairs']for x in v);after=sum(x['new_pairs']for x in v)
 rays0=sum(x['old_acute_edge_crossings']for x in v);rays1=sum(x['new_acute_edge_crossings']for x in v)
 worse=[q for q in v if q['new_acute_edge_crossings']>q['old_acute_edge_crossings'] and q['old_pairs']==0]
 if before and after/max(1,before)<.59 and rays1/max(1,rays0)<.64 and len(worse)<8:
  accepted.append(p);properties.add((p['leaf'],p['blade']))
 else:
  rejected.append({'leaf':p['leaf'],'blade':p['blade'],'before_native_pairs':before,'after_native_pairs':after,'before_native_edge_crossings':rays0,'after_native_edge_crossings':rays1,'left_alone':'Rejected after the independent native review.'})
for q in young['edited']:
 if (q['leaf'],q['blade']) not in properties:accepted.append(q)
for p in accepted:
 # No positive curve point is allowed to fade across a distant season.
 # Independent clearance checks use the resulting actual Blender curve.
 a={int(k):float(d)for k,d in p['keys']};dates=sorted(a)
 for i,f in enumerate(dates):
  if a[f]<.0001:continue
  preceding=dates[i-1] if i else 1
  following=dates[i+1] if i+1<len(dates) else 1092
  if f-preceding>14:a[max(1,f-14)]=0.
  if following-f>14:a[min(1092,f+14)]=0.
 # If the candidate made even one independently observed approach
 # worse, release that correction there rather than force the leaf.
 for r in test['per_site'].get(p['leaf']+'|'+str(p['blade']),[]):
  if (r['new_pairs']>r['old_pairs']+3 or (r['old_pairs']==0 and r['new_acute_edge_crossings']>0)):
   k=int(r['frame']);a[k]=0.
 p['keys']=sorted(a.items())
assert accepted
output.write_text(json.dumps({'parent_sha256':base['parent_sha256'],'edited':accepted,
 'left_alone':rejected,'scope':'Accepted source shape corrections and a candidate juvenile supplement; each local elastic angle returns to zero between distinct short contact episodes.'},ensure_ascii=False,indent=2)+'\n')
print('ACCEPTED PLAN',len(accepted),len(rejected),'youngest stored active handling',min(min(int(x)for x,y in p['keys']if y>.01)for p in accepted),flush=True)
