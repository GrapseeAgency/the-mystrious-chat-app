"""Compare both files after independent read of pinned exact published input.
Samples do not establish botanical calibration or collision freedom."""
import bpy,sys,numpy as np,hashlib,json,collections,math,os
from pathlib import Path
D=Path(sys.argv[sys.argv.index('--')+1]).resolve()
NEW=Path(sys.argv[sys.argv.index('--')+2]).resolve()
choice=sys.argv[sys.argv.index('--')+3:]
H=json.loads((NEW.parent/'draw-of-air-authoring.json').read_text())
aliases={r['alias']:r['source_donor']for g in H['scopes'].values()for q in g['older']for r in q['marked']}
SAMP=[int(x)for x in choice] or [978,1069,1133,1144,1145,1182,1326,1509,3516,4246,6436,9617,9721,9826,9904]
SAMP=list(dict.fromkeys([*SAMP,989,1100,1114,1127,1145,1248,1509,1510,2682,3151,3516,9539,9540,9581,458,556]))
def dig(data):return hashlib.sha256(data).hexdigest()
def ar(a,key='co',w=3,dtype='<f4'):
 v=np.empty(len(a)*w,dtype=dtype);a.foreach_get(key,v);return v.reshape(-1,w)
def mesh_signature(m):
 # Native material indices and any existing rest data remain where authored. Afterlight instance matrices are now included.
 # Hash both the base and every shape key, before modifiers.
 H=hashlib.sha256()
 H.update(ar(m.vertices).tobytes())
 for k,a in (('vertices',m.edges),('vertex_index',m.loops)):
  H.update(ar(a,k,w=2 if k=='vertices' else 1,dtype='<i4').tobytes())
 n=0
 if m.shape_keys:
  for k in m.shape_keys.key_blocks:
   H.update(k.name.encode());H.update(ar(k.data).tobytes());n+=len(k.data)
 return [H.hexdigest(),len(m.vertices),n,len(m.polygons)]
def actions():
 result={}
 for a in bpy.data.actions:
  H=hashlib.sha256();n=0
  for c in a.fcurves:
   H.update(c.data_path.encode());H.update(str(c.array_index).encode())
   for k in c.keyframe_points:
    H.update(np.array([*k.co,*k.handle_left,*k.handle_right],'<f4').tobytes());H.update(k.interpolation.encode())
    n+=1
  result[a.name]=[H.hexdigest(),n]
 return result
def structure(t):
 if not t:return None
 return [sorted((n.name,n.bl_idname,n.label,getattr(n,'operation',''),getattr(n,'attribute_name','')) for n in t.nodes),
         sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in t.links)]
