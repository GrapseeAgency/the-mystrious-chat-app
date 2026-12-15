"""Native matched Cycles proofs, no saved camera change."""
import bpy,sys,hashlib,json
from pathlib import Path
argv=sys.argv[sys.argv.index('--')+1:]
D=Path(argv[0]);D.mkdir(parents=True,exist_ok=True)
mode=argv[1];names=argv[2:]
SHA=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
S={
 'Winter-Coat':('01',458,'Silk •'),
 'April-472':('01',472,'April •'),
 'April-475':('01',475,'April •'),
 'April-477':('01',477,'April •'),
 'April-479':('01',479,'April •'),
 'April-481':('01',481,'April •'),
 'April-482':('01',482,'April •'),
 'April-484':('01',484,'April •'),
 'April-486':('01',486,'April •'),
 'April-487':('01',487,'April •'),
 'April-489':('01',489,'April •'),
 'April-491':('01',491,'April •'),
 'Early-Flower':('01',2682,'Years •'),
 'Orchard-Bloom':('01',9617,'Years •'),
 'Phone-Bloom':('04',9617,'Grove • full profile'),
}
def make(k):
 sid,f,cam=S[k]
 sc=next(s for s in bpy.data.scenes if s.name.startswith(sid));bpy.context.window.scene=sc;sc.frame_set(f)
 cam=next(o for o in sc.objects if o.type=='CAMERA' and o.name.startswith(cam))
 sc.camera=cam;sc.render.engine='CYCLES';sc.cycles.device='CPU'
 sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.seed=46;sc.cycles.use_animated_seed=False
 sc.cycles.adaptive_threshold=.036;sc.cycles.adaptive_min_samples=5
 mobile=sid=='04'
 sc.cycles.samples={'trial':10,'close':24,'story':16,'portrait':20}[mode]
 w,h=(752,1482) if mobile else ((640,640)if mode=='close'else(540,540))
 if mode=='trial':w,h=(266,525)if mobile else(416,416)
 R=sc.render;R.image_settings.file_format='PNG';R.image_settings.color_depth='8'
 R.image_settings.color_mode='RGBA' if mobile else 'RGB';R.film_transparent=mobile
 R.resolution_x=w;R.resolution_y=h;R.resolution_percentage=100
 R.use_stamp=False;R.use_stamp_filename=False;R.use_persistent_data=False
 R.filepath=str(D/(k+'.png'))
 bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get();C=cam.evaluated_get(g)
 data=dict(file_sha256=SHA,frame=f,scene=sc.name,camera=cam.name,projection=C.data.type,lens=C.data.lens,matrix=[list(row)for row in C.matrix_world],
          ortho=C.data.ortho_scale,focus=C.data.dof.focus_distance,dof=C.data.dof.use_dof,shift=[C.data.shift_x,C.data.shift_y],
          sample_count=sc.cycles.samples,seed=sc.cycles.seed,dimensions=[w,h],transparent=mobile)
 print('Photo',mode,k,f,w,h,flush=True)
 bpy.ops.render.render(write_still=True)
 (D/(k+'.json')).write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
for k in names:
 if not (D/(k+'.png')).exists() or not (D/(k+'.json')).exists():make(k)
