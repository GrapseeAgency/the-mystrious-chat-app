"""Fingerprint inherited scene DNA while comparing exact published Ochiba to Kihada."""
import bpy,numpy as np,hashlib,json,os
from pathlib import Path
D=bpy.data;S=bpy.context.scene
q=Path(os.environ['FINGERPRINT'])
M='Ochiba · inactive placeholder'
CONTROL='Ochiba · actual late-fall leaf '
A='Awase · compressed unfolding vector'
dig={}
def put(g,x):
 h=dig.setdefault(g,hashlib.sha256());h.update(x if isinstance(x,bytes)else json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode());h.update(b'\0')
def arr(g,x,k,n,dt='f'):
 a=np.empty(n*len(x),dt);x.foreach_get(k,a);put(g,a.tobytes())
def base(x):
 if isinstance(x,bpy.types.ID):return ['id',x.name]
 if hasattr(x,'to_list'):return x.to_list()
 if isinstance(x,(str,int,float,bool))or x is None:return x
 return str(type(x))
root=S.name
assert root.startswith(('Tare •','Ochiba •'))and tuple((S.frame_start,S.frame_end))==(1,1092)
def scene_name(n):return 'the one original wisteria source' if n==root else n
counts={}
for ob in sorted((v for v in D.objects ),key=lambda a:a.name):
 label='plant objects'
 put(label,[ob.name,ob.type,ob.parent.name if ob.parent else None,ob.data.name if ob.data else None,
  ob.hide_render,ob.hide_viewport,ob.rotation_mode,[list(v)for v in ob.matrix_parent_inverse]])
 put(label,[list(v)for v in ob.matrix_basis])
 put(label,sorted(c.name for c in ob.users_collection))
 put(label,list(ob.color))
 put(label,[([('DATA' if s.material and s.material.name.startswith('Kihada · ')else s.link),
   s.material.get('Kihada · original material',s.material.name)if s.material else None])for s in ob.material_slots])
 z=ob.animation_data
 put(label,z.action.name if z and z.action else None)
 if z:
  for f in sorted(z.drivers,key=lambda a:(a.data_path,a.array_index)):
   
   d=f.driver
   put('original object driver links',[ob.name,f.data_path,f.array_index,f.mute,d.expression,d.type,[[v.name,v.type,[(base(t.id),t.data_path,t.transform_type,t.transform_space)for t in v.targets]]for v in d.variables]])
 for c in ob.constraints:
  put(label,[c.name,c.type,base(getattr(c,'target',None)),c.influence])
 for m in ob.modifiers:

  put(label,[m.name,m.type,m.show_viewport,m.show_render])
  if m.type=='NODES':put(label,[m.node_group.name,[(k,base(v))for k,v in sorted(m.items())]])
  elif m.type=='SUBSURF':put(label,[m.levels,m.render_levels,m.subdivision_type])
 if ob.type=='CAMERA':
  c=ob.data
  put('optics',[ob.name,c.name,c.type,c.ortho_scale,c.lens,c.clip_start,c.clip_end,base(ob.get('Width')),base(ob.get('Height'))])
counts['objects']=len(D.objects)
for x in sorted((m for m in D.meshes ),key=lambda a:a.name):
 g='native editable surfaces'
 put(g,[x.name,len(x.vertices),len(x.edges),len(x.polygons),[z.name if z else None for z in x.materials]])
 arr(g,x.vertices,'co',3);arr(g,x.edges,'vertices',2,'i');arr(g,x.loops,'vertex_index',1,'i');arr(g,x.polygons,'material_index',1,'i')
 put(g,sorted((p.name,p.domain,p.data_type)for p in x.attributes if not p.name.startswith('Kihada · ')))
 for z in x.attributes:
  if not z.name.startswith(('Kihada · ','.')) and z.data_type in {'FLOAT','FLOAT_VECTOR','FLOAT_COLOR','INT','BOOLEAN'}:
   prop,n,dt={'FLOAT':('value',1,'f'),'FLOAT_VECTOR':('vector',3,'f'),'FLOAT_COLOR':('color',4,'f'),'INT':('value',1,'i'),'BOOLEAN':('value',1,'?')}[z.data_type]
   arr('all inherited named mesh fields',z.data,prop,n,dt)
 if A in x.color_attributes:arr('Awase native pair-opening byte colours',x.color_attributes[A].data,'color',4)