def snapshot():
 pack={i.name:dig(i.packed_file.data)for i in bpy.data.images if i.packed_file};assert len(pack)==7
 axes={}
 for s in bpy.data.scenes:
  if not s.name.startswith(('01','04')):continue
  axes[s.name]=sorted([(o['V67 ID'],o['support'],int(o['first sampled age']),int(o['branch order']),o.data.name)for o in s.objects if 'V67 ID' in o])
  assert len(axes[s.name])==1016
 M={m.name:mesh_signature(m) for m in bpy.data.meshes}
 cameras={}
 for scene in bpy.data.scenes:
  bpy.context.window.scene=scene;scene.frame_set(1145);bpy.context.view_layer.update()
  dg=bpy.context.evaluated_depsgraph_get()
  for o in scene.objects:
   if o.type!='CAMERA':continue
   ev=o.evaluated_get(dg)
   cameras[o.name]=dict(name=ev.data.name,matrix=[list(x)for x in ev.matrix_world],lens=ev.data.lens,orthographic=ev.data.ortho_scale)

 retained_bark={}
 litter={}
 imprint={}
 lamina={}
 for o in bpy.data.meshes:
  ls=sorted(a.name for a in o.attributes if a.name.startswith('Lamina • '))
  if ls:lamina[o.name]=dig(b''.join(z.encode()+ar(o.attributes[z].data,'vector').tobytes()for z in ls))
 for m in bpy.data.meshes:
  rows=sorted(a.name for a in m.attributes if a.name.startswith('Imprint '))
  if rows:
   check=hashlib.sha256()
   for a in rows:
    check.update(a.encode());check.update(ar(m.attributes[a].data,'vector').tobytes())
   imprint[m.name]=check.hexdigest()
 for m in bpy.data.meshes:
  names=sorted(x.name for x in m.attributes if x.name.startswith('Afterlight '))
  if not names:continue
  H=hashlib.sha256()
  for a in names:
   x=m.attributes[a]
   if x.data_type=='FLOAT_VECTOR':
    H.update(ar(x.data,'vector',3).tobytes())
   else:
    assert x.data_type in ('INT','FLOAT'),(a,x.data_type)
    H.update(ar(x.data,'value',1,'<i4' if x.data_type=='INT' else '<f4').tobytes())
   H.update(a.encode())
  litter[m.name]=H.hexdigest()
 for m in bpy.data.meshes:
  if 'FW Cork coordinates' not in m.attributes:continue
  V=ar(m.attributes['FW Cork coordinates'].data,'vector')
  W=ar(m.attributes['FW Mature cortex'].data,'vector')
  age=ar(m.attributes['FW Cork born'].data,'value',1)
  retained_bark[m.name]=dig(V.tobytes()+W.tobytes()+age.tobytes())
 assert len(retained_bark)>=2050
 return dict(first_lamina=lamina,imprint=imprint,afterlight_litter=litter,materials={m.name:structure(m.node_tree)for m in bpy.data.materials},groups={g.name:structure(g)for g in bpy.data.node_groups},packed=pack,meshes=M,axes=axes,actions=actions(),cameras=cameras,retained_bark=retained_bark)
def native(is_new):
 q={};bark={}
 vname='FW Cork coordinates';bname='FW Cork born'
 for s in bpy.data.scenes:
  if not s.name.startswith(('01','04')):continue
  tag=s.name[:2];bpy.context.window.scene=s
  tr=next(o for o in s.objects if o.get('V67 ID')=='trunk')
  leaf=('Field / ' if tag=='01'else'Profile / ')+'Feather shoots'
  pfx=tag+' / First Wood / '
  bark[tag]={}
  for fr in SAMP:
   s.frame_set(fr);g=bpy.context.evaluated_depsgraph_get()
   ids=[pfx+'Leader',pfx+'Lateral',*[o.name for o in s.objects if o.name.startswith(pfx+'Leaf ') and fr>=1085]] if 962<=fr<=1144 else [tr.name,leaf,*[o.name for o in s.objects if o.get('support')=='trunk' and 'V67 ID' in o]]
   W=hashlib.sha256();K=hashlib.sha256();c=collections.Counter();set0=[]
   # The intentional first-leaf visibility/deformation is evaluated separately.
   ids=[n for n in ids if not n.startswith(pfx+'Leaf ')]
   for n in ids:
    o=s.objects[n]
    if o.hide_render:continue
    z=o.evaluated_get(g);P=ar(z.data.vertices);W.update(n.encode());W.update(P.tobytes());W.update(np.asarray(z.matrix_world,dtype='<f4').tobytes())
    v=z.data
    if is_new and len(v.vertices)>0 and vname in v.attributes and n!=leaf and not n.startswith(pfx+'Leaf '):
     uv=ar(v.attributes[vname].data,'vector')
     born=ar(v.attributes[bname].data,'value',w=1)
     assert len(uv)==len(P) and np.isfinite(uv).all() and np.isfinite(born).all() and np.max(abs(uv))>.009, (s.name,fr,n)
     expanded=ar(v.attributes['FW Mature cortex'].data,'vector');assert len(expanded)==len(uv) and np.isfinite(expanded).all()
     set0.append([n,len(uv),float(np.ptp(uv,axis=0).max()),float(born.min()),float(born.max())])
    elif is_new and len(v.vertices)>0 and n!=leaf and not n.startswith(pfx+'Leaf '):
     raise ValueError(('Missing stable coordinates',fr,n))
   instances=[]
   for it in g.object_instances:
    if it.is_instance:
     source=aliases.get(it.object.name,it.object.name);c[source.split()[0]]+=1
     instances.append((source,np.asarray(it.matrix_world,dtype='<f4').tobytes()))
   for source,x in sorted(instances):K.update(source.encode());K.update(x)
   q[(tag,fr)]=[W.hexdigest(),K.hexdigest(),dict(c)]
   bark[tag][str(fr)]=set0
   print(tag,fr,dict(c),len(set0),flush=True)
 return q,bark
