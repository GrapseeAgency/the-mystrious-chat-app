"""Native Cycles proofs. Cameras move exactly as in Living Forks; none are saved by this script."""
from pathlib import Path
from math import floor
import bpy,sys,json,hashlib,os,struct
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pacing import WALL_DATES,WALL_STILLS,REUSE_AFTER
D=bpy.data;S=bpy.context.scene
dst,mode,*start_end=sys.argv[sys.argv.index('--')+1:]
out=Path(dst).resolve();out.mkdir(parents=True,exist_ok=True)
base=Path(D.filepath).resolve()
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=h(base)
cams={'wall':'Yoshino | at the garden wall','phone':'Profile | 390 × 844',
      'stem':'Yoshino | out into the light','bud':'Yoshino | the early lateral',
      'near':'Yoshino | two summers','leader':'Yoshino | growing leader'}
paired=[('stem',212),('stem',216),('stem',224),('bud',113),('wall',533),('wall',843),('wall',949),
        ('wall',1403),('near',1419),('near',1645),('wall',1456),('wall',1522)]
profile_pairs=[('phone',843),('phone',949),('phone',1403)]
trial=[('stem',212),('stem',216),('stem',224),('wall',843),('near',1419)]
moves=list(range(208,227))+[228,234]
jobs={'trial':trial,'pair':paired,'profile-pair':profile_pairs,
      'portrait':[('phone',t)for t in (1,104,533,843,949,967,1382,1403,1456,1522,1567,1646,1702)],
      'still': [('wall',t)for t in WALL_STILLS] +
               [('stem',t)for t in (207,212,216,224,234)] +
               [('near',t)for t in (1382,1403,1411,1419,1431,1456,1645)]+[('bud',113)],
      'motion':[('wall',t)for t in WALL_DATES],
      'motion-stem':[('stem',t)for t in moves]}
j=jobs[mode]
assert mode=='portrait' or mode=='profile-pair' or not base.name.endswith('-Profile.blend')
a=int(start_end[0]) if start_end else 0
b=int(start_end[1]) if len(start_end)>1 else len(j)
cache=out/(mode+'.json')
if cache.exists():
 old=json.loads(cache.read_text());assert old['source_sha256']==source
 rows={r['index']:r for r in old['frames']}
else:rows={}
S.render.engine='CYCLES';S.cycles.use_denoising=True
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.resolution_percentage=100
S.cycles.max_bounces=2;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=0
S.render.threads_mode='FIXED';S.render.threads=4;S.render.use_persistent_data=True
for i in range(a,min(b,len(j))):
 key,t=j[i];movie=mode.startswith('motion')
 if mode=='motion' and i>=REUSE_AFTER and t in WALL_STILLS and i not in rows:continue
 whn=(390,844,6) if key=='phone' else ((374,448,5)if mode=='motion'else ((488,366,6) if mode=='motion-stem'else ((340,260,4)if mode=='trial'else ((560,670,8)if key=='wall'else (704,528,9)))))
 w,hg,n=whn;filename=(f'pose-{i:03d}'if movie else f'{key}-{t:04d}')+'.png';p=out/filename
 if i in rows:
  z=rows[i];assert [z['view'],z['frame'],z['file'],z['sha256']]==[key,t,filename,h(p)];continue
 S.camera=D.objects[cams[key]]
 S.frame_set(floor(t),subframe=t%1)
 bpy.context.view_layer.update()
 S.render.resolution_x=w;S.render.resolution_y=hg;S.cycles.samples=n
 ca=S.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
 O=ca.data
 measured=dict(camera=[[float(z)for z in v]for v in ca.matrix_world],
             optics=[O.lens,O.sensor_width,O.sensor_height,O.shift_x,O.shift_y,O.dof.use_dof,O.dof.focus_distance,O.dof.aperture_fstop])
 S.render.filepath=str(p);assert 'FINISHED' in bpy.ops.render.render(write_still=True)
 with p.open('rb')as f:assert struct.unpack('>II',f.read(24)[16:24])==(w,hg)
 rows[i]=dict(index=i,file=p.name,sha256=h(p),view=key,frame=t,width=w,height=hg,samples=n,**measured)
 q=cache.with_suffix('.tmp');q.write_text(json.dumps(dict(source=base.name,source_sha256=source,frames=[rows[k]for k in sorted(rows)]),indent=2,ensure_ascii=False));q.replace(cache)
 print('FRAME',mode,i+1,len(j),key,t,p.name,flush=True)
assert source==h(base)
