"""Actual Cam same-node petiole rest or continuous distal leaf pitch.
Original donor, stage clock, phyllotaxis site and source topology kept.
No native; physical candidate only."""
import math,collections
import numpy as np
from floral_ap3_camellia_live_owner_mount_table_dec28 import ray,unit

def seat_pose(P,skin,W,a,style):
 P=np.asarray(P);m=a['actual_mount'];axis=a['axis'];k,h=m['bracket'];frac=m['fraction'];idx=collections.defaultdict(list)
 for j,(i,k0,c)in enumerate(skin.descriptors):
  if i==axis:idx[k0].append(j)
 R=np.asarray([W[idx[j]]for j in range(len(skin.plans[axis]['us']))]);C=R.mean(1);center=(1-frac)*C[k]+frac*C[h];ring=(1-frac)*R[k]+frac*R[h];t=unit(C[min(h+1,len(C)-1)]-C[max(0,k-1)]if a['kind']=='upper'else C[h]-C[k]);rad=unit(np.asarray(m['radial'])-t*(np.asarray(m['radial'])@t));angle,relief=style;assert abs(angle)<=.70 and 0<=relief<=.85
 K=np.array(((0.,-t[2],t[1]),(t[2],0.,-t[0]),(-t[1],t[0],0.)));rot=np.eye(3)+math.sin(angle)*K+(1-math.cos(angle))*(K@K);r,rad=ray(ring,center,rot@rad,t);Q=(P-center)@rot.T+center;inset=m['inset_m']*(1-relief);target=center+rad*(r-inset);Q+=target-Q[:6].mean(0);assert np.linalg.norm(Q[:6].mean(0)-target)<1e-11
 return Q,dict(actual_seat_angle_rad=angle,original_station_bracket=[k,h],actual_seat_fraction=frac,actual_inset_m=inset,actual_polygon_radius_m=r)

def blade_pose(P,angle):
 P=np.asarray(P);Q=P.copy();base=P[:6].mean(0);pivot=P[12:18].mean(0);X=unit(pivot-base);V=P[18:]-pivot;U=V-(V@X)[:,None]*X;_,_,vt=np.linalg.svd(U,full_matrices=False);Y=unit(vt[0]-X*(vt[0]@X));Z=unit(np.cross(X,Y));L=float(np.max(V@X));assert L>0
 for i,v in enumerate(V,18):
  x,y,z=v@X,v@Y,v@Z;t=np.clip((x/L-.12)/.88,0,1);t=t*t*(3.-2.*t);p=angle*t;Q[i]=pivot+(x*math.cos(p)-z*math.sin(p))*X+y*Y+(x*math.sin(p)+z*math.cos(p))*Z
 assert np.array_equal(Q[:18],P[:18]);return Q,dict(actual_blade_pitch_rad=angle,actual_original_petiole_vertices_exact=18)
