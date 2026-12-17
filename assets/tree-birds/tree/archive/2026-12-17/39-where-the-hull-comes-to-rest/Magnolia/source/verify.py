"""Independent reopened native A/B. Actual ripe fruit instance meshes, wood, litter and optics."""
from pathlib import Path
import bpy,numpy as np,sys,math,hashlib,json
Q,C,tag,calJ=sys.argv[sys.argv.index('--')+1:];Q,C=Path(Q),Path(C)
R=json.loads((C.parent/'authoring.json').read_text())
def H(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert H(bpy.data.filepath)==R['parent_SHA256'] and H(C)==R['master_SHA256'] and H(calJ)==R['calibration_SHA256']
annual=json.loads(Path(calJ).read_text())['forms'][tag]['annual_observed_date_receipts']
route=next(x for x in R['changes'] if x['scene'].startswith(tag))
g0=route['native_form_ground']
def arr(data,k,n,dtype):
 p=np.empty(len(data)*n,dtype);data.foreach_get(k,p);return p.reshape(-1,n)
def digest_mesh(m):
 q=hashlib.sha256(arr(m.vertices,'co',3,'<f4').tobytes())
 for x,shape,n in [(m.edges,'vertices',2),(m.loops,'vertex_index',1),(m.polygons,'loop_total',1)]:
  q.update(arr(x,shape,n,'<i4').tobytes())
 if m.shape_keys:
  for x in m.shape_keys.key_blocks:q.update(x.name.encode()+arr(x.data,'co',3,'<f4').tobytes())
 for x in m.materials:q.update((x.name if x else '').encode())
 return q.hexdigest()
def action(x):
 q=hashlib.sha256()
 for f in x.fcurves:
  q.update(f.data_path.encode()+str(f.array_index).encode()+f.extrapolation.encode())
  for k in f.keyframe_points:q.update(k.interpolation.encode()+np.asarray([*k.co,*k.handle_left,*k.handle_right],'<f4').tobytes())
 return q.hexdigest()
def gt(x):
 return (sorted((n.name,n.bl_idname,getattr(getattr(n,'node_tree',None),'name',None))for n in x.nodes),sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in x.links))
def banks():
 return dict(meshes={m.name:digest_mesh(m)for m in bpy.data.meshes},actions={a.name:action(a)for a in bpy.data.actions},
   graphs={x.name:gt(x)for x in bpy.data.node_groups}, materials={x.name:gt(x.node_tree)if x.node_tree else None for x in bpy.data.materials},
   packed={x.name:hashlib.sha256(x.packed_file.data).hexdigest()for x in bpy.data.images if x.packed_file},
   text={t.name:hashlib.sha256(t.as_string().encode()).hexdigest()for t in bpy.data.texts})
def sel():
 s=bpy.data.scenes[route['scene']];bpy.context.window.scene=s;return s
def mapping(s,f,full):
 s.frame_set(int(f),subframe=float(f-int(f)));bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
 pulse=[];fruit={};q=hashlib.sha256()
 for i in g.object_instances:
  if not i.is_instance:continue
  parent=i.parent.name;k=i.object.name
  if parent==route['actor']and k.startswith('Fruit '):
   k0=str(i.persistent_id[0]);assert k0 not in fruit
   M=np.asarray(i.matrix_world).copy()
   z=arr(i.object.data.vertices,'co',3,'<f4')@M[2,:3]+M[2,3]
   fruit[k0]=dict(position=M[:3,3].tolist(),native_actual_low_world_z=float(z.min()),scale=i.matrix_world.to_scale().x,donor=k,matrix=M.tolist())
  elif full:
   pulse.append(((parent+'\0'+k).encode()+np.asarray(i.matrix_world,dtype='<f4').tobytes()))
 if full:
  for o in sorted(s.objects,key=lambda x:x.name):
   a=o.evaluated_get(g)
   if o.type=='CAMERA':
    q.update(o.name.encode()+np.asarray(a.matrix_world,dtype='<f4').tobytes())
    q.update(np.asarray([a.data.lens,a.data.ortho_scale,a.data.shift_x,a.data.shift_y,a.data.dof.focus_distance,a.data.dof.aperture_fstop],'<f4').tobytes())
   if o.type=='MESH' and (o.get('V67 ID') or 'First Wood' in o.name or 'Root flare' in o.name or 'Afterlight / settled' in o.name):
    q.update(o.name.encode()+bytes([a.hide_render,a.hide_viewport])+np.asarray(a.matrix_world,dtype='<f4').tobytes())
    if not(a.hide_render or a.hide_viewport):q.update(arr(a.data.vertices,'co',3,'<f4').tobytes())
  for b in sorted(pulse):q.update(b)
 return dict(frame=f,fruit=fruit,rest_of_living_scene_sha=q.hexdigest()if full else None,original_other_instances=len(pulse)if full else None)
