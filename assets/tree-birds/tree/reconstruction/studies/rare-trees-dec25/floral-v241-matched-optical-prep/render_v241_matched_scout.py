"""SOURCE ONLY matched V2.4.1 optics candidate; not yet source-master bound.
One actual native frame per separately root-authorized future guard. Uses the
actual stored native body/shoot/flower/foliage geometry; no art edits, culling,
scene save, changed lighting, or hidden replacement. The old V2.3 root camera
functions are reused exact. The adult-f407 Rhodo native flower memory route
must be separately reviewed; do not run this file without exact new guard.
"""
import bpy,sys,hashlib,json,math,argparse
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
from bpy_extras.object_utils import world_to_camera_view
V=Vector
BASE=Path(__file__).resolve().parent;OLD=BASE.parent/'floral-v23-anatomy-scout-prep'
assert hashlib.sha256((OLD/'render_v23_anatomy_scout.py').read_bytes()).hexdigest()=='6555393ed06767b2df1ecf4f5b39c17bcece89b55e648118095ca831692f0b4d'
sys.path.insert(0,str(OLD))
from render_v23_anatomy_scout import sha,vtuple,bounds,center,sample,bbox,fit,new_cam,record_projection,ray_visible,ground_height,root_plate
SPECS={'camellia-japonica':dict(taxon='Camellia japonica L.',name='Camellia-Japonica-Winter-Rose-v2.4.1-Surface-Laterals.blend',axes=2608,sites=3739,roots=6,fork=7,juvenile=2159,branch_radius=.45,trunk_radius=.31,leader_crop=.72,juvenile_trunk=.13,bloom=390),
 'rhododendron-arboreum':dict(taxon='Rhododendron arboreum Sm.',name='Rhododendron-Arboreum-Crimson-Corymb-v2.4.1-Surface-Laterals.blend',axes=3446,sites=4618,roots=7,fork=8,juvenile=2286,branch_radius=.60,trunk_radius=.42,leader_crop=1.10,juvenile_trunk=.18,bloom=407)}
def shot_frames(spec):
 return {'fixed-portrait':(1,85,140,180,205,258,365,spec['bloom'],533,648,720),'matched-lower-fork':(140,180,365),'matched-juvenile-seat':(85,180,365),'upper-leader':(140,180,205),'whole-young':(1,85,180),'root-contact':(365,),'flower-branch':(spec['bloom'],)}
def read_points(core,frame,identity,axis):
 keys=core.data.shape_keys.key_blocks;k=keys[0 if frame==1 else 'Cambial tissue growth frame %04d'%frame]
 return [core.matrix_world@v.co for v,i in zip(k.data,identity) if i==axis]
def evaluated_points(core,dg):
 e=core.evaluated_get(dg);me=e.to_mesh()
 try:return [e.matrix_world@v.co for v in me.vertices]
 finally:e.to_mesh_clear()
def map_live(core,dg,control_samples):
 ps=evaluated_points(core,dg);k=KDTree(len(ps))
 for i,p in enumerate(ps):k.insert(p,i)
 k.balance();return [k.find(p)[0] for p in control_samples]
def camera_signature(cam):
 return hashlib.sha256(json.dumps(dict(matrix=[list(row) for row in cam.matrix_world],lens=float(cam.data.lens),sensor_height=float(cam.data.sensor_height),sensor_fit=cam.data.sensor_fit),sort_keys=True,separators=(',',':')).encode()).hexdigest()
def scene_at(scene,f):
 scene.frame_set(f);bpy.context.view_layer.update();return bpy.context.evaluated_depsgraph_get()

