"""Roles of exact held parent100 original internal source contacts, no new
predicate or native execution."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
from plant_graph import graph,ArcPath
from floral_ap3_camellia_parent100_crown_source_v2_dec29 import source
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
C,H,V,F,G,R,host,old,new,mounts,meta=source();p=json.load(open(D/'floral-ap3-camellia-parent100-crown-v2-f188-dec29-proof.json'));assert phash(V)==p['new_world']and fhash(F)==p['new_faces'];cfg,axes,_=graph('camellia-japonica')
# Reconstruct each exact branch's appended vertices and faces; distinguish
# annulus, sleeve, original free ring, distal segments and living tip.
roles={};face_roles={};vs=len(C);fs=0
for m in meta:
 aid=m['original_axis'];a=axes[aid];path=ArcPath(a.points,a.radii);distance=max(x[0]for x in m['actual_ray_exits_m']);_,_,r=path.at(distance/path.length);u0=(distance+1.5*r*m['actual_depth'])/path.length;front=m['actual_current_growth_front'];arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.asarray(a.points),axis=0),axis=1))];uu=[u0]+[float(x/path.length)for x in arc if u0<x/path.length<front-1e-10]+[front];n=len(uu);ann=m['actual_exact_boundary_edges']
 for j in range(16):roles[vs+j]=(aid,'material',j)
 for k in range(n):
  for j in range(16):roles[vs+16+k*16+j]=(aid,'free_ring',k,j,uu[k])
 roles[vs+16+n*16]=(aid,'current_tip',front)
 for i in range(ann+16+16*(n-1)+16):face_roles[fs+i]=(aid,'annulus' if i<ann else 'bridge' if i<ann+16 else 'free_segment' if i<ann+16+16*(n-1) else 'tip',i)
 fs+=ann+16+16*(n-1)+16;vs+=16+16*n+1
assert fs==len(G) and vs==len(V)
rows=[]
for q in p['checks']:
 items=[]
 for k,j,verts in q['actual_wood_internal_sample']:
  other=G[j];items.append(dict(first=[roles.get(v,('original_parent_vertex',v))for v in verts],second=[roles.get(v,('original_parent_vertex',v))for v in other],second_face_role=face_roles[j],original_triangle=k,original_other_face=j))
 rows.append(dict(diagonal=q['diagonal'],actual_total_contacts=q['actual_wood_internal_count'],actual_proof_sample_roles=items))
out=dict(source_world=phash(V),source_faces=fhash(F),actual_prior_receipt=hashlib.sha256((D/'floral-ap3-camellia-parent100-crown-v2-f188-dec29-proof.json').read_bytes()).hexdigest(),checks=rows);o=D/'floral-ap3-camellia-parent100-contact-roles-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest())
for q in rows:
 print(q['diagonal'],q['actual_total_contacts']);print([(x['first'][0],x['second_face_role'])for x in q['actual_proof_sample_roles']])
