"""Actual source primary-collar repair candidate for Ginkgo and Sweetgum.

The current welded topology is closed, yet specific original native mature
collar shapes intersect the first child neck. Preserve the genuine parent
skin site and exact original sockets, outgoing branch direction, organ hosts,
all foreign child sockets and distal canopy. Move only a short unoccupied
proximal continuation along its true outgoing axis so the existing collar
rings taper into that same branch without crossing. No native launch.
"""
from __future__ import annotations
import hashlib
import numpy as np
from types import SimpleNamespace
from grounded_root_relief import smooth,need
SELECT={"ginkgo":(16,27,28,29,30,31),"sweetgum":(27,29,31,32,33,34,35)}
def digest(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def layout(meta,dense,off,flat,hosts,species):
 a0=meta["axes"][0];nv=int(dense.max())+1;owner=np.full(nv,-1,np.int32);parent=dense[meta["offset"][0]:meta["offset"][0]+a0["rings"]*a0["sides"]].reshape(a0["rings"],a0["sides"])
 for a in meta["axes"]:
  o=meta["offset"][a["id"]];z=dense[o:o+a["rings"]*a["sides"]];owner[z[z>=0]]=a["id"]
  for o in meta["collar_offsets"][a["id"]]:
   z=dense[o:o+a["sides"]];owner[z[z>=0]]=a["id"]
 rid=np.full(nv,-1,np.int32)
 for j,row in enumerate(parent):rid[row[row>=0]]=j
 host_mask=np.zeros(nv,bool);host_mask[hosts]=True
 nxt=np.arange(len(flat),dtype=np.int64)+1;nxt[off[1:]-1]=off[:-1];aa=flat;bb=flat[nxt]
 def faces_for(ix):
  mark=np.zeros(nv,dtype=np.int8);mark[ix]=1;return np.flatnonzero(np.add.reduceat(mark[flat],off[:-1])>0)
 out=[]
 for i in SELECT[species]:
  a=meta["axes"][i];need(a["order"]==1 and a["parent"]==0 and len(meta["collar_offsets"][i])==2,"exact original selected true primary branch")
  n=a["sides"];r=dense[meta["offset"][i]:meta["offset"][i]+a["rings"]*n].reshape(a["rings"],n);c=np.asarray([dense[o:o+n] for o in meta["collar_offsets"][i]])
  need(r.shape==(29,20) and c.shape==(2,20) and np.all(r[0]>=0) and np.all(c>=0),"actual existing source primary neck and two continuous collar loops")
  # Exact actual old zipper correspondence, not angle-guessing or rebuilding.
  ma=np.isin(aa,c[1])&np.isin(bb,r[0]);mb=np.isin(bb,c[1])&np.isin(aa,r[0])
  pp=np.unique(np.column_stack((np.r_[aa[ma],bb[mb]],np.r_[bb[ma],aa[mb]])),axis=0);need(len(pp)==n and len(np.unique(pp[:,0]))==n and len(np.unique(pp[:,1]))==n,"actual one-to-one source collar-to-first-ring edges")
  mp={int(x):int(y) for x,y in pp};end=np.array([mp[int(x)] for x in c[1]],np.int32)
  # Protect every original leaf, bud, pollen, fruit host and every secondary
  # or smaller branch socket on the selected same primary axis.
  z=r[r>=0];mark=np.zeros(nv,bool);mark[z]=True;protected=set()
  for f in faces_for(z):
   q=flat[off[f]:off[f+1]]
   if np.any(owner[q]!=i):protected.update(int(x) for x in q if mark[x])
  held=[j for j,row in enumerate(r) if any(host_mask[x] or int(x) in protected for x in row[row>=0])]
  lim=min(held,default=len(r)-1);need(lim>=3,"actual free existing branch-neck rings before original organ/other branch support")
  near=[]
  for f in faces_for(c[0]):
   q=flat[off[f]:off[f+1]];near.extend(int(x) for x in q if rid[x]>=0)
  near=np.unique(near);need(len(near)>=4,"actual parent mantle patch boundary")
  z0=rid[near];pr=parent[max(0,int(z0.min())-1):min(len(parent),int(z0.max())+2)]
  # Include all rings that will move, the next original fixed ring and the
  # source's actual adjacent parent mantle and other fixed junctions.
  z=np.unique(np.r_[r[:lim+1].reshape(-1),c.reshape(-1),pr.reshape(-1)]);z=z[z>=0]
  tris=[];face=[]
  for f in faces_for(z):
   q=flat[off[f]:off[f+1]]
   tris.extend((q[0],q[j],q[j+1]) for j in range(1,len(q)-1));face.extend([f]*(len(q)-2))
  # The actual existing first collar faces expose the original parent
  # socket perimeter and logical trunk cells. Recover that exact authored
  # rectangle without rebuilding the earlier tree or guessing angle.
  from cambial_geometry import patch_perimeter
  boundary=set(map(int,near));ka=int(z0.min());kb=int(z0.max());candidates=[]
  for jj in range(a0["sides"]):
   for w in range(1,8):
    per=patch_perimeter(ka,jj,kb-ka,w)
    if set(int(parent[x,y%a0["sides"]]) for x,y in per)==boundary:candidates.append((ka,jj,kb-ka,w))
  need(len(candidates)==1,"exact original parent socket perimeter rectangle")
  out.append({"axis":i,"start":float(a["start"]),"full":float(a["full"]),"rings":r,"collars":c,"target_end":end,"free_prefix_rings":int(lim),"parent_ring_map":parent,"original_parent_patch":candidates[0],"parent_boundary_vertices":near,"protected_socket_vertices":np.array(sorted(protected),np.int32),"triangles":np.asarray(tris,np.int32),"face_ids":np.asarray(face,np.int32)})
 return out,owner
def loop_radius(q,axis):
 q=q.astype(np.float64);r=q-q.mean(0);r-=((r@axis)[:,None]*axis)
 return float(np.sqrt(np.mean(np.sum(r*r,axis=1))))
def trunk_skin(meta,spec,age):
 """Only the exact original published trunk ring source, including its
 already removed parent socket interior samples. Never instantiate/build a
 new tree. Verify the surviving original source mantle at the actual key.
 """
 from cambial_geometry import CambialPlant
 q=object.__new__(CambialPlant);q.c=spec;q.is_g=spec["kind"]=="ginkgo";b=SimpleNamespace(**meta["axes"][0])
 q.axes=[b];q.childs={0:[SimpleNamespace(**a) for a in meta["axes"] if a["parent"]==0]};q.roff={0:0}
 q._radial=[];q._setup_radial();cc,ww,uu,vv=q._state(age)
 C=np.asarray(cc[0],np.float32);rs=np.asarray(ww[0],np.float32);U=np.asarray(uu[0],np.float32);V=np.asarray(vv[0],np.float32)
 from cambial_geometry import sm
 ids=q._idx;r=rs[ids]*(1.+q._mod*sm(.07,.82,age))
 xyz=(C[ids]+U[ids]*(r*q._cos)[:,None]+V[ids]*(r*q._sin)[:,None]).reshape(b.rings,b.sides,3)
 return q,b,xyz,(cc,ww,uu,vv)
def skin_sites(skin,rect,age,inset,sides):
 from cambial_geometry import patch_perimeter,scalar
 q,b,_,(cc,ww,uu,vv)=skin;k,j,a,w=rect;per=patch_perimeter(k,j,a,w);size=len(per);c0=k+a*.5;c1=j+w*.5;pts=[]
 for t in range(sides):
  u=t*size/sides;i=int(u);f=u-i;z,jj=per[i];zz,j1=per[(i+1)%size]
  if i==size-1:j1=per[0][1]
  fz=scalar(z,zz,f);fj=scalar(jj,j1,f)
  ins=float(inset) if np.ndim(inset)==0 else float(inset[t])
  pts.append(q._sample(b,scalar(c0,fz,ins),scalar(c1,fj,ins),age,cc,ww,uu,vv))
 return np.asarray(pts,dtype=np.float64)
def revise(original,layouts,meta,spec,age,extra=1.3,ratio_goal=2.0,policy=None,skin_cache=None):
 from cambial_geometry import sm,patch_perimeter
 need(original.dtype==np.float32,"exact original native age key")
 out=original.copy();witness=[];skin=skin_cache if skin_cache is not None else trunk_skin(meta,spec,age);_,_,trunk,_=skin;policy={} if policy is None else policy
 for q in layouts:
  i=q["axis"];r=q["rings"];c=q["collars"];end=q["target_end"];lim=q["free_prefix_rings"]
  C=np.asarray([original[row[row>=0]].astype(np.float64).mean(0) for row in r]);d=C[1]-C[0];length=float(np.linalg.norm(d));start=q["start"]
  raw=original[r[0]].astype(np.float64);old0=original[c[0]].astype(np.float64);old1=original[c[1]].astype(np.float64);end0=original[end].astype(np.float64)
  site0=(old0-.16*end0)/.84;site1=(old1-.64*end0)/.36
  site_error=float(np.max(np.abs(site0-site1)));need(site_error<1.6e-5,"actual original same parent skin blend")
  parent=q["parent_ring_map"];rect=q["original_parent_patch"];a,b,c0,w=rect;per=patch_perimeter(a,b,c0,w)
  xyz=np.asarray([trunk[x,y%parent.shape[1]] for x,y in per],dtype=np.float32);native=original[np.asarray([parent[x,y%parent.shape[1]] for x,y in per],dtype=np.int32)]
  err=float(np.max(np.abs(xyz-native)))
  if err>2e-6:continue
  live=sm(start,q["full"],age);old_inset=.55+.22*live
  actual_old=skin_sites(skin,rect,age,old_inset,len(end));site_match=float(np.max(np.abs(actual_old-site1)))
  need(site_match<1.6e-5,"exact actual sampled parent skin for original source collar")
  if age<=start or length<1e-6:
   # Before a branch exists, both filled collar rings really follow the
   # original curved parent mantle; no collapsed-cone dimple at bud site.
   out[c[0]]=skin_sites(skin,rect,age,.84*old_inset,len(end)).astype(np.float32)
   out[c[1]]=skin_sites(skin,rect,age,.36*old_inset,len(end)).astype(np.float32)
   witness.append({"axis":i,"growth":"prebirth continuous parent skin","native_parent_boundary_max_error_m":err,"native_old_parent_site_max_error_m":site_match,"actual_neck_shift_m":0.})
   continue
  d/=length;R=loop_radius(raw,d)
  if R<1e-9:continue
  station=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];L=float(station[lim])
  # Early child has small true radius but fixed original parent patch.
  # Shrink the inner physical skin samples; by adult the old source parent
  # mantle is recovered and only the already demonstrated axial taper moves.
  old_site_radius=loop_radius(actual_old,d);target_ratio=float(np.clip(ratio_goal*R/max(old_site_radius,1e-12),.035,1.))
  release=float(smooth(.24,.88,live))
  cfg=policy.get(i,{})
  scale=float(cfg.get("scale",release+(1.-release)*target_ratio));need(.02<=scale<=1.,"physical parent skin inset in observed patch")
  target_inset=old_inset*scale
  new_site=skin_sites(skin,rect,age,target_inset,len(end))
  neck=(raw-C[0])@d;site=(new_site-C[0])@d
  needed=max(.08*R,float(site.max()-neck.min()+.25*R));factor=float(cfg.get("factor",extra));cap=float(cfg.get("cap",.36));need(.7<=factor<=3. and .32<=cap<=.42,"positive bounded continuation along old child path")
  shift=min(cap*L,needed*factor);S=shift*d
  approx=new_site*.36+end0*.64;ratio=loop_radius(approx,d)/R
  alpha=float(cfg.get("alpha",np.clip(1.-.36*min(1.,1.08/max(ratio,1e-12)),.64,.91)));need(.55<=alpha<=.93,"physical continuous collar taper")
  for j in range(lim):
   ix=r[j];ix=ix[ix>=0];wt=1.-float(smooth(0.,L,station[j]));out[ix]=(original[ix].astype(np.float64)+wt*S).astype(np.float32)
  loft0=old0+.84*(new_site-actual_old)+.16*S
  loft1=old1+(1.-alpha)*(new_site-actual_old)+(alpha-.64)*(end0-actual_old)+alpha*S
  # Blend the exact curved skin annuli into the original living neck
  # outgrowth, based on the real source time and branch dimensions.
  together=float(cfg.get("blend",smooth(.025,.34,live)));need(0.<=together<=1.,"actual skin-to-loft continuous blend")
  p0=skin_sites(skin,rect,age,.84*target_inset,len(end));p1=skin_sites(skin,rect,age,.36*target_inset,len(end))
  out[q["collars"][0]]=((1.-together)*p0+together*loft0).astype(np.float32)
  out[q["collars"][1]]=((1.-together)*p1+together*loft1).astype(np.float32)
  need(np.array_equal(out[r[lim:][r[lim:]>=0]],original[r[lim:][r[lim:]>=0]]) and np.array_equal(out[q["protected_socket_vertices"]],original[q["protected_socket_vertices"]]),"unchanged original distal and foreign child collar/organ support")
  witness.append({"axis":i,"parent_patch":[int(v) for v in rect],"native_parent_boundary_max_error_m":err,"native_old_parent_site_max_error_m":site_match,"actual_old_site_inverse_max_error_m":site_error,"source_radius_m":R,"actual_neck_shift_m":shift,"old_skin_inset":old_inset,"new_skin_inset":target_inset,"growth_skin_loft_blend":together,"old_collar2_to_neck_RMS_ratio":loop_radius(old1,d)/R,"new_collar2_to_neck_RMS_ratio":loop_radius(out[q["collars"][1]],d)/R,"native_second_collar_blend":alpha,"actual_free_prefix_rings":lim})
 return out,witness