def matched_lower_fork(scene,core,stored,spec,target):
 """Same world-space camera computed from the same actual native adult and
 earlier shape key geometry in every independent single-frame run."""
 axis=spec['fork'];A=stored['axes'][axis];seat=V(A['points'][0]);ident=[x.value for x in core.data.attributes['source_axis_id'].data]
 # Preserve exact species-specific anatomical branch and measured actual seat.
 assert A['order']==1 and min((a for a in stored['axes'] if a['order']==1),key=lambda a:a['station'])['id']==axis
 def control(f):
  b=[p for p in read_points(core,f,ident,axis) if (p-seat).length<spec['branch_radius']]
  t=[p for p in read_points(core,f,ident,0) if (p-seat).length<spec['trunk_radius']]
  assert len(b)>8 and len(t)>8;return sample(b,42),sample(t,36)
 reference=[]
 for f in (140,180,365):
  b,t=control(f);reference+=b+t
 dg=scene_at(scene,365);b,t=control(365);b=map_live(core,dg,b);t=map_live(core,dg,t)
 target_point=center(reference);lens=49;ranked=[]
 for index in range(16):
  theta=index*math.tau/16;el=math.radians(18 if index%2==0 else 26);d=V((math.cos(theta)*math.cos(el),math.sin(theta)*math.cos(el),math.sin(el)))
  loc,rot,dist=fit(reference,target_point,d,lens,.10)
  bh=sum(ray_visible(scene,dg,loc,p,core,.010) for p in b);th=sum(ray_visible(scene,dg,loc,p,core,.010) for p in t)
  if bh>=3 and th>=3:ranked.append((min(bh,th),bh+th,-index,index,loc,rot))
 assert ranked,'no real mature reference fork visibility'
 _,_,_,index,loc,rot=max(ranked,key=lambda q:q[:3])
 dg=scene_at(scene,target);cam=new_cam(scene,loc,rot,lens,'V241 matched fixed lower welded fork')
 b2,t2=control(target);b2=map_live(core,dg,b2);t2=map_live(core,dg,t2)
 bh=sum(ray_visible(scene,dg,loc,p,core,.012) for p in b2);th=sum(ray_visible(scene,dg,loc,p,core,.012) for p in t2)
 assert bh>=1 and th>=2,'actual matched growing fork not sufficiently visible'
 projection=record_projection(scene,cam,reference)
 return cam,dict(shot='matched-lower-fork',method='Same actual mature reference view and fixed physical optical fit of the same true primary fork and actual stored control shapes at 140/180/365. Camera no model edit.',same_camera_frames=[140,180,365],source_branch_axis=axis,source_branch_birth=A['birth'],source_branch_end=A['end'],actual_source_seat_m=vtuple(seat),reference_view_index=index,actual_target_branch_surface_hits=bh,actual_target_trunk_surface_hits=th,projection=projection,camera_signature=camera_signature(cam))

def matched_juvenile(scene,core,spec,target):
 """Natural developing low lateral, attached leaves and persistent wood at
 one original site with one fixed optical view across the matched ages."""
 i=spec['juvenile'];op=scene.objects['V241 true juvenile surface seat %04d'%i];twig=scene.objects['V24 durable juvenile twig %04d'%i]
 leaves=[x for x in scene.objects if x.name.startswith('V24 attached juvenile leaf %04d-'%i)]
 assert op.get('v241_actual_surface_support') and twig.parent==op and twig.get('v241_true_surface_seated_shoot') and leaves
 identity=[x.value for x in core.data.attributes['source_axis_id'].data];reference=[];reference_rows=[]
 # Use actual native geometry and actual mobile bark support pose at each key.
 for f in (85,180,365):
  dg=scene_at(scene,f);support=op.evaluated_get(dg);ww=twig.evaluated_get(dg)
  assert not ww.hide_render and ww.scale.x>.02
  seat=support.matrix_world.translation;pts=bbox(ww)
  for o in leaves:
   e=o.evaluated_get(dg)
   if not e.hide_render and e.scale.x>.05:pts+=bbox(e)
  trunk=[p for p in read_points(core,f,identity,0) if (p-seat).length<spec['juvenile_trunk']]
  pts+=sample(trunk,24);reference.extend(pts)
  reference_rows.append(dict(frame=f,actual_surface_support_world_m=vtuple(seat),actual_native_wood_scale=float(ww.scale.x),visible_attached_leaf_count=sum(not o.hide_render and o.scale.x>.05 for o in leaves),fit_bounds=bounds(pts)))
 dg=scene_at(scene,365);e=twig.evaluated_get(dg);seat=op.evaluated_get(dg).matrix_world.translation
 woody=[e.matrix_world@v.co for v in e.data.vertices];witness=sample(sorted(woody,key=lambda p:(p-seat).length),30)
 rad=V(op['v241_radial_direction']).normalized();target_point=center(reference);lens=54;ranked=[]
 for index,angle in enumerate((-.86,-.55,-.25,.25,.55,.86,1.10,-1.10)):
  turn=V((math.cos(angle)*rad.x-math.sin(angle)*rad.y,math.sin(angle)*rad.x+math.cos(angle)*rad.y,.24)).normalized()
  loc,rot,dist=fit(reference,target_point,turn,lens,.12)
  hits=sum(ray_visible(scene,dg,loc,p,twig,.004) for p in witness)
  if hits>=2:ranked.append((hits,-index,index,loc,rot))
 assert ranked,'adult persistent juvenile branch not directly visible'
 _,_,index,loc,rot=max(ranked,key=lambda q:q[:2]);dg=scene_at(scene,target)
 cam=new_cam(scene,loc,rot,lens,'V241 matched fixed juvenile surface lateral')
 e=twig.evaluated_get(dg);w=sample([e.matrix_world@v.co for v in e.data.vertices],30)
 hits=sum(ray_visible(scene,dg,loc,p,twig,.004) for p in w)
 # Early leaves may occlude part of the woody shoot; no geometry hiding.
 attach=sum(not o.hide_render and o.scale.x>.05 for o in leaves)
 assert hits>=1 or attach>0,'matched lateral no actual visible witness'
 projection=record_projection(scene,cam,reference)
 return cam,dict(shot='matched-juvenile-seat',method='Same fixed physical camera fits true native juvenile wood and attached leaf geometry at 85/180/365; actual earlier leaves and retained adult wood, no proxy.',site_index=i,same_camera_frames=[85,180,365],reference_geometry=reference_rows,actual_target_wood_surface_hits=hits,actual_target_attached_visible_count=attach,reference_view_index=index,projection=projection,camera_signature=camera_signature(cam))

