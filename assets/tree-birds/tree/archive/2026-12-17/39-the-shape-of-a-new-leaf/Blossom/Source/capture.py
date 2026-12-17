"""Registered native Blossom frames; temporary proof only. Never save altered cameras."""
import bpy,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from leaf_basis import basis
D=bpy.data;S=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
mode,out,layout=args[0],Path(args[1]),Path(args[2])
if mode=='pilot':
 from unfurl import author
 author()
out.mkdir(parents=True,exist_ok=False)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
input_sha=sha(Path(D.filepath))
shoot_lookup={x.name:basis(x)for x in D.collections['D | Serrate blades with petiole'].objects}
settings={'graft':('Yoshino | growing leader',460,600,10),
 'scaffold':('Yoshino | whole specimen',470,600,10),
 'orchard':('Yoshino | at the garden wall',510,630,11),
 'portrait':('Profile | 390 × 844',390,844,11)}
def pose(x):
 S.frame_set(int(x),subframe=x-int(x));bpy.context.view_layer.update()
def pick(f):
 pose(f);dg=bpy.context.evaluated_depsgraph_get();leaves=[]
 for a in dg.object_instances:
  if not a.is_instance or not a.parent:continue
  bank=a.parent.original.name;n=a.object.original.name
  if bank not in ('06 • Whip and scaffold foliage','Nurse wood | alternating serrate blades') or n not in shoot_lookup:continue
  m=a.matrix_world.copy()
  if abs(m.to_3x3().determinant()) <1e-8 or m.translation.z<.32:continue
  leaf=shoot_lookup[n]
  p=m@Vector((0.,0.,leaf['aabb'][1][2]*.46))
  size=(m.to_3x3()@Vector((0.,0.,leaf['aabb'][1][2]))).length
  b=Vector([v[1]for v in leaf['basis_xyz']]);normal=(m.to_3x3()@b).normalized()
  leaves.append((p,size,normal,bank,n,tuple(m.translation)))
 assert leaves
 b=KDTree(len(leaves))
 for i,(p,*_)in enumerate(leaves):b.insert(p,i)
 b.balance();rank=[]
 for q,size,n,bank,leaf,seat in leaves:
  if not .019<size<.13:continue
  around=len(b.find_range(q,.15))
  for sign in (-1.,1.):
   u=(n*sign+Vector((.10,-.14,.26))).normalized()
   dist=.42; v=q+u*dist
   h,p,norm,idx,obj,mm=S.ray_cast(dg,v,-u,distance=dist+.015)
   factor=1.0
   if h and (p-v).length<dist-.06:factor=.33
   angle=abs(n.dot(u))
   score=(.28+angle)*factor*(1.0+.14*min(around,6))/(1.+11.*abs(size-.048))
   rank.append((score,tuple(q),tuple(u),dist,bank,leaf,seat,around))
 assert rank
 _,p,n,d,bank,leaf,v,c=max(rank,key=lambda x:x[0])
 return dict(target=p,view=n,distance=d,lens=81.,old_real_pivot=v,old_template=leaf,old_bank=bank,nearby_original_leaves=c,frame=f)
if any(s.startswith('detail')for s in args[3:]):
 if mode=='before' and not layout.is_file():
  lensf=float(next(s.split('@')[1]for s in args[3:]if s.startswith('detail')))
  layout.write_text(json.dumps(pick(lensf),ensure_ascii=False,indent=2)+'\n')
 z=json.loads(layout.read_text())
 c=D.cameras.new('TEMP original leaf midrib comparison')
 camera=D.objects.new(c.name,c);S.collection.objects.link(camera)
 p=Vector(z['target']);v=Vector(z['view']).normalized();camera.location=p+v*z['distance']
 camera.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();c.lens=z['lens'];c.clip_start=.005;c.dof.use_dof=False
S.render.engine='CYCLES';S.cycles.use_denoising=True
S.cycles.max_bounces=2;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=0
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
S.render.threads_mode='FIXED';S.render.threads=4;S.render.use_persistent_data=True
S.render.use_stamp=False;S.render.resolution_percentage=100
rows=[]
for arg in args[3:]:
 k,z0=arg.split('@');f=float(z0);pose(f)
 if k=='detail':S.camera=camera;x,y,s=540,430,12
 else:
  name,x,y,s=settings[k];S.camera=D.objects[name]
 bpy.context.view_layer.update()
 S.render.resolution_x=x;S.render.resolution_y=y;S.cycles.samples=s
 d=S.camera.evaluated_get(bpy.context.evaluated_depsgraph_get());c=d.data
 p=out/f'{k}-{f:07.2f}.png';S.render.filepath=str(p.resolve())
 assert 'FINISHED'in bpy.ops.render.render(write_still=True)
 rows.append(dict(frame=f,shot=k,filename=p.name,sha256=sha(p),size=[x,y],samples=s,
   native_cam=d.name,world=[list(u) for u in d.matrix_world],
   optics=[c.lens,c.sensor_width,c.sensor_height,c.shift_x,c.shift_y,c.clip_start,c.clip_end,c.dof.use_dof,c.dof.focus_distance,c.dof.aperture_fstop]))
 print('LEAF MATCHED OPTICS',mode,k,f,flush=True)
(out/'Optics.json').write_text(json.dumps(dict(input_sha=input_sha,mode=mode,frames=rows),ensure_ascii=False,indent=2)+'\n')
