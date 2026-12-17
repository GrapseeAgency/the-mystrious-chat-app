"""Read-only exact geometry, optic and clock signatures for the same plant."""
import bpy,hashlib,struct
import numpy as np
from pigment import GROUP
def add(h,*z):
 for b in z:
  if not isinstance(b,bytes):b=repr(b).encode()
  h.update(struct.pack('<I',len(b)));h.update(b)
def arr(li,k,n=1,dt='f'):
 a=np.empty(len(li)*n,dtype=dt);li.foreach_get(k,a);return a.tobytes()
def curves(h,o):
 if not(o.animation_data and o.animation_data.action):return
 act=o.animation_data.action
 for c in sorted(act.fcurves,key=lambda c:(c.data_path,c.array_index)):
  add(h,c.data_path,c.array_index,c.extrapolation,[(q.interpolation,q.easing)for q in c.keyframe_points],
      *(arr(c.keyframe_points,k,2)for k in ('co','handle_left','handle_right')))
def raw():
 D=bpy.data;S=bpy.context.scene
 world,beams,shape,years=(hashlib.sha256()for _ in range(4));nv=nk=0
 for o in sorted(D.objects,key=lambda o:o.name):
  add(world,o.name,o.type,o.hide_render,o.parent.name if o.parent else None,sorted(c.name for c in o.users_collection),
      np.asarray(o.matrix_basis,'f').tobytes())
  curves(world,o)
  if o.type=='CAMERA':
   c=o.data;add(beams,o.name,c.type,c.lens,c.sensor_width,c.sensor_height,c.shift_x,c.shift_y,c.clip_start,c.clip_end,
      c.dof.use_dof,c.dof.aperture_fstop,c.dof.focus_distance);curves(beams,c)
  if o.type!='MESH':continue
  m=o.data;nv+=len(m.vertices)
  add(world,m.name,arr(m.vertices,'co',3),arr(m.loops,'vertex_index',1,'i'),arr(m.polygons,'material_index',1,'i'),
    [x.get('attached_autumn_original_material',x.name) if x else None for x in m.materials])
  for a in sorted(m.attributes,key=lambda a:a.name):
   key={'FLOAT':('value',1,'f'),'FLOAT_VECTOR':('vector',3,'f'),'FLOAT2':('vector',2,'f'),'INT':('value',1,'i')}.get(a.data_type)
   add(world,a.name,a.domain,a.data_type,len(a.data),arr(a.data,*key)if key else b'')
  for m0 in o.modifiers:
   add(world,m0.name,m0.type,m0.show_render,m0.show_viewport)
   if m0.type=='LATTICE':add(world,m0.strength,m0.object.name)
   if m0.type=='NODES'and m0.node_group:
    g=m0.node_group;n=g.get('attached_autumn_original_group',g.name)
    add(world,n);curves(years,g)
  if m.shape_keys:
   k=m.shape_keys
   curves(shape,k)
   for q in k.key_blocks:nk+=1;add(shape,q.name,q.frame,q.interpolation,arr(q.data,'co',3))
 for o in sorted(D.collections['D | Serrate blades with petiole'].objects,key=lambda o:o.name):
  for x in o.data.materials:
   if x and (x.get('attached_autumn_original_material',x.name)).startswith('Yoshino | leaf flush '):
    add(years,o.name,x.get('attached_autumn_original_material',x.name));curves(years,x.node_tree)
 add(beams,S.camera.name,S.frame_start,S.frame_end,S.render.fps,S.render.resolution_x,S.render.resolution_y,
     [(x.name,x.frame,x.camera.name if x.camera else None)for x in S.timeline_markers])
 return dict(original_data_digest=world.hexdigest(),unchanged_cameras_digest=beams.hexdigest(),original_shapes_digest=shape.hexdigest(),
      original_annual_actions_digest=years.hexdigest(),mesh_vertices=nv,key_count=nk)
