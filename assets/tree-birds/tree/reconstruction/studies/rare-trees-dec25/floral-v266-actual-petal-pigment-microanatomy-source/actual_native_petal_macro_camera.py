"""Root future true on-tree corolla macro, exact actual original V266
source donor and actual evaluated fold state. No hidden source leaves/
neighbor blossoms, no isolated proxy flower or edited/save scene. Native
macro view source selected through actual visibility rays; hold if no
whole original genuine corolla/inner tissue can be seen."""
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
import math
from petal_tissue_fields import layouts,MASK,UV,METRIC,CROSS,need,REFERENCES
def mean(v):
 return sum(v,Vector((0.,0.,0.)))/len(v)
def pose(points,target,direction,cam,scene,bpy):
 view=direction.normalized();up=Vector((0,0,1));up=up-view*up.dot(view)
 if up.length<.25:up=Vector((1,0,0));up=up-view*up.dot(view)
 up.normalize();right=up.cross(view).normalized();up=view.cross(right).normalized();cam.rotation_euler=Matrix((right,up,view)).transposed().to_euler()
 cam.data.lens=70.;cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36.;cam.data.clip_start=.001;cam.data.clip_end=100.;radius=max((x-target).length for x in points);distance=max(.065,3.8*radius)
 for _ in range(20):
  cam.location=target+view*distance;bpy.context.view_layer.update();p=[world_to_camera_view(scene,cam,x)for x in points]
  if all(x.z>0 for x in p):
   xr=[min(x.x for x in p),max(x.x for x in p)];yr=[min(x.y for x in p),max(x.y for x in p)]
   if min(xr+yr)>=.075 and max(xr+yr)<=.925:return distance,xr,yr
  distance*=1.12
 raise RuntimeError('actual original full corolla physical fit unavailable')
