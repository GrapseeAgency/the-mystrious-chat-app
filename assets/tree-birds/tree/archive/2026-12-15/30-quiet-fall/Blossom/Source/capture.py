"""Direct native renderer: keep identical inherited cameras and optics in the A/B views."""
import bpy,sys,json,math,hashlib,struct
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shots import CAM,JOB
D=bpy.data;S=bpy.context.scene
k=sys.argv.index('--')
destination,mode,*rest=sys.argv[k+1:];Z=Path(destination).resolve();Z.mkdir(parents=True,exist_ok=True)
base=Path(D.filepath).resolve()
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=h(base)
seq=JOB[mode]
start=int(rest[0])if rest else 0;end=int(rest[1])if len(rest)>1 else len(seq)
old={};index=Z/(mode+'.json')
if index.exists():
 temp=json.loads(index.read_text());assert temp['source_sha256']==source;old={r['index']:r for r in temp['frames']}
S.render.engine='CYCLES'
S.cycles.use_denoising=True;S.cycles.max_bounces=2;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=0
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.resolution_percentage=100
S.render.threads_mode='FIXED';S.render.threads=4;S.render.use_persistent_data=True
for i in range(start,min(end,len(seq))):
 view,frame=seq[i];a=int(frame);subframe=frame-a
 dims=(390,844,6) if view=='phone' else ((560,670,8) if view=='wall'else ((488,366,6)if mode=='motion-ground'else (704,528,9)))
 x,y,samples=dims
 label=f'{a:04d}'if subframe==0 else f'{frame:.2f}'
 file=(f'pose-{i:03d}'if mode=='motion-ground'else view+'-'+label)+'.png';dest=Z/file
 if i in old:
  row=old[i]
  assert (view,frame,file,h(dest))==(row['view'],row['frame'],row['file'],row['sha256'])
  continue
 S.frame_set(a,subframe=subframe)
 S.camera=D.objects[CAM[view]]
 bpy.context.view_layer.update()
 S.render.resolution_x=x;S.render.resolution_y=y;S.cycles.samples=samples
 ca=S.camera.evaluated_get(bpy.context.evaluated_depsgraph_get());o=ca.data;d=o.dof
 optics=[o.lens,o.sensor_width,o.sensor_height,o.shift_x,o.shift_y,d.use_dof,d.focus_distance,d.aperture_fstop]
 matrix=[[float(v)for v in w]for w in ca.matrix_world]
 S.render.filepath=str(dest);assert 'FINISHED' in bpy.ops.render.render(write_still=True)
 with dest.open('rb')as f:assert struct.unpack('>II',f.read(24)[16:24])==(x,y)
 old[i]=dict(index=i,view=view,file=file,frame=frame,width=x,height=y,samples=samples,camera=matrix,optics=optics,sha256=h(dest))
 t=index.with_suffix('.tmp');t.write_text(json.dumps(dict(source=base.name,source_sha256=source,frames=[old[q]for q in sorted(old)]),indent=2,ensure_ascii=False));t.replace(index)
 print('FRAME',mode,i+1,len(seq),view,frame,file,flush=True)
assert source==h(base)