counts['meshes']=len(D.meshes)
for k in sorted(D.shape_keys,key=lambda a:a.name):
 put('shape coordinates',[k.name,k.use_relative,k.animation_data.action.name if k.animation_data and k.animation_data.action else None])
 for x in k.key_blocks:
  put('shape coordinates',[x.name,x.relative_key.name,x.vertex_group,x.mute]);arr('shape coordinates',x.data,'co',3)
counts['shape keys']=len(D.shape_keys)
for x in sorted((v for v in D.actions ),key=lambda a:a.name):
 g='stored action curves'
 put(g,[x.name,len(x.fcurves)]) # Original donor copies explicitly receive a fake-user hold.
 for f in sorted(x.fcurves,key=lambda z:(z.data_path,z.array_index)):
  put(g,[f.data_path,f.array_index,f.extrapolation,f.mute,[k.interpolation for k in f.keyframe_points]])
  for prop in ('co','handle_left','handle_right'):arr(g,f.keyframe_points,prop,2)
counts['actions']=len(D.actions)
for x in sorted(D.scenes,key=lambda s:scene_name(s.name)):
 g='original scene and calendar'
 put(g,[scene_name(x.name),x.frame_start,x.frame_end,x.render.fps,x.render.fps_base,[(a.name,a.frame)for a in x.timeline_markers]])
 put(g,[x.render.resolution_x,x.render.resolution_y,x.render.resolution_percentage,x.camera.name if x.camera else None])
 if x.sequence_editor:
  for a in sorted(x.sequence_editor.sequences,key=lambda p:p.frame_final_start):
   if a.type=='SCENE':
    put(g,[a.name,a.type,scene_name(a.scene.name),a.scene_camera.name,a.frame_final_start,a.frame_final_end,a.frame_start,a.frame_offset_start,a.frame_offset_end])
for x in sorted((m for m in D.materials if not m.name.startswith('Kihada · ')),key=lambda m:m.name):
 g='assigned materials and existing optics'
 put(g,[x.name,x.use_nodes,list(x.diffuse_color)])
 if x.use_nodes:
  t=x.node_tree;put(g,[t.name,[(n.name,n.type,n.label)for n in t.nodes]])
  put(g,[(l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in t.links])
  for n in t.nodes:
   if hasattr(n,'color_ramp'):
    put(g,[n.color_ramp.interpolation,[[v.position,list(v.color)]for v in n.color_ramp.elements]])
   for i in n.inputs:
    if hasattr(i,'default_value'):put(g,[i.identifier,base(i.default_value)])
  ab=t.animation_data
  if ab:
   for f in ab.drivers:put(g,[f.data_path,f.array_index,f.driver.expression])
   for f in ab.action.fcurves if ab.action else []:arr(g,f.keyframe_points,'co',2)
for t in sorted(D.node_groups,key=lambda n:n.name):
 put('original geometry node graphs',[t.name,[(n.name,n.type,n.label)for n in t.nodes],
       [(l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in t.links]])
counts['node_groups']=len(D.node_groups)
counts['materials']=sum(not m.name.startswith('Kihada · ')for m in D.materials)
with open(D.filepath,'rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
out=dict(master_sha256=sha,counters=counts,fingerprints={k:v.hexdigest()for k,v in dig.items()},
 scope='All existing objects, cameras, native shape coordinates, mesh topology and inherited named data, original stored action curves, animations, calendar, original materials and Geometry Nodes links. Exact old material is used in the normalized comparison for only the two added Kihada object-level shader overrides; underlying data-level material checked unchanged. Only new Kihada attributes and materials are excluded.')
q.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print('ORIGINAL DRAWINGS',counts,flush=True)
