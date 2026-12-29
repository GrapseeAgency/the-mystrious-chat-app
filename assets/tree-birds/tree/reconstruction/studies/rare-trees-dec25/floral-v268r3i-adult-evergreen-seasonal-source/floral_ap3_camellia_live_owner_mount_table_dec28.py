"""Actual original living Cam branch-site owner targets from evaluated
new complete physical ring polygons. Preserve original leaf geometry,
source birth/scale/fade and wind rotation. True finite petiole center
placement, not an invented new site. Native/contact still separate."""
import numpy as np
from plant_graph import individual_leaf_radial,mounted_site_offset,length_fraction
def unit(x):
 x=np.asarray(x,dtype=float);return x/np.linalg.norm(x)
def ray(radius_polygon,center,radial,tangent):
 radial=np.asarray(radial);tangent=unit(tangent);radial=unit(radial-tangent*(radial@tangent));side=unit(np.cross(tangent,radial))
 section=np.column_stack(((radius_polygon-center)@radial,(radius_polygon-center)@side));hits=[]
 for a,b in zip(section,np.roll(section,-1,axis=0)):
  if a[1]*b[1]<=0 and abs(a[1]-b[1])>1e-12:
   t=-a[1]/(b[1]-a[1]);r=float(a[0]+t*(b[0]-a[0]))
   if r>0:hits.append(r)
 assert hits
 return min(hits),radial
def surface_mount(rings,us,site,base_local,petiole_world,petiole_radius,frame,axes,slug,individual):
 C=rings.mean(1);cap=next(k for k,u in enumerate(us)if u>=length_fraction(axes[site['axis']],frame))
 if frame>=axes[site['axis']].birth and length_fraction(axes[site['axis']],frame)>1e-6:cap=max(1,cap)
 if individual:
  u=site['station'];l=max(k for k,x in enumerate(us)if x<=u);h=min(k for k,x in enumerate(us)if x>=u);t=(u-us[l])/(us[h]-us[l])if h!=l else 0.
  # Exact source nominal station brackets existing complete physical
  # rings; at first emergence both can still be at the actual true tip.
  k,l2=l,h;assert h>=l
  tangent=C[min(h+1,len(C)-1)]-C[max(0,l-1)]
  if np.linalg.norm(tangent)<1e-9:tangent=np.asarray(site['tangent'])
  radial=np.asarray(individual_leaf_radial(site));center=(1-t)*C[k]+t*C[l2];ring=(1-t)*rings[k]+t*rings[l2]
  r,radial=ray(ring,center,radial,tangent);inset=min(.00065,r*.35)
  owner=center+radial*(r-inset)-base_local;return owner,dict(bracket=[k,l2],fraction=t,radius_m=r,inset_m=inset,actual_center=center.tolist(),radial=radial.tolist())
 # Real pioneer original petiole direction, current actual source centerline
 # physical nearest projection. No move to distant arbitrary actor origin.
 origin=np.asarray(site['point'])+np.asarray(mounted_site_offset(axes,site,slug,frame))+base_local;poss=[]
 for k in range(cap):
  d=C[k+1]-C[k];n=float(d@d)
  if n<1e-18:continue
  t=float(np.clip((origin-C[k])@d/n,0,1));q=C[k]+d*t;poss.append((float(np.linalg.norm(origin-q)),k,t,q))
 assert poss
 _,k,t,center=min(poss,key=lambda x:(x[0],x[1]));tangent=C[k+1]-C[k];ring=(1-t)*rings[k]+t*rings[k+1]
 r,radial=ray(ring,center,petiole_world,tangent);inset=min(.00065,.4*r,max(.000015,1.1*petiole_radius))
 owner=center+radial*(r-inset)-base_local
 return owner,dict(bracket=[k,k+1],fraction=t,radius_m=r,inset_m=inset,actual_center=center.tolist(),radial=radial.tolist())
