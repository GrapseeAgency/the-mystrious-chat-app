"""Read-only A/B of exact old and new native files, including actual emitted bark age."""
from pathlib import Path
import sys, json, hashlib, collections
import bpy, numpy as np
O,C,tag=sys.argv[sys.argv.index('--')+1:];O=Path(O);C=Path(C)
r=json.loads((C.parent/'authoring.json').read_text())
def H(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert H(bpy.data.filepath)==r['parent_SHA256'] and H(C)==r['master_SHA256']
A=r['attribute']; group=[x for x in r['affected_carriers'] if x['scene'].startswith(tag)]
targets={x['actor']:x for x in group};assert len(targets)==2
def arr(a,n,k,d):
 p=np.empty(len(a)*n,d);a.foreach_get(k,p);return p.reshape(-1,n)
def mesh(m,stored=False):
 def enc(a,n,k,d):return arr(a,n,k,d).tobytes()
 h=hashlib.sha256()
 for a,n,k,d in [(m.vertices,3,'co','<f4'),(m.edges,2,'vertices','<i4'),(m.loops,1,'vertex_index','<i4'),(m.polygons,1,'loop_total','<i4')]:
  h.update(enc(a,n,k,d))
 if stored:
  for q in m.materials:h.update((q.name if q else '').encode())
  if m.shape_keys:
   for k in m.shape_keys.key_blocks:h.update(k.name.encode()+enc(k.data,3,'co','<f4'))
 return h.hexdigest()
def action(a):
 h=hashlib.sha256()
 for f in a.fcurves:
  h.update(f.data_path.encode()+str(f.array_index).encode()+f.extrapolation.encode())
  for k in f.keyframe_points:h.update(k.interpolation.encode()+np.asarray([*k.co,*k.handle_left,*k.handle_right],'<f4').tobytes())
 return h.hexdigest()
def graph(g):
 if not g:return None
 return (sorted((n.name,n.bl_idname,getattr(getattr(n,'node_tree',None),'name',None))for n in g.nodes),
 sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in g.links))
def bank():
 return dict(meshes={x.name:mesh(x,True)for x in bpy.data.meshes},graphs={n.name:graph(n)for n in bpy.data.node_groups},
 materials={x.name:graph(x.node_tree)for x in bpy.data.materials},actions={a.name:action(a)for a in bpy.data.actions},
 maps={i.name:hashlib.sha256(i.packed_file.data).hexdigest()for i in bpy.data.images if i.packed_file},
 texts={t.name:hashlib.sha256(t.as_string().encode()).hexdigest()for t in bpy.data.texts},
 scene_rosters={s.name:tuple(sorted(x.name for x in s.objects))for s in bpy.data.scenes})
def scene():
 s=next(s for s in bpy.data.scenes if s.name.startswith(tag));bpy.context.window.scene=s;return s
