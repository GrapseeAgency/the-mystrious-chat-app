"""Actual source original pioneer node inside real welded parent/child
collar before first free ring. Cast true petiole radial through existing
mixed collar triangles at original current source station. Source only."""
import numpy as np
from plant_graph import mounted_site_offset
from floral_ap3_camellia_live_owner_mount_table_dec28 import unit

def tris(face,d):
 if len(face)==3:return [face]
 if len(face)==4:
  a,b,c,e=face;return [(a,b,c),(a,c,e)]if d==0 else[(a,b,e),(b,c,e)]
 return [(face[0],face[j],face[j+1])for j in range(1,len(face)-1)]
def ray_triangle(o,v,A):
 a,b,c=A;e=b-a;f=c-a;p=np.cross(v,f);det=float(e@p)
 if abs(det)<1e-14:return None
 t=o-a;u=float(t@p/det);q=np.cross(t,e);w=float(v@q/det);r=float(f@q/det)
 return r if u>=-1e-9 and w>=-1e-9 and u+w<=1.+1e-9 and r>0 else None

def mount(skin,W,faces,raw,site,local,frame):
 axis=site['axis'];assert skin.slug=='camellia-japonica'and site.get('interim')and site['station']<skin.plans[axis]['us'][0]
 W=np.asarray(W);raw=np.asarray(raw);idx=[j for j,(a,k,c)in enumerate(skin.descriptors)if a==axis and k==0];nxt=[j for j,(a,k,c)in enumerate(skin.descriptors)if a==axis and k==1];p0=W[idx].mean(0);t=unit(W[nxt].mean(0)-p0);delta=p0-raw[idx].mean(0)
 # Real original parent aperture center to true first child ring,
 # original source station fraction within this physical welded span.
 mixed=[(j,f)for j,f in enumerate(faces)if all(k<len(skin.descriptors)for k in f)and {skin.descriptors[k][0]for k in f}=={0,axis}];assert mixed;parent_ids=sorted({k for j,f in mixed for k in f if skin.descriptors[k][0]==0});parent=W[parent_ids].mean(0);frac=site['station']/skin.plans[axis]['us'][0];assert 0<frac<1.;origin=parent+(p0-parent)*frac;t=unit(p0-parent)
 base=local[:6].mean(0);ptip=local[12:18].mean(0);v=unit(ptip-base-t*((ptip-base)@t));rad=float(np.linalg.norm(local[:6]-base,axis=1).max());selected=[]
 for d in(0,1):
  hits=[]
  for j,f in mixed:
   for tri in tris(f,d):
    r=ray_triangle(origin,v,W[list(tri)])
    if r is not None:hits.append((r,j,tri))
  if not hits:return None,dict(actual_original_collar_station=site['station'],actual_missing_ray_diagonal=d)
  selected.append(min(hits,key=lambda x:x[0]))
 r=min(x[0]for x in selected);inset=min(.00065,.35*r,max(.00002,rad));point=origin+v*(r-inset);allowed={j for _,j,_ in selected};verts={k for _,_,tri in selected for k in tri}
 for j,f in mixed:
  if len(verts.intersection(f))>=2:allowed.add(j)
 return local+point-base,dict(actual_original_collar_station=site['station'],actual_true_welded_interpolated_center_m=origin.tolist(),actual_original_collar_station_fraction=frac,actual_parent_aperture_center_m=parent.tolist(),actual_child_first_ring_center_m=p0.tolist(),actual_radial_ray=v.tolist(),actual_physical_ray_distances_m=[x[0]for x in selected],actual_actual_mixed_hit_face_ids=[x[1]for x in selected],actual_allowed_mixed_source_face_ids=sorted(allowed),actual_inset_m=inset,actual_contact_target_m=point.tolist())
