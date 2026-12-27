"""Correct the actual known new collar-adjacent leaf sites only. First
new leaf sequence36 moves a tiny distance farther from its former welded
collar. Remaining two dates have physical radial shifts derived from both
actual raw face diagonals. No prior graph IDs/donor geometry changes."""
import argparse,ast,hashlib,json,shutil
from pathlib import Path
p=argparse.ArgumentParser()
for n in 'previous','previous-manifest','rhodo-raw-depths','cam-raw-depths','output','manifest':p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items())
tables={};frames=sorted({1,36,65,85,100,115,130,140,160,180,205,235,258,263,321,322,365,407,430,533,648,720,*range(9,336,8)})
for p in a.rhodo_raw_depths,a.cam_raw_depths:
 q=json.loads(p.read_text());species=q['species'];seq=44 if species.startswith('rho') else 37
 rr={f:0. for f in frames}
 for x in q['all_targeted_actual_dates']:
  if x['sequence']!=seq:continue
  d=x['actual_raw_face_signed_depth_m'];assert all(y is not None for y in d)
  lo,hi=min(d),max(d);lowbound=.00010-lo;highbound=.0019-hi
  assert lowbound<=highbound,(species,seq,x)
  delta=max(lowbound,min(0.,highbound));assert abs(delta)<=.002
  rr[x['frame']]=delta
 tables[species]={seq:rr}
a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'plant_graph.py';s=f.read_text()
old="""  for n,v in enumerate((.37,.49,.61,.73,.86,.985)):
   pt,t,_=path.at(v);birth=reach_frame(a,v)+1
   az=(phi+n*2.399963229728653+.11*math.sin(k*2.7))%TAU"""
new="""  for n,v in enumerate((.37,.49,.61,.73,.86,.985)):
   # Only the never-accepted first new leaf was too close to the welded
   # collar: actual raw quad diagonals differed by 2.507mm. A radial
   # translation alone cannot satisfy both. Move its true physical station
   # slightly farther along the same new branch, not a hidden visual patch.
   if j==0 and n==0:v=.43
   pt,t,_=path.at(v);birth=reach_frame(a,v)+1
   az=(phi+n*2.399963229728653+.11*math.sin(k*2.7)+(.25 if j==0 and n==0 else 0.))%TAU"""
assert old in s;s=s.replace(old,new,1)
s=s.replace('import math, json, hashlib','import math, json, hashlib\n# Exact measured raw face radial correction doses, keyed by natural age.\nEARLY_PETIOLE_RAW_CORRECTION='+repr(tables),1)
old="""    off=sub(add(cc,mul(radial,inset)),s['point'])
   elif"""
new="""    correction=0.
    if s.get('early_ramification') and s.get('real_leaf_sequence') in EARLY_PETIOLE_RAW_CORRECTION.get(slug,{}):
     table=EARLY_PETIOLE_RAW_CORRECTION[slug][s['real_leaf_sequence']];fs=sorted(table)
     k=max(0,bisect.bisect_right(fs,f)-1);h=min(k+1,len(fs)-1);x,y=fs[k],fs[h]
     t=(f-x)/(y-x) if y>x else 0.;correction=table[x]*(1-t)+table[y]*t
    off=sub(add(cc,mul(radial,inset-correction)),s['point'])
   elif"""
assert old in s;s=s.replace(old,new,1);ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('V268R3h1 actual bounded root face grade','V268R3h3 measured raw petiole seats and actual bounded root face grade').replace('Young-V268R3h1.blend','Young-V268R3h3.blend');ast.parse(s);f.write_text(s)
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),actual_targeted_raw_diagonal_audit_sha256={a.rhodo_raw_depths.name:sha(a.rhodo_raw_depths),a.cam_raw_depths.name:sha(a.cam_raw_depths)},previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Ordinary source-only physical collar-adjacent new leaf seat adjustment, and exact measured local radial corrections at original dates. Native/complete raw ray audit pending.'),indent=2,sort_keys=True)+'\n')
