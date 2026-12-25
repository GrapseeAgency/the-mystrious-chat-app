"""Additive ground-seated cambial root relief, using exact existing welded wood IDs.

The prior master, all topology, parent stations, actual organ IDs and all non-root
shape-key coordinates remain immutable. Only seven original root rings, their existing collar vertices and the contiguous
basal trunk contact field may move. Nothing is hidden or replaced with soil tricks.
"""
from __future__ import annotations
import hashlib,json,math
from pathlib import Path
import numpy as np
PRESETS={
 "ginkgo":{"visible_end":(.68,.43,.60,.37,.64,.48,.54),"top_radius":1.12,"buried_width":.49},
 "sweetgum":{"visible_end":(.70,.50,.63,.41,.59,.47,.71),"top_radius":1.05,"buried_width":.47}}
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def digest(data):return hashlib.sha256(data).hexdigest()
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
def grade(x,y):
 return .008*np.cos(.71*x+.48*y)-.008+.026*np.sin(.14*x)*np.sin(.12*y)-.016*(1-np.exp(-.22*(x*x+y*y)))
def heights(q):return q[:,2]-grade(q[:,0],q[:,1])
def norm(x):
 x=np.asarray(x,dtype=np.float64);length=np.linalg.norm(x);return x/max(length,1e-12)
def layout(meta,dense,offsets,indices):
 axes=meta["axes"];need([q["id"] for q in axes[:8]]==list(range(8)) and axes[0]["order"]==0 and all(a["order"]==-1 and a["parent"]==0 for a in axes[1:8]),"original trunk + seven roots")
 dense=np.asarray(dense,dtype=np.int32);offsets=np.asarray(offsets,dtype=np.int64);indices=np.asarray(indices,dtype=np.int32)
 need(offsets[0]==0 and offsets[-1]==len(indices) and np.all(np.diff(offsets)>=3),"original face topology")
 nv=int(np.max(dense))+1;need(nv==int(meta["witness"]["total_wood_vertices"]),"exact original dense addresses")
 nxt=np.arange(len(indices),dtype=np.int64)+1;nxt[offsets[1:]-1]=offsets[:-1]
 aa=indices;bb=indices[nxt];roots=[]
 for a in axes[1:8]:
  i=a["id"];n=a["sides"];r=a["rings"];o=meta["offset"][i]
  ids=dense[o:o+r*n].reshape(r,n)
  cols=np.stack([dense[e:e+n] for e in meta["collar_offsets"][i]])
  need(ids.shape==(13,14) and cols.shape==(2,14) and np.min(ids)>=0 and np.min(cols)>=0,"original intact root rings and two welded collars")
  last=cols[-1];ring=ids[0]
  m=(np.isin(aa,last)&np.isin(bb,ring));k=(np.isin(bb,last)&np.isin(aa,ring));pairs=np.unique(np.column_stack((np.r_[aa[m],bb[k]],np.r_[bb[m],aa[k]])),axis=0)
  need(len(pairs)==n and np.array_equal(np.sort(pairs[:,0]),np.sort(last)) and np.array_equal(np.sort(pairs[:,1]),np.sort(ring)),"exact actual collar/root transverse edge correspondence")
  link={int(x):int(y) for x,y in pairs};phase=[int(np.flatnonzero(ring==link[int(c)])[0]) for c in last]
  roots.append({"axis":i,"angle":a["angle"],"phase":a["phase"],"birth":a["start"],"mature":a["full"],"length_m":a["l"],"radius_m":a["radius"],"rings":ids.tolist(),"collars":cols.tolist(),"collar_to_first_ring":phase})
 allowed=np.asarray([j for q in roots for part in (q["rings"],q["collars"]) for row in part for j in row],dtype=np.int32)
 need(len(allowed)==7*(13+2)*14 and len(np.unique(allowed))==len(allowed),"only exact original root and collar member vertices")
 return roots,np.sort(allowed)
def cross_width(q,toward):
 center=q[:,:2].mean(axis=0);side=np.array([-toward[1],toward[0]],dtype=np.float64)
 return max(float(np.max(np.abs((q[:,:2]-center)@side))),1e-12)
