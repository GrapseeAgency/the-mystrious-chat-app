"""Exact clean V2.3 LOCAL ONLY native Rhodo f365 linked-corolla scout candidate.
Requires a separately source/master/reopen-pinned supervisor created after actual native verification; no direct execution approval.
All scene geometry, materials, lighting and animation stay exactly as authored.
Camera is derived from the same actual source. A distinct render-only native
collection-instance representation shares exact corolla geometry and field inputs;
all visible geometry/material/poses retained, no master save.
No saved scene, grass hiding, added props, image overlay, synthetic render or audio.
"""
import bpy,sys,json,argparse,hashlib,math,re
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.kdtree import KDTree
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parent))
from static_corolla_instances import shared_corollas
V=Vector
SHOTS={'camellia-japonica':{'root-contact':365,'root-union':365,'branch-collar':365,'flower-branch':390,'birth-1':1,'birth-85':85,'birth-180':180,'portrait':390},'rhododendron-arboreum':{'root-contact':365,'root-union':365,'branch-collar':365,'flower-branch':407,'birth-1':1,'birth-85':85,'birth-180':180,'portrait':407}}
SPECIES={'camellia-japonica':('Camellia japonica L.',2608,3739,6,'Camellia-Japonica-Winter-Rose-v2.3-Root-Ribs.blend'),'rhododendron-arboreum':('Rhododendron arboreum Sm.',3446,4618,7,'Rhododendron-Arboreum-Crimson-Corymb-v2.3-Root-Ribs.blend')}

def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def vtuple(p):return tuple(float(x) for x in p)
def bounds(points):return dict(min_m=[min(p[i] for p in points) for i in range(3)],max_m=[max(p[i] for p in points) for i in range(3)])
def center(points):return V(tuple((min(p[i] for p in points)+max(p[i] for p in points))/2 for i in range(3)))
def sample(ps,n=20):
 if len(ps)<=n:return list(ps)
 return [ps[round(i*(len(ps)-1)/(n-1))] for i in range(n)]
def bbox(obj):return [obj.matrix_world@V(p) for p in obj.bound_box]
def radial(p):return math.hypot(p.x,p.y)
def aim(direction):return (-direction).to_track_quat('-Z','Y')
def proj_basis(direction):
 rot=aim(direction);return rot,rot@V((1,0,0)),rot@V((0,1,0))

def fit(points,target,direction,lens=47,margin=.10):
 # Perspective solution with fixed 24mm vertical film gate. Every point's
 # actual view-space depth is honored, not a fixed camera guessed from height.
 direction=direction.normalized();rot,right,up=proj_basis(direction);th=12/lens;tw=th*360/640;limit=1-2*margin
 d=max((p-target).dot(direction)+max(abs((p-target).dot(right))/(tw*limit),abs((p-target).dot(up))/(th*limit),.02) for p in points)
 d=max(d,.07);loc=target+direction*d
 return loc,rot,d

def new_cam(scene,location,rotation,lens,name):
 data=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,data);scene.collection.objects.link(o)
 o.matrix_world=Matrix.Translation(location)@rotation.to_matrix().to_4x4();data.type='PERSP';data.lens=lens;data.sensor_fit='VERTICAL';data.sensor_height=24;data.clip_start=.002;data.clip_end=100;data.dof.use_dof=False;scene.camera=o
 return o

def record_projection(scene,cam,points):
 bpy.context.view_layer.update();xy=[world_to_camera_view(scene,cam,p) for p in points]
 assert all(q.z>0 and .025<=q.x<=.975 and .025<=q.y<=.975 for q in xy),('native fit violated',bounds(xy))
 return dict(projected_x_range=[min(q.x for q in xy),max(q.x for q in xy)],projected_y_range=[min(q.y for q in xy),max(q.y for q in xy)],world_fit_bounds=bounds(points),camera_location_m=vtuple(cam.location),camera_lens_mm=float(cam.data.lens),actual_fit_point_count=len(points))

def ground_height(soil,x,y):
 # Test actual evaluated terrain, not assumed zero plane.
 im=soil.matrix_world.inverted();o=im@V((x,y,20));d=im.to_3x3()@V((0,0,-1));hit,co,normal,index=soil.ray_cast(o,d.normalized())
 assert hit,'actual terrain not below plant';return (soil.matrix_world@co).z

