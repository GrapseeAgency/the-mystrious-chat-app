"""Strict affected-face collision gate over the whole original native mesh.
The exact old native mesh fan triangles and original shared-index exclusions
are retained. Search all foreign faces against the affected branch envelopes,
not merely the selected local neighborhood. Same strict edge/triangle test as
the earlier original local gate. No writes or native process.
"""
import numpy as np
from grounded_root_relief import need
def fan_triangles(offsets,flat):
 off=np.asarray(offsets,dtype=np.int32);v=np.asarray(flat,dtype=np.int32);length=off[1:]-off[:-1];need(np.min(length)>=3 and np.max(length)==42 and np.count_nonzero(length==42)==2 and off[0]==0 and off[-1]==len(v),"actual bounded original face fan index topology")
 rows=[];fs=[]
 for j in range(1,int(length.max())-1):
  ff=np.flatnonzero(length>j+1).astype(np.int32);o=off[ff]
  rows.append(np.column_stack((v[o],v[o+j],v[o+j+1])).astype(np.int32));fs.append(ff)
 return np.concatenate(rows),np.concatenate(fs)
def screen_with_prepared(xyz,tri,face,affected,pre=None):
 if len(affected)==0:return {"changed_triangles":0,"foreign_candidate_triangles":0,"candidate_pairs":0,"strict_cross_pairs":0,"strict_face_pairs":[]}
 # Precomputed global xyz/triangle bounding boxes can be reused across
 # anatomically distinct primary branch neighborhoods, all exact same xyz.
 if pre is None:
  p=xyz[tri].astype(np.float64);mn=p.min(axis=1);mx=p.max(axis=1)
 else:p,mn,mx=pre
 mark=np.zeros(len(xyz),dtype=bool);mark[np.asarray(affected,dtype=np.int32)]=True
 changed=np.any(mark[tri],axis=1);ids=np.flatnonzero(changed)
 if not len(ids):return {"changed_triangles":0,"foreign_candidate_triangles":0,"candidate_pairs":0,"strict_cross_pairs":0,"strict_face_pairs":[]}
 lo=mn[ids].min(axis=0);hi=mx[ids].max(axis=0)
 group=np.flatnonzero(np.all((mx>=lo)&(mn<=hi),axis=1));pairs=[]
 for a in ids:
  b=group[np.all((mx[group]>=mn[a])&(mn[group]<=mx[a]),axis=1)]
  b=b[(b!=a)&~(changed[b]&(b<a))]
  b=b[~np.any(tri[a,:,None]==tri[b,None,:],axis=(1,2))]
  if len(b):pairs.append(np.column_stack((np.full(len(b),a,np.int32),b)))
 ij=np.concatenate(pairs,axis=0) if pairs else np.empty((0,2),np.int32);ij.sort(axis=1)
 a=p[ij[:,0]];b=p[ij[:,1]];hit=np.zeros(len(ij),bool)
 for x,y in ((a,b),(b,a)):
  for k in range(3):
   o=x[:,k];d=x[:,(k+1)%3]-o;e1=y[:,1]-y[:,0];e2=y[:,2]-y[:,0]
   h=np.cross(d,e2);det=np.einsum("ij,ij->i",e1,h);sel=np.abs(det)>1e-12;inv=np.zeros(len(det));inv[sel]=1/det[sel];ss=o-y[:,0]
   u=inv*np.einsum("ij,ij->i",ss,h);q=np.cross(ss,e1);vv=inv*np.einsum("ij,ij->i",d,q);tt=inv*np.einsum("ij,ij->i",e2,q)
   hit|=sel&(u>1e-5)&(vv>1e-5)&(u+vv<1.-1e-5)&(tt>1e-5)&(tt<1.-1e-5)
 cross=sorted(set(tuple(sorted(map(int,q))) for q in face[ij[hit]]))
 return {"changed_triangles":len(ids),"foreign_candidate_triangles":len(group),"candidate_pairs":len(ij),"strict_cross_pairs":int(hit.sum()),"strict_face_pairs":[list(q) for q in cross]}
def audit(xyz,tri,face,layout,changed):
 # All true local branch neighborhoods union; duplicate pair counts may
 # be repeated in individual rows, never mistaken as independent faces.
 p0=xyz[tri];active=np.any((p0[:,1]!=p0[:,0])|(p0[:,2]!=p0[:,0]),axis=1)
 # Exactly point-collapsed triangles have zero directed segment and face
 # determinants in both orders under the unchanged strict test. Remove
 # only these mathematical zero cases, not near-degenerate or line faces.
 inactive=int((~active).sum());tri=tri[active];face=face[active];p=p0[active].astype(np.float64);del p0
 mn=p.min(axis=1);mx=p.max(axis=1);rows=[]
 for q in layout:
  own=np.unique(np.r_[q["rings"][:q["free_prefix_rings"]].reshape(-1),q["collars"].reshape(-1)])
  X=np.intersect1d(changed,own[own>=0]);r=screen_with_prepared(xyz,tri,face,X,(p,mn,mx));rows.append({"axis":q["axis"],"exact_point_collapsed_faces_skipped":inactive,**r})
 return rows
