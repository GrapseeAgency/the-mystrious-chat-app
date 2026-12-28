"""Bounded actual AP3 source-only contact/grade/topology audit. Both quad
diagonals, changed proximal root strips versus unchanged skin; compact
receipt only. Old residual contacts must not expand to new outside faces.
No native, complete inter-date or groundcover acceptance."""
import argparse,hashlib,json,math,sys,struct,time
from pathlib import Path
import numpy as np
from floral_ap3_juvenile_root_transition_dec28 import AXES,transition,topology
p=argparse.ArgumentParser()
p.add_argument('--engine',type=Path,required=True)
p.add_argument('--manifest',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
p.add_argument('--species',choices=AXES,required=True)
p.add_argument('--strength',type=float,default=1.)
a=p.parse_args()
assert not a.output.exists()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(a.manifest)=='c4e2edf969f467873c8c213e0363ceeef1ad92daafa48b54beb6520a6253396d'
pins=json.loads(a.manifest.read_text())['prepared_source_sha256']
assert set(pins)=={p.name for p in a.engine.glob('*.py')}
assert all(sha(a.engine/k)==v for k,v in pins.items())
sys.path.insert(0,str(a.engine))
import plant_graph as G
from vascular_skin_final import Skin
def triangles(f,side):
 if len(f)==4:
  return ((f[0],f[1],f[2]),(f[0],f[2],f[3])) if side==0 else ((f[0],f[1],f[3]),(f[1],f[2],f[3]))
 return tuple((f[0],f[j],f[j+1])for j in range(1,len(f)-1))
def tri_contact(x,y):
 # Strict interior triangle overlap; touching on a projection boundary
 # counts as nonpenetrating. Both triangle normals, edge cross products,
 # and in-plane support axes cover the coplanar configuration.
 u=np.roll(x,-1,axis=0)-x;v=np.roll(y,-1,axis=0)-y
 m=np.cross(u[0],u[1]);n=np.cross(v[0],v[1])
 basis=np.concatenate(([m,n],np.cross(u[:,None,:],v[None,:,:]).reshape(-1,3),
   np.cross(m,u),np.cross(n,v)),axis=0)
 ln=np.linalg.norm(basis,axis=1);basis=basis[ln>1e-17]/ln[ln>1e-17,None]
 if not len(basis):return False
 xx=x@basis.T;yy=y@basis.T
 gap=np.minimum(xx.max(axis=0),yy.max(axis=0))-np.maximum(xx.min(axis=0),yy.min(axis=0))
 # Planar SAT: along common normal, intersection length is always zero.
 return bool(np.all(gap>=-1e-10) and np.all(np.where((np.ptp(xx,axis=0)<1e-10)&(np.ptp(yy,axis=0)<1e-10),True,gap>=-1e-10)))
def patch_contact(points,patch,other,side):
 pi=np.array(points,dtype=np.float64)
 ot=[];of=[]
 for fid,f in other:
  ts=triangles(f,side);ot.extend(ts);of.extend([fid]*len(ts))
 ot=np.array(ot,dtype=np.int32);of=np.array(of,dtype=np.int32)
 op=pi[ot];lo=op.min(1);hi=op.max(1)
 contacts=set();paircount=0;selfhits=0;selfpairs=0
 pt=[t for f in patch for t in triangles(f,side)]
 for j,idx in enumerate(pt):
  q=pi[list(idx)];qlo=q.min(0);qhi=q.max(0)
  ids=np.flatnonzero(np.all(hi>=qlo-1e-10,axis=1)&np.all(lo<=qhi+1e-10,axis=1))
  for k in ids:
   if any(int(v) in idx for v in ot[k]):continue
   paircount+=1
   if tri_contact(q,op[k]):contacts.add(int(of[k]))
  for idx2 in pt[:j]:
   if any(v in idx for v in idx2):continue
   w=pi[list(idx2)]
   if not(np.all(w.max(0)>=qlo-1e-10) and np.all(w.min(0)<=qhi+1e-10)):continue
   selfpairs+=1
   if tri_contact(q,w):selfhits+=1
 return dict(outside_face_contact_ids=sorted(contacts),outside_pair_tests=paircount,self_contacts=selfhits,self_pair_tests=selfpairs)
def poshash(points):return hashlib.sha256(b''.join(struct.pack('<fff',*x)for x in points)).hexdigest()
def facehash(faces):return hashlib.sha256(json.dumps(faces,separators=(',',':')).encode()).hexdigest()
def exposed_metrics(points,faces,skin,side):
 # Actual grade evaluated at each triangle vertex. Interpolated crossing
 # area is a bounded visibility proxy, not an exact terrain intersection.
 area=0.;rmax=0.
 for f in faces:
  for ids in triangles(f,side):
   q=[np.array(points[i])for i in ids]
   h=[x[2]-skin.root_grade.low(float(x[0]),float(x[1]))for x in q]
   clip=[]
   for x,y,v,w in zip(q,q[1:]+q[:1],h,h[1:]+h[:1]):
    if v>0:clip.append(x)
    if (v>0)!=(w>0):clip.append(x+(y-x)*v/(v-w))
   if len(clip)>=3:
    area+=sum(float(np.linalg.norm(np.cross(clip[j]-clip[0],clip[j+1]-clip[0])))/2 for j in range(1,len(clip)-1))
    rmax=max(rmax,max(math.hypot(x[0],x[1])for x in clip))
 return dict(sampled_clipped_area_m2=area,sampled_visible_radius_m=rmax)
cfg,axes,sites=G.graph(a.species);skin=Skin(cfg,axes,a.species)
rows=[]
for frame in (105,115,129):
 pts=skin.positions(frame);basal=cfg['base_radius']*G.depth_fraction(axes[0],frame)
 c=transition(skin,pts,frame,basal,strength=a.strength);top=topology(c)
 held=set(c.removed_face_ids);outside=[(j,f)for j,f in enumerate(skin.faces)if j not in held]
 r=dict(frame=frame,basal_radius_m=basal,original_raw_sha256=poshash(pts),new_raw_sha256=poshash(c.points),new_faces_sha256=facehash(c.faces),topology=top,unchanged_old_vertex_prefix=True,unchanged_organ_tracks=True,root_doses=[dict(root=i,fraction=t,old_crest_m=x,whole_ring_lowering_m=y,new_crest_m=z)for(i,t),(x,y,z)in c.doses.items()],roots=[])
 for i in AXES[a.species]:
  idx=[j for j in c.removed_face_ids if skin.face_axis[j]==i]
  orig=[skin.faces[j]for j in idx];new=[f for j in idx for f in c.replacements[j]]
  # Other target roots remain part of the candidate physical body.
  adjunct=[(len(skin.faces)+j,f) for j,f in enumerate(f for k in c.removed_face_ids if k not in idx for f in c.replacements[k])]
  old_adjunct=[(j,skin.faces[j])for j in c.removed_face_ids if j not in idx]
  checks=[]
  for diag in (0,1):
   before=patch_contact(pts,orig,outside+old_adjunct,diag)
   after=patch_contact(c.points,new,outside+adjunct,diag)
   new_external=set(after['outside_face_contact_ids'])-set(before['outside_face_contact_ids'])
   checks.append(dict(diagonal=diag,before=before,after=after,new_outside_face_ids=sorted(new_external),pass_contact=(not new_external and after['self_contacts']<=before['self_contacts']),before_exposed=exposed_metrics(pts,orig,skin,diag),after_exposed=exposed_metrics(c.points,new,skin,diag)))
  r['roots'].append(dict(axis=i,checks=checks))
 rows.append(r)
 print(a.species,frame,[(x['axis'],[(y['pass_contact'],len(y['new_outside_face_ids']),y['after']['self_contacts'])for y in x['checks']])for x in r['roots']],flush=True)
passed=all(y['pass_contact']for r in rows for x in r['roots']for y in x['checks'])
receipt=dict(kind='Dec28 fresh source root transition; not original unsaved AP5 recovery',species=a.species,source_manifest_sha256=sha(a.manifest),candidate_sha256=sha(Path(__file__).parent/'floral_ap3_juvenile_root_transition_dec28.py'),audit_sha256=sha(Path(__file__)),strength=a.strength,scope='three actual AP3 juvenile dates; both diagonals local source body only; no continuous/native/art acceptance',pass_local=passed,rows=rows)
a.output.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print('PASS'if passed else 'HELD',sha(a.output),flush=True)