def ray_visible(scene,dg,loc,p,target,tol):
 direction=p-loc;length=direction.length
 if length<=.005:return False
 hit,co,normal,index,ob,m=scene.ray_cast(dg,loc,direction.normalized(),distance=length+tol)
 return bool(hit and ob and ob.name==target.name and (co-p).length<=tol)

def root_plate(scene,dg,stored,core,soil,shot,expected_roots):
 # Root frame 365 is an authored exact cambial shape. Use its actual dense
 # mesh data + source_axis_id and find nearest live subdivided skin points.
 assert scene.frame_current==365
 axes=stored['axes'];rootids=[a['id'] for a in axes if a['kind']=='root'];assert len(rootids)==expected_roots
 base=float(stored['config']['base_radius']);m=core.data;keys=m.shape_keys
 k=keys.key_blocks['Cambial tissue growth frame 0365'];assert k.value>.9999 and len(k.data)==len(m.vertices)
 identity=[x.value for x in m.attributes['source_axis_id'].data]
 ce=core.evaluated_get(dg);em=ce.to_mesh()
 try:live=[ce.matrix_world@v.co for v in em.vertices];assert len(live)>=100000
 finally:ce.to_mesh_clear()
 kd=KDTree(len(live))
 for i,p in enumerate(live):kd.insert(p,i)
 kd.balance()
 # Query actual varying terrain grade beneath each living root surface.
 # The V2.3 contact region is not an assumed flat plane.
 g0=ground_height(soil,0,0);groups={};metrics={};fit_pts=[];root_candidates={}
 for rid in rootids:
  ps=[core.matrix_world@v.co for v,aid in zip(k.data,identity) if aid==rid]
  assert len(ps)>30
  live_ps=[kd.find(q)[0] for q in ps]
  contacts=[float(p.z-ground_height(soil,p.x,p.y)) for p in sample(live_ps,32)]
  above=sorted([p for p in live_ps if p.z>ground_height(soil,p.x,p.y)+.002 and radial(p)>base*.67],key=lambda p:(radial(p),p.z))
  assert min(contacts)<0,('actual root not below local soil',rid)
  groups[rid]=above;root_candidates[rid]=sample(above,12);fit_pts+=sample(above,24)
  metrics[str(rid)]=dict(source_samples=len(ps),actual_live_surface_samples=len(live_ps),sampled_clearance_range_m=[min(contacts),max(contacts)],above_soil_samples=len(above),visible_radial_max_m=max((radial(p) for p in above),default=0.),min_surface_z_m=min(p.z for p in live_ps),max_surface_z_m=max(p.z for p in live_ps))
 # The real lowest welded primary fork, not an invented decorative collar.
 primary=sorted((a for a in axes if a['order']==1 and a['id'] in set(identity)),key=lambda a:a['points'][0][2])[0]
 seat=V(primary['points'][0]);bid=primary['id'];branch=[core.matrix_world@v.co for v,aid in zip(k.data,identity) if aid==bid and (core.matrix_world@v.co-seat).length<.36]
 trunk=[core.matrix_world@v.co for v,aid in zip(k.data,identity) if aid==0 and (core.matrix_world@v.co-seat).length<.26]
 branch=[kd.find(q)[0] for q in branch];trunk=[kd.find(q)[0] for q in trunk];assert len(branch)>8 and len(trunk)>8
 branch_test=sample(sorted(branch,key=lambda p:(p.z,p.x,p.y)),16)+sample(trunk,8)
 # Three genuine Camellia and four Rhododendron surface ribs are
 # intended; the other woody support roots must remain genuinely embedded.
 visible_ids=[i for i,ps in root_candidates.items() if ps]
 assert len(visible_ids)==(3 if expected_roots==6 else 4),('actual V2.3 surface rib hierarchy differs',visible_ids)
 dominant=max(visible_ids,key=lambda i:metrics[str(i)]['visible_radial_max_m'])
 assert max(metrics[str(i)]['visible_radial_max_m'] for i in visible_ids)>1.45*min(metrics[str(i)]['visible_radial_max_m'] for i in visible_ids)
 dominant_tail=sample(groups[dominant][max(0,int(len(groups[dominant])*.68)):],8)
 # Distinct truthful optics: closer root/soil plate first, then a root-to-
 # union context plate, then branch ridge close-up. Curvature and material
 # remain actual; existing grass/litter/terrain and all woody tissue intact.
 if shot=='branch-collar':fit_pts=sample(branch,34)+sample(trunk,30)
 else:
  if shot=='root-union':fit_pts+=sample(branch,28)+sample(trunk,24)
  else:
   basal=[core.matrix_world@v.co for v,aid in zip(k.data,identity) if aid==0 and g0-.006<(core.matrix_world@v.co).z<g0+base*3.0]
   fit_pts+=sample(sorted(basal,key=lambda p:p.z),32)
  ext=max(x['visible_radial_max_m'] for x in metrics.values());extra=ext*1.17
  fit_pts.extend(V((extra*math.cos(a*math.tau/16),extra*math.sin(a*math.tau/16),ground_height(soil,extra*math.cos(a*math.tau/16),extra*math.sin(a*math.tau/16)))) for a in range(16))
 target=center(fit_pts);lens=47;ranked=[]
 # Root surface accessibility is actual scene ray casting through all authored
 # geometry including grass. Pick a single normal three-quarter viewing angle.
 for index in range(12):
  ang=index*math.tau/12;el=math.radians((30 if index%2==0 else 38) if shot=='root-contact' else (20 if index%2==0 else 28));direction=V((math.cos(ang)*math.cos(el),math.sin(ang)*math.cos(el),math.sin(el)))
  loc,rot,dist=fit(fit_pts,target,direction,lens,.10)
  if loc.z<=ground_height(soil,loc.x,loc.y)+.10:continue
  hits={str(r):sum(ray_visible(scene,dg,loc,p,core,.011) for p in ps) for r,ps in root_candidates.items()}
  bh=sum(ray_visible(scene,dg,loc,p,core,.014) for p in branch_test)
  nr=sum(n>0 for n in hits.values());tail_hits=sum(ray_visible(scene,dg,loc,p,core,.009) for p in dominant_tail)
  ranked.append((nr,bh,sum(hits.values()),-index,index,loc,rot,dist,hits,tail_hits))
 assert ranked,'no authentic native anatomy view'
 if shot=='branch-collar':
  best=max(ranked,key=lambda r:(r[1],r[2],r[3]))
 else:
  # The longest real root's low re-entry strip must be directly visible, and
  # other supporting ribs remain in view. A biological occluded root is not
  # a reason to rotate toward a misleading uniform radial skirt.
  suitable=[r for r in ranked if r[0]>=2 and r[8].get(str(dominant),0)>0 and r[9]>0]
  assert suitable,'no direct visible dominant root re-entry with another rib'
  best=max(suitable,key=(lambda r:(r[0],r[9],r[2],r[3])) if shot=='root-contact' else (lambda r:(min(r[1],5),r[0],r[9],r[2],r[3])))
 nr,bh,ns,_,idx,loc,rot,dist,hits,tail_hits=best
 if shot!='branch-collar':assert nr>=2 and hits[str(dominant)]>0 and tail_hits>0,('dominant actual tapering root not visible',nr,tail_hits)
 if shot!='root-contact':assert bh>=2,('root union or collar not visibly seated',bh)
 names={'root-contact':'V23 native living root contact','root-union':'V23 native root and lower branch union','branch-collar':'V23 native branch ridge and bark anatomy'}
 cam=new_cam(scene,loc,rot,lens,names[shot]);projection=record_projection(scene,cam,fit_pts)
 proof=dict(method='Actual evaluated root axis mesh, terrain rays, live scene visibility of root and lower primary union; no model or grass edits',native_evaluated_wood_vertex_count=len(live),root_axis_ids=rootids,root_ground_witnesses=metrics,root_visible_ray_hits_by_axis=hits,root_axes_with_visible_surface_witness=nr,actual_above_soil_surface_rib_ids=visible_ids,actual_embedded_structural_root_ids=[i for i in rootids if i not in visible_ids],dominant_surface_root_axis=dominant,dominant_root_distal_visible_ray_hits=tail_hits,branch_axis=bid,branch_union_source_seat_m=vtuple(seat),branch_visibility_ray_hits=bh,terrain_center_height_m=g0,view_candidate_count=len(ranked),selected_view_index=idx,projection=projection,**{'actual_camera_target_m':vtuple(target)})
 return cam,proof