def upper_leader(scene,core,stored,spec,target):
 """Actual changing tip/pioneer detail; separate moving detail, never a
 relative-scale substitute for the matched fixed full portrait."""
 dg=scene_at(scene,target);ident=[x.value for x in core.data.attributes['source_axis_id'].data]
 main=read_points(core,target,ident,0);apex=max(main,key=lambda p:p.z);near=[p for p in main if apex.z-p.z<spec['leader_crop']]
 pts=map_live(core,dg,sample(near,50));leaf_rows=[]
 for o in scene.objects:
  if not o.name.startswith('Juvenile pioneer foliage '):continue
  ix=int(o.name.split()[-1]);q=stored['sites'][ix]
  if q['axis']!=0 or not q.get('interim'):continue
  ev=o.evaluated_get(dg)
  if ev.hide_render or ev.scale.x<.05 or apex.z-center(bbox(ev)).z>spec['leader_crop']:continue
  pts+=bbox(ev);leaf_rows.append(dict(site=ix,actual_world_bounds=bounds(bbox(ev)),actual_native_scale=float(ev.scale.x),source_station=q['station']))
 mer=scene.objects['Advancing main apical vegetative bud'];e=mer.evaluated_get(dg)
 assert not e.hide_render and e.scale.x>.05;pts+=bbox(e)
 # Also include source top primary scion immediately beside advancing apex.
 for a in stored['axes']:
  if a['order']!=1 or not a['birth']<=target:continue
  q=[p for p in read_points(core,target,ident,a['id']) if abs(p.z-apex.z)<spec['leader_crop']*.85 and (p-apex).length<spec['leader_crop']*1.5]
  pts+=sample(q,12)
 assert len(pts)>30
 tp=center(pts);lens=51;loc,rot,dist=fit(pts,tp,V((.38,-1,.23)).normalized(),lens,.11)
 cam=new_cam(scene,loc,rot,lens,'V241 actual advancing leader and measured pioneer leaves')
 projection=record_projection(scene,cam,pts)
 return cam,dict(shot='upper-leader',method='Actual advancing native cambial tip, true meristem and nearby visible attached pioneer/primary geometry; independent moving detail, not fixed-scale comparison.',actual_apex_world_m=vtuple(apex),actual_visible_nearby_pioneer_sites=leaf_rows,actual_meristem_bounds=bounds(bbox(e)),projection=projection,camera_signature=camera_signature(cam))

