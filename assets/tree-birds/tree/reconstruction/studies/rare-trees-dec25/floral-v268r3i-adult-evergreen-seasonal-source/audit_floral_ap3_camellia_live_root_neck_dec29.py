"""Actual fixed-root topology source at selected original developmental
dates; compare exact changed physical patch to prior original same date.
No native, no continuous clearance between all samples."""
import ast,hashlib,json,sys,collections
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source';sys.path.insert(0,str(E))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
P=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';assert sha(P)=='28ddba0803fc8eec27664d7d8c4f8fd72c440661aebd19c7ba08df785ce1a8b6';names={'triangles','tri_contact','patch_contact','poshash','facehash','exposed_metrics'};nodes=[n for n in ast.parse(P.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(P),'exec'))
from plant_graph import graph,depth_fraction
from vascular_skin_final import Skin
from floral_ap3_juvenile_root_transition_dec28 import transition,topology
from floral_ap3_camellia_live_root_neck_dec29 import compose
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
f=int(sys.argv[1]);cfg,axes,sites=graph('camellia-japonica');s=Skin(cfg,axes,'camellia-japonica');b=cfg['base_radius']*depth_fraction(axes[0],f);old=transition(s,s.positions(f),f,b);S,N,meta=compose(s,f,b)
if f==115:
 p=json.load(open(D/'floral-ap3-camellia-root23-true-section-grade-dec28-proof.json'));assert phash(N.points)==p['actual_raw_sha256'] and fhash(N.faces)==p['actual_faces_sha256']
key=lambda P,f:tuple(P[j]for j in f)
A=collections.Counter(key(old.points,x)for x in old.faces);B=collections.Counter(key(N.points,x)for x in N.faces);common=A&B
def split(c,Q):
 seen=collections.Counter();patch=[];outside=[]
 for j,x in enumerate(c.faces):
  k=key(c.points,x);seen[k]+=1
  if seen[k]<=Q[k]:outside.append((j,x))
  else:patch.append(x)
 return patch,outside
O,OA=split(old,common);G,GA=split(N,common);assert len(OA)==len(GA)==sum(common.values())
# Exactly unaffected old world face coordinates common; all actual change
# faces included, even when source transition subdivides a real patch.
rows=[]
for d in(0,1):
 a=patch_contact(old.points,O,OA,d);z=patch_contact(N.points,G,GA,d);oa={key(old.points,old.faces[j])for j in a['outside_face_contact_ids']};nz={key(N.points,N.faces[j])for j in z['outside_face_contact_ids']}
 V=np.asarray(N.points)[[t for x in G for t in triangles(x,d)]];norms=np.linalg.norm(np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]),axis=1)
 ok=not(nz-oa)and z['self_contacts']<=a['self_contacts']and min(norms)>1e-13
 rows.append(dict(diagonal=d,old=a,new=z,new_outside_count=len(nz-oa),actual_new_min_cross=float(min(norms)),pass_local=bool(ok)));print(f,d,ok,len(nz-oa),a['self_contacts'],z['self_contacts'],flush=True)
out=dict(scope='Actual live-mapped young compact root neck sampled at original developmental date, true grade-based section lowering, original other faces exact, no continuous full life/native',frame=f,actual_sections=meta,actual_topology=topology(N),actual_new_raw_sha256=phash(N.points),actual_new_faces_sha256=fhash(N.faces),actual_old_patch_faces=len(O),actual_new_patch_faces=len(G),actual_unchanged_faces=len(OA),checks=rows,pass_local=all(x['pass_local']for x in rows),native_acceptance=False)
o=D/f'floral-ap3-camellia-live-root-neck-f{f}-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(o),out['pass_local'],flush=True)