def revise_at_interpolated_key(original,q,meta,spec,left,right,t,policy=None,skins=None):
 """Piecewise source candidate at an actual native in-between age, using
 exact interpolated parent mantle instead of re-evaluating a nonlinear tree.
 Source-only. No original clock change or birth guess."""
 from cambial_geometry import sm,patch_perimeter
 age=(1.-t)*left+t*right
 # Original branch is already partially living at some original saved-key
 # intervals. Use actual measured original evaluated branch and interpolate
 # its literal original source live factors; do not collapse original support.
 live=(1.-t)*sm(q["start"],q["full"],left)+t*sm(q["start"],q["full"],right)
 sl,sr=skins if skins is not None else (trunk_skin(meta,spec,left),trunk_skin(meta,spec,right))
 out=original.copy();r=q["rings"];c=q["collars"];end=q["target_end"];lim=q["free_prefix_rings"];rect=q["original_parent_patch"];parent=q["parent_ring_map"]
 a,b,c0,w=rect;per=patch_perimeter(a,b,c0,w);boundary=np.asarray([parent[x,y%parent.shape[1]] for x,y in per],dtype=np.int32)
 xyz0=np.asarray([sl[2][x,y%parent.shape[1]] for x,y in per],np.float64);xyz1=np.asarray([sr[2][x,y%parent.shape[1]] for x,y in per],np.float64)
 xyz=((1.-t)*xyz0+t*xyz1).astype(np.float32);err=float(np.max(np.abs(xyz-original[boundary])));need(err<3e-6,"actual frozen-linear original parent mantle")
 def site(inset0,inset1=None):
  if inset1 is None:inset1=inset0
  return (1.-t)*skin_sites(sl,rect,left,inset0,len(end))+t*skin_sites(sr,rect,right,inset1,len(end))
 old0=original[c[0]].astype(np.float64);old1=original[c[1]].astype(np.float64);end0=original[end].astype(np.float64)
 a0=.55+.22*sm(q["start"],q["full"],left);a1=.55+.22*sm(q["start"],q["full"],right)
 actual_old=site(a0,a1);site1=(old1-.64*end0)/.36
 site_match=float(np.max(np.abs(actual_old-site1)));need(site_match<1.8e-5,"exact interpolated actual original source parent site")
 C=np.asarray([original[row[row>=0]].astype(np.float64).mean(0) for row in r]);d=C[1]-C[0];length=float(np.linalg.norm(d));raw=original[r[0]].astype(np.float64)
 if length<1e-6:
  pscale=float((policy or {}).get("prebirth",.025));need(.0005<=pscale<=.025,"small true source prebirth parent skin");out[c[0]]=site(pscale*.84*a0,pscale*.84*a1).astype(np.float32);out[c[1]]=site(pscale*.36*a0,pscale*.36*a1).astype(np.float32);return out,{"axis":q["axis"],"age":age,"live":live,"state":"original branch entirely collapsed","parent_err":err,"old_site_err":site_match}
 d/=length;R=loop_radius(raw,d);need(R>1e-9,"actual branch has finite native neck")
 station=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];L=float(station[lim]);cfg={} if policy is None else policy
 old_rad=loop_radius(actual_old,d);ratio_goal=2.
 target=float(np.clip(float(cfg.get("ratio_goal",ratio_goal))*R/max(old_rad,1e-12),float(cfg.get("min_scale",.025)),1.))
 rel=float(smooth(.24,.88,live))
 scale=float(cfg.get("scale",target if cfg.get("natural_nested",False) else rel+(1.-rel)*target));need(.0005<=scale<=1.,"physical parent skin sample")
 new_site=site(a0*scale,a1*scale)
 needed=max(.08*R,float(((new_site-C[0])@d).max()-((raw-C[0])@d).min()+.25*R))
 factor=float(cfg.get("factor",1.3));cap=float(cfg.get("cap",.36));need(.7<=factor<=3. and .32<=cap<=.42,"bounded original true continuation")
 shift=min(cap*L,needed*factor);S=shift*d
 approx=new_site*.36+end0*.64;ratio=loop_radius(approx,d)/R
 alpha=float(cfg.get("alpha",np.clip(1.-.36*min(1.,1.08/max(ratio,1e-12)),.64,.91)));need(.55<=alpha<=.93,"real tapered proximal collar")
 together=float(cfg.get("blend",smooth(.025,.34,live)));need(0.<=together<=1.,"physical branch emergence")
 for j in range(lim):
  ix=r[j];ix=ix[ix>=0];out[ix]=(original[ix].astype(np.float64)+(1.-float(smooth(0.,L,station[j])))*S).astype(np.float32)
 loft0=old0+.84*(new_site-actual_old)+.16*S
 loft1=old1+(1.-alpha)*(new_site-actual_old)+(alpha-.64)*(end0-actual_old)+alpha*S
 p0=site(.84*a0*scale,.84*a1*scale)
 inner=.36
 if cfg.get("natural_nested",False):inner=float(cfg.get("inner",np.clip(.84*1.04*R/max(loop_radius(p0,d),1e-12),.36,.78)))
 inner_arr=inner
 if "inner_corner" in cfg:
  center,width,minimum=cfg["inner_corner"];theta=np.arange(len(end),dtype=float);distance=np.abs((theta-center+len(end)*.5)%len(end)-len(end)*.5)
  inner_arr=inner+(minimum-inner)*(1.-np.asarray(smooth(0.,width,distance),dtype=float))
 p1=site(inner_arr*a0*scale,inner_arr*a1*scale)
 out[c[0]]=((1.-together)*p0+together*loft0).astype(np.float32)
 out[c[1]]=((1.-together)*p1+together*loft1).astype(np.float32)
 need(np.array_equal(out[r[lim:][r[lim:]>=0]],original[r[lim:][r[lim:]>=0]]) and np.array_equal(out[q["protected_socket_vertices"]],original[q["protected_socket_vertices"]]),"protected old branch socket/organ support")
 return out,{"axis":q["axis"],"age":age,"live":live,"parent_err":err,"old_site_err":site_match,"actual_neck_R":R,"actual_old_parent_R":old_rad,"actual_free_prefix_length":L,"shift_m":shift,"scale":scale,"alpha":alpha,"blend":together,"inner_skin_inset_factor":inner}

