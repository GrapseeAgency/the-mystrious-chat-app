"""Actual V4c original Rhodo donor4621 true current cap and neck. Both
original diagonals, unchanged full nearby visible leaf source and actual
host wood, direct original petiole support. Held if any newly intersecting
scope. No native or material acceptance."""
import ast,hashlib,json,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
q=D/'audit_floral_ap3_rhodo_actual_full_young_terminal_neck_and_crown_dec28.py';exec(compile(q.read_text().split('rows=[];leafs=[];gaps=[]')[0],str(q)+' exact full source arrays','exec'))
from floral_ap3_rhodo_terminal_4621_true_neck_dec28 import pose
from floral_ap3_exact_source_contact_bvh_dec28 import hits
pred=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py';assert sha(pred)=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7';nodes=[n for n in ast.parse(pred.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'tris','mesh_tri','bounded_gap'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(pred),'exec'))
p=D/'floral-ap3-rhodo-actual-full-young-terminal-neck-and-crown-dec28-proof.json';assert sha(p)=='d115c6211534fb6db21d1ac0d05d297e39979a6882610577da491a958fc8484a';meta=json.load(open(p))['actual_terminal_woody_donor_rows'][0];i=4621;a=3446;assert meta['site']==i and meta['host']==a and meta['actual_cap_ring']==15;g=exp['leaf-4621'];V=np.asarray(g['points']);F=g['faces'];cap=P[idx[a,15]];prior=P[idx[a,14]];Q,m=pose(V,cap,prior);assert abs(m['actual_old_neck_radius_m']/m['actual_parent_cap_radius_m']-meta['actual_child_parent_ratio'])<1e-12
lo=np.minimum(V.min(0),Q.min(0))-3e-6;hi=np.maximum(V.max(0),Q.max(0))+3e-6
wood=[f for f in root.faces if np.all(P[list(f)].max(0)>=lo)and np.all(P[list(f)].min(0)<=hi)];localhost={j for j,f in enumerate(wood)if all(v<len(skin.descriptors)and skin.descriptors[v][0]==a for v in f)}
rows=[]
for d in(0,1):
 A=mesh_tri(V,F,d);B=mesh_tri(Q,F,d);W=mesh_tri(P,wood,d);old,n0,_=hits(A,W,bounded_gap,3e-6);new,n1,_=hits(B,W,bounded_gap,3e-6);tube={j for j,f in enumerate(F)if set(f)<=set(range(32))};allowed={(x,y)for x,y in new if x in tube and y in localhost};held=new-old-allowed;peer=[]
 for key,x in exp.items():
  if key=='leaf-4621':continue
  U=np.asarray(x['points']);
  if np.any(U.max(0)<lo)or np.any(U.min(0)>hi):continue
  T=mesh_tri(U,x['faces'],d);o,t0,_=hits(A,T,bounded_gap,3e-6);z,t1,_=hits(B,T,bounded_gap,3e-6)
  if z-o:peer.append(dict(actor=key,added_pairs=[list(t)for t in sorted(z-o)]))
  n0+=t0;n1+=t1
 # True direct own foliage support from exact old source donor leaf pivots.
 import types
 oo=types.ModuleType('rho_terminal_actual_donor');src=(E/'organs.py').read_text();exec(compile(src.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),str(E/'organs.py'),'exec'),oo.__dict__);gg=oo.adult_annual_foliage_geo(True,cfg,sites[i]['variant'],Mats())[0];assert fhash(gg.f)==fhash(F)
 oldtube=mesh_tri(V,[F[j]for j in sorted(tube)],d);newtube=mesh_tri(Q,[F[j]for j in sorted(tube)],d);supports=[]
 for start,end,_ in gg.leaf_pivots:
  faces=[ff for ff in F if set(ff)<=set(range(start,min(start+18,end)))];assert faces
  o,_,_=hits(mesh_tri(V,faces,d),oldtube,bounded_gap,3e-6);z,_,_=hits(mesh_tri(Q,faces,d),newtube,bounded_gap,3e-6);supports.append(dict(original_start=start,old=len(o),candidate=len(z),retained=bool(z)or not o))
 pass_local=bool(allowed)and not held and not peer and all(r['retained']for r in supports);rows.append(dict(diagonal=d,actual_old_wood_pairs=len(old),actual_new_wood_pairs=len(new),actual_true_host_neck_contacts=len(allowed),actual_new_forbidden_wood_pairs=[list(t)for t in sorted(held)],actual_new_peer_pairs=peer,actual_petiole_supports=supports,actual_narrow_tests=n0+n1,pass_local=pass_local));print(d,pass_local,len(allowed),len(held),len(peer),flush=True)
out=dict(scope='Actual original Rhodo terminal cohort4621 true cap and supported living four-neck taper, old donor leaf geometry and clock fixed. Whole visible peer source AABB exact local; no native/full temporal.',prior_sha256=sha(p),source_sha256=sha(D/'floral_ap3_rhodo_terminal_4621_true_neck_dec28.py'),audit_sha256=sha(Path(__file__)),actual_old_world_sha256=phash(V),actual_new_world_sha256=phash(Q),actual_faces_sha256=fhash(F),actual_neck=m,checks=rows,pass_local=all(r['pass_local']for r in rows),native_acceptance=False)
o=D/'floral-ap3-rhodo-terminal-4621-true-neck-dec28-proof.json';assert not o.exists();o.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(o),out['pass_local'],flush=True)