s=sel();prior=banks();capture={}
control=(962,978,1058,1104,1144,1191,1222,1272,1326,2421,3151,6436,8261,9356,9539,9617,9721,9804,9816,9824,9825)
touch=(9844,9846,9849,9851,9853,9854,9904)

annualf={r['actual_frame'] for r in annual.values()}
dates=sorted(set(control+touch)|annualf)
for f in dates:capture[f]=mapping(s,f,f in control or f in touch)
print(tag,'parent dated poses read',len(dates),flush=True)

assert len(capture[9844]['fruit'])>4
bpy.ops.wm.open_mainfile(filepath=str(C),load_ui=False,use_scripts=False)
s=sel();now=banks()
for k,d in prior.items():
 for n,v in d.items():assert now[k].get(n)==v,(tag,k,n)
A={f:mapping(s,f,f in control or f in touch)for f in capture}
for f,v in A.items():
 assert v['rest_of_living_scene_sha']==capture[f]['rest_of_living_scene_sha'] and v['original_other_instances']==capture[f]['original_other_instances'], (tag,f,'original tree changed')
 assert v['fruit'].keys()==capture[f]['fruit'].keys(),(tag,f,'fruit roster changed')
 for k,new in v['fruit'].items():
  old=capture[f]['fruit'][k]
  assert old['donor']==new['donor']
  if f in control:assert np.array_equal(old['matrix'],new['matrix']),(tag,f,k,'before release and during all earlier growth must be exact')
  elif f in touch or f in annualf:
   assert abs(np.asarray(old['matrix'])[:3,:3]-np.asarray(new['matrix'])[:3,:3]).max()<.00000045,(tag,f,k,'no old scale or orientation changed')
B={}
for k,p in capture[9844]['fruit'].items():
 fset=[9844,9846,9849,9851]
 old=[capture[f]['fruit'][k] for f in fset]
 new=[A[f]['fruit'][k] for f in fset]
 diam=lambda pts:max(math.dist(a['position'][:2],b['position'][:2]) for a in pts for b in pts)*1000
 err=max(abs(r['native_actual_low_world_z']-g0-.00045)for r in new)*1000
 B[k]=dict(frames=fset,donor=p['donor'],old_rest_lateral_span_mm=diam(old),corrected_rest_lateral_span_mm=diam(new),max_real_vertex_error_from_calibrated_tangent_mm=err,old=old,new=new)
 assert diam(new)<.1,(tag,k,diam(new),'unwanted rest sway')
 assert err<.08,(tag,k,err,'under/over grade')
assert max(v['old_rest_lateral_span_mm'] for v in B.values())>20

age_report={}
for y,z in annual.items():
 f=z['actual_frame']; links=A[f]['fruit']; old=capture[f]['fruit']
 assert len(links)==z['rooted_late_fertile_stations'],(tag,y,len(links),z,'same actual fruit selection')
 mm={k:1000*(q['native_actual_low_world_z']-g0)for k,q in links.items()}
 assert all(abs(d-.45)<.08 for d in mm.values()),(tag,y,f,mm)
 age_report[y]=dict(frame=f,old_presence=len(old),exact_same_mature_roster=len(links),tangent_clearance_mm=mm)
assert not A[9854]['fruit'] and not A[9904]['fruit']
report=dict(scene=s.name,Blender=bpy.app.version_string,parent_SHA256=R['parent_SHA256'],master_SHA256=R['master_SHA256'],
 old_data_banks_verified={k:len(v)for k,v in prior.items()},
 frame_pairs=[dict(old=capture[f],new=A[f])for f in capture],annual_ground_support_by_age=age_report,actual_mature_ground_corrections=B,
 original_model_ground_world_m=g0,scope='Reopened source and revised native Blender for actual stock growth ages, first winters, flight stages and ground. Exact donor, material, shape arrays and calendar preserved; tangent grade support, not a physical collision solver, soil simulation, seed release or app.')
Q.mkdir(parents=True,exist_ok=True)
(Q/(tag+'-native-ab.json')).write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print(tag,'unmodified old lives and mature touchdown exact',len(B),'resting fruits',flush=True)
