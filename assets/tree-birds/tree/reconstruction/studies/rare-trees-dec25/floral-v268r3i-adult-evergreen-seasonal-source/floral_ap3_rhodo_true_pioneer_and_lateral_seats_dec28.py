"""Actual Rhodo juvenile nodes lacking direct host support. Three genuine
pioneer clusters anchor to same original source station on actual current
polygon center. Original juvenile spray2290 emerges from true main bole
as same short lateral donor instead of parallel tube. Source only."""
import numpy as np,math,collections
from plant_graph import length_fraction
from floral_ap3_camellia_live_owner_mount_table_dec28 import ray,unit

def complete_station(skin,W,site,frame):
 a=site['axis'];u=site['station'];assert u<=length_fraction(skin.axes[a],frame)+1e-8;idx=collections.defaultdict(list)
 for j,(i,k,c)in enumerate(skin.descriptors):
  if i==a:idx[k].append(j)
 us=skin.plans[a]['us'];n=skin.plans[a]['n'];full={k:W[j]for k,j in idx.items()if len(j)==n};lo=max(k for k in full if us[k]<=u);hi=min(k for k in full if us[k]>=u);t=(u-us[lo])/(us[hi]-us[lo])if lo!=hi else 0.;R=(1-t)*full[lo]+t*full[hi];C=R.mean(0);a0=max([k for k in full if k<lo],default=lo);a1=min([k for k in full if k>hi],default=hi);T=unit(full[a1].mean(0)-full[a0].mean(0));return R,C,T,[lo,hi,t]

def pioneer(P,skin,W,site,frame,pivots):
 R,C,T,br=complete_station(skin,W,site,frame);base=np.asarray([P[lo:lo+6].mean(0)for lo,hi,*_ in pivots]).mean(0);Q=np.asarray(P)+(C-base)
 return Q,dict(original_station=site['station'],actual_host_ring_bracket=br,actual_common_base_world_m=C.tolist(),actual_rigid_translation_m=(C-base).tolist())

def lateral(P,skin,W,site,frame,angle=.86):
 R,C,T,br=complete_station(skin,W,site,frame);p=np.asarray(site['point']);radial=unit(np.array((p[0],p[1],0.))-T*(np.array((p[0],p[1],0.))@T));r,radial=ray(R,C,radial,T);base=P[:8].mean(0);axis=unit(P[8:16].mean(0)-base);target=unit(T*math.cos(angle)+radial*math.sin(angle));v=np.cross(axis,target);cos=float(axis@target);K=np.array(((0.,-v[2],v[1]),(v[2],0.,-v[0]),(-v[1],v[0],0.)));rot=np.eye(3)+K+K@K/(1.+cos);neck=float(np.linalg.norm(P[:8]-base,axis=1).max());inset=min(.00065,.4*r,.75*neck);seat=C+radial*(r-inset);Q=(P-base)@rot.T+seat;assert abs(np.linalg.det(rot)-1)<1e-9
 return Q,dict(original_station=site['station'],actual_host_ring_bracket=br,actual_lateral_angle_from_host_rad=angle,actual_true_bole_radius_m=r,actual_inset_m=inset,actual_new_base_world_m=seat.tolist())
