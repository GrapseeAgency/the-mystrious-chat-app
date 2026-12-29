"""Actual old terminal evergreen woody continuation is too thick for its
real parent cap. Reduce only existing radial neck/twig thickness as its
living support develops. Original centerline, all original leaf positions,
source tissue IDs, topology and scale/turnover clocks remain untouched."""
import numpy as np

def taper_existing_tube(local,parent_cap_radius):
 V=np.asarray(local,dtype=float);Q=V.copy();centers=V[:32].reshape(4,8,3).mean(1);R=float(np.linalg.norm(V[:8]-centers[0],axis=1).max());assert R>0 and parent_cap_radius>0
 factor=min(1.,.90*parent_cap_radius/R)
 # All four real original centerline sections and exact original taper
 # ratios preserved; no new geometry, no extending donor or shrinking leaves.
 for k,C in enumerate(centers):Q[8*k:8*k+8]=C+(V[8*k:8*k+8]-C)*factor
 assert np.array_equal(V[32:],Q[32:]);assert np.max(np.abs(Q[:32].reshape(4,8,3).mean(1)-centers))<1e-12
 return Q,factor
