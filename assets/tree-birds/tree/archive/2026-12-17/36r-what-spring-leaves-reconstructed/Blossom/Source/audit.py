"""Native source/pose parity, independently reopened; no Blender writes."""
import bpy, sys, json, hashlib, struct, math, runpy
from pathlib import Path
from collections import Counter
import numpy as np
D=bpy.data;S=bpy.context.scene
B={'05 • Scattered petals','Fan | falling petals','Renewal | their petal fall'}
L='Original autumn leaves | What Winter Keeps'
STAMP='Spring litter | weather after the landing'
H=hashlib.sha256
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def align(v,k,n=3,dtype='f'):
 a=np.empty(len(v)*n,dtype=dtype);v.foreach_get(k,a);return a
def mix(H,*z):
 for a in z:
  if not isinstance(a,bytes):a=repr(a).encode()
  H.update(struct.pack('<I',len(a)));H.update(a)
def curves(h,id):
 if not(id.animation_data and id.animation_data.action):return
 g=id.animation_data.action;mix(h,g.name)
 for c in sorted(g.fcurves,key=lambda q:(q.data_path,q.array_index)):
  mix(h,c.data_path,c.array_index)
  for k in ('co','handle_right','handle_left'):mix(h,align(c.keyframe_points,k,2).tobytes())
MESH=('TRUNK','Scion | extending apical tip','Yoshino | first leader integration','B01','B03','B05','B08',
      'Bole | living branch collars','Nurse wood | annual extension and release',
      'Renewal | wood retained over winter',*[f'Collar tongue {i:02d}'for i in range(6)])
def source_data():
 cage,keys,cams,w=H(),H(),H(),H();vertices=0;qty=0
 for o in sorted(D.objects,key=lambda o:o.name):
  mix(cage,o.name,o.type,o.parent.name if o.parent else '',sorted(v.name for v in o.users_collection),o.hide_render)
  if o.type=='CAMERA':
   cam=o.data
   mix(cams,o.name,cam.type,cam.lens,cam.sensor_width,cam.sensor_height,cam.shift_x,cam.shift_y,
       cam.dof.use_dof,cam.dof.focus_distance,cam.dof.aperture_fstop,np.asarray(o.matrix_basis,'f').tobytes())
   curves(cams,o);curves(cams,cam)
  if o.type!='MESH':continue
  z=o.data;vertices+=len(z.vertices)
  mix(cage,z.name,align(z.vertices,'co').tobytes(),align(z.loops,'vertex_index',1,'i').tobytes(),
      align(z.polygons,'material_index',1,'i').tobytes(),[m.name for m in z.materials if m])
  for a in sorted(z.attributes,key=lambda a:a.name):
   t={'FLOAT':('value',1,'f'),'FLOAT_VECTOR':('vector',3,'f'),'FLOAT2':('vector',2,'f'),'INT':('value',1,'i')}.get(a.data_type)
   mix(cage,a.name,a.domain,a.data_type,len(a.data),align(a.data,*t).tobytes()if t else b'')
  for m in o.modifiers:
   mix(cage,m.name,m.type,m.show_viewport,m.show_render)
   if m.type=='NODES':
    g=m.node_group
    if o.name in B and g.name.startswith(STAMP):f=g['spring_litter_original']
    else:f=g.name
    mix(cage,f)
   if m.type=='LATTICE':mix(cage,m.object.name,m.strength)
  if z.shape_keys:
   k=z.shape_keys;curves(keys,k)
   for p in k.key_blocks:
    qty+=1;mix(keys,p.name,p.frame,p.interpolation,align(p.data,'co').tobytes())
 curves(w,D.objects['Wind | prevailing breeze and crown habit'].data.shape_keys)
 curves(w,D.node_groups['Leaf Yield | living petiole flex'])
 for o in D.objects[L].modifiers:
  if o.type=='NODES':curves(w,o.node_group);mix(w,o.node_group.name)
 mix(cams,S.camera.name,S.render.resolution_x,S.render.resolution_y,S.render.fps,S.frame_start,S.frame_end,
     [(m.frame,m.name,m.camera.name if m.camera else '')for m in S.timeline_markers])
 return dict(cage_vertices=vertices,key_blocks=qty,cage=cage.hexdigest(),keys=keys.hexdigest(),
    inherited_wind_leaf_litter=w.hexdigest(),cameras=cams.hexdigest())
