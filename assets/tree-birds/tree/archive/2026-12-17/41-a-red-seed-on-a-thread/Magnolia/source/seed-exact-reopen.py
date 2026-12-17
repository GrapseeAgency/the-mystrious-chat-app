"""Reopen both exact editables and compare preserved native life stages and seed-only changes."""
from pathlib import Path
import sys,bpy,json,hashlib,numpy as np
P=Path(sys.argv[-3]); candidate=Path(sys.argv[-2]);tag=sys.argv[-1]
assert hashlib.file_digest(Path(bpy.data.filepath).open('rb'),'sha256').hexdigest()=='4cd5ea7799fe8c13be9d73dad83ba3d7aea2a513acca784f4f3ec80b661f06ad'
def scene():
 r=next(s for s in bpy.data.scenes if s.name.startswith(tag));bpy.context.window.scene=r
 return r
s=scene()
prefix='Field'if tag=='01'else 'Profile'
fruit=prefix+' / Fruit set';o=s.objects[fruit];g=o.modifiers[0].node_group
Vmat='Seeds • orange-red sarcotesta'
thread='Funicle • browned pale vascular silk'
def arr(c,n,k,d):
 a=np.empty((len(c),n),d);c.foreach_get(k,a.ravel());return a
def fp(*ar):
 h=hashlib.sha256()
 for a in ar:h.update(a if isinstance(a,bytes)else a.tobytes())
 return h.hexdigest()
fc=next(f for f in g.animation_data.action.fcurves if 'Season • day of year' in f.data_path)
frames=[962,1058,1144,1191,2056,2604,4246,7092,9539,9617,9721,9904]
for y in [21,25]:
 ay=1145+365*(y-2)
 for day in [222,260,274,282,287,307]:
  frames.append(min(range(ay+210,ay+351),key=lambda j:abs(fc.evaluate(j)-day)))
frames=tuple(sorted(set(frames)))
def pose(f):
 s.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
 ordinary=[]; natives={}; posecount=0
 for q in d.object_instances:
  if not q.is_instance:continue
  if q.parent.name!=fruit:
   ordinary.append((q.parent.name+'\0'+q.object.name).encode()+np.asarray(q.matrix_world,'<f4').tobytes());continue
  e=q.object; p=e.data; m=np.asarray(q.matrix_world,'<f8'); k=(e.name,tuple(q.persistent_id))
  X=arr(p.vertices,3,'co','<f4')
  if e.name not in natives:
   I={m.name:i for i,m in enumerate(p.materials)}
   faces={k:[]for k in I}
   for f0 in p.polygons:faces[p.materials[f0.material_index].name].extend(f0.vertices[:])
   S0=np.asarray(sorted(set(faces.get(Vmat,[]))),dtype='i')
   T0=np.asarray(sorted(set(faces.get(thread,[]))),dtype='i')
   prot=[]
   for name,seq in sorted(faces.items()):
    if name in (Vmat,thread):continue
    tab=np.asarray(seq,dtype='i');prot.append(fp(X[tab]))
   natives[e.name]={'prot':prot,'seeds':X[S0],'thread':X[T0],'instances':[]}
  lo=float((X@m[:3,:3].T+m[:3,3])[:,2].min())
  natives[e.name]['instances'].append((k,fp(m),lo))
  posecount+=1
 cams=[];direct=[]
 for cam in s.objects:
  if cam.type=='CAMERA':
   e=cam.evaluated_get(d);cams.append(cam.name.encode()+np.asarray([*np.asarray(e.matrix_world).ravel(),e.data.lens,e.data.shift_x,e.data.shift_y],'<f4').tobytes())
 for obj in sorted(s.objects,key=lambda o:o.name):
  if obj.type!='MESH' or not(obj.get('V67 ID') or 'First Wood' in obj.name or 'Afterlight / settled' in obj.name or 'Root flare' in obj.name):continue
  e=obj.evaluated_get(d)
  direct.append(obj.name.encode()+bytes([e.hide_viewport,e.hide_render])+np.asarray(e.matrix_world,'<f4').tobytes())
  if not(e.hide_viewport or e.hide_render):direct.append(arr(e.data.vertices,3,'co','<f4').tobytes())
 return dict(direct=fp(*direct),native=natives,ordinary=fp(*sorted(ordinary)),cameras=fp(*sorted(cams)),count=posecount)
old={f:pose(f)for f in frames}
clocks={f:fc.evaluate(f) for f in frames}
before_sha=hashlib.file_digest(Path(bpy.data.filepath).open('rb'),'sha256').hexdigest()
after_sha=hashlib.file_digest(candidate.open('rb'),'sha256').hexdigest()
receipt=json.loads((P/'seed-authoring.json').read_text())
assert after_sha==receipt['master_sha256']
bpy.ops.wm.open_mainfile(filepath=str(candidate.resolve()),load_ui=False,use_scripts=False)
s=scene()
new={f:pose(f)for f in frames}
results=[]
for f in frames:
 a,b=old[f],new[f]
 assert a['count']==b['count'] and a['ordinary']==b['ordinary'] and a['cameras']==b['cameras'] and a['direct']==b['direct'],(tag,f,'not an isolated seed change')
 assert set(a['native'])==set(b['native'])
 row=dict(frame=f,unchanged_existing_materials_and_poses=True,nonfruit_instance_hash=a['ordinary'],direct_seedling_wood_root_litter_hash=a['direct'],camera_hash=a['cameras'],original_fruits=a['count'],samples={})
 for n,z in a['native'].items():
  p=b['native'][n]
  ai,bi=sorted(z['instances']),sorted(p['instances'])
  assert all(u[:2]==v[:2] for u,v in zip(ai,bi))and z['prot']==p['prot'],(tag,f,n,'pericarp or transform changed')
  assert z['seeds'].shape==p['seeds'].shape
  phase=clocks[f]
  changed=np.linalg.norm(z['seeds']-p['seeds'],axis=1);k=int((changed>1.e-6).sum())
  moves=[x[2]-o[2]for o,x in zip(ai,bi)]
  min_move,max_move=min(moves),max(moves)
  if phase<272 or f<1145:assert k==0 and len(p['thread'])==0,(tag,f,phase,n,'early chart disturbed')
  if phase>305:assert -.0004<min_move<=max_move<.0004,(tag,f,n,'previously anchored husk support changed',min_move,max_move)
  if k:assert k==81 and (len(p['thread'])>0 or float(changed.max())<.0013),(tag,f,n,k,'bad aril / tether counts')
  row['samples'][n]=dict(civil_clock=phase,cones=len(ai),one_seed_vertices=k,silk_vertices=len(p['thread']),pull_mm=float(changed.max()*1000),min_changed_whole_fruit_support_mm=min_move*1000,max_changed_whole_fruit_support_mm=max_move*1000)
 print(tag,row,flush=True);results.append(row)
assert any(s['one_seed_vertices']for q in results for s in q['samples'].values())
(P/f'{tag}-seed-exact-reopen.json').write_text(json.dumps(dict(source_revision_sha256=before_sha,master_sha256=after_sha,Blender=bpy.app.version_string,scene=s.name,frames=results),indent=2,ensure_ascii=False))
