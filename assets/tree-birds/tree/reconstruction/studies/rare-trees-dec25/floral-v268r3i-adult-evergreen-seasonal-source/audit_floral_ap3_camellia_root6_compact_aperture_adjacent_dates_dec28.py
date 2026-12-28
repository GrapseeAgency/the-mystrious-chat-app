"""Actual Cam f115 compact root6 aperture: local triangle evidence only."""
import ast,hashlib,json,sys,math,struct
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
P=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';assert sha(P)=='28ddba0803fc8eec27664d7d8c4f8fd72c440661aebd19c7ba08df785ce1a8b6'
names={'triangles','tri_contact','patch_contact','poshash','facehash','exposed_metrics'};nodes=[n for n in ast.parse(P.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names];assert {n.name for n in nodes}==names
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(P)+' exact prior strict contact predicates','exec'))
prior=D/'floral-ap3-camellia-root6-aperture-extent-dec28-proof.json';assert sha(prior)=='ea6341ecff152d831295ea75f769ecd1573e1c35057b6c991171f02cd0b5c015'
sys.path.insert(0,str(E));from plant_graph import graph,depth_fraction
from vascular_skin_final import Skin
from floral_ap3_juvenile_root_transition_dec28 import transition,topology
from floral_ap3_camellia_root6_compact_aperture_dec28 import compact_skin
cfg,axes,sites=graph('camellia-japonica');s=Skin(cfg,axes,'camellia-japonica');c,restored,bridge,original_ids=compact_skin(s)
prior_local=D/'floral-ap3-camellia-root6-compact-aperture-dec28-proof.json';assert sha(prior_local)=='9f3488eae2757d6ed3e57ee1f500352fad814cc7eec8516de4025af22d7f6880'
date_rows=[]
def key(p,f):return tuple(p[j]for j in f)
for frame in(105,125):
 raw=s.positions(frame);b=cfg['base_radius']*depth_fraction(axes[0],frame);base=transition(s,raw,frame,b);pts=c.positions(frame);assert pts[:len(raw)]==raw
 new=transition(c,pts,frame,b)
 oldpatch=[f for f in base.faces if any(v<len(raw)and s.descriptors[v][0]==0 for v in f)and any(v<len(raw)and s.descriptors[v][0]==6 for v in f)]
 assert len(oldpatch)==40
 newpatch=restored+bridge;newkeys={key(new.points,f)for f in newpatch};oldkeys={key(base.points,f)for f in oldpatch}
 A=[(j,f)for j,f in enumerate(base.faces)if key(base.points,f)not in oldkeys]
 B=[(j,f)for j,f in enumerate(new.faces)if key(new.points,f)not in newkeys]
 assert {key(base.points,f)for j,f in A}=={key(new.points,f)for j,f in B}
 rows=[]
 for d in(0,1):
  old=patch_contact(base.points,oldpatch,A,d);candidate=patch_contact(new.points,newpatch,B,d)
  oldoutside={key(base.points,base.faces[j])for j in old['outside_face_contact_ids']};newoutside={key(new.points,new.faces[j])for j in candidate['outside_face_contact_ids']}
  verts=np.asarray(new.points)[[t for f in newpatch for t in triangles(f,d)]]
  normals=np.cross(verts[:,1]-verts[:,0],verts[:,2]-verts[:,0]);degenerate=int(np.sum(np.linalg.norm(normals,axis=1)<1e-13))
  pass_local=not(newoutside-oldoutside)and candidate['self_contacts']<=old['self_contacts']and degenerate==0
  rows.append(dict(diagonal=d,old=old,candidate=candidate,new_outside_contact_count=len(newoutside-oldoutside),degenerate_triangles=degenerate,pass_local=pass_local))
  print('CAM actual root aperture adjacent date',frame,d,pass_local,flush=True)
 parent=sorted({v for f in bridge for v in f if c.descriptors[v][0]==0});ap=max(pts[v][2]for v in parent)-min(pts[v][2]for v in parent)
 date_rows.append(dict(frame=frame,actual_old_vertices_exact=len(raw),outside_coordinate_faces_exact=len(A),new_aperture_height_m=ap,new_raw_sha256=poshash(new.points),new_faces_sha256=facehash(new.faces),checks=rows))
receipt=dict(scope='actual Cam root6 compact appendix local source at two independent nearby dates, not full-life clearance',prior_local_sha256=sha(prior_local),audit_sha256=sha(Path(__file__)),source_sha256=sha(D/'floral_ap3_camellia_root6_compact_aperture_dec28.py'),dates=date_rows,pass_local=all(r['pass_local']for a in date_rows for r in a['checks']),native_acceptance=False)
o=D/'floral-ap3-camellia-root6-compact-aperture-adjacent-dates-dec28-proof.json';assert not o.exists();o.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print(receipt['pass_local'],sha(o),flush=True)
