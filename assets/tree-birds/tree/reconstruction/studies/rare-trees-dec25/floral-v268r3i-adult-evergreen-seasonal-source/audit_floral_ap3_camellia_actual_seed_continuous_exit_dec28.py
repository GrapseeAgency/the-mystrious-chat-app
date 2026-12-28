"""Actual original seed rigid exits versus conservative continuous moved
valve hulls and all moving peer seeds. Local release only; no native."""
import ast,hashlib,json,sys,types
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source';sys.path.insert(0,str(E))
from plant_graph import graph
from animation_plan import capsule_dehiscence_rows,evaluated_scalar_rows
from floral_ap3_camellia_actual_capsule_opening_geometry_dec28 import parts
from floral_ap3_camellia_actual_seed_continuous_exit_dec28 import envelope,swept,contained_vertices,candidate_directions
from floral_ap3_exact_source_contact_bvh_dec28 import hits
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'tris','mesh_tri','bounded_gap'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
src=(E/'organs.py').read_text();org=types.ModuleType('actual_cam_seed');exec(compile(src.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),str(E/'organs.py'),'exec'),org.__dict__)
class M(dict):
 def __missing__(self,k):self[k]=len(self);return self[k]
cfg,axes,sites=graph('camellia-japonica');v=int(sys.argv[1]);m=M();g=org.capsule_dehiscence_geo(False,cfg,v,m);G=parts(g)
p=D/f'floral-ap3-camellia-actual-capsule-rigid-opening-variant{v}-dec28-proof.json';prior=json.load(p.open());assert prior['pass_local']
clock_rows=[]
for i,s in enumerate(sites):
 if not s['flower']or s['phase']>=.32 or s['variant']!=v:continue
 k=capsule_dehiscence_rows(s,False);f=next(t for t in range(1,721)if evaluated_scalar_rows(k,t)>.9);u=evaluated_scalar_rows(k,f);assert evaluated_scalar_rows(k,f-1)<=.9;clock_rows.append((i,f,u))
 uu={x[2]for x in clock_rows};assert len(uu)==1;u=next(iter(uu));env=[envelope(g,u,G,tris,d)for d in(0,1)];X=env[0][0];maxz=float(max(np.max(e[0][:,2]),np.max(e[1][:,2])) for e in []) if False else max(float(e[k][:,2].max())for e in env for k in(0,1));seeds=[X[x]for x in g.capsule_seed_ids];seedfaces=[[g.f[f]for f in a['faces']]for a in G if a['name'].startswith('seed')]
margin=3e-6
def disjoint(A,B,AE,BE=None):
 if np.any(A[4].max(0)<B[3].min(0)-margin)or np.any(A[3].min(0)>B[4].max(0)+margin):return True,0
 h,n,_=hits(A,B,bounded_gap,margin)
 if h:return False,n
 if contained_vertices(AE,B[1],margin)or (BE is not None and contained_vertices(BE,A[1],margin)):return False,n
 return True,n
def trial(seed,delta,idx):
 points,faces,eq=swept(seed,delta);A=mesh_tri(points,[tuple(x)for x in faces],0);lo=A[3].min(0);hi=A[4].max(0);n=0
 for d,(_,_,obs,offsets)in enumerate(env):
  for j,f,x,y,sag,l,h in obs:
   if np.any(h<lo-margin)or np.any(l>hi+margin):continue
   if sag>0:
    Q=(np.concatenate((x,y))[:,None,:]+sag*offsets[None,:,:]).reshape(-1,3);C=ConvexHull(Q);B=mesh_tri(Q,[tuple(z)for z in C.simplices],0);ok,k=disjoint(A,B,eq,C.equations)
   else:
    B=mesh_tri(x,[(0,1,2)],0);ok,k=disjoint(A,B,eq)
   n+=k
   if not ok:return False,n,('continuous_valve_or_stalk',d,j,f)
 # Keep stationary peers conservative while choosing each direction.
 for j,other in enumerate(seeds):
  if idx==j:continue
  H=ConvexHull(other);B=mesh_tri(other,[tuple(z)for z in H.simplices],0);ok,k=disjoint(A,B,eq,H.equations);n+=k
  if not ok:return False,n,('stationary_peer',j)
 return True,n,None
rows=[];selected=[]
for i,seed in enumerate(seeds):
 center=seed.mean(0);rad=center.copy();rad[2]=0;radius=float(np.linalg.norm(seed-center,axis=1).max());attempts=[]
 for direction in candidate_directions(np.array((0.,0.,1.)),rad):
  length=(maxz-center[2]+radius+.003)/direction[2]
  if length>.075:continue
  delta=direction*length;ok,n,hold=trial(seed,delta,i);attempts.append(dict(delta=delta.tolist(),narrow_tests=n,held=hold))
  if ok:selected.append(delta);break
 else:selected.append(None)
 rows.append(dict(seed=i,original_seed_ids=list(g.capsule_seed_ids[i]),original_center_m=center.tolist(),selected_delta_m=None if selected[-1] is None else selected[-1].tolist(),attempts=attempts,pass_local=selected[-1] is not None))
peers=[]
if all(x is not None for x in selected):
 for i,seed in enumerate(seeds):
  for j in range(i+1,len(seeds)):
   Q,F,eq=swept(seed,selected[i]-selected[j]);A=mesh_tri(Q,[tuple(x)for x in F],0);H=ConvexHull(seeds[j]);B=mesh_tri(seeds[j],[tuple(x)for x in H.simplices],0);ok,n=disjoint(A,B,eq,H.equations);peers.append(dict(original_seed_pair=[i,j],pass_relative_continuous=ok,narrow_tests=n))
out=dict(scope='Actual three original local Cam seed exits versus complete conservative continuous remaining rigid valve and stalk envelopes; exact relative moving peer swept volumes. Original release first integer >.9 unchanged. Local exit only, no native/world flight/ground.',variant=v,opening_receipt_sha256=sha(p),actual_original_release_clocks=clock_rows,actual_original_release_progress=u,actual_seed_rows=rows,actual_moving_peer_checks=peers,actual_continuous_valve_triangle_envelope_count=sum(len(e[2])for e in env),pass_local=all(x['pass_local']for x in rows)and len(peers)==3 and all(x['pass_relative_continuous']for x in peers),native_acceptance=False)
o=D/f'floral-ap3-camellia-actual-seed-continuous-exit-variant{v}-dec28-proof.json';assert not o.exists();o.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(o),out['pass_local'],[(x['seed'],x['pass_local'])for x in rows],flush=True)