def repose(original,roots,kind,allowed,trunk):
 need(kind in PRESETS and original.dtype==np.float32,"source float32")
 out=original.copy();pres=PRESETS[kind];iids=np.asarray(allowed,dtype=np.int32);q=original[iids].astype(np.float64);xy=q[:,:2];h=heights(q)
 sum_delta=np.zeros(len(q));weight=np.zeros(len(q))
 for root in roots:
  i=root["axis"];r=np.asarray(root["rings"],dtype=np.int32)
  orig=original[r].astype(np.float64);cent=orig.mean(axis=1);d=norm(cent[-1,:2]-cent[0,:2])
  if np.linalg.norm(d)<.99:continue
  ss=np.column_stack((cent[:,:2]@d,cent[:,:2]@np.array([-d[1],d[0]])))
  if np.any(np.diff(ss[:,0])<=1e-8):continue
  side=np.array([-d[1],d[0]]);width=np.asarray([cross_width(a,d) for a in orig])
  rad=width[0];active=float(smooth(.0008,.009,rad))
  if active<=0.:continue
  x=np.linspace(0.,1.,len(orig));p=xy@d;lateral=xy@side
  u=np.interp(p,ss[:,0],x);path=np.interp(p,ss[:,0],ss[:,1])
  original_heights=np.asarray([heights(a) for a in orig]);low=original_heights.min(axis=1);high=original_heights.max(axis=1)
  top0=max(0.,min(high[0]*.76,rad*pres["top_radius"]))
  tip=min(high[-1],-.001);e=pres["visible_end"][i-1];bury=rad*pres["buried_width"]
  target=np.where(x<=e,top0*np.maximum(0.,1.-x/e)**1.42,tip*smooth(e,1.,x))
  bottom=np.minimum(-bury*(1.-.26*x),target-.9*width)
  # One continuous affine grade map at each XY location, not a separate displaced
  # tube, and the same map is applied to nearby trunk and all collar vertices.
  k=np.clip((target-bottom)/np.maximum(high-low,1e-9),.42,1.12)
  shift=np.minimum(0.,bottom-k*low)
  # Smooth lateral field extends across the shared trunk/parent socket. The
  # complete deformation is a pointwise convex blend of monotone z maps.
  # This leaves XY unchanged, avoids roots growing into adjacent roots.
  lim=np.interp(p,ss[:,0],width)
  lim=np.maximum(lim,rad*.43)
  lat=np.abs(lateral-path)
  w=(1.-smooth(lim*1.05,lim*2.65,lat))*smooth(ss[0,0]*.45,ss[0,0]*.86,p)*active
  # Distal taper is a smooth horizontal transition into the exact original root.
  w*=1.-smooth(.72,.94,u)
  v=np.interp(p,ss[:,0],k);b=np.interp(p,ss[:,0],shift)
  # Preserve tissue above the affected basal root plane; preserve sufficient
  # deep soil below the shift. Slopes are strictly positive on all four pieces.
  H=max(high.max()+rad*.35,rad*2.7);F=max(H+rad*2.75,H*1.65)
  D=np.maximum(np.abs(b)*1.75,rad*1.25)
  atH=v*H+b;need(np.all(atH<F) and np.all(D+b>0.),"positive column-map slopes")
  y=np.where(h< -D,h,np.where(h<0.,-D+(D+b)*(h+D)/D,np.where(h<=H,v*h+b,np.where(h<F,atH+(F-atH)*(h-H)/(F-H),h))))
  sum_delta+=w*(y-h);weight+=w
 # Blend all root sector fields on each original XY column. This is a
 # monotone vertical function with constant weights within each XY column.
 delta=sum_delta/np.maximum(1.,weight)
 q[:,2]+=delta;out[iids]=q.astype(np.float32)
 # The original buried basal ngon is non-planar. Its old triangulation already
 # crosses one adjacent buried face at adulthood. Seat this existing cap on one
 # plane below its actual adjacent tissue, without adding faces or changing XY.
 # Keep exact dormant keys unchanged.
 if np.any(delta!=0.):
  cap=np.asarray(trunk[0],dtype=np.int32);need(np.all(cap>=0) and len(cap)==42,"exact original basal cap")
  rings=np.asarray(trunk[1:8],dtype=np.int32);rings=rings[rings>=0]
  rr=np.linalg.norm(out[cap,:2],axis=1).max();near=iids[(np.linalg.norm(out[iids,:2],axis=1)<=rr+.012)&(~np.isin(iids,cap))]
  under=np.unique(np.r_[rings,near]);need(len(under)>30,"existing buried support tissue")
  depth=min(float(out[cap,2].min()),float(out[under,2].min())-max(.0002,float(rr)*.008),float(np.min(grade(out[cap,0],out[cap,1])))-.003)
  out[cap,2]=np.float32(depth)
 return out
