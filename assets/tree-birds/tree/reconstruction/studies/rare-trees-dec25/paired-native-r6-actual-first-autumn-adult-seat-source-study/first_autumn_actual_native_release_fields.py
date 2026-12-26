"""First-autumn physical seat source for all original mature leaf rows.
Actual existing native FCurve inversion and exact stored key positions;
no adult-rest landing approximation, no physically impossible late-born
previous-year litter. Original source identity maintained. No native launch."""
from __future__ import annotations
import math,hashlib
import numpy as np
from grounded_root_relief import grade,need
from r6_living_side_root_body_v2 import soil_floor_bounds
from first_cycle_native_true_ground_contact import source_root_footprints,root_contact,cell_bound
AGES=(0.,.038,.083,.13,.18,.236,.29,.345,.404,.46,.516,.576,.635,.691,.748,.807,.86,.906,.955,1.)
RELEASE="first_autumn_release_origin";GROUND="first_autumn_ground_seat";ENABLE="first_autumn_release_enable"
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def sm(a,b,x):
 z=np.clip((x-a)/(b-a),0.,1.);return z*z*(3.-2.*z)
def curve_clock(scene,clock):
 ac=scene.animation_data.action;f=next(q for q in ac.fcurves if q.data_path=='["Season clock"]');g=next(q for q in ac.fcurves if q.data_path=='["Growth age"]');c=np.asarray(clock,dtype=np.float64);u,inv=np.unique(c,return_inverse=True);fs=np.empty(len(u),float);ages=np.empty(len(u),float)
 pts=[(float(x.co[0]),float(x.co[1]))for x in f.keyframe_points];X=np.asarray(pts,float)
 need(np.all(np.diff(X[:,1])>0) and f.evaluate(1.)<=u.min()<=u.max()<=f.evaluate(640.),"actual original monotone native season clock and first-year row phase")
 for i,x in enumerate(u):
  k=int(np.clip(np.searchsorted(X[:,1],x,side="right")-1,0,len(X)-2));lo,hi=X[k,0],X[k+1,0]
  for j in range(27):
   mid=(lo+hi)*.5
   if f.evaluate(mid)<x:lo=mid
   else:hi=mid
  t=(lo+hi)*.5;fs[i]=t;ages[i]=g.evaluate(t)
 return fs[inv],ages[inv]
def keypos(keys,ages,ids):
 i=np.clip(np.searchsorted(AGES,ages,side="right")-1,0,len(AGES)-2);out=np.empty((len(ids),3),float)
 for j in np.unique(i):
  use=np.flatnonzero(i==j);w=(ages[use]-AGES[j])/(AGES[j+1]-AGES[j]);out[use]=keys[j][ids[use]].astype(float)*(1-w[:,None])+keys[j+1][ids[use]].astype(float)*w[:,None]
 return out
def wind(x,age,t,H):
 # Actual exact original botanical_nodes.woodwind mathematical source.
 x=x.astype(float);X,Y,Z=x.T;by=np.clip(Z/H,0,1)**1.72;tender=.046*sm(.08,1.65,Z)*(1.-sm(.23,.53,age));w=.28*by+tender
 p=.63*np.sin(t*1.31-Z*.27+X*.40);s2=.25*np.sin(t*2.13+Y*.73-Z*.15);s3=.12*np.sin(t*3.12+X*.71+Y*.55);out=x.copy();out[:,0]+=w*(p+s2+s3);out[:,1]+=w*.42*np.sin(t*1.53-X*.70+Z*.24)
 return out
def actual_release_fields(scene,spec,keys,hosts,phase,birth,size,variants,donors,roottri):
 from mathutils import Euler
 phase=phase.astype(float);birth=birth.astype(float);size=size.astype(float);drop=spec["fall_base"]+phase*spec["fall_spread"];dt=spec["fall_time"]*(.76+.24*phase);frames,age=curve_clock(scene,drop);origin=wind(keypos(keys,age,hosts),age,frames/24.,spec["height"])
 en=sm(birth,birth+.071,age)*sm(.055,.175,origin[:,2]);active=size*en>.018
 land=np.column_stack((origin[:,0]+.87+.68*np.sin(17.2*phase)+.25*origin[:,2],origin[:,1]+.56*np.cos(16.3*phase),np.zeros(len(origin))))
 # Physical growing first-year wood may occupy a nominal ground seat.
 # The same true original soil/actual source root triangle envelope is
 # checked through the first winter. Only genuinely earlier release
 # candidates are physically seated; inactive future rows cannot become
 # historical litter.
 _,end_age=curve_clock(scene,np.asarray([1.32]));u,grid,root=source_root_footprints(keys,roottri);end_age=float(end_age[0]);rows=[]
 land[:,2]=grade(land[:,0],land[:,1])+.001 # never used for nonliving release rows.
 for i in np.flatnonzero(active):
  ph=float(phase[i]);dv,faces=donors[int(variants[i])];r=np.asarray(Euler((.14*math.sin(ph),.12*math.sin(ph*13.),ph*math.tau),"XYZ").to_matrix(),float);v=(dv@r.T)*(size[i]*en[i]);minz=float(v[:,2].min())
  oldxy=land[i,:2].copy();travel=oldxy-origin[i,:2];travel/=max(np.linalg.norm(travel),1e-12);_,fa=curve_clock(scene,np.asarray([drop[i]+dt[i]]));cands=[]
  for shift in (0.,.025,.05,.075,.10,.125,.15,.20):
   xy=oldxy+shift*travel;C=v[:,:2]+xy;bound=(C.min(0)-.00025,C.max(0)+.00025);floor=float(cell_bound(u,grid,np.asarray([bound[0]]),np.asarray([bound[1]]),"max")[0]);top=root_contact(bound,root,u,grid,float(fa[0]),end_age);clear=top<=floor+.0003;cands.append((clear,shift,xy,C,top,floor))
   if clear:break
  clear,shift,xy,C,top,floor=next((q for q in cands if q[0]),min(cands,key=lambda q:q[4]-q[5]))
  height=floor-minz+.00030;lo,hi=soil_floor_bounds(C[:,0],C[:,1]);gap=float(np.min(v[:,2]+height-hi))
  if gap>.0035:
   tc=C[faces];mx=cell_bound(u,grid,tc.min(1),tc.max(1),"max");height=float(np.max(mx-v[faces,2].min(1)))+.00030
  if not clear:height=max(height,top-minz+.0003)
  gap=float(np.min(v[:,2]+height-hi));need(gap>=.00029,"actual donor vertices clear native original floor upper bound")
  land[i]=[xy[0],xy[1],height];rows.append({"row":int(i),"root_clear":bool(clear),"real_fall_drift_shift_m":shift,"actual_donor_min_upper_floor_gap_m":gap})
 fields={RELEASE:origin.astype(np.float32),GROUND:land.astype(np.float32),ENABLE:en.astype(np.float32)}
 need(all(np.all(np.isfinite(x))for x in fields.values()),"actual intact original finite source")
 return fields,{"actual_first_year_eligible_rows":int(active.sum()),"actual_first_year_ineligible_rows":int((~active).sum()),"actual_first_drop_growth_range":[float(age.min()),float(age.max())],"actual_first_drop_frame_range":[float(frames.min()),float(frames.max())],"actual_new_source_field_sha256":{n:digest(x)for n,x in fields.items()},"actual_grounded_living_first_year_rows":rows,"actual_root_clear_landing_rows":sum(q["root_clear"]for q in rows),"actual_max_clear_floor_gap_m":max((q["actual_donor_min_upper_floor_gap_m"]for q in rows if q["root_clear"]),default=0.)}