control=snapshot()
old=dig(Path(bpy.data.filepath).read_bytes())
assert old=='2327d539c51ceefd9581ad8e0a6b8eb2711317abb04b2590e208a682279b012b'
before,_=native(False)
bpy.ops.wm.open_mainfile(filepath=str(NEW),load_ui=False,use_scripts=False)
saved=snapshot()
assert saved['first_lamina']==control['first_lamina'] and len(saved['first_lamina'])==8
assert saved['imprint']==control['imprint'] and len(saved['imprint'])==17
assert saved['afterlight_litter']==control['afterlight_litter'] and len(saved['afterlight_litter'])==2
assert all(saved['meshes'][k]==v for k,v in control['meshes'].items()) and saved['axes']==control['axes'] and saved['packed']==control['packed'] and saved['retained_bark']==control['retained_bark']
assert {k:saved['actions'][k]for k in control['actions']}==control['actions']
for category in ('materials','groups'):
 assert {k:saved[category][k]for k in control[category]}==control[category],category
assert set(control['cameras'])==set(saved['cameras'])
camera_error=0.
for key,a in control['cameras'].items():
 b=saved['cameras'][key]
 d=float(np.max(abs(np.asarray(a['matrix'])-np.asarray(b['matrix']))))
 camera_error=max(d,camera_error)
 assert a['name']==b['name'] and abs(a['lens']-b['lens'])<1e-6 and abs(a['orthographic']-b['orthographic'])<1e-6 and d<2e-6,(key,d,a,b)
after,reports=native(True)
assert after==before,[(k,a,b)for k,a,b in zip(before.keys(),before.values(),after.values())if a!=b]
proof=dict(pinned_parent_SHA256=old,validated_distal_flex_aliases=len(aliases),output_SHA256=dig(NEW.read_bytes()),unchanged_meshes=len(control['meshes']),unchanged_mesh_xyz_controls=sum(t[1]+t[2]for t in control['meshes'].values()),
 ancestry_sha256=dig(json.dumps(control['axes'],sort_keys=True).encode()),tagged_axes_each=1016,unchanged_actions=len(control['actions']),unchanged_fcurve_keys=sum(x[1]for x in control['actions'].values()),
 preserved_original_materials=len(control['materials']),preserved_original_node_groups=len(control['groups']),preserved_original_cameras=len(control['cameras']),original_camera_max_matrix_error=camera_error,unchanged_maps=control['packed'],unchanged_bark_surfaces=len(control['retained_bark']),
 preserved_first_lamina_fields=len(saved['first_lamina']),preserved_imprint_cork_station_meshes=len(saved['imprint']),preserved_afterlight_litter_point_meshes=len(saved['afterlight_litter']),frames=SAMP,native_cases=[dict(pose=a,frame=f,visible_wood_hash=x[0],instance_matrix_hash=x[1],instance_counts=x[2]) for (a,f),x in after.items()],bark_attributes=reports,
 scope="Both files reopened in Blender 4.3.2. Exact mesh positions, edge indices, face loops and every shape-key XYZ; exact fcurve key coordinates and handles; old camera datablocks and packed maps. Primary branch evaluated vertex/transform hash and all native organ instance transforms at each named pose. No displacement or biology accuracy claimed.")
out=D/('readback-'+str(SAMP[0])+'-'+str(SAMP[-1])+'.json')
out.write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
print('Matched',len(before),'native cases.',out.name,flush=True)
