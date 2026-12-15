"""Offline independent checks on Annual.json in the release."""
from pathlib import Path
import json,math,hashlib
base=Path(__file__).resolve().parent.parent
year=json.loads((base/'Proof'/'Annual.json').read_text())
studio=base/'Yoshino-A-Bud-Becomes-a-Branch.blend'
assert year['studio']==studio.name and year['sha256']==hashlib.sha256(studio.read_bytes()).hexdigest()
assert year['windows']==[[-38+105*i,104]for i in range(13)]+[[1327,240],[1568,240]]
assert year['wood_members']==1503
data={q['frame']:q for q in year['poses']}
assert len(year['poses'])==len(data)==78 and list(data)==sorted(data)
assert min(data)==1 and max(data)==1702
foliage={'04 • Leaf fans','06 • Whip and scaffold foliage','07 • Copper terminal flush',
'Fan | alternate blades','Nurse wood | alternating serrate blades','Renewal | petioles and blades',
'Short shoots | alternate foliage'}
def n(t,field):
 return data[t]['source_instances'].get(field,0)
def leaves(t):
 return sum(n(t,k)for k in foliage)
for t,q in data.items():
 lower=q['wood_extent_min_m'];upper=q['wood_extent_max_m']
 assert all(math.isfinite(x) and math.isfinite(y) and x<y for x,y in zip(lower,upper))
 assert .5<q['bole_top_m']<=upper[2]+1e-5
 assert all(0<u<500 for u in q['bole_span_at_20cm_mm'])
 assert 1<=q['noncollapsed_permanent_axes']<=1503
 assert all(type(x)==int and x>0 for x in q['source_instances'].values())
assert data[1]['noncollapsed_permanent_axes']==1 and .54<data[1]['wood_extent_max_m'][2]<.56
season=[]
for k,w in enumerate(year['windows'][:13]):
 start=w[0];summer=start+60;rest=start+107;fall=start+87
 assert (k==0 or start+14 in data) and fall in data
 assert leaves(summer)>0 and leaves(rest)==0
 season.append(summer)
def growing(frames):
 for axis in range(2):
  values=[data[t]['bole_span_at_20cm_mm'][axis]for t in frames]
  assert all(a<b for a,b in zip(values,values[1:])),values
growing([1]+season+[1456,1702])
counts=[data[t]['noncollapsed_permanent_axes']for t in season]
assert sorted(counts)==counts and counts[-1]==1503
assert n(489,'Nurse wood | first buds')==n(510,'Nurse wood | first axillary flowers')==49
assert n(489,'Short shoots | winter tips')==n(510,'Short shoots | axillary flowers')==11
assert n(510,'Nurse wood | alternating serrate blades')==0 and leaves(547)>0
assert leaves(1327)==0<leaves(1382)<leaves(1456) and leaves(1456)>leaves(1522)>leaves(1545)>leaves(1567)==0
assert leaves(1567)<leaves(1623)<leaves(1702)
assert n(1382,'03 • Axillary clusters')==n(1623,'03 • Axillary clusters')==19824
assert n(1567,'Renewal | basal flower buds')==n(1623,'Renewal | flowers on last year’s wood')==187
assert all(data[t]['noncollapsed_permanent_axes']==1503 for t in data if t>=1282)
print('PASS',len(data),'dates; 13 young crowns followed by 13 bare rests; both mature blooms and renewed foliage')
