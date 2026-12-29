"""Exact new developmental source role diagnostic (not repeat acceptance).
Map previous combined held self/peer and original donor contact pairs to
actual source-axis faces and original petiole identities. Distinguish
material annulus parent tissue from new child wood. No acceptance claim."""
import ast,sys,json,hashlib,collections
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_rhodo_larger_three_legacy_crown_v3_dec29 import source
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
from plant_graph import graph,ArcPath
C,H,Z,G,R,A,meta=source();prior=json.load(open(D/'floral-ap3-rhodo-larger-three-legacy-crown-v3-f188-dec29-proof.json'));assert phash(Z)==prior['new_wood_sha256']and fhash([x for j,x in enumerate(H)if j not in R]+G)==prior['new_faces_sha256'];_,axes,_=graph('rhododendron-arboreum');roles=[];vertex_roles={};vbase=len(C)
for m in meta:
 a=axes[m['original_axis']];path=ArcPath(a.points,a.radii);distance=max(x[0]for x in m['actual_ray_exits_m']);_,_,r=path.at(distance/path.length);u=(distance+1.5*r*m['actual_depth'])/path.length;arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.asarray(a.points),axis=0),axis=1))];uu=[u]+[float(q/path.length)for q in arc if u<q/path.length<=1+1e-10];n=len(uu);ann=m['actual_exact_boundary_edges'];roles.extend([(a.id,'parent_annulus',j)for j in range(ann)]+[(a.id,'neck_bridge',j)for j in range(16)]+[(a.id,'distal_side',j)for j in range(16*(n-1))]+[(a.id,'distal_cap',j)for j in range(16)]);vertex_roles.update({j:(a.id,'rim',(j-vbase)%16)for j in range(vbase,vbase+16)});vertex_roles.update({j:(a.id,'child_ring',(j-vbase-16)//16,(j-vbase-16)%16)for j in range(vbase+16,vbase+16+16*n)});vbase+=16+16*n+1
assert len(roles)==len(G) and vbase==len(Z);out=[]
for d in(0,1):
 N=indexed(Z,G,d);h,t=contact(N,N);pairs=[]
 for k,f,vs in h:
  if set(vs)&set(G[f]):continue
  fi=int(N[2][k]);pairs.append(dict(face_a=fi,face_b=f,role_a=roles[fi],role_b=roles[f],vertices_a=vs,vertices_b=G[f],actual_vertex_roles=[vertex_roles.get(i,('existing',i))for i in vs]))
 donor=A['leaf-2320'];leaf=indexed(donor['points'],donor['faces'],d);h,t=contact(leaf,N);hits=[]
 for k,f,vs in h:
  r=next((j for j,ids in enumerate(donor['neck_roles'])if set(vs)<=set(ids)),None);hits.append(dict(new_face=f,actual_role=roles[f],original_petiole_role=r,leaf_vertices=vs))
 assert len(pairs)==prior['checks'][d]['actual_patch_self_or_peer_pairs']and len(hits)==prior['checks'][d]['existing_ten_actor_checks']['leaf-2320']['new_patch_hits'];out.append(dict(diagonal=d,actual_internal_pairs=pairs,leaf2320_actual_new_hits=hits));print('diag',d,'internal',[(x['role_a'],x['role_b'])for x in pairs],'leaf',[(x['actual_role'],x['original_petiole_role'])for x in hits],flush=True)
p=dict(scope='Exact held developmental V3 actual contact roles, not geometry change or acceptance',checks=out);o=D/'floral-ap3-rhodo-larger-crown-contact-roles-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),flush=True)
