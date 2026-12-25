"""Vectorized exact sampled strict nonshared native triangle crossings for spur body candidate.

The full exact foreign native polygon AABBs are a broad phase only; putative
pairs then use the same strict nonadjacent triangle edge/interior crossing
predicate as the rooted source gate, against original or simultaneous new
geometry respectively. Preserve all source topology, no native launch or render.
"""
from __future__ import annotations
import numpy as np
import scipy
from scipy.spatial import cKDTree
from hashlib import sha256
def need(q,m):
 if not bool(q):raise RuntimeError(m)
def digest(a):return sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def boxes(v,off,flat):
 q=v[flat];return np.minimum.reduceat(q,off[:-1],axis=0),np.maximum.reduceat(q,off[:-1],axis=0)
def sphere(lo,hi):
 return (lo.astype(np.float64)+hi.astype(np.float64))*.5,np.linalg.norm((hi.astype(np.float64)-lo.astype(np.float64))*.5,axis=1)
def local_safe(v):
 v=v.astype(np.float64);c=v.mean(axis=2);q=v-c[:,:,None,:];r=np.linalg.norm(q,axis=3)
 direct=c[:,2]-c[:,0];n=np.linalg.norm(direct,axis=1);d=direct/np.maximum(n[:,None],1e-14)
 s=np.einsum("nrjc,nc->nrj",v,d)
 ok=(n>1e-8)&(r.min(axis=(1,2))>1e-9)&(s[:,0].max(axis=1)+1e-7<s[:,1].min(axis=1))&(s[:,1].max(axis=1)+1e-7<s[:,2].min(axis=1))
 edge=np.roll(v,-1,axis=2)-v
 sign=np.einsum("nrjc,nc->nrj",np.cross(edge,np.roll(edge,-1,axis=2)),d)
 ok&=np.all((sign.min(axis=2)>1e-12)|(sign.max(axis=2)<-1e-12),axis=1)
 unit=q/np.maximum(r[:,:,:,None],1e-14)
 ok&=np.min(np.sum(unit[:,:-1]*unit[:,1:],axis=3),axis=(1,2))>=.70
 return ok
def flatten(lists):
 sizes=np.array([len(q) for q in lists],dtype=np.int64)
 if not sizes.sum():return np.empty(0,dtype=np.int64),np.empty(0,dtype=np.int64)
 return np.repeat(np.arange(len(lists),dtype=np.int64),sizes),np.concatenate(lists).astype(np.int64,copy=False)
def triangles(off,flat):
 sizes=np.diff(off)-2;need(np.all(sizes>=1),"actual native polygons at least triangles")
 idx=np.r_[0,np.cumsum(sizes,dtype=np.int64)];base=np.repeat(off[:-1],sizes)
 step=np.arange(idx[-1],dtype=np.int64)-np.repeat(idx[:-1],sizes)
 t=np.column_stack((flat[base],flat[base+step+1],flat[base+step+2])).astype(np.int32)
 return t,idx,sizes
def strict_triangle(a,b):
 # Same existing proper edge/interior crossing predicate, both directions,
 # excluding tangential/coplanar and topologically shared-index pairs.
 hit=np.zeros(len(a),dtype=bool)
 for x,y in ((a,b),(b,a)):
  for k in range(3):
   o=x[:,k];d=x[:,(k+1)%3]-o;e1=y[:,1]-y[:,0];e2=y[:,2]-y[:,0]
   h=np.cross(d,e2);det=np.einsum("ij,ij->i",e1,h);sel=np.abs(det)>1e-12
   inv=np.zeros(len(det));inv[sel]=1/det[sel];s=o-y[:,0];u=inv*np.einsum("ij,ij->i",s,h);q=np.cross(s,e1);v=inv*np.einsum("ij,ij->i",d,q);tt=inv*np.einsum("ij,ij->i",e2,q)
   hit|=sel&(u>1e-5)&(v>1e-5)&(u+v<1.-1e-5)&(tt>1e-5)&(tt<1.-1e-5)
 return hit