def flower_branch(scene,dg,stored):
 axes=stored['axes'];sites=stored['sites'];eligible=[]
 def ancestor(i):
  while axes[i]['order']>2:i=axes[i]['parent']
  return i
 for o in scene.objects:
  if not o.name.startswith('Open flower '):continue
  i=int(o.name.split()[-1]);ev=o.evaluated_get(dg);u=float(ev.modifiers['Botanical petal unfold'][o['corolla_open_socket']])
  if ev.hide_render or ev.scale.x<.80 or u<.65:continue
  pts=bbox(ev);p=center(pts);eligible.append((i,o,p,ancestor(sites[i]['axis']),u))
 assert len(eligible)>12
 # Find a real small flowering branch with multiple physically nearby blooms
 # sharing a woody secondary ancestor, not isolated flowers on a black stage.
 candidates=[]
 for item in sorted(eligible,key=lambda q:(q[2].y,q[2].z,q[0]))[:100]:
  neighbors=sorted([x for x in eligible if x[3]==item[3] and (x[2]-item[2]).length<=.42],key=lambda x:((x[2]-item[2]).length,x[0]))[:5]
  if len(neighbors)>=3:candidates.append((len(neighbors),-item[2].y,-item[0],neighbors))
 assert candidates,'no native nearby flowers on a common living branch';group=max(candidates,key=lambda q:q[:3])[3]
 pts=[];info=[];leaf_count=0
 for i,o,p,aid,u in group:
  pts+=bbox(o.evaluated_get(dg));seat=scene.objects['Shoot seat %04d'%i];pts.append(seat.evaluated_get(dg).matrix_world.translation)
  leaf=scene.objects.get('Evergreen leaf cohort %04d'%i)
  if leaf and not leaf.hide_render:pts+=bbox(leaf.evaluated_get(dg));leaf_count+=1
  info.append(dict(site=i,secondary_axis=aid,world_flower_center_m=vtuple(p),native_open_fraction=u))
 assert leaf_count>=3
 # Include the actual wood endpoint and proximal section of each bloom's
 # terminal source axis in the same portrait plate.
 for i,o,p,aid,u in group:
  a=axes[sites[i]['axis']];pts.extend(V(q) for q in a['points'][-min(4,len(a['points'])):])
 target=center(pts);lens=53;direction=V((.35,-1,.26)).normalized();loc,rot,dist=fit(pts,target,direction,lens,.12);cam=new_cam(scene,loc,rot,lens,'V23 native flowering branch | attached corollas and leaves')
 return cam,dict(method='Actual evaluated neighboring bloom geometry and evergreen leaf bounds, common secondary woody support, camera only',selected_blooms=info,selected_leaf_bearing_shoots=leaf_count,projection=record_projection(scene,cam,pts))

