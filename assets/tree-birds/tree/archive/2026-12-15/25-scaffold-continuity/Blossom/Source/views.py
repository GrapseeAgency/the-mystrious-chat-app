"""Reproducible native views of the affected branches and the same surrounding tree.
blender -b FILE.blend --disable-autoexec -t 5 --python-exit-code 7 -P Source/views.py -- output mode [frame limit]
"""
import bpy,numpy as np,sys,json,math,hashlib
from pathlib import Path
from mathutils import Vector
D=bpy.data;S=bpy.context.scene
dst,mode,*cap=sys.argv[sys.argv.index('--')+1:]
out=Path(dst).resolve();out.mkdir(parents=True,exist_ok=True)
limit=int(cap[0]) if cap else 999
source=Path(D.filepath).resolve();sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
finger=sha(source)
cams={'wall':'Yoshino | at the garden wall','phone':'Profile | 390 × 844',
      'swell':'Yoshino | from a single bud','tip':'Yoshino | two summers','face':'Yoshino | last white petals'}
native_dates=[1,22,49,67,127,234,337,442,510,547,652,757,862,967,1072,1177,1282,1327,1368,1382,1393,1403,1428,1456,1498,1514,1522,1545,1567,1607,1623,1634,1655,1702]
shoulder_dates=[442,489,510,547,600,652,698,757,820,862,920,967,1027,1072,1122,1177,1230,1282,1327,1368,1382,1456,1522,1567,1623,1702]
look=[
 ('S01',537),('S01',862),('S01',1072),('S01',1327),('S01',1382),('S01',1456),('S01',1522),('S01',1567),('S01',1623),('S01',1702),
 ('S03',757),('S03',1327),('S03',1382),('S03',1567),('S07',862),('S07',1327),('S07',1567),
 ('S01-side',1327),('S01-side',1567),('S01-rear',1567),
 ('wall',22),('wall',442),('wall',1072),('wall',1382),('wall',1456),('wall',1522),('wall',1567),('wall',1623),('wall',1702),
 ('tip',1391),('tip',1456),('tip',1522),('tip',1567),('tip',1623),
 ('swell',203),('swell',234),('face',1397.5)]
compare=[('S01',537),('S01',1327),('S01',1567),('S01-side',1567),('S01-rear',1567),('S03',1327),('S03',1567),('S07',1567)]
jobs={'studio':look,'before':compare,'portrait':[('phone',t)for t in (1,127,547,862,1382,1456,1522,1567,1623,1702)],
      'motion':[('wall',t)for t in native_dates],'motion-fork':[('S01',t)for t in shoulder_dates],
      'trial':[('S01',537),('S01',1567),('S03',1567),('S07',1567),('S01-side',1567),('S01-rear',1567)]}
cam=D.objects.new('Union Study | observation lens',D.cameras.new('Union Study | observation lens'));S.collection.objects.link(cam)
cam.data.lens=59;cam.data.clip_start=.00022;cam.data.dof.use_dof=True;cam.data.dof.aperture_blades=9
def point(vs):
 p=np.empty(len(vs)*3,'f');vs.foreach_get('co',p);return p.reshape(-1,3).astype('d')
def cage(o):
 ks=o.data.shape_keys;k=list(ks.key_blocks);t=ks.eval_time
 ix=min(max(int(np.searchsorted([v.frame for v in k],t)),1),len(k)-1)
 p,q=k[ix-1:ix+1];b=np.clip((t-p.frame)/(q.frame-p.frame),0,1)
 return point(p.data)*(1-b)+point(q.data)*b
def camera(kind):
 if kind in cams:return D.objects[cams[kind]],None
 n='B'+kind[1:3];ob=D.objects[n];p=cage(ob)
 c,r,z=[p[j*6:(j+1)*6]for j in range(3)]
 root=c.mean(0);away=r.mean(0)
 vec=Vector((away-root).tolist())
 if vec.length<.00001:
  vec=Vector((p[12:18].mean(0)-root).tolist())
 if vec.length<.00001:
  q=point(ob.data.shape_keys.key_blocks[-1].data)
  vec=Vector((q[6:12].mean(0)-q[:6].mean(0)).tolist())
 d=vec.normalized();up=Vector((0.,0.,1.));t=(up-d.dot(up)*d).normalized()
 right=d.cross(t).normalized()
 if kind.endswith('side'):by=right+.51*d-.19*t
 elif kind.endswith('rear'):by=-right+.53*d+.14*t
 elif n=='B07':by=-right+.23*d+.17*t
 else:by=right+.24*d+.23*t
 radius=float(np.linalg.norm(r-away,axis=1).mean())
 W=max(.25 if n!='B07'else .47,7.2*radius,.76*vec.length)
 if mode=='motion-fork':W=max(.26,6.8*radius)
 aim=Vector(root.tolist())+(.26 if mode=='motion-fork'else .24)*vec;tgt=max(.06,W*cam.data.lens/cam.data.sensor_width)
 by.normalize();cam.location=aim+tgt*by
 cam.rotation_euler=(-by).to_track_quat('-Z','Y').to_euler()
 cam.data.dof.focus_distance=tgt;cam.data.dof.aperture_fstop=min(90.,max(12.,12/W))
 return cam,dict(arm=n,ring_radius_mm=round(radius*1000,8),aim=list(aim),width_m=W)
S.render.engine='CYCLES';S.cycles.use_denoising=True
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.resolution_percentage=100
S.render.use_persistent_data=True;S.cycles.max_bounces=2;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=0
seq=[]
file=out/(mode+'.json')
if file.is_file():
 x=json.loads(file.read_text());assert x['input']['sha256']==finger;seq=x['frames']
for j,(k,f)in enumerate(jobs[mode][:limit]):
 movie=mode.startswith('motion')
 whn=(390,844,6) if k=='phone'else ((324,390,4)if mode=='motion'else ((416,312,5)if mode=='motion-fork'else ((336,252,4)if mode=='trial'else ((500,600,6)if k=='wall'else (688,516,8)))))
 x,y,samples=whn;S.render.resolution_x=x;S.render.resolution_y=y;S.cycles.samples=samples
 name=f'pose-{j:03d}'if movie else k+'-'+(f'{int(f):04d}'if int(f)==f else str(f))
 p=out/(name+'.png')
 if j<len(seq):
  v=seq[j];assert [v['frame'],v['view'],v['sha256']]==[f,k,sha(p)];continue
 S.frame_set(math.floor(f),subframe=f%1);bpy.context.view_layer.update()
 S.camera,station=camera(k);bpy.context.view_layer.update()
 ca=S.camera.evaluated_get(bpy.context.evaluated_depsgraph_get());opt=ca.data
 if k=='face':
  S.render.use_persistent_data=False;S.render.threads_mode='FIXED';S.render.threads=3
 S.render.filepath=str(p);bpy.ops.render.render(write_still=True)
 row=dict(file=p.name,sha256=sha(p),view=k,frame=f,dimensions=[x,y],samples=samples,station=station,
   camera=[[float(z)for z in v]for v in ca.matrix_world],lens=[opt.lens,opt.sensor_width,opt.sensor_height,opt.shift_x,opt.shift_y,opt.dof.use_dof,opt.dof.focus_distance,opt.dof.aperture_fstop])
 seq.append(row);tmp=file.with_suffix('.tmp');tmp.write_text(json.dumps(dict(input=dict(file=source.name,sha256=finger),frames=seq),indent=2));tmp.replace(file)
 print('FRAME',mode,j+1,len(jobs[mode]),f,k,flush=True)