def report(before,after,roots):
 result=[]
 for r in roots:
  ids=np.asarray(r["rings"],dtype=np.int32);co=np.asarray(r["collars"],dtype=np.int32)
  def measure(v):
   hh=[heights(v[j]) for j in ids];h=[float(x.max()) for x in hh];low=[float(x.min()) for x in hh]
   p=v[ids].mean(axis=1);seg=np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1);d=np.r_[0,np.cumsum(seg)]
   last=max([j for j,t in enumerate(h) if t>.003],default=-1)
   return {"ring_max_above_grade_m":h,"ring_min_above_grade_m":low,"collar_min_above_grade_m":[float(heights(v[j]).min()) for j in co],"raised_ring_count":sum(t>.004 for t in low),"exposed_ring_count":sum(t>.003 for t in h),"exposed_centreline_length_m":float(d[max(0,last)]),"max_above_grade_m":max(h),"buried_tip_max_m":h[-1],"first_ring_width_m":2*cross_width(v[ids[0]],norm(p[1,:2]-p[0,:2]))}
  result.append({"axis":r["axis"],"prior":measure(before),"new":measure(after)})
 return result
def local_intersections(vertices,offsets,flat,allowed,basal):
 # Proper triangle edge/interior crossings among local root/collar and low trunk
 # faces. Excludes adjacent shared-index triangles and coplanar/tangent cases.
 # This is a bounded useful guard, not a full general mesh-intersection theorem.
 nv=len(vertices);mark=np.zeros(nv,dtype=bool);mark[np.r_[allowed,basal]]=True
 fs=np.flatnonzero(np.add.reduceat(mark[flat].astype(np.int8),offsets[:-1])>0)
 tris=[];face=[]
 for i in fs:
  q=flat[offsets[i]:offsets[i+1]]
  tris.extend([(q[0],q[k],q[k+1]) for k in range(1,len(q)-1)]);face.extend([i]*(len(q)-2))
 t=np.asarray(tris,dtype=np.int32);f=np.asarray(face);p=vertices[t].astype(np.float64);mn=p.min(axis=1);mx=p.max(axis=1);pairs=[]
 for lo in range(0,len(t),100):
  z=slice(lo,min(lo+100,len(t)));q=np.all((mx[z,None,:]>=mn[None,:,:])&(mn[z,None,:]<=mx[None,:,:]),axis=2)
  i,j=np.where(q);i=i+lo;valid=j>i;i,j=i[valid],j[valid]
  ok=~np.any(t[i,:,None]==t[j,None,:],axis=(1,2));pairs.extend(zip(i[ok],j[ok]))
 ij=np.asarray(pairs,dtype=np.int32);a=p[ij[:,0]];b=p[ij[:,1]];hit=np.zeros(len(ij),dtype=bool);above=np.zeros(len(ij),dtype=bool)
 for x,y in ((a,b),(b,a)):
  for k in range(3):
   o=x[:,k];d=x[:,(k+1)%3]-o;e1=y[:,1]-y[:,0];e2=y[:,2]-y[:,0]
   h=np.cross(d,e2);det=np.einsum('ij,ij->i',e1,h);sel=np.abs(det)>1e-12
   inv=np.zeros(len(det));inv[sel]=1/det[sel];s=o-y[:,0];u=inv*np.einsum('ij,ij->i',s,h);q=np.cross(s,e1);v=inv*np.einsum('ij,ij->i',d,q);tt=inv*np.einsum('ij,ij->i',e2,q)
   yes=sel&(u>1e-5)&(v>1e-5)&(u+v<1.-1e-5)&(tt>1e-5)&(tt<1.-1e-5)
   hit|=yes;pt=o+d*tt[:,None];above|=yes&(pt[:,2]>grade(pt[:,0],pt[:,1])+.001)
 return {"local_triangles":len(t),"candidates":len(ij),"strict_nonadjacent_cross_pairs":int(hit.sum()),"strict_above_grade_cross_pairs":int(above.sum()),"above_grade_face_ids":sorted(set(f[ij[above]].reshape(-1).tolist()))}

def original_trunk(meta,dense):
 a=meta["axes"][0];return dense[meta["offset"][0]:meta["offset"][0]+a["rings"]*a["sides"]].reshape(a["rings"],a["sides"])
def source_arrays(meta,dense,offs,flat):
 roots,root_ids=layout(meta,dense,offs,flat);trunk=original_trunk(meta,dense);target=np.unique(np.r_[root_ids,trunk[trunk>=0]]).astype(np.int32)
 return roots,root_ids,trunk,target
def verify_unchanged(a,b,target,organ_hosts):
 need(a.shape==b.shape and a.dtype==b.dtype==np.float32 and np.all(np.isfinite(b)),"same exact finite native key shape")
 diff=np.flatnonzero(np.any(a!=b,axis=1));need(np.all(np.isin(diff,target)) and not np.any(np.isin(diff,organ_hosts)),"no non-root/basal wood or exact original organ host coordinate changes")
 need(np.array_equal(a[:,:2],b[:,:2]),"no original horizontal root overlap or crown position alteration")
 return diff