frames=(414,930,962,1058,1144,1191,1222,1272,1326,1471,1691,2056,2421,2604,3151,4246,4429,6436,8261,9539,9617,9721,9826,9849,9904)
def pose(s,f,edited=False):
 s.frame_set(f);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
 people=collections.Counter();inst=[];hf=hashlib.sha256()
 for k in g.object_instances:
  if not k.is_instance:continue
  key=k.object.name
  people[key.split()[0]]+=1
  inst.append((k.parent.name+'\0'+key).encode()+np.asarray(k.matrix_world,dtype='<f4').tobytes())
 for b in sorted(inst):hf.update(b)
 banks=hashlib.sha256();shape={};shader_age={};n_cam=0
 for o in sorted(s.objects,key=lambda q:q.name):
  e=o.evaluated_get(g)
  if o.type=='CAMERA':
   n_cam+=1
   x=(*np.asarray(e.matrix_world,dtype='<f4').ravel(),e.data.lens,e.data.shift_x,e.data.shift_y,e.data.dof.focus_distance,e.data.ortho_scale,e.data.dof.aperture_fstop)
   banks.update(o.name.encode()+np.asarray(x,dtype='<f4').tobytes())
  if o.type!='MESH':continue
  if o.get('V67 ID') or 'First Wood' in o.name or 'Afterlight / settled' in o.name or 'Root flare' in o.name:
   banks.update(o.name.encode()+bytes([e.hide_viewport,e.hide_render])+np.asarray(e.matrix_world,dtype='<f4').tobytes())
   if not(e.hide_render or e.hide_viewport):banks.update(arr(e.data.vertices,3,'co','<f4').tobytes())
  if o.name in targets:
   p=e.data;vis=not(e.hide_viewport or e.hide_render) and len(p.polygons)>0
   shape[o.name]=dict(visible=vis,xyz_topology_sha256=mesh(p)if vis else None,verts=len(p.vertices) if vis else 0,faces=len(p.polygons)if vis else 0)
   if not vis:continue
   old_mat=[m.name for m in p.materials if m]
   material='Bark • Wood remembers its summers' if edited else 'Bark • cinnamon shoot'
   assert material in old_mat,(tag,f,o.name,old_mat,p.name)
   foo=p.attributes.get(A)
   if not edited:
    assert foo is None
   else:
    assert foo is not None and foo.domain=='POINT' and foo.data_type=='FLOAT',(tag,f,o.name,list(p.attributes.keys()))
    ts=arr(foo.data,1,'value','<f4').ravel()
    old_age=p.attributes.get('first frame');err=None
    if f<1145:assert np.max(abs(ts))<1.e-6
    if old_age is not None:
     ng=next(m.node_group for m in o.modifiers if m.type=='NODES'and m.node_group.name==targets[o.name]['additive_group'])
     phase=ng.nodes['Advance • shoot years'].outputs[0].default_value
     expected=(phase-arr(old_age.data,1,'value','<f4').ravel())*.1 if f>=1145 else np.zeros_like(ts)
     err=float(np.max(abs(ts-expected)));assert err<.00002,(tag,f,err)
    shader_age[o.name]=dict(age_min=float(ts.min()),age_max=float(ts.max()),vertices_read=len(ts),warm_vertices=int((ts<=1.15).sum()),maturing_vertices=int(((ts>1.15)&(ts<6.4)).sum()),mature_vertices=int((ts>=6.4).sum()),read_against_original_birth_error_years=err)
 return dict(frame=f,instances=hf.hexdigest(),instance_types=dict(people),original_tree_and_camera_coordinates=banks.hexdigest(),n_cameras=n_cam,targets_shape=shape,age_layer=shader_age)
s=scene();B=bank();X=[pose(s,f) for f in frames]
print(tag,'exact parent sampled',len(X),flush=True)
bpy.ops.wm.open_mainfile(filepath=str(C),load_ui=False,use_scripts=False)
s=scene();C0=bank()
for k,d in B.items():
 for n,v in d.items():assert C0[k].get(n)==v,(k,n,'old native bank changed')
Y=[pose(s,f,True)for f in frames]
for x,y in zip(X,Y):
 assert all(x[k]==y[k]for k in x if k!='age_layer'),(tag,x['frame'],'coordinate, topology or unmatched original actor discrepancy',x['targets_shape'],y['targets_shape'])
phase={f:r0['age_layer'] for f,r0 in zip(frames,Y)}
assert max((c['mature_vertices']for f in (9539,9721,9904)for c in phase[f].values()),default=0)>1000
assert any(c['maturing_vertices']>20 for f in (2421,2604,3151,4246)for c in phase[f].values())
O.mkdir(parents=True,exist_ok=True)
(O/(tag+'-native-ab.json')).write_text(json.dumps(dict(scene=s.name,Blender=bpy.app.version_string,parent_SHA256=r['parent_SHA256'],master_SHA256=r['master_SHA256'],
 protected_banks={q:len(v)for q,v in B.items()},dated_native_compare=[dict(old=x,new=y)for x,y in zip(X,Y)],
 scope='Actual evaluated Blender coordinates and attributes for inherited cameras, woody life, mother ground, flowers, leaves, buds and fruits. A measurable material change only on original emerged fine wood. Finite modeled stages and seasons, not field biophysics or phone hardware.'),indent=2,ensure_ascii=False)+'\n')
print(tag,'complete',len(X),'native A/B rows',flush=True)
