"""Exact held Cam parent40 new patch role diagnostic. No geometry or
acceptance change: identify true internal contacts by original child face
role and physical ring sector, preserving all 42 original donors."""
import ast,sys,json,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
p=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';nodes=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'triangles','tri_contact'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'))
a=D/'audit_floral_ap3_rhodo_two_legacy_living_foliage_v3_dec29.py';nodes=[n for n in ast.parse(a.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'indexed','conservative_survivors','contact'}];COUNTERS={'vector_pairs':0,'conservatively_separated':0,'scalar_pairs':0};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(a),'exec'))
from floral_ap3_camellia_parent40_coherent_crown_dec29 import source
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from plant_graph import graph,ArcPath
C,H,V,F,G,R,host,A,old,new,mounts,meta=source();prior=json.load(open(D/'floral-ap3-camellia-parent40-coherent-crown-f188-dec29-proof.json'));assert phash(V)==prior['new_wood']and fhash(F)==prior['new_faces'];_,axes,_=graph('camellia-japonica');roles=[];vr={};vbase=len(C)
for m in meta:
 a=axes[m['original_axis']];path=ArcPath(a.points,a.radii);distance=max(x[0]for x in m['actual_ray_exits_m']);_,_,r=path.at(distance/path.length);u=(distance+1.5*r*m['actual_depth'])/path.length;arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.asarray(a.points),axis=0),axis=1))];uu=[u]+[float(x/path.length)for x in arc if u<x/path.length<=1+1e-10];n=len(uu);ann=m['actual_exact_boundary_edges'];roles.extend([(a.id,'parent_annulus',j)for j in range(ann)]+[(a.id,'neck_bridge',j)for j in range(16)]+[(a.id,'distal_side',j)for j in range(16*(n-1))]+[(a.id,'distal_cap',j)for j in range(16)]);vr.update({j:(a.id,'rim',(j-vbase)%16)for j in range(vbase,vbase+16)});vr.update({j:(a.id,'child_ring',(j-vbase-16)//16,(j-vbase-16)%16)for j in range(vbase+16,vbase+16+16*n)});vbase+=16+16*n+1
assert len(roles)==len(G)and vbase==len(V);out=[]
for d in(0,1):
 N=indexed(V,G,d);h,t=contact(N,N);pairs=[]
 for k,f,vs in h:
  if set(vs)&set(G[f]):continue
  fi=int(N[2][k]);pairs.append(dict(face_a=fi,face_b=f,role_a=roles[fi],role_b=roles[f],actual_vertices_a=vs,actual_vertices_b=G[f],actual_role_vertices_a=[vr.get(v,('existing',v))for v in vs]))
 assert len(pairs)==prior['checks'][d]['actual_wood_internal_count'];out.append(dict(diagonal=d,actual_internal_pairs=pairs));print(d,[(x['role_a'],x['role_b'])for x in pairs],flush=True)
p=dict(scope='Exact Cam parent40 held material geometry role diagnostic only',checks=out);o=D/'floral-ap3-camellia-parent40-contact-roles-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),flush=True)