def allowed_axis_vertices(q):
 u=np.unique(np.r_[q["rings"][:q["free_prefix_rings"]].reshape(-1),q["collars"].reshape(-1)])
 return u[u>=0]
def revise_saved_key(original,layouts,meta,spec,age,hosts,species,skin_cache=None):
 """Final paired source rule applied to the existing 20 native key bank.
 No extra shape keys, clock, new branch, remesh, vertex indexing or support
 changes. Large lower Ginkgo scaffold keeps the original graduated loft.
 Thin ascending branches use real nested curved parent skin and taper.
 """
 need(tuple(q["axis"] for q in layouts)==SELECT[species],"exact original affected primary branch selection")
 skin=trunk_skin(meta,spec,age) if skin_cache is None else skin_cache
 out=original.copy();rows=[];allowed=[]
 for q in layouts:
  i=q["axis"];ix=allowed_axis_vertices(q);allowed.append(ix)
  if species=="ginkgo" and i==16:
   y,w=revise(original,[q],meta,spec,age,skin_cache=skin);w=w[0];w["mode"]="original wider primary graduated loft"
   # The one original last dormant .290 key precedes axis 16 actual
   # authored birth .30379. Tighten only that existing parent skin seat;
   # leaves/camera/earlier dates stay exact, and linear emergence is smooth.
   if age==.29:
    need("growth" in w and .3037<q["start"]<.3039,"actual original last dormant selected Ginkgo scaffold key")
    y,w=revise_at_interpolated_key(original,q,meta,spec,age,age,0.,policy={"prebirth":.001},skins=(skin,skin));w["mode"]="original wider primary final dormant parent skin seat"
  else:
   pp={"blend":0.,"ratio_goal":3.1,"natural_nested":True}
   if species=="sweetgum" and i in (32,34):pp.update(prebirth=.001,min_scale=.001)
   if species=="sweetgum" and i==35:pp["inner_corner"]=(18,4.,.10)
   y,w=revise_at_interpolated_key(original,q,meta,spec,age,age,0.,policy=pp,skins=(skin,skin));w["mode"]="nested actual curved parent mantle";w["source_policy"]=pp
  changed=np.flatnonzero(np.any(y!=original,axis=1));need(np.all(np.isin(changed,ix)),"axis local free real neck and two collar rings only")
  out[ix]=y[ix];rows.append(w)
 Z=np.concatenate(allowed);need(len(np.unique(Z))==len(Z),"disjoint original branch correction vertices");changed=np.flatnonzero(np.any(out!=original,axis=1))
 need(np.all(np.isin(changed,Z)) and np.array_equal(out[hosts],original[hosts]),"every actual original organ support stays byte-exact")
 return out,rows,changed
