"""Actual short-shoot Ginkgo closed lamina+petiole source, fine actual dichotomous
vein relief mapped onto real upper blade. Original projected vein paths
clipped/unioned, no floating ribbons, actual source body unchanged.
"""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;S=D.parent/'autumn-gold-ginkgo-v51-cambial-crown';P=D.parent/'paired-cambial-branch-emergence-v1';sys.path[:0]=[str(S),str(P)]
from botanical_geometry import lamina
from refine_sweetgum_dec28_actual_nonconvex_blade_and_veins_v3 import signed,ccw,intersection,subtract,bary,EPS,AREA
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def dig(x,t='<f8'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def mapped(q):
 var=q['actual_source_variant'];old,F0,roles0=lamina('ginkgo',var);old=np.asarray(old,float);need(dig(old)==q['actual_source_donor_sha256'],'exact original Ginkgo source donor')
 V=np.asarray(q['actual_joined_vertices_m'],float);F=[tuple(x)for x in q['actual_joined_triangles']];roles=q['actual_joined_roles'];need(dig(V)==q['actual_joined_vertex_sha256'] and not q['actual_held_strict_nonincident_pairs'],'actual passed physical body and petiole template')
 vein=[p for p,r in zip(F0,roles0)if r==2];vt,_=triangulate(vein,range(len(vein)),0);qv=old[vt,:2];qlo=qv.min(1);qhi=qv.max(1)
 widths=np.asarray([np.linalg.norm(old[q[0],:2]-old[q[1],:2])for q in vein]+[np.linalg.norm(old[q[2],:2]-old[q[3],:2])for q in vein]);relief=float(np.median(widths)*.25);need(0<relief<.0002,'actual original fine physical vein width relation')
 # Actual upper laminate surface includes the source aperture split. No other
 # layer is altered. Source body retained as exact original paired solid.
 positions=V.tolist();faces=list(F);rm=list(roles);parents=[];zrange=[];area0=0.;area1=0.;dups=0.;raw=sum(abs(signed(q))for q in qv);clipn=0
 for ti,t0 in enumerate(F):
  if roles[ti]!=0:continue
  tri=V[np.asarray(t0)];base=tri[:,:2]
  if abs(signed(base))<=AREA:continue
  lo=base.min(0);hi=base.max(0);intersecting=np.flatnonzero(np.all((qhi>=lo-EPS)&(qlo<=hi+EPS),axis=1));cells=[]
  for i in intersecting:
   poly=intersection(ccw(qv[i]),base);ap=abs(signed(poly))
   if ap<=AREA:continue
   area0+=ap;clipn+=1;parts=[poly]
   for prev in cells:
    pmin=prev.min(0);pmax=prev.max(0);next=[]
    for x in parts:
     if np.any(x.max(0)<pmin-EPS)or np.any(x.min(0)>pmax+EPS):next.append(x);continue
     if abs(signed(intersection(x,prev)))<=AREA:next.append(x)
     else:next.extend(subtract(x,prev))
    parts=next
    if not parts:break
   cells.extend(parts)
  for i,p0 in enumerate(cells):
   for p1 in cells[i+1:]:
    if np.any(p0.max(0)<p1.min(0)-EPS)or np.any(p0.min(0)>p1.max(0)+EPS):continue
    dups+=abs(signed(intersection(p0,p1)))
  for poly in cells:
   ap=abs(signed(poly));need(ap>AREA,'physical positive overlay cell')
   area1+=ap;poly=ccw(poly);bot=[];top=[]
   for xy in poly:
    w=bary(tri,xy);need(w.min()>-1e-7,'actual original ribbon projection within parent blade triangle')
    z=float(w@tri[:,2]);b=(float(xy[0]),float(xy[1]),z);t=(float(xy[0]),float(xy[1]),z+relief);bot.append(len(positions));positions.append(b);top.append(len(positions));positions.append(t);zrange.append((b[2]-z,t[2]-z))
   # Cell side wall begins at exact actual material surface. No floating gap.
   # No duplicate projected area; coincident cell seams remain explicitly
   # held for whole donor acoustic/physics, not portrayed as skeletal veins.
   for i in range(len(poly)):
    k=(i+1)%len(poly);faces.extend(((bot[i],bot[k],top[k]),(bot[i],top[k],top[i])));rm.extend((2,2));parents.extend((ti,ti))
   for k in range(1,len(poly)-1):faces.append((top[0],top[k],top[k+1]));rm.append(2);parents.append(ti)
 need(area1<=area0+1e-9 and area0<=raw+1e-9 and dups<1e-10 and len(parents)>0,'actual unioned original source footprint only')
 Z=np.asarray(zrange);need(np.max(np.abs(Z[:,0]))<1e-15 and np.max(np.abs(Z[:,1]-relief))<1e-15,'actual attached relief exact zero lower gap')
 need(np.array_equal(np.asarray(positions[:len(V)]),V) and faces[:len(F)]==F,'prior whole physical blade and petiole exact')
 return {'actual_source_variant':var,'actual_prior_joined_body_sha256':q['actual_joined_vertex_sha256'],'actual_source_original_donor_sha256':dig(old),'actual_source_original_vein_quads':len(vein),'actual_original_projected_ribbon_area_m2':raw,'actual_clipped_projected_ribbon_area_m2':area0,'actual_union_projected_vein_area_m2':area1,'actual_residual_overlay_overlap_m2':dups,'actual_clipped_intersections':clipn,'actual_source_median_vein_width_m':float(np.median(widths)),'actual_positive_surface_relief_m':relief,'actual_new_vein_surface_and_wall_faces':len(parents),'actual_original_body_vertex_count':len(V),'actual_original_body_face_count':len(F),'actual_new_vertex_sha256':dig(positions),'actual_new_vertices_m':positions,'actual_new_triangles':faces,'actual_new_roles':rm,'actual_source_parent_triangles_for_vein_faces':parents}
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh attached vein source')
 pp=D/'Ginkgo-Dec29-Actual-Short-Fan-Welded-Petiole-Canonical-V2-Source.json';need(sha(pp)=='98993badcc218bac8908558f60e1c1fb3629692c05e06b037e48b294f9bc3e29','actual passed physical donor source')
 q=json.loads(pp.read_bytes());rows=[mapped(x)for x in q['actual_source_templates']if not x['actual_held_strict_nonincident_pairs'] and x['actual_source_variant']in (0,1,2)];need({r['actual_source_variant']for r in rows}=={0,1,2},'actual three visible short-shoot body variants at .404')
 result={'schema':'anuxeve.ginkgo.dec29.actual_short_fan_conforming_vein_relief','actual_joined_source_donor_sha256':sha(pp),'actual_material_donor_rows':rows,'scope':'Original real dichotomous donor vein projected footprints clipped and unioned on exact qualified thick fan upper sheet; actual geometric raised surface and walls start at exact blade surface (no gap), original physical shell/petiole unchanged. Vein overlay/body seam integration not closed manifold, new donor actor physical peer/local wood and native optic checks required. Original alternate quad diagonal short-shoot holds remain separate; actual explicit canonical triangles passed body. Variant3 not currently visible in actual .404 short shoot roster.'};a.out.open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out),[(q['actual_source_variant'],q['actual_new_vein_surface_and_wall_faces'])for q in rows],flush=True)
if __name__=='__main__':main()
