"""Reopen the harvest. Compare the final attached floret against the
same linked mesh's stored world pose on that date. Inspect every whole
frame on its way down, through landing and before the litter clears."""
import bpy,math,hashlib,json
import numpy as np
from mathutils import Quaternion
from collections import defaultdict
from pathlib import Path
D=bpy.data;s=bpy.context.scene
p=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
air=next(c for c in p.children if c.name.startswith('21  /  Aoba'))
faces={o['Aoba · flower']:o for o in air.objects}
assert len(faces)==len(air.objects)==296
src=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()
def summary(a):
 a=np.asarray(a)
 return dict(n=int(a.size),minimum=float(a.min()),median=float(np.median(a)),maximum=float(a.max()))
def points(seq):
 a=np.empty(len(seq)*3,'f');seq.foreach_get('co',a);return a.reshape(-1,3).astype('d')
def fc(o,prop,i=0):return o.animation_data.action.fcurves.find(prop,index=i)
def vis(o,f):return fc(o,'hide_render').evaluate(f)<.5
def graph(o,dep):
 q=o.evaluated_get(dep);m=np.asarray(q.matrix_world)
 return points(q.data.vertices)@m[:3,:3].T+m[:3,3]
samples={};tasks=defaultdict(list);plane=.018
ages=[];first=[];rows=[];origins=[];revisit=[];touch=[];still=[];active=[];remaining=[];first_departure=[]
cam=next(c for c in s.objects if c.name.startswith('21 ·'))
camview=np.array(cam.matrix_world.inverted());factor=cam['Height']/cam.data.ortho_scale
edge=1000.;text=[];clip=[]
def values(o,prop,n,t):
 return np.array([[q.evaluate(k) for q in [fc(o,prop,i) for i in range(n)]] for k in t])
def project(x):
 xy=x@camview[:2,:3].T+camview[:2,3]
 return xy[:,:,0]*factor+376.,741.5-xy[:,:,1]*factor
for name,z in sorted(faces.items()):
 o=D.objects[name];assert z.data==o.data and z.parent is None
 assert o.parent.name==z['Aoba · source spray']
 assert 'Standard released' not in o.data.shape_keys.key_blocks
 assert abs(z['Aoba · tone']-o['Aoba · tone'])<.0001
 assert not z.constraints and z.rotation_mode=='QUATERNION'
 assert tuple(z.delta_location)==(0.,)*3 and tuple(z.delta_scale)==(1.,)*3
 f,h,c=[int(z['Aoba · '+k])for k in ('launch','landing','clears')]
 assert int(o['Aoba · launch'])==f and f<h<c<880
 key=fc(o,'hide_render').keyframe_points[2]
 assert abs(key.co.x-f-.5)<1.e-4
 assert vis(o,f) and not vis(z,f) and vis(o.parent,f)
 assert not vis(z,c) and not vis(z,1084) and vis(o,1084)
 assert all(vis(z,t) and not vis(o,t) for t in range(f+1,c))
 assert all(abs(fc(z,'hide_viewport').evaluate(t)-fc(z,'hide_render').evaluate(t))<.001 for t in range(f-1,c+2))
 assert len(z.data.vertices)==157
 before=fc(o,'scale').evaluate(f);remaining.append(before)
 assert before>.997
 times=range(f,c)
 M=values(z,'location',3,times)
 R=np.stack([np.asarray(Quaternion(t).normalized().to_matrix())for t in values(z,'rotation_quaternion',4,times)])
 keys=z.data.shape_keys
 x=np.stack([points(k.data) for k in keys.key_blocks])
 curves=[fc(keys,k.path_from_id('value')) for k in list(keys.key_blocks)[1:]]
 w=np.array([[curve.evaluate(t)for curve in curves]for t in times])
 mesh=x[0]+(w@(x[1:]-x[0]).reshape(len(curves),-1)).reshape(-1,157,3)
 world=(mesh*np.array(z.scale))@np.swapaxes(R,1,2)+M[:,None,:]
 low=1000.*(world[:,:,2].min(1)-plane)
 active.extend(low[:h-f].tolist());still.extend(low[h-f:].tolist());touch.append(low[h-f])
 x,y=project(world);outside=np.minimum.reduce([x,y,752.-x,1483.-y])
 edge=min(edge,float(outside.min()))
 if outside.min()<0:clip.append([name,float(outside.min())])
 overlap=(y<59)|((x>209)&(x<359)&(y>466)&(y<536))|((x>24)&(x<566)&(y>565)&(y<609))|((x>52)&(x<290)&(y>630)&(y<1307))
 if overlap.any():text.append([name,(np.flatnonzero(overlap.any(1))+f).tolist()])
 for k,t,q in [('last attached',f,o),('first airborne',f+1,z),('touchdown',h,z)]:
  tasks[t].append((q,k,world[t-f].copy()))
 centre=world[:,27:152].mean(1)
 initial=float(np.linalg.norm(centre[1]-centre[0])*1000.)
 first_departure.append(initial)
 rows.append(dict(parent=name,flying_mesh=z.name,launch=f,contact=h,clears=c,
   first_centre_displacement_mm=round(initial,5),flight_frames=h-f,minimum_rest_clearance_mm=round(float(low[h-f:].min()),5)))
 ages.append(h-f);first.append(f)