def snap(f):
 S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 rig=H();raw=[];air=[];ground={};num=Counter();gc=Counter();bins=Counter()
 for n in MESH:
  q=D.objects[n].evaluated_get(dg)
  mix(rig,n,align(q.data.vertices,'co').tobytes(),np.asarray(q.matrix_world,'f').tobytes())
 for q in dg.object_instances:
  if not q.is_instance or not q.parent:continue
  n=q.parent.original.name;which=q.object.original.name;p=q.matrix_world.copy()
  if abs(p.to_3x3().determinant())<=1e-12:continue
  a=tuple(float(x)for x in p.translation);m=np.asarray(p,'f').tobytes();num[n]+=1
  if n not in B:raw.append((n,which,m));continue
  if a[2]>.056:
   air.append((n,which,m));continue
  pos=(n,which,*(round(x,6)for x in a))
  rot=tuple(round(float(x),5)for x in p.to_quaternion());sc=float(p.to_scale().length)
  ground.setdefault(pos,[]).append((rot,round(sc,8)))
  gc[n]+=1
  x,y,_=a;r=math.hypot(x,y);bins[(n,'sheltered'if r<1.85 else ('open'if r>2.65 else'middle'))]+=1
 a,b=H(),H()
 for x in sorted(raw):mix(a,*x)
 for x in sorted(air):mix(b,*x)
 print('SPRING FIELD',f,'air',len(air),'near ground',sum(gc.values()),'winter carry',num[L],flush=True)
 return dict(f=f,rig=rig.hexdigest(),surround=a.hexdigest(),air=b.hexdigest(),air_count=len(air),
      ground=ground,near=dict(gc),counts=dict(num),bins=dict(bins))
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0];original,destination=Path(args[1]),Path(args[2]);chapter=args[3]
chapters={'open':[1,22,233,843,1327,1382,1391,1403,1415,1427],
          'first':[1435,1441,1447,1453,1459,1469,1480,1522,1549,1567],
          'return':[1623,1632,1644,1656,1668,1676,1682,1688,1694,1702],
          'benchmark':[1403,1415,1441,1447,1453,1644,1682,1688,1694,1702]}
Z=chapters[chapter]
cur=Path(D.filepath)
def all_snap():
 global D,S
 D=bpy.data;S=bpy.context.scene;return source_data(),[snap(f) for f in Z]
if mode=='memory':
 assert sha(cur)==sha(original)
 frame=S.frame_current;sub=S.frame_subframe;camera=S.camera
 A,X=all_snap()
 S.frame_set(frame,subframe=sub);S.camera=camera;bpy.context.view_layer.update()
 m=Path(__file__).with_name('spring_litter.py').resolve()
 sys.argv=[str(m),'--','probe']
 runpy.run_path(str(m),run_name='__main__')
 C,Y=all_snap()
else:
 assert mode=='exact'
 C,Y=all_snap()
 bpy.ops.wm.open_mainfile(filepath=str(original.resolve()),load_ui=False,use_scripts=False)
 A,X=all_snap()
assert A==C,(A,C)
bench={1447:(9809,10784,9775),1453:(4595,5759,4574),1688:(9898,10953,9762),
       1694:(4639,6023,4554),1702:(309,309,309)}
rows=[]
for x,y in zip(X,Y,strict=True):
 f=x['f'];assert f==y['f'] and x['rig']==y['rig'] and x['surround']==y['surround'] and x['air']==y['air'],(f,x['air_count'],y['air_count'])
 same=set(x['ground'])&set(y['ground']);diff=[]
 for pos in same:
  old=x['ground'][pos];new=y['ground'][pos]
  if len(old)==len(new)==1:
   r,q=old[0][0],new[0][0];p=min(max(abs(a-b)for a,b in zip(r,q)),max(abs(a+b)for a,b in zip(r,q)))
   if p>1e-4:diff.append((pos,p))
 assert not diff,(f,diff[:3])
 if f in (1,22,233,843,1327,1382,1391,1403,1480,1522,1549,1567,1623,1632,1644,1702):
  assert x['ground']==y['ground'],(f,'Exact inactive/fully airborne controls')
 p,q=sum(x['near'].values()),sum(y['near'].values())
 if f in bench:assert (p,q,len(same))==bench[f],(f,p,q,len(same),bench[f])
 if f==1688:
  def band(z,name):return sum(v for (n,k),v in z['bins'].items() if k==name)
  assert tuple(band(z,key)for z in (x,y)for key in ('sheltered','open'))==(8824,82,10007,54)
 rows.append(dict(frame=f,unchanged_airborne=x['air_count'],prior_near_ground=x['near'],current_near_ground=y['near'],
     common_ground_origins=len(same),current_ground_vals=q,prior_ground_vals=p,
     near_ground_bands_prior=[[*k,v]for k,v in sorted(x['bins'].items())],
     near_ground_bands_current=[[*k,v]for k,v in sorted(y['bins'].items())],
     older_winter_leaf_count=x['counts'].get(L,0),wood_sha=x['rig'],surrounding_matrices_sha=x['surround'],
     retained_prior_benchmark_matched=f in bench))
destination.write_text(json.dumps(dict(mode=mode,chapter=chapter,prior_sha=sha(original),current_sha=sha(cur)if mode=='exact'else None,
  exact_original=A,rows=rows,scope='Native point scale/matrix readback; origin height is not measured contact physics. Benchmarks are recorded previous observations, not missing source files.'),indent=2,ensure_ascii=False)+'\n')
print('SPRING FIELD PASS',mode,chapter,len(rows),flush=True)
