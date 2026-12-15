"""Native comparative photos. Camera only in memory; no objects removed.
blender -b ROOTFLARE_or_CORK_LINES.blend --disable-autoexec -t 4 --python-exit-code 7 -P Source/views.py -- output-directory studio|portrait|trial|motion [stop]
"""
import bpy,json,sys,math,hashlib
from pathlib import Path
from mathutils import Vector
import numpy as np
D=bpy.data;S=bpy.context.scene
p,mode,*end=sys.argv[sys.argv.index('--')+1:];out=Path(p).resolve();out.mkdir(parents=True,exist_ok=True)
limit=int(end[0])if end else 999
T=D.objects['TRUNK']
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
studio={'bole':[1,127,442,547,862,1327,1456,1567,1702],
        'heel':[1,547,1327,1567,1702],
        'side':[1567], 'rear':[1567],
        'junction':[1382],
        'wall':[22,442,757,1382,1456,1522,1567,1623,1702],
        'tip':[1391,1456,1522,1567,1623],'face':[1393.35,1397.5]}
jul={'profile':[1,127,547,862,1382,1456,1522,1567,1623,1702]}
samples=[1,22,49,67,113,224,337,442,489,510,547,652,757,862,967,1072,1177,1282,1304,1327,1362,1373,1382,1393,1403,1428,1456,1482,1498,1514,1522,1528,1545,1567,1607,1618,1623,1634,1646,1684,1702]
MOTION=[(f,'wall') for f in samples]
ages=[1,15,22,49,67,94,127,173,203,234,291,337,384,442,489,547,652,757,862,967,1072,1177,1282,1327,1382,1456,1522,1567,1623,1702]
MOTION_BARK=[(f,'heel')for f in ages]
JOBS={'studio':[(f,k)for k,v in studio.items()for f in v], 'portrait':[(f,k)for k,v in jul.items()for f in v],
      'before':[(1,'heel'),(547,'heel'),(1327,'heel'),(1567,'heel'),(1702,'heel'),(1567,'bole'),(1567,'side'),(1567,'rear'),(1382,'junction')],
      'motion':MOTION,'motion-root':MOTION_BARK,'trial':[(1,'heel'),(547,'heel'),(1567,'heel'),(1567,'side'),(1567,'rear')]}
cameras={'profile':'Profile | 390 × 844','wall':'Yoshino | at the garden wall','tip':'Yoshino | two summers','face':'Yoshino | last white petals','swell':'Yoshino | from a single bud'}
cam=D.objects.new('Comparative lens | bark',D.cameras.new('Comparative lens | bark'));S.collection.objects.link(cam)
cam.data.lens=59.;cam.data.clip_start=.00022
def xyz(vs):
 a=np.empty(len(vs)*3,'f');vs.foreach_get('co',a);return a.reshape(-1,3).astype('d')
def raw(o):
 # Query current shape-key control mesh before subdivision, but keep the
 # entire rest of the scene in the native evaluated Cycles render.
 ks=o.data.shape_keys
 lis=list(ks.key_blocks);st=np.array([k.frame for k in lis])
 t=ks.eval_time
 j=int(np.clip(np.searchsorted(st,t),1,len(st)-1))
 a,b=lis[j-1:j+1]
 beta=np.clip((t-a.frame)/(b.frame-a.frame),0,1)
 return xyz(a.data)*(1-beta)+xyz(b.data)*beta
def ring(data,k,i):
 p=data[k*i:k*(i+1)];c=p.mean(0);return c,np.linalg.norm(p-c,axis=1).mean(),p
