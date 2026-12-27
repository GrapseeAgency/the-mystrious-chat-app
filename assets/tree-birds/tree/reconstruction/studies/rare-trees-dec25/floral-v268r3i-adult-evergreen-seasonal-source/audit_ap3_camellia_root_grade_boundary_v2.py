"""Exact actual AP3 Camellia f115 source root ring grade and camera diagnosis.
No native; use accepted actual AP3 author receipt hash, original soil, both
possible diagonals; no geometry edits. Focus real basal structural rings.
"""
import sys,math,collections,hashlib,struct,json
from pathlib import Path
A=Path(__file__).parent;E=A/'ap3-integrated-engine-source';sys.path.insert(0,str(E))
from plant_graph import graph,depth_fraction,norm,sub,dot
from vascular_skin_final import Skin
F=115
def mean(P):return tuple(sum(x[i]for x in P)/len(P)for i in range(3))
cfg,axes,sites=graph('camellia-japonica');skin=Skin(cfg,axes,'camellia-japonica');P=skin.positions(F)
sha=hashlib.sha256(b''.join(struct.pack('<fff',*q)for q in P)).hexdigest()
baseline=json.loads((A/'ap3-rooted-f115-camellia-native-author-v1/artist-specimen-receipt.json').read_text());assert baseline['actual_raw_wood_sha256']==sha
rootids={i for i in skin.plans if axes[i].kind=='root'};rootring=collections.defaultdict(list);protected=set()
for face,i in zip(skin.faces,skin.face_axis):
 if i in rootids and len({skin.descriptors[j][0]for j in face})>1:protected.update(face)
for j,(i,k,v) in enumerate(skin.descriptors):
 if i in rootids:rootring[i,k].append(j)
b=cfg['base_radius']*depth_fraction(axes[0],F);rows=[]
for (i,k),js in sorted(rootring.items()):
 q=[P[j]for j in js];c=mean(q);lo=[v[2]-skin.root_grade.low(v[0],v[1])for v in q];hi=[v[2]-skin.root_grade.pair(v[0],v[1])[1]for v in q]
 rows.append(dict(axis=i,ring=k,original_station=skin.plans[i]['us'][k],center=c,center_horizontal_radius_m=math.hypot(*c[:2]),max_radial_radius_m=max(norm(sub(v,c))for v in q),actual_grade_min_m=min(hi),actual_grade_max_m=max(lo),actual_exposed_vertices=sum(x>0 for x in lo),actual_wholly_buried=max(lo)<0,protected_vertices=sum(j in protected for j in js),vertices=js,actual_xyz=q))
print(json.dumps(dict(scope='Actual AP3 raw wood f115 and exact source grade interval. Rendered subdivision may differ; not native or candidate acceptance.',original_raw_sha256=sha,original_young_basal_radius_m=b,root_axes=sorted(rootids),rows=rows),indent=2,sort_keys=True))