def strict_face_pairs(A,B,t,off,counts,a_xyz,b_xyz):
 need(len(A)==len(B),"exact native changed/foreign polygon pair set")
 if not len(A):return np.zeros(0,dtype=bool)
 ca=counts[A];cb=counts[B];mass=ca*cb;rr=np.r_[0,np.cumsum(mass,dtype=np.int64)]
 j=np.repeat(np.arange(len(A),dtype=np.int64),mass);n=np.arange(rr[-1],dtype=np.int64)-np.repeat(rr[:-1],mass)
 ta=t[off[A[j]]+n//cb[j]];tb=t[off[B[j]]+n%cb[j]];keep=~np.any(ta[:,:,None]==tb[:,None,:],axis=(1,2))
 j=j[keep];ta=ta[keep];tb=tb[keep]
 a=a_xyz[ta].astype(np.float64);b=b_xyz[tb].astype(np.float64)
 bb=np.all(a.max(axis=1)>=b.min(axis=1),axis=1)&np.all(a.min(axis=1)<=b.max(axis=1),axis=1)
 result=np.zeros(len(A),dtype=bool)
 if bb.any():
  got=strict_triangle(a[bb],b[bb]);result[j[bb][got]]=True
 return result
def screen(original,new,layout,off,flat,requested):
 need(scipy.__version__=="1.17.0","exact source-only spatial dependency")
 ids=layout["ring_ids"];req=np.asarray(requested,dtype=bool)&layout["eligible"];diff=np.any(original!=new,axis=1)
 allowed=np.zeros(len(original),dtype=bool);allowed[ids[req,1:].reshape(-1)]=True
 need(not np.any(diff&~allowed),"only existing designated distal spur vertex changes")
 active=req&np.any(diff[ids[:,1:]],axis=(1,2))
 if not active.any():
  return req,{"requested_existing_spurs":int(req.sum()),"actively_changed_existing_spurs":0,"held_by_local_axial_or_ring_gate":0,"held_by_foreign_original_strict_triangle_crossing":0,"held_by_new_candidate_strict_triangle_crossing":0,"actual_candidate_foreign_polygon_bounds_pairs":0,"actual_candidate_candidate_polygon_bounds_pairs":0,"remaining_for_next_age_gate":int(req.sum()),"remaining_true_axis_ids_sha256":digest(layout["axis_ids"][req]),"original_shape_key_sha256":digest(original),"preliminary_candidate_sha256":digest(new),"scope":"No actual existing source coordinate changed at this source date."}
 owner=np.full(len(original),-1,dtype=np.int32);owner[ids.reshape(-1)]=np.repeat(np.arange(len(ids),dtype=np.int32),18)
 face_owner=np.maximum.reduceat(owner[flat],off[:-1]);surface=np.zeros(len(original),dtype=bool);surface[ids[active,1:].reshape(-1)]=True
 changed=np.logical_or.reduceat(surface[flat],off[:-1]);fids=np.flatnonzero(changed)
 order=fids[np.argsort(face_owner[fids],kind="stable")];uniq,start,count=np.unique(face_owner[order],return_index=True,return_counts=True)
 need(np.array_equal(uniq,np.flatnonzero(active)) and np.all(count==13),"existing exactly 13 body faces per physically changed genuine spur body")
 F=order.reshape(-1,13);lo,hi=boxes(original,off,flat);nl,nh=boxes(new,off,flat);scent,srad=sphere(lo,hi)
 # Axis aggregate bound for spatial lookup; exact individual native polygon
 # AABBs are then tested and real chronological IDs retained.
 aglo=nl[F].min(axis=1);aghi=nh[F].max(axis=1);cent,rad=sphere(aglo,aghi)
 local=local_safe(new[ids[uniq]]);foreign=np.zeros(len(uniq),dtype=bool);t,to,tc=triangles(off,flat);broad_pairs=0;new_pairs=0
 edges=[0.,.004,.010,.025,.060,.16,.42,1.2,4.,np.inf]
 for low,high in zip(edges[:-1],edges[1:]):
  static=np.flatnonzero((srad>=low)&(srad<high))
  if not len(static):continue
  tr=cKDTree(scent[static]);maxrad=float(srad[static].max());ix=np.flatnonzero(local&~foreign)
  for a in range(0,len(ix),256):
   bb=ix[a:a+256];lists=tr.query_ball_point(cent[bb],rad[bb]+maxrad+2e-7,workers=1);q,f=flatten(lists)
   if not len(q):continue
   q=bb[q];f=static[f]
   ok=(face_owner[f]!=uniq[q])&np.all(lo[f]<=aghi[q]+1e-7,axis=1)&np.all(hi[f]>=aglo[q]-1e-7,axis=1)
   q=q[ok];f=f[ok]
   for start0 in range(0,len(q),4096):
    a0=q[start0:start0+4096];b0=f[start0:start0+4096]
    mat=np.all(nl[F[a0]]<=hi[b0,None,:]+1e-7,axis=2)&np.all(nh[F[a0]]>=lo[b0,None,:]-1e-7,axis=2)
    j,h=np.nonzero(mat);broad_pairs+=len(j)
    hit=strict_face_pairs(F[a0[j],h],b0[j],t,to,tc,new,original)
    foreign[a0[j[hit]]]=True
 good=np.flatnonzero(local&~foreign);newbad=np.zeros(len(uniq),dtype=bool)
 if len(good)>1:
  tr=cKDTree(cent[good]);mr=float(rad[good].max())
  for i in range(0,len(good),256):
   a=good[i:i+256];left,right=flatten(tr.query_ball_point(cent[a],rad[a]+mr+2e-7,workers=1))
   if not len(left):continue
   aa=a[left];bb=good[right];keep=(bb>aa)&np.all(aglo[aa]<=aghi[bb]+1e-7,axis=1)&np.all(aghi[aa]>=aglo[bb]-1e-7,axis=1);aa=aa[keep];bb=bb[keep]
   for j in range(0,len(aa),512):
    x=aa[j:j+512];y=bb[j:j+512]
    lx=nl[F[x]][:,:,None,:];hx=nh[F[x]][:,:,None,:];ly=nl[F[y]][:,None,:,:];hy=nh[F[y]][:,None,:,:]
    mat=np.all(lx<=hy+1e-7,axis=3)&np.all(hx>=ly-1e-7,axis=3)
    k,aa,bb=np.nonzero(mat);new_pairs+=len(k)
    hit=strict_face_pairs(F[x[k],aa],F[y[k],bb],t,to,tc,new,new)
    newbad[x[k[hit]]]=True;newbad[y[k[hit]]]=True
 accepted=np.zeros(len(req),dtype=bool);accepted[uniq]=local&~foreign&~newbad
 accepted|=req&~active
 return accepted,{"requested_existing_spurs":int(req.sum()),"actively_changed_existing_spurs":int(active.sum()),"held_by_local_axial_or_ring_gate":int((~local).sum()),"held_by_foreign_original_strict_triangle_crossing":int((local&foreign).sum()),"held_by_new_candidate_strict_triangle_crossing":int(newbad.sum()),"actual_candidate_foreign_polygon_bounds_pairs":broad_pairs,"actual_candidate_candidate_polygon_bounds_pairs":new_pairs,"remaining_for_next_age_gate":int(accepted.sum()),"remaining_true_axis_ids_sha256":digest(layout["axis_ids"][accepted]),"original_shape_key_sha256":digest(original),"preliminary_candidate_sha256":digest(new),"scope":"Batched actual native polygon bounds establish eligible foreign candidates; strict nonshared-index edge/interior triangle crossings against actual original and concurrent proposed foreign tissue, same rooted-source strict predicate. No complete coplanar/tangential/continuous collision or native optical guarantee."}
