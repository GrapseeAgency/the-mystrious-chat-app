"""Actual original Rhodo site4621 mature woody terminal spray was 3.45x
its real current parent cap, 12.09mm inside-axis base offset. Seat exact
original donor at actual living cap, preserve all old leaf geometry and
clock, taper only actual four existing neck circles to supported diameter.
Not derived from Cam donor; actual Rhodo source roles only."""
import numpy as np

def pose(V,cap,prior):
 V=np.asarray(V);cap=np.asarray(cap);prior=np.asarray(prior);assert len(V)>32 and len(cap)>2
 C=cap.mean(0);t=C-prior.mean(0);t/=np.linalg.norm(t);r=float(np.linalg.norm(cap-C,axis=1).max());centers=V[:32].reshape(4,8,3).mean(1);old=float(np.linalg.norm(V[:8]-centers[0],axis=1).max());factor=min(1.,.90*r/old);P=V.copy()
 for k,c in enumerate(centers):P[k*8:(k+1)*8]=c+(V[k*8:(k+1)*8]-c)*factor
 d=C-t*min(.00065,.35*r,.75*.90*r)-centers[0];P+=d
 assert np.max(np.abs(P[32:]-V[32:]-d))<1e-12
 return P,dict(actual_parent_cap_radius_m=r,actual_old_neck_radius_m=old,actual_new_neck_radius_m=old*factor,actual_new_ratio=old*factor/r,actual_original_donor_translation_m=d.tolist(),actual_original_four_center_offsets_exact=float(np.max(np.abs(P[:32].reshape(4,8,3).mean(1)-centers-d)))<1e-12)
