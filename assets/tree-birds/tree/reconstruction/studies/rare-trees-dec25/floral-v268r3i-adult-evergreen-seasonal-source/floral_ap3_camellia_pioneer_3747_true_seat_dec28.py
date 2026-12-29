"""Seat four genuine old Camellia pioneer leaf donors onto their actual
current finite compact-shaft sections. Preserve actual source clocks,
actor IDs, old leaf petiole/lamina shape/orientation and physical axial
mount; translate the complete original donor only onto true bark surface,
using measured petiole outward direction and actual polygon section.
"""
import numpy as np
TARGETS={3747}
def seat(skin,points,axis,world):
 assert axis==2610
 us=skin.plans[axis]['us'];n=skin.plans[axis]['n']
 rr={k:[]for k in range(len(us))}
 for j,(a,k,c)in enumerate(skin.descriptors):
  if a==axis:rr[k].append((c,j))
 rings=np.asarray([[points[j]for c,j in sorted(rr[k])]for k in range(len(us))]);assert rings.shape==(len(us),n,3)
 C=rings.mean(1);origin=np.asarray(world[:6]).mean(0);tip=np.asarray(world[12:18]).mean(0);pet=tip-origin
 cand=[]
 from plant_graph import length_fraction
 cap=next(k for k,u in enumerate(us)if u>=length_fraction(skin.axes[axis],115))
 for k in range(cap):
  v=C[k+1]-C[k];den=float(v@v)
  if den<1e-18:continue
  t=max(0.,min(1.,float((origin-C[k])@v/den)));q=C[k]+v*t
  cand.append((float(np.linalg.norm(origin-q)),k,t,q))
 gap,k,t,q=min(cand,key=lambda z:(z[0],z[1]))
 tangent=C[k+1]-C[k];tangent/=np.linalg.norm(tangent);rad=pet-tangent*float(pet@tangent)
 assert np.linalg.norm(rad)>1e-8;rad/=np.linalg.norm(rad);side=np.cross(tangent,rad);side/=np.linalg.norm(side)
 ring=(1-t)*rings[k]+t*rings[k+1];rel=ring-q;uv=np.column_stack((rel@rad,rel@side));inter=[]
 for a,b in zip(uv,np.roll(uv,-1,axis=0)):
  if a[1]*b[1]<=0 and abs(a[1]-b[1])>1e-12:
   k0=-a[1]/(b[1]-a[1]);r=float(a[0]+k0*(b[0]-a[0]))
   if r>0:inter.append(r)
 assert inter
 radius=min(inter);petiole_rad=float(np.linalg.norm(np.asarray(world[:6])-origin,axis=1).max())
 inset=min(.00065,.40*radius,max(.000015,1.10*petiole_rad))
 target=q+rad*(radius-inset);delta=target-origin
 return delta,dict(original_complete_ring_bracket=[k,k+1],actual_axial_fraction=t,actual_old_petiolar_base_center_m=origin.tolist(),actual_section_center_m=q.tolist(),actual_old_centerline_gap_m=gap,actual_true_radial_surface_m=radius,actual_base_inset_m=inset,actual_original_world_petiole_radius_m=petiole_rad,actual_new_base_center_m=target.tolist(),actual_mount_translation_m=float(np.linalg.norm(delta)),actual_outward_petiole_dot=float(pet@rad/np.linalg.norm(pet)))
