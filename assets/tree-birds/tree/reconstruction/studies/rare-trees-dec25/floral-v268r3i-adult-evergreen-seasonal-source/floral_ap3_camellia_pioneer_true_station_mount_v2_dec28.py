"""Actual original Cam pioneer node anchoring. Old world-point nearest
projection collapses source .79 to cap and .24 to ring0 as branch grows.
Seat same original persistent station on true growing ring polygon,
retain original petiole direction and clock. Source only."""
import numpy as np
from plant_graph import length_fraction
from floral_ap3_camellia_live_owner_mount_table_dec28 import ray,surface_mount

def mount(rings,us,site,base_local,petiole_world,petiole_radius,frame,axes,slug):
 assert slug=='camellia-japonica' and site.get('interim') and not site.get('individual_upper')
 u=site['station'];front=length_fraction(axes[site['axis']],frame);assert u<=front+1e-8,(u,front,frame)
 if u<us[0]:
  # Actual nominal node inside original mixed welded collar, before first free ring. Preserve assessed seat; explicit collar hold, no absent ring invention.
  owner,meta=surface_mount(rings,us,site,base_local,petiole_world,petiole_radius,frame,axes,slug,False);meta['actual_original_persistent_station']=u;meta['actual_original_pre_first_free_ring_collar']=True;return owner,meta
 C=rings.mean(1);lo=max(k for k,x in enumerate(us)if x<=u);hi=min(k for k,x in enumerate(us)if x>=u);t=(u-us[lo])/(us[hi]-us[lo])if hi!=lo else 0.
 center=(1-t)*C[lo]+t*C[hi];R=(1-t)*rings[lo]+t*rings[hi];tangent=C[min(hi+1,len(C)-1)]-C[max(0,lo-1)]
 if np.linalg.norm(tangent)<1e-9:tangent=np.asarray(site['tangent'])
 r,rad=ray(R,center,petiole_world,tangent);inset=min(.00065,.4*r,max(.000015,1.1*petiole_radius));owner=center+rad*(r-inset)-base_local
 return owner,dict(bracket=[lo,hi],fraction=t,radius_m=r,inset_m=inset,actual_center=center.tolist(),radial=rad.tolist(),actual_original_persistent_station=u)
