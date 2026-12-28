"""Actual local old valve/seed opening contact diagnosis at true original
source clock samples for eight variants. No geometry changes or native."""
import ast,hashlib,json,sys,types
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source';sys.path.insert(0,str(E))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
from plant_graph import graph
from animation_plan import capsule_dehiscence_rows,evaluated_scalar_rows
from floral_ap3_camellia_actual_capsule_opening_geometry_dec28 import parts,pose
from floral_ap3_exact_source_contact_bvh_dec28 import hits
p=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py';assert sha(p)=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'tris','mesh_tri','bounded_gap'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
src=(E/'organs.py').read_text();org=types.ModuleType('actual_cam_capsule');exec(compile(src.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),str(E/'organs.py'),'exec'),org.__dict__)
class M(dict):
 def __missing__(self,k):self[k]=len(self);return self[k]
cfg,axes,sites=graph('camellia-japonica');m=M();clock=sorted({evaluated_scalar_rows(capsule_dehiscence_rows(s,False),f)for s in sites if s['flower']and s['phase']<.32 for f in range(575,630)})
# Every actual unique original native integer progress; keep seed visible
# through old release boundary exactly. No new schedule.
sample=[u for u in clock if u<=.9];assert sample[0]==0
v=int(sys.argv[1]);g=org.capsule_dehiscence_geo(False,cfg,v,m);G=parts(g);rows=[];baseline={}
for u in sample+[1.]:
 X=pose(g,u)
 for d in(0,1):
  Q=[mesh_tri(X,[g.f[i]for i in a['faces']],d)for a in G]
  for i,a in enumerate(G):
   for j,b in enumerate(G[i+1:],i+1):
    if u>.9 and ('seed' in a['name']or 'seed'in b['name']):continue
    H,n,_=hits(Q[i],Q[j],bounded_gap,3e-6)
    k=(i,j,d)
    if u==0:baseline[k]=H
    new=H-baseline[k];seed=('seed'in a['name']or 'seed'in b['name'])
    if H or new:rows.append(dict(progress=u,diagonal=d,part_a=a['name'],part_b=b['name'],actual_pairs=len(H),actual_added_pairs=len(new),actual_first_pairs=[list(x)for x in sorted(new)[:20]],actual_narrow_pair_tests=n,actual_seed_or_wall=seed))
 print(v,u,len(rows),flush=True)
o=D/f'floral-ap3-camellia-actual-capsule-opening-variant{v}-dec28-proof.json';assert not o.exists();o.write_text(json.dumps(dict(scope='Actual original Cam local valve/seed/source stalk geometry, original opening clock sample diagnosis, only original geometry; no added correction or native accept',variant=v,actual_unique_original_progress=sample+[1.],actual_role_source=[dict(name=x['name'],vertices=len(x['ids']),faces=len(x['faces']))for x in G],actual_contact_rows=rows,actual_added_nonseam_pairs=sum(x['actual_added_pairs']for x in rows),native_acceptance=False),sort_keys=True,indent=2)+'\n');print(sha(o),flush=True)