def whole_young(scene,core,soil,stored,target):
 # Physically small complete living seedling/juvenile, separate adaptive
 # detail at each actual age. Fixed portrait is the scale comparison.
 dg=scene_at(scene,target);soil=scene.objects['Rooted terrain • shade soil'].evaluated_get(dg);g=ground_height(soil,0,0);wood=[p for p in evaluated_points(core,dg) if p.z>=g-.003]
 assert wood
 pts=sample(sorted(wood,key=lambda p:p.x),32)+sample(sorted(wood,key=lambda p:p.y),32)+sample(sorted(wood,key=lambda p:p.z),40)
 prefixes=('Initial juvenile true leaves','Juvenile pioneer foliage','Evergreen leaf cohort','Advancing main apical vegetative bud','V24 durable juvenile twig ','V24 attached juvenile leaf ')
 instances=0;actual_minor_wood=0
 for o in scene.objects:
  if o.name.startswith(prefixes):
   ev=o.evaluated_get(dg)
   if ev.hide_render or ev.scale.x<.05:continue
   pts+=bbox(ev);instances+=1
  elif 'axis_id' in o and o.type=='CURVE' and not o.hide_render:
   ev=o.evaluated_get(dg)
   if ev.data.bevel_factor_end<=.005:continue
   # Use actually evaluated curve mesh, never full adult curve bounds for a
   # partially grown distal curve. Temporary geometry freed immediately.
   me=ev.to_mesh()
   try:
    if not me or not me.vertices:continue
    qs=[ev.matrix_world@v.co for v in me.vertices]
    pts+=sample(sorted(qs,key=lambda p:p.x),8)+sample(sorted(qs,key=lambda p:p.y),8)+sample(sorted(qs,key=lambda p:p.z),10);actual_minor_wood+=1
   finally:ev.to_mesh_clear()
 assert instances>0
 pts.append(V((0,0,g)));tp=center(pts);lens=51;loc,rot,dist=fit(pts,tp,V((.39,-1,.18)).normalized(),lens,.10)
 cam=new_cam(scene,loc,rot,lens,'V241 actual whole young developmental stage')
 bark=core.data.materials[0].node_tree.nodes['V22 cambial tissue maturity'].outputs[0].default_value
 return cam,dict(shot='whole-young',method='Actual evaluated whole young tree, true newly seated juvenile laterals/leaf organs, actual exposed minor wood, living seedling meristem. Optics adapt at each physical stage; fixed portrait is scale comparison.',actual_live_body_wood_bounds=bounds(wood),native_bark_age=float(bark),actual_young_organ_instances_in_fit=instances,actual_minor_wood_meshes_in_fit=actual_minor_wood,projection=record_projection(scene,cam,pts),camera_signature=camera_signature(cam))

def flower_branch(scene,stored,spec,target):
 """Only true adjacent flower geometry on existing distal woody network.
 Fixes former source lookup of Shoot seat %04d (actual object includes axis).
 """
 dg=scene_at(scene,target);axes=stored['axes'];sites=stored['sites'];eligible=[]
 seats={int(o.name.split()[2]):o for o in scene.objects if o.name.startswith('Shoot seat ')}
 assert len(seats)==spec['sites']
 def ancestor(i):
  while axes[i]['order']>2:i=axes[i]['parent']
  return i
 for o in scene.objects:
  if not o.name.startswith('Open flower '):continue
  i=int(o.name.split()[-1]);ev=o.evaluated_get(dg);u=float(ev.modifiers['Botanical petal unfold'][o['corolla_open_socket']])
  if ev.hide_render or ev.scale.x<.8 or u<.65:continue
  assert o.parent==seats[i] and sites[i]['flower'];p=center(bbox(ev));eligible.append((i,o,p,ancestor(sites[i]['axis']),u))
 assert len(eligible)>12
 candidates=[]
 for item in sorted(eligible,key=lambda q:(q[2].y,q[2].z,q[0]))[:100]:
  neighbors=sorted([x for x in eligible if x[3]==item[3] and (x[2]-item[2]).length<=.42],key=lambda x:((x[2]-item[2]).length,x[0]))[:5]
  if len(neighbors)>=3:candidates.append((len(neighbors),-item[2].y,-item[0],neighbors))
 assert candidates,'no actual common secondary flowering branch visible'
 group=max(candidates,key=lambda q:q[:3])[3];pts=[];info=[];count=0
 for i,o,p,aid,u in group:
  pts+=bbox(o.evaluated_get(dg));pts.append(seats[i].evaluated_get(dg).matrix_world.translation)
  leaf=scene.objects.get('Evergreen leaf cohort %04d'%i)
  if leaf and not leaf.hide_render:pts+=bbox(leaf.evaluated_get(dg));count+=1
  a=axes[sites[i]['axis']];pts.extend(V(q) for q in a['points'][-min(4,len(a['points'])):])
  info.append(dict(site=i,actual_shoot_seat=seats[i].name,common_secondary_woody_axis=aid,native_open_fraction=u,world_center_m=vtuple(p)))
 assert count>=3
 tp=center(pts);lens=53;loc,rot,d=fit(pts,tp,V((.35,-1,.26)).normalized(),lens,.12)
 cam=new_cam(scene,loc,rot,lens,'V241 actual attached flowering branch')
 return cam,dict(shot='flower-branch',method='Actual neighboring opened corolla geometry, real site root/leaf and common secondary wooden support; corrected exact native seat lookup.',selected_blooms=info,selected_leaf_bearing_shoots=count,projection=record_projection(scene,cam,pts),camera_signature=camera_signature(cam))

