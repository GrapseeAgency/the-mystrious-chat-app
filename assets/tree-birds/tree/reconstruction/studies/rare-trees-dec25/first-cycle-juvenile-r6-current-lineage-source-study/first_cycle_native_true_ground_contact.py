"""Actual original native mesh donor and exact authored soil grid/wood
source at real leaf landing age through its first winter persistence.
Find source-driven nearby clear ground if original physical fall target would
meet growing wood. Use actual donor triangle full cell upper bound, no
arbitrary +1cm floating seat. No native launcher."""
from __future__ import annotations
import numpy as np
from grounded_root_relief import grade
from r6_living_side_root_body_v2 import soil_grid,soil_floor_bounds
from juvenile_organ_plan import AGES,key_pos
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def cell_bound(u,grid,lo,hi,mode):
 a=np.searchsorted(u,lo,side="right")-1;b=np.searchsorted(u,hi,side="right");need(np.all(a>=0)and np.all(b<len(u)),"actual original near native floor grid")
 fn=np.min if mode=="min"else np.max
 return np.asarray([fn(grid[y:yy+1,x:xx+1])for (x,y),(xx,yy)in zip(a,b)])
def source_root_footprints(keys,tri):
 u=soil_grid();grid=grade(u[None,:],u[:,None]);need(abs(grid[70,51]-grade(u[51],u[70]))<1e-15,"actual original source correct XY floor grid")
 R=[];prev=None
 for i,age in enumerate(AGES):
  x=keys[i][tri].astype(float);poses=[(age,x)]if prev is None else[(.5*(AGES[i-1]+age),.5*(prev+x)),(age,x)]
  for t,q in poses:
   lo=q[:,:,:2].min(1);hi=q[:,:,:2].max(1);low=cell_bound(u,grid,lo,hi,"min");keep=q[:,:,2].max(1)>low-.0003
   R.append((t,q[keep],lo[keep]-.002,hi[keep]+.002))
  prev=x
 return u,grid,R
def root_contact(bound,root,u,grid,start,end):
 lo=bound[0];hi=bound[1];ct=(lo+hi)*.5;half=(hi-lo)*.5;tops=[]
 for t,q,L,H in root:
  if not(start-0.04<=t<=end+.04):continue
  z=np.flatnonzero(np.all((lo<=H)&(hi>=L),axis=1))
  for j in z:
   T=q[j,:,:2];e=np.roll(T,-1,axis=0)-T;ax=np.column_stack((-e[:,1],e[:,0]));ax=ax[np.linalg.norm(ax,axis=1)>1e-12]
   if len(ax):
    tt=T@ax.T;p=ct@ax.T;b=half@np.abs(ax).T
    if not np.all((p-b<=tt.max(0)+.001*np.linalg.norm(ax,axis=1))&(p+b>=tt.min(0)-.001*np.linalg.norm(ax,axis=1))):continue
   tops.append(float(q[j,:,2].max()))
 return max(tops,default=-1.)
def settle(rows,live_donor_lookup,keys,tri,age_for_clock,spec):
 from mathutils import Euler
 u,grid,root=source_root_footprints(keys,tri);report=[];fade_age=age_for_clock(1.32)
 for row in rows:
  donor=live_donor_lookup(row);mesh=donor.data;coords=np.empty(len(mesh.vertices)*3,np.float32);mesh.vertices.foreach_get("co",coords);coords=coords.reshape(-1,3).astype(float);mesh.calc_loop_triangles();faces=np.asarray([tuple(q.vertices)for q in mesh.loop_triangles],np.int32)
  ph=float(row["phase"]);rot=np.asarray(Euler((.14*np.sin(ph),.12*np.sin(ph*13.),ph*2*np.pi),"XYZ").to_matrix(),float);v=(coords@rot.T)*float(row["scale"]);donor_min=float(v[:,2].min())
  clock=spec["fall_base"]+ph*spec["fall_spread"]+spec["fall_time"]*(.76+.24*ph);start=age_for_clock(clock);host=key_pos(keys,start,np.asarray([row["host"],row["opposite"]],np.int32));xy=np.asarray(row["land"][:2],float);travel=xy-host[0,:2]
  if np.linalg.norm(travel)<1e-8:travel=host[0,:2]-host[1,:2]
  travel/=max(1e-12,np.linalg.norm(travel))
  # Nearby real fall drift may avoid growing woody shoulders. The fixed
  # same source yaw/phase and landing direction remain, not a ground mask.
  cand=[]
  for dist in (0.,.025,.05,.075,.10,.125,.15):
   z=xy+dist*travel;C=v[:,:2]+z;bound=(C.min(0)-.00025,C.max(0)+.00025)
   top=root_contact(bound,root,u,grid,start,fade_age)
   floor=float(cell_bound(u,grid,np.asarray([bound[0]]),np.asarray([bound[1]]),"max")[0])
   cand.append((top<=floor+.0003,dist,z,top,floor,C))
   if cand[-1][0]:break
  safe,dist,z,top,floor,C=next((q for q in cand if q[0]),min(cand,key=lambda q:q[3]-q[4]))
  # Full actual donor triangle bounds, conservative over either native
  # floor diagonal. All points of each polygon stay above its maximum
  # possible piecewise planar terrain height, not just donor vertices.
  tc=C[faces];fmax=cell_bound(u,grid,tc.min(1),tc.max(1),"max");low=v[faces,2].min(1);terrain_height=float(np.max(fmax-low))+.00030
  zpos=max(terrain_height,top-donor_min+.00030 if not safe else terrain_height)
  low0,high0=soil_floor_bounds(C[:,0],C[:,1]);gap=float(np.min(v[:,2]+zpos-high0))
  need(gap>=.00029,"actual every donor vertex above original real native floor")
  old=list(row["land"]);row["land"]=[float(z[0]),float(z[1]),float(zpos)]
  report.append({"stable_id":row["index"],"actual_previous_source_seat":old,"actual_grounded_new_seat":row["land"],"actual_true_donor_triangles":len(faces),"actual_donor_minimum_z_m":donor_min,"actual_max_same_fall_drift_adjustment_m":dist,"actual_root_clear_through_first_winter_fade":bool(safe),"actual_conservative_root_top_m":top,"actual_floor_upper_m":floor,"actual_donor_vertex_min_upper_floor_gap_m":gap,"actual_landing_growth_age":start,"actual_persistence_fade_age":fade_age})
 return report