print('Aoba',len(faces),'florets; first free frames',min(first)+1,max(first)+1,'ground',summary(still),'edge',edge,'overlays',len(text),flush=True)
lens=next(c for c in s.objects if c.name.startswith('67 ·'))
follow=D.objects[lens['Flower']];drift=D.objects[lens['Air control']]
assert int(lens['Cast frame'])==751 and int(lens['Land frame'])==785
subject_errors=[];depth_errors=[]
for t in range(747,788):tasks[t]
for t,pending in sorted(tasks.items()):
 s.frame_set(t);dep=bpy.context.evaluated_depsgraph_get()
 if 747<=t<=787:
  item=drift if t>751 else follow
  assert not item.hide_render
  centre=graph(item,dep)[27:152].mean(0)
  matrix=np.asarray(lens.matrix_world.inverted())
  local=matrix[:3,:3]@centre+matrix[:3,3]
  subject_errors.append(1000*float(np.linalg.norm(local[:2])))
  depth_errors.append(1000*abs(float(local[2])+lens.data.dof.focus_distance))
 for o,k,x in pending:
  assert not o.hide_render,(t,o.name,k)
  err=1000.*float(np.linalg.norm(graph(o,dep)-x,axis=-1).max())
  (origins if k=='last attached' else revisit).append(err)
print('Aoba handoff',summary(origins),summary(revisit),flush=True)
out={'master_sha256':src,'linked_florets':len(faces),'distinct_original_sprays':len({z['Aoba · source spray']for z in faces.values()}),
 'camera_67':dict(subject=follow.name,frames=[747,787],petal_centre_offset_from_optical_axis_mm=summary(subject_errors),focus_depth_error_mm=summary(depth_errors)),
 'attachment_last_frame':summary(first),'last_attached_floret_object_scale':summary(remaining),'airborne_frames':summary(ages),
 'handoff_control_mesh_delta_mm':summary(origins),'live_airborne_and_landing_delta_mm':summary(revisit),
 'first_centroid_step_mm':summary(first_departure),'in_flight_minimum_clearance_mm':summary(active),
 'first_contact_clearance_mm':summary(touch),'all_rest_clearances_mm':summary(still),
 'profile_inset_px':edge,'off_frame':clip,'geometry_intersecting_reference_text_zone_dates':text,
 'scope':'World coordinates in the offline Blender scene, before subdivision. Integer frames of the first shed cycle. The comparison uses every one of the 157 points on each whole flower; the airborne pose is stored on the last attached frame but is shown only after it. Every position in flight and at rest is recomputed directly from the linked shape keys, quaternion and motion curves. Native graph cross-checks on the last attached pose, first free pose and touch down. Distance is relative to the 18 mm studio plane, not grass contacts or an inter-object collision check. Text rectangles are vertex tests only, not visibility.', 'events':rows}
study=[]
sides=[next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(v+' ·'))for v in ('66','69')]
assert sides[0]['Pinna']==sides[1]['Pinna'] and sides[0]['Index']==sides[1]['Index']
for t in [*range(737,747),755]:
 s.frame_set(t)
 d=bpy.context.evaluated_depsgraph_get()
 for leafcam in (sides if t==755 else sides[:1]):
  leaf=D.objects[leafcam['Pinna']]
  assert not leaf.hide_render
  v=graph(leaf,d)[-61*leaf['Leaflets']:].reshape(-1,61,3)[leafcam['Index']]
  a=leafcam.calc_matrix_camera(d,x=leafcam['Width'],y=leafcam['Height'])
  w=np.array(a@leafcam.matrix_world.inverted())
  pt=v@w[:,:3].T+w[:,3]
  pos=pt[:,:2]/pt[:,3,None]*.5+.5
  q=(.63*pos[22]+.37*pos[37]) if leafcam==sides[0] else .55*pos[27]+.45*pos[37]
  study.append(dict(frame=t,camera=leafcam.name,leaf=leaf.name,index=int(leafcam['Index']),midrib_xy=q.tolist(),
    terminal_xy=pos[37].tolist(),minimum_tip_inset=float(np.minimum(pos[37],1.-pos[37]).min())))
print('PINNA LENS',study[-2:],flush=True)
out['leaf_view']=dict(note='Unobstructed projection of the named midrib and tip controls in each full still gate, measured from lower left. Not an occlusion test; the aspect of the movie differs slightly.',views=study)
Path('air-check.json').write_text(json.dumps(out,indent=2,ensure_ascii=False))
assert len(origins)==296 and len(revisit)==592 and len(set(first))>8
assert max(origins)<.02 and max(revisit)<.02
assert min(active)>.1 and min(still)>.08 and max(still)<.66
assert min(first_departure)>1 and max(first_departure)<120 and edge>0

assert max(subject_errors)<.05 and max(depth_errors)<.05
