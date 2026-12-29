"""Exact current actual Cam root2 residual exterior contacts; identify
physical original neighbor/core faces and new root material roles without
changing geometry or classifying pre-existing overlap as clearance."""
import ast,collections,sys,json,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_camellia_root2_developmental_material_dec29 import source
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from plant_graph import graph
from vascular_skin_final import Skin
W,F,Z,H,meta=source();prior=json.load(open(D/'floral-ap3-camellia-root2-developmental-material-f85-dec29-proof.json'));assert phash(Z)==prior['new_world']and fhash(H)==prior['new_faces'];cfg,axes,_=graph('camellia-japonica');skin=Skin(cfg,axes,'camellia-japonica');assert len(W)==len(skin.descriptors);key=lambda P,f:tuple(tuple(P[j])for j in f);Af=collections.Counter(key(W,f)for f in F);Bf=collections.Counter(key(Z,f)for f in H);common=Af&Bf
seen=collections.Counter();oldoutside={}
for i,f in enumerate(F):
 k=key(W,f);seen[k]+=1
 if seen[k]<=common[k]:oldoutside[k]=i
seen=collections.Counter();P=[];O=[];pf=[];of=[]
for j,f in enumerate(H):
 k=key(Z,f);seen[k]+=1
 if seen[k]<=common[k]:O.append(f);of.append(oldoutside[k])
 else:P.append(f);pf.append(j)
metaR=set(meta['actual_original_root_first_ring_ids']);Gstart=len(H)-(meta['actual_exact_boundary_edges']+16);ann=meta['actual_exact_boundary_edges'];roles=lambda j:('parent_annulus',j-Gstart)if Gstart<=j<Gstart+ann else('root_bridge',j-Gstart-ann)if j>=Gstart+ann else('original_root2_side' if set(H[j])&metaR else 'restored_parent_material',j)
rows=[]
for d in(0,1):
 a=indexed(Z,P,d);b=indexed(Z,O,d);h,t=contact(a,b);hits=[];distinct=set()
 for k,j,vs in h:
  if set(vs)&set(O[j]):continue
  oi=of[j];ni=pf[int(a[2][k])];distinct.add(oi);hits.append(dict(new_face=ni,new_role=roles(ni),new_triangle_vertices=vs,actual_outside_face=oi,actual_outside_axis=skin.face_axis[oi],outside_descriptors=[skin.descriptors[x]for x in F[oi]],actual_new_triangle_xyz=Z[list(vs)].tolist(),outside_face_xyz=Z[list(O[j])].tolist()))
 assert len(distinct)==prior['checks'][d]['actual_new_outside_count'];rows.append(dict(diagonal=d,actual_unique_outside_faces=sorted(distinct),actual_contact_pairs=hits));print(d,[(x['new_role'],x['actual_outside_axis'],x['outside_descriptors'])for x in hits],flush=True)
p=dict(scope='Exact residual real root2 outside contacts, no geometry changes or native claims',checks=rows);o=D/'floral-ap3-camellia-root2-residual-roles-f85-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),flush=True)