def look(f,kind):
 if kind in cameras:return D.objects[cameras[kind]],None
 p=raw(T)
 if kind=='bole':
  center,r,_=ring(p,11,1)
  cp,_,_=ring(p,11,2)
  direction=Vector((cp-center).tolist()).normalized()
  aim=Vector(center.tolist())+direction*(max(.006,r)*.52)
  width=max(.085,r*3.94)
  sight=Vector((-.42,-1.0,.09)).normalized()
 if kind in ('heel','side','rear'):
  center,r,_=ring(p,11,0)
  base=Vector(center.tolist());aim=base+Vector((0.,0.,max(-.04,-r*.45)))
  width=max(.15,r*6.4)
  sight=Vector({'heel':(-.36,-1.,.56),'side':(1.,.35,.68),'rear':(.16,1.,.62)}[kind]).normalized()
 if kind=='junction':
  # Same junction on a permanent first-order branch. No overlays or crop.
  O=D.objects['B01'];p=raw(O);c,r,_=ring(p,6,0);tip,_,_=ring(p,6,1)
  aim=Vector((c+.18*(tip-c)).tolist())
  width=max(.20,r*6.8)
  sight=Vector((-.96,-.56,.02)).normalized()
  center=c
 depth=width*cam.data.lens/cam.data.sensor_width
 cam.location=aim+sight*depth;cam.rotation_euler=(-sight).to_track_quat('-Z','Y').to_euler()
 cam.data.dof.use_dof=True;cam.data.dof.focus_distance=max(.0006,depth-r*.77)
 cam.data.dof.aperture_fstop=min(160.,max(9.,13/width));cam.data.dof.aperture_blades=9
 return cam,dict(r_m=r,ring_world_m=center.tolist(),aim_world_m=list(aim),native_width_m=width)
S.render.engine='CYCLES';S.cycles.use_denoising=True
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.resolution_percentage=100;S.render.use_persistent_data=True
S.cycles.max_bounces=2;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=0
file=out/(mode+'.json');source=Path(bpy.data.filepath).resolve()
he=h(source)
try:
 q=json.loads(file.read_text());assert q['input']['sha256']==he;ledger=q['frames']
except FileNotFoundError:ledger=[]
for j,(f,k)in enumerate(JOBS[mode][:limit]):
 w,hg,ns=(390,844,6)if mode=='portrait'else ((308,368,3)if mode=='motion'else ((416,312,4)if mode=='motion-root'else ((330,246,4)if mode=='trial'else ((500,600,6)if k=='wall'else (712,534,9)))))
 if mode=='studio' and k=='face' and f==1397.5:
  S.render.use_persistent_data=False
  S.render.threads_mode='FIXED';S.render.threads=3
  ns=6
 S.render.resolution_x=w;S.render.resolution_y=hg;S.cycles.samples=ns
 names={True:f'pose-{j:03d}',False:k+'-'+(f'{int(f):04d}'if int(f)==f else str(f))}
 dest=out/(names[mode.startswith('motion')]+'.png')
 if j<len(ledger):
  rec=ledger[j];assert rec['file']==dest.name and rec['sha256']==h(dest) and [f,k]==[rec['frame'],rec['view']];continue
 S.frame_set(math.floor(f),subframe=f%1);bpy.context.view_layer.update()
 S.camera,station=look(f,k);bpy.context.view_layer.update()
 view=S.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
 optics=view.data
 S.render.filepath=str(dest)
 bpy.ops.render.render(write_still=True)
 assert dest.is_file()
 ledger.append(dict(frame=f,view=k,order=j,file=dest.name,sha256=h(dest),size=[w,hg],samples=ns,station=station,
    optics=[optics.lens,optics.sensor_width,optics.sensor_height,optics.shift_x,optics.shift_y,optics.dof.use_dof,optics.dof.focus_distance,optics.dof.aperture_fstop],
    matrix=[[float(i)for i in row]for row in view.matrix_world]))
 tmp=file.with_suffix('.tmp')
 tmp.write_text(json.dumps(dict(input=dict(file=source.name,sha256=he),frames=ledger),indent=2));tmp.replace(file)
 print('FRAME',mode,j+1,len(JOBS[mode]),f,k,flush=True)