def birth(scene,dg,core,soil):
 # A separate optical inspection for each true early age, not the main fixed
 # growth film camera. Physical dimensions retained so no false scale claim.
 ce=core.evaluated_get(dg);me=ce.to_mesh();g=ground_height(soil,0,0)
 try:wood=[ce.matrix_world@v.co for v in me.vertices if (ce.matrix_world@v.co).z>=g-.003];assert wood
 finally:ce.to_mesh_clear()
 pts=sample(sorted(wood,key=lambda p:p.x),24)+sample(sorted(wood,key=lambda p:p.y),24)+sample(sorted(wood,key=lambda p:p.z),32)
 visible_leafs=0
 for o in scene.objects:
  if not o.name.startswith(('Initial juvenile true leaves','Juvenile pioneer foliage','Evergreen leaf cohort','Advancing main apical vegetative bud')):continue
  ev=o.evaluated_get(dg)
  if ev.hide_render or ev.scale.x<.05:continue
  pts+=bbox(ev);visible_leafs+=1
 assert visible_leafs>0;pts.append(V((0,0,g)));target=center(pts);lens=52;direction=V((.4,-1,.18)).normalized();loc,rot,dist=fit(pts,target,direction,lens,.11);cam=new_cam(scene,loc,rot,lens,'V23 native birth inspection | actual physical stage')
 return cam,dict(method='Actual live wood and visible juvenile organ bounds; separate optical inspection per stage; physical metrics retained',live_wood_bounds=bounds(wood),visible_juvenile_organ_instances=visible_leafs,terrain_base_height_m=g,projection=record_projection(scene,cam,pts),scale_note='Each juvenile shot is a separate close optical study; no geometry scaling; physical wood bounds accompany actual view')

