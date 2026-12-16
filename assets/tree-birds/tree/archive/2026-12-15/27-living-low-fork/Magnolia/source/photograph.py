"""Native matched Cycles proofs, no saved camera change."""
import bpy,sys,hashlib,json
from pathlib import Path
argv=sys.argv[sys.argv.index('--')+1:]
D=Path(argv[0]);D.mkdir(parents=True,exist_ok=True)
mode=argv[1];names=argv[2:]
SHA=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
S={
 'Year2':('01',1326,'Years •'),
 'Early-Flower':('01',2682,'Years •'),
 'Phone-Form':('04',3516,'Grove • full profile'),
 'Winter-Bud':('01',458,'Silk •'),
 'Bearing-Cup':('01',481,'April •'),
 'Spent-Cup':('01',489,'April •'),
 'Opening-Cup':('01',472,'April •'),
 'Flower-Fruit':('01',556,'Fruit inspection'),
 'Bloom':('01',9617,'Years •'),
 'Summer':('01',9721,'Years •'),
 'Autumn':('01',9826,'Years •'),
 'Winter':('01',9904,'Years •'),
 'Phone-Bloom':('04',9617,'Grove • full profile'),
 'Phone-Winter':('04',9904,'Grove • full profile'),
}
def fruit(s,f):
 from mathutils import Vector as V
 dg=bpy.context.evaluated_depsgraph_get()
 wood=next(q for q in s.objects if q.get('V67 ID')=='trunk-1-late1-3-2').evaluated_get(dg)
 o=wood.matrix_world@(sum((q.co for q in wood.data.vertices[-6:]),V())/6.)
 options=[((x.matrix_world.translation-o).length,x.matrix_world.copy(),x.object.name) for x in dg.object_instances
  if x.is_instance and x.parent.name=='Field / Fruit set' and x.object.name.startswith('Fruit ')]
 assert options,('No summer fruit instances',f)
 gap,T,name=min(options,key=lambda x:x[0]);print('Nearest fruit to the exact original twig tip',f,gap,name,flush=True)
 assert gap<.10,(f,gap,name,'Nearest fruit is not the tracked support')
 target=T@V((.001,0.,.035))
 eye=V((.58,-.94,.27)).normalized()
 data=bpy.data.cameras.new('Same fruit and bearing twig')
 data.lens=85;data.dof.use_dof=True;data.dof.aperture_fstop=15.
 d=.23*data.lens/36.;data.dof.focus_distance=d
 camera=bpy.data.objects.new(data.name,data);s.collection.objects.link(camera)
 camera.location=target+eye*d;camera.rotation_euler=(-eye).to_track_quat('-Z','Y').to_euler()
 return camera
def make(k):
 sid,f,cam=S[k]
 sc=next(s for s in bpy.data.scenes if s.name.startswith(sid));bpy.context.window.scene=sc;sc.frame_set(f)
 cam=fruit(sc,f) if cam=='Fruit inspection' else next(o for o in sc.objects if o.type=='CAMERA' and o.name.startswith(cam))
 sc.camera=cam;sc.render.engine='CYCLES';sc.cycles.device='CPU'
 sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.seed=46;sc.cycles.use_animated_seed=False
 sc.cycles.adaptive_threshold=.036;sc.cycles.adaptive_min_samples=5
 mobile=sid=='04'
 sc.cycles.samples={'trial':10,'close':18,'story':16,'portrait':20}[mode]
 w,h=(752,1482) if mobile else ((592,592)if mode=='close'else(540,540))
 if mode=='close' and k=='Spent-Cup': w=h=640;sc.cycles.samples=24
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