def main():
 p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--sha256',required=True);p.add_argument('--output',required=True);p.add_argument('--frames',required=True,type=int);p.add_argument('--species',required=True,choices=sorted(SPECS));p.add_argument('--shot',required=True,choices=sorted(shot_frames(SPECS['camellia-japonica'])));p.add_argument('--samples',required=True,type=int,choices=[24])
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);q=Path(a.input);out=Path(a.output);spec=SPECS[a.species]
 assert q.name==spec['name'] and sha(q)==a.sha256 and a.frames in shot_frames(spec)[a.shot] and not out.exists()
 bpy.ops.wm.open_mainfile(filepath=str(q),load_ui=False,use_scripts=False);scene=bpy.context.scene
 assert scene['taxon']==spec['taxon'] and scene.get('v241_surface_seat_model') and scene.get('v24_juvenile_persistence_model') and scene.get('v23_root_rib_model')
 assert (scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage)==(360,640,100) and scene.render.engine=='CYCLES'
 stored=json.loads(bpy.data.texts['Living tree axial graph.json'].as_string());assert len(stored['axes'])==spec['axes'] and len(stored['sites'])==spec['sites']
 core=scene.objects['Connected cambial wood | roots and scaffold'];dg=scene_at(scene,a.frames);soil=scene.objects['Rooted terrain • shade soil'].evaluated_get(dg)
 original={o.name:bool(o.hide_render) for o in scene.objects}
 if a.shot=='matched-lower-fork':cam,proof=matched_lower_fork(scene,core,stored,spec,a.frames)
 elif a.shot=='matched-juvenile-seat':cam,proof=matched_juvenile(scene,core,spec,a.frames)
 elif a.shot=='upper-leader':cam,proof=upper_leader(scene,core,stored,spec,a.frames)
 elif a.shot=='whole-young':cam,proof=whole_young(scene,core,soil,stored,a.frames)
 elif a.shot=='flower-branch':cam,proof=flower_branch(scene,stored,spec,a.frames)
 elif a.shot=='root-contact':
  cam,proof=root_plate(scene,dg,stored,core,soil,'root-contact',spec['roots']);proof['camera_signature']=camera_signature(cam)
 else:
  cam=scene.objects['Main fixed root portrait'];scene.camera=cam;proof=dict(method='Original fixed world-space rooted portrait; common physical scale',camera_signature=camera_signature(cam))
 assert scene.frame_current==a.frames and all(scene.objects[n].hide_render==v for n,v in original.items())
 assert not any(i.source=='FILE' and not i.packed_file for i in bpy.data.images)
 scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE';scene.render.threads_mode='FIXED';scene.render.threads=2
 out.mkdir(mode=0o700);png=out/('frame-%04d.png'%a.frames);scene.render.filepath=str(png);bpy.ops.render.render(write_still=True)
 assert png.is_file() and png.stat().st_size>1000 and sha(q)==a.sha256
 receipt=dict(scene_sha256=a.sha256,species=spec['taxon'],source_frame=a.frames,shot=a.shot,camera=cam.name,composition=proof,original_visibility_unchanged=True,no_scene_save=True,samples=24,denoiser='OPENIMAGEDENOISE',width=360,height=640,outputs=[dict(frame=a.frames,file=png.name,size_bytes=png.stat().st_size,sha256=sha(png))],scope='Actual V241 local native optical frame; no remote binary read-back, film, photorealism or app claim.')
 (out/'complete.json').write_text(json.dumps(receipt,indent=2)+'\n');print('SEALED_NATIVE_FRAMES 1',flush=True)
if __name__=='__main__':main()
