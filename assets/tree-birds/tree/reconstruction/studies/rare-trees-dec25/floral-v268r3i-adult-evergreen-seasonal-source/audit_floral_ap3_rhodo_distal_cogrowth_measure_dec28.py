"""Actual immutable native author f115 source centre/ring metrics; not a
collision acceptance. For independent artist checkpoint preservation."""
import sys,json,hashlib,struct,math
from pathlib import Path
from collections import defaultdict
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
from plant_graph import graph
from vascular_skin_final import Skin
from floral_ap3_rhodo_juvenile_distal_internode_cogrowth_dec28 import source,START
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def phash(p):return hashlib.sha256(b''.join(struct.pack('<fff',*x)for x in p)).hexdigest()
slug='rhododendron-arboreum';cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug);raw=skin.positions(115)
assert phash(raw)=='b906784d772b6c700a1474d1583cef8214777fc37c2495bd307d9245f533d44c'
new,station,meta=source(skin,raw,115)
r=defaultdict(list)
for j,(i,k,col) in enumerate(skin.descriptors):r[i,k].append(j)
def center(P,ids):return tuple(sum(P[j][t]for j in ids)/len(ids)for t in range(3))
rows=[]
for i,st in START.items():
 ks=[k for ii,k in r if ii==i]
 cap=r[i,max(ks)];oldcap=center(raw,cap);newcap=center(new,cap)
 # Every physical old/new per-ring internal chord vector is preserved.
 err=max(math.dist(tuple(raw[j][t]-raw[ids[0]][t]for t in range(3)),tuple(new[j][t]-new[ids[0]][t]for t in range(3)))for k in ks for ids in [r[i,k]] for j in ids)
 assert err<1e-12
 rows.append(dict(axis=i,protected_station=st,old_cap=oldcap,new_cap=newcap,cap_displacement_m=math.dist(oldcap,newcap),max_ring_chord_error_m=err))
A=D/'ap3-dec28-rhodo-native-order-cold-native-author-v1/artist-specimen-receipt.json';assert sha(A)=='afd11675d8158069d078b2e8867ca717bcd59c76244527b4dbe8e866382a4f4f'
actors=[]
for x in json.loads(A.read_text())['actual_visible_source_actors']:
 st=sites[x['site']]['station'];delta=station(x['axis'],st);m=math.sqrt(sum(v*v for v in delta))
 if m>1e-12:actors.append(dict(site=x['site'],axis=x['axis'],station=st,scale=x['scale'],old_location=x['location'],new_location=[a+b for a,b in zip(x['location'],delta)],movement_m=m))
assert len(actors)==10
rootids=[j for j,(i,k,col) in enumerate(skin.descriptors)if axes[i].kind=='root'];assert all(raw[j]==new[j]for j in rootids)
o=D/'floral-ap3-rhodo-distal-cogrowth-actual-measure-dec28.json';assert not o.exists()
q=dict(scope='actual source compact young internode geometry draft only, neither full contacts nor native acceptance',actual_native_baseline_receipt_sha256=sha(A),old_raw_sha256=phash(raw),new_raw_sha256=phash(new),source_sha256=sha(D/'floral_ap3_rhodo_juvenile_distal_internode_cogrowth_dec28.py'),all_root_vertices_unchanged=len(rootids),original_vertex_count=len(raw),changed_vertex_count=sum(x!=y for x,y in zip(raw,new)),ring_metrics=rows,actual_existing_actors=actors,metadata=meta,adult_source_clock_unchanged=True,native_acceptance=False)
o.write_text(json.dumps(q,indent=2,sort_keys=True)+'\n');print(sha(o),rows)
