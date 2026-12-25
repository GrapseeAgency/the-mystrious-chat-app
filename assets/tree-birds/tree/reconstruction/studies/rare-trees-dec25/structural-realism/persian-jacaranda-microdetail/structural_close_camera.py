"""In-memory close proof camera targeting actual evaluated living structural wood.
Does not render or save. Caller must pin exact new master, grant one native slot,
and for Persian perform the approved exact linked-leaf proof before adding the
temporary camera. Preserve original profile camera and source disk unchanged.
"""
import bpy, math
from mathutils import Vector
import numpy as np
def unit(v):
 v=Vector(v);assert v.length>1.e-8;return v.normalized()
def rings(obj,dep,graph):
 e=obj.evaluated_get(graph);n=13 if dep<=2 else 9;k=11 if dep<=1 else 7
 assert len(e.data.vertices)==n*k
 coords=np.asarray([list(e.matrix_world@v.co)for v in e.data.vertices],dtype='f8').reshape(n,k,3)
 return coords,coords.mean(axis=1)
def at(arr,t):
 u=float(np.clip(t,0,1))*(len(arr)-1);i=min(len(arr)-2,int(u));return arr[i]*(1-u+i)+arr[i+1]*(u-i)
def view_fit(target,direction,points,minimum,margin=1.18):
 p=Vector(target);d=unit(direction);q=(-d).to_track_quat('-Z','Y');qi=q.inverted()
 projected=[qi@(Vector(x)-p)for x in np.asarray(points).reshape(-1,3)]
 bounds=[min(v.x for v in projected),max(v.x for v in projected),min(v.y for v in projected),max(v.y for v in projected)]
 scale=max(minimum,2*margin*max(abs(x)for x in bounds))
 assert all(abs(x)<=scale/2 for x in bounds)
 return p,d,scale,bounds
def actual_close_frame(slug,shot):
 assert slug in ('persian-silk-tree','cerrado-jacaranda-study')
 assert shot in ('root-overview','root-bark','major-union')
 return (738 if slug=='persian-silk-tree'else 774)if shot=='major-union'else 605
def create_actual_close_camera(A,slug,shot):
 S=bpy.context.scene;D=bpy.data
 assert 'structural_living_junction_revision'in A and S.camera.name==A['full_profile_camera']
 f=actual_close_frame(slug,shot);assert S.frame_current==f,'Set true source frame and complete any required original geometry proof first.'
 # Use actual native evaluated vertices at the chosen true source clock.
 g=bpy.context.evaluated_depsgraph_get();W=A['stable_axis_history'];dep={};wmap={}
 for row in W:
  i=row['id'];dep[i]=0 if row['parent']is None else dep[row['parent']]+1;wmap[i]=row
 stem,sc=rings(D.objects[wmap[0]['native_object']],0,g)
 toes={i:rings(D.objects[row['native_object']],dep[i],g)for i,row in wmap.items()if 'root toe'in row['native_object']}
 assert len(toes)==6
 if shot=='root-overview':
  # Elevated oblique view; whole plate and emerging toe paths, including
  # underground endpoint positions as framing witnesses for crop safety.
  root=np.concatenate([a.reshape(-1,3)for a,c in toes.values()])
  lowstem=stem[sc[:,2]<.72].reshape(-1,3);assert len(lowstem)
  midpoint=(root.min(axis=0)+root.max(axis=0))*.5;target=np.array([midpoint[0],midpoint[1],.14])
  points=np.concatenate([root,lowstem])
  p,d,scale,bounds=view_fit(target,(.35,-.80,.62),points,1.85)
  detail=dict(root_toe_ids=sorted(toes),all_six_toe_geometry_and_lower_bole_projected=True,intentional_crop=False)
 elif shot=='root-bark':
  # Move around actual root radial fan toward a real toe, rather than staring
  # horizontally at the trunk and mistaking the visible first toe for all roots.
  front=Vector((.15,-1.,0.));choices=[]
  for i,(a,c)in toes.items():
   v=Vector(c[-1]-c[0]);v.z=0.
   if v.length>1.e-6:choices.append((unit(v).dot(unit(front)),i))
  i=max(choices)[1];a,c=toes[i]
  mid=c[len(c)//3];base=sc[0];target=.56*mid+.44*base;target[2]=max(.085,float(target[2])+.13)
  ray=unit(Vector((c[-1,0]-c[0,0],c[-1,1]-c[0,1],0.)))
  side=Vector((-ray.y,ray.x,0.));direction=unit(.89*ray+.45*side+Vector((0,0,.36)))
  points=np.concatenate([stem[:2].reshape(-1,3),a[:5].reshape(-1,3)])
  # Intentionally crop distal roots; preserve the close root collar and actual
  # bark contact, not an unverified whole-root framing claim.
  p,d,scale,bounds=view_fit(target,direction,points,.70,1.10)
  detail=dict(selected_root_toe_id=i,full_plate_view=False,intentional_crop=True,actual_root_mid_center_m=mid.tolist())
 else:
  # Existing mature primary branch seats, not a generic arbitrary fork.
  i=246 if slug=='persian-silk-tree'else 7
  row=wmap[i];assert row['parent']==0 and row['parent_station']>.60
  child,cc=rings(D.objects[row['native_object']],dep[i],g)
  t=float(row['parent_station']);seat=at(sc,t)
  v=Vector(cc[3]-cc[0]);v.z=0.;v=unit(v)
  side=unit(Vector((-v.y,v.x,0.)))
  if side.y>0:side=-side
  d0=unit(side+Vector((0,0,.22)))
  target=seat*.64+cc[2]*.36
  j=int(round(t*(len(sc)-1)));points=np.concatenate([stem[max(0,j-1):min(len(stem),j+2)].reshape(-1,3),child[:4].reshape(-1,3)])
  p,d,scale,bounds=view_fit(target,d0,points,.84,1.13)
  detail=dict(parent_axis_id=0,child_axis_id=i,unchanged_material_station=t,actual_native_parent_seat_m=seat.tolist(),actual_child_first_ring_center_m=cc[0].tolist(),intentional_crop=True)
 name='QA temporary actual structural '+shot;assert name not in D.objects and name not in D.cameras
 camdata=D.cameras.new(name);camdata.type='ORTHO';camdata.ortho_scale=scale;camdata.clip_start=.003;camdata.clip_end=50.;camdata.dof.use_dof=False
 cam=D.objects.new(name,camdata);S.collection.objects.link(cam);cam.location=p+d*3.;cam.rotation_euler=(p-cam.location).to_track_quat('-Z','Y').to_euler()
 S.camera=cam;S.render.resolution_x=768;S.render.resolution_y=768;S.render.resolution_percentage=100
 bpy.context.view_layer.update()
 receipt=dict(scope='Temporary actual evaluated native geometry close framing only. No source save, no render performed by this helper, no claim of visual/art acceptance. Original profile camera remains in native datablocks.',shot=shot,native_source_frame=f,temporary_camera_name=name,actual_target_m=list(p),view_direction=list(d),ortho_scale_m=scale,square_resolution=[768,768],projected_actual_witness_bounds_m=bounds,native_camera_matrix=[list(q)for q in cam.matrix_world],detail=detail)
 return cam,receipt