def main():
 p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--sha256',required=True);p.add_argument('--output',required=True);p.add_argument('--frames',required=True);p.add_argument('--species',choices=sorted(SPECIES),required=True);p.add_argument('--camera',choices=sorted(SHOTS['camellia-japonica']),required=True);p.add_argument('--samples',type=int,choices=[24],required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);q=Path(a.input);out=Path(a.output);f=SHOTS[a.species][a.camera];taxon,axes_count,site_count,root_count,filename=SPECIES[a.species]
 assert a.species=='rhododendron-arboreum' and a.camera=='root-contact' and f==365 and a.sha256=='73bc30f363a4efe5cd6734b6175c37d7a0c52933607c2ea83744e2ebbc1dacd0'
 assert a.frames==str(f) and re.fullmatch('[0-9a-f]{64}',a.sha256) and q.name==filename and sha(q)==a.sha256 and not out.exists()
 bpy.ops.wm.open_mainfile(filepath=str(q),load_ui=False,use_scripts=False);scene=bpy.context.scene;assert scene['taxon']==taxon and scene.get('v23_root_rib_model')
 assert scene.render.resolution_x==360 and scene.render.resolution_y==640 and scene.render.resolution_percentage==100 and scene.render.engine=='CYCLES'
 assert not any(i.source=='FILE' and not i.packed_file for i in bpy.data.images)
 scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();core=scene.objects['Connected cambial wood | roots and scaffold'];soil=scene.objects['Rooted terrain • shade soil'].evaluated_get(dg)
 stored=json.loads(bpy.data.texts['Living tree axial graph.json'].as_string());assert len(stored['axes'])==axes_count and len(stored['sites'])==site_count
 original_objects={o.name:bool(o.hide_render) for o in scene.objects};assert not core.hide_render
 if a.camera in ('root-contact','root-union','branch-collar'):cam,composition=root_plate(scene,dg,stored,core,soil,a.camera,root_count)
 elif a.camera=='flower-branch':cam,composition=flower_branch(scene,dg,stored)
 elif a.camera.startswith('birth-'):cam,composition=birth(scene,dg,core,soil)
 else:cam=scene.objects['Main fixed root portrait'];scene.camera=cam;composition=dict(method='Original native fixed-root portrait lens; no scene geometry edit',camera_location_m=vtuple(cam.location),camera_lens_mm=float(cam.data.lens))
 # Retain original geometry/camera witness; substitute exact live collection
 # instances only after that witness. No authored visibility or scene save.
 linked_proof=shared_corollas(scene,stored,a.sha256)
 assert linked_proof['no_culling'] and linked_proof['exact_world_matrices'] and linked_proof['original_visibility_unchanged']
 assert all(scene.objects[n].hide_render==v for n,v in original_objects.items()),'existing scene visibility changed'
 scene.cycles.device='CPU';scene.cycles.samples=a.samples;scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE';scene.render.threads_mode='FIXED';scene.render.threads=2
 out.mkdir(mode=0o700,exist_ok=False);png=out/('frame-%04d.png'%f);scene.render.filepath=str(png);bpy.ops.render.render(write_still=True)
 assert png.is_file() and png.stat().st_size>1000 and sha(q)==a.sha256
 bark=core.data.materials[0];assert bark.get('v22_native_age_keyframes')==6
 rec=dict(scene_sha256=a.sha256,actual_bark_model=bark['v22_bark_model'],v23_metric_micro_albedo=bool(bark['v23_native_metric_albedo_microflecks']),native_bark_age=float(bark.node_tree.nodes['V22 cambial tissue maturity'].outputs[0].default_value),species=scene['taxon'],camera=cam.name,shot=a.camera,source_frame=f,samples=a.samples,denoiser='OPENIMAGEDENOISE',width=360,height=640,outputs=[dict(frame=f,file=png.name,size_bytes=png.stat().st_size,sha256=sha(png))],composition=composition,exact_linked_corolla_proof=linked_proof,original_visibility_unchanged=True,no_scene_save=True,scope='LOCAL ONLY actual native V2.3 root-contact scout, previously verified geometry camera and exact linked original mesh/field/transform instances; no film, photorealism, app or remote claim.')
 (out/'complete.json').write_text(json.dumps(rec,indent=2)+'\n');print('SEALED_NATIVE_FRAMES 1',flush=True)
if __name__=='__main__':main()
