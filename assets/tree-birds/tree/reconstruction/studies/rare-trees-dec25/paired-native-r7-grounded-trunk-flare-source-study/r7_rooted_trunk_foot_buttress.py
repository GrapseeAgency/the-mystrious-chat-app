"""Actual rooted trunk and seven existing connected root collar sectors.
Broaden the original load-bearing cambial trunk foot at real basal elevations
into measured major native root directions, smooth continuous physical map.
Same original topology, stable donor hosts, deep root and all unrelated wood.
No soil cover, camera trick or added radial fins."""
import numpy as np,math
from grounded_root_relief import grade,smooth,need
def unit(x):return x/max(np.linalg.norm(x),1e-14)
def census(old,roots,trunk):
 centers=[];rs=[]
 for ids in trunk[:18]:
  q=old[ids[ids>=0]].astype(float);C=q.mean(0);rad=np.linalg.norm(q[:,:2]-C[:2],axis=1);h=q[:,2]-grade(q[:,0],q[:,1]);centers.append(C)
  rs.append({"centre":C.tolist(),"median_radius_m":float(np.median(rad)),"max_radius_m":float(rad.max()),"height_above_grade_m":float(np.median(h)),"remaining_native_ring_vertices":len(q)})
 rc=[]
 for r in roots:
  ids=np.asarray(r["rings"],np.int32);co=np.asarray(r["collars"],np.int32);q=old[ids].astype(float);c=q.mean(1);h=q[:,:,2]-grade(q[:,:,0],q[:,:,1]);D=unit(c[2,:2]-c[0,:2]);root_width=float(np.ptp((q[0,:,:2]-c[0,:2])@np.asarray([-D[1],D[0]])));row={"axis":r["axis"],"actual_native_root_direction":D.tolist(),"actual_native_first_root_ring_width_m":root_width,"actual_native_first_root_crest_m":float(h[0].max()),"actual_native_root_parent_radius_m":float(np.linalg.norm(c[0,:2]-np.asarray(centers[0])[:2])),"actual_native_existing_collar_mean_radii_m":[float(np.mean(np.linalg.norm(old[x,:2]-np.asarray(centers[0])[:2],axis=1)))for x in co]}
  rc.append(row)
 return rs,rc
def reshape(old,roots,trunk,hosts,age,species):
 out=old.copy();R,C=census(old,roots,trunk)
 if age<=.54:return out,{"changed":0,"actual_trunk_before":R,"actual_roots":C}
 # Actual physical trunk center at this original basal elevation.
 cen=np.asarray(R[0]["centre"],float)[:2];hr=np.asarray([q["height_above_grade_m"]for q in R]);radii=np.asarray([q["median_radius_m"]for q in R]);j=int(np.argmin(np.abs(hr-.19)));base=float(radii[j])
 if base<.035:return out,{"changed":0,"actual_trunk_before":R,"actual_roots":C}
 # Real growth-defined root radius vs trunk radius; no uniform giant
 # circular bulb. Major native root's relative footprint controls natural
 # irregular flared broader shoulder in its actual original direction.
 dirs=np.asarray([q["actual_native_root_direction"]for q in C]);ww=np.asarray([q["actual_native_first_root_ring_width_m"]for q in C]);hh=np.asarray([q["actual_native_first_root_crest_m"]for q in C]);load=(ww*hh);load/=max(float(load.max()),1e-9)
 # Protect every actual original donor host and all upper trunk rings.
 # No original deep root (station >=5) is allowed to move.
 ix=np.unique(np.r_[trunk[:18][trunk[:18]>=0],*[np.asarray(r["rings"],np.int32)[:5].reshape(-1)for r in roots],*[np.asarray(r["collars"],np.int32).reshape(-1)for r in roots]])
 need(not np.any(np.isin(ix,hosts)),"actual original donor host zone unaffected")
 q=old[ix].astype(float);xy=q[:,:2]-cen;rr=np.linalg.norm(xy,axis=1);D=xy/np.maximum(rr[:,None],1e-12);h=q[:,2]-grade(q[:,0],q[:,1]);align=np.maximum(0.,D@dirs.T);sectors=(align**10)@load;sectors/=max(1.,float(load.max()))
 # Near-grade broader trunk foot dies smoothly before real outer root
 # continuation. Physical horizontal map monotone and strongly bounded
 # for authentic wide root shoulder, no upturned thin spike.
 shoulder=(.070+.13*np.clip(sectors,0.,1.))*base
 # Adult natural irregular cambial foot rather than a vertical pole.
 vertical=smooth(-.22,-.045,h)*(1.-smooth(.075,.48,h))
 # Root main tissue has larger true body near trunk and only gradual
 # lateral extension; same actual root deep/outer body held.
 radial=smooth(.20*base,.58*base,rr)*(1.-smooth(1.20*base,2.48*base,rr))
 strength=float(smooth(.54,.94,age))*(1. if species=="ginkgo"else 1.06)
 shift=shoulder*vertical*radial*strength
 new=q.copy();new[:,:2]+=shift[:,None]*D;new[:,2]+=grade(new[:,0],new[:,1])-grade(q[:,0],q[:,1]);out[ix]=new.astype(np.float32)
 ch=np.flatnonzero(np.any(out!=old,axis=1));need(np.all(np.isin(ch,ix)) and not np.any(np.isin(ch,hosts)) and all(np.array_equal(out[np.asarray(r["rings"],np.int32)[5:]],old[np.asarray(r["rings"],np.int32)[5:]])for r in roots),"same actual original deep root, original hosts and unrelated native wood exact")
 nr,nc=census(out,roots,trunk)
 return out,{"changed":len(ch),"actual_max_flare_radial_m":float(np.max(shift)),"actual_basal_source_radius_m":base,"actual_max_source_growth_flare_ratio":float(np.max(shift)/base),"actual_trunk_before":R,"actual_trunk_after":nr,"actual_roots_before":C,"actual_roots_after":nc}