def view_subject(o,ev,rho,variant,k,vertices=False):
 geo=ev.data.vertices;mw=ev.matrix_world;lay=layouts(rho,variant)
 if rho:
  p=lay[k];a,n,m=p['start'],p['rows'],p['cols'];q=lambda i,j,s=0:mw@geo[a+2*(i*m+j)+s].co
  root=mean([q(0,j)for j in range(0,m,5)]);mouth=mean([q(n-1,j)for j in range(0,m,5)]);axis=(mouth-root).normalized();target=root.lerp(mouth,.59);vertex_range=(k*1254,(k+1)*1254)
  probes=[q(i,j,1)for i in (2,4,6)for j in(0,10,20,30,40)]
 else:
  a,n,m=lay[0]['start'],lay[0]['rows'],lay[0]['cols'];roots=[];tips=[];probes=[]
  for p in lay:
   q=lambda i,j,s=0:mw@geo[p['start']+2*(i*m+j)+s].co
   roots.append(q(0,m//2));tips.append(q(n-1,m//2));probes.extend(q(i,m//2,0)for i in (5,9,13))
  root=mean(roots);mouth=mean(tips);axis=(mw.to_3x3()@Vector((0,0,1))).normalized();target=root.lerp(mouth,.65);vertex_range=(0,len(geo))
 outward=Vector((target.x,target.y,.12)).normalized();score=axis.dot(outward)+.08*math.hypot(target.x,target.y)
 row=dict(actor=o,evaluated=ev,axis=axis,target=target,score=score,vertex_range=vertex_range,probes=probes,variant=variant,single_bell_index=k if rho else None)
 if vertices:row['points']=[mw@geo[i].co for i in range(*vertex_range)]
 return row
def select_actual_native_macro(bpy,scene,slug,proof,frame):
 need(slug in REFERENCES and proof['species']==slug and proof['actual_native_original_exact_raw_geometry_and_fold_source'] and frame==(407 if slug.startswith('rho')else 390),'exact prior accepted real flowering frame source only')
 rho=slug.startswith('rho');ledger={r['actual_native_mesh_name']:r for r in proof['actual_raw_named_flower_donor_and_field_ledger']};scene.frame_set(frame);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();actors=[]
 for o in scene.objects:
  if o.type!='MESH' or o.data.name not in ledger or not o.data.get('v266_actual_raw_petal_fields_verified'):continue
  ev=o.evaluated_get(dg)
  if ev.hide_render or ev.matrix_world.to_scale().x<.8:continue
  need(len(ev.data.vertices)==len(o.data.vertices)and len(ev.data.polygons)==len(o.data.polygons)and all(o.data.attributes.get(k)and ev.data.attributes.get(k)for k in (MASK,UV,METRIC,CROSS)),'actual mapped native original fold/geometry node topology or source tissue attr missing')
  q=ev.matrix_world.translation;actors.append((math.hypot(q.x,q.y),q.z,o.name,o,ev))
 need(actors,'actual mapped visible original real flowers not present')
 candidates=[]
 for _,__,___,o,ev in sorted(actors,key=lambda r:r[:3],reverse=True)[:24]:
  v=ledger[o.data.name]['original_variant']
  for k in range(19)if rho else (0,):
   c=view_subject(o,ev,rho,v,k);candidates.append(c)
 need(candidates,'actual source full native real flower subject missing')
 camera=bpy.data.cameras.new('V266 exact native real blossom macro');cam=bpy.data.objects.new('V266 temporary actual intact blossom camera',camera);scene.collection.objects.link(cam);scene.camera=cam;scene.render.resolution_x=360;scene.render.resolution_y=640;scene.render.resolution_percentage=100
 for i,c in enumerate(sorted(candidates,key=lambda q:q['score'],reverse=True)[:36]):
  o,ev=c['actor'],c['evaluated'];c=view_subject(o,ev,rho,c['variant'],c['single_bell_index']or 0,vertices=True)
  # A mild oblique viewing direction to show the living bell wall/cup and
  # genuine actual stamens. Never substitute or hide neighboring material.
  v=(c['axis']+Vector((c['target'].x,c['target'].y,.10)).normalized()*.14).normalized()
  dist,xr,yr=pose(c['points'],c['target'],v,cam,scene,bpy);r=[];a,b=c['vertex_range']
  for q in c['probes']:
   d=q-cam.location;hit,pt,norm,f,obj,mat=scene.ray_cast(dg,cam.location,d.normalized(),distance=d.length+.002)
   ok=bool(hit and obj is not None and (obj.original.name if hasattr(obj,'original')else obj.name)==o.name and 0<=f<len(o.data.polygons) and all(a<=j<b for j in o.data.polygons[f].vertices)and(pt-q).length<.0015)
   r.append(dict(actual_same_native_finite_corolla_visible=ok,actual_source_hit_distance_m=(pt-q).length if hit else None,actual_native_source_face=f if hit else None))
  if sum(x['actual_same_native_finite_corolla_visible']for x in r)<(4 if rho else 6):continue
  pin=ledger[o.data.name];return cam,dict(scope='Actual one whole Rhodo native bell or full Camellia flower, preserved live surrounding original canopy; native original evaluated geometry/fold, no proxy or hidden source. Macro only, not full film.',species=slug,source_frame=frame,actual_native_source_actor=o.name,actual_native_original_flower_mesh=o.data.name,actual_native_original_mesh_open_sha256=pin['actual_original_raw_geometry']['actual_native_raw_position_sha256'],actual_native_original_mesh_fold_sha256=pin['actual_original_raw_geometry']['actual_native_raw_closed_bud_position_sha256'],actual_native_tissue_fields_sha256=pin['actual_metric_tissue_fields_sha256'],actual_native_subject_bell_index=c['single_bell_index'],actual_native_selected_entire_vertex_range=list(c['vertex_range']),actual_native_whole_subject_projected_bounds=[xr,yr],actual_native_camera_distance_m=dist,actual_native_inner_corolla_visibility_rays=r,actual_native_camera_transform=[list(z)for z in cam.matrix_world],actual_previous_visibility_no_changes=True,actual_native_candidates_screened=i+1)
 raise RuntimeError('No whole real native flower macro with sufficient actual unobstructed source corolla rays; hold, no geometry concealment')
