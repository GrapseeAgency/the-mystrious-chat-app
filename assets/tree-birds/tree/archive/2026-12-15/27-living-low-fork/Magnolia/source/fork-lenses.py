"""Lock the original camera independently of later natural collar fitting."""
import bpy,sys,json,hashlib,math
from pathlib import Path
import numpy as np
from mathutils import Matrix,Vector as V
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0];C=Path(args[1]);D=Path(args[2]);names=args[3:]
D.mkdir(exist_ok=True,parents=True)
SRC='96042095f7d9685d19d7ef55b5e44ddec526a638c0296aee92f39d95c13266a2'
SHA=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
def xyz(o,dg):
 e=o.evaluated_get(dg);M=np.asarray(e.matrix_world);A=np.empty(len(e.data.vertices)*3,'f');e.data.vertices.foreach_get('co',A)
 return A.reshape(-1,3)@M[:3,:3].T+M[:3,3]
S={
 'Young-Join':('01',3325,.32),
 'Established-Join':('01',5881,.55),
 'Old-Join':('01',9896,.79),
 'Grove-Join':('04',9896,.70),
}
def scene(tag,frame):
 s=next(sc for sc in bpy.data.scenes if sc.name.startswith(tag));bpy.context.window.scene=s;s.frame_set(frame);return s
if mode=='pin':
 assert SHA==SRC
 result={}
 for name,(tag,f,span)in S.items():
  s=scene(tag,f);g=bpy.context.evaluated_depsgraph_get()
  tr=next(o for o in s.objects if o.get('V67 ID')=='trunk')
  arm=next(o for o in s.objects if o.get('V67 ID')=='trunk-lateSkirtLeft')
  a=xyz(arm,g);root=a[:16].mean(0);w=xyz(tr,g)
  trunk=w[np.argsort(abs(w[:,2]-root[2]))[:33]].mean(0);trunk[2]=root[2]
  outward=root-trunk;outward[2]=0
  assert np.linalg.norm(outward)>.002,(tag,f,root.tolist(),trunk.tolist())
  toward=outward/np.linalg.norm(outward);across=np.array([toward[1],-toward[0],0.])
  look=.77*toward+.70*across+np.array([0.,0.,.10]);eye=V(look).normalized()*span*2.
  aim=V(root*.78+trunk*.22)+V((0,0,span*.06))
  T=Matrix.Translation(aim+eye)@(-eye).to_track_quat('-Z','Y').to_matrix().to_4x4()
  result[name]=dict(tag=tag,frame=f,matrix=[list(t)for t in T],focal_length=72.,sensor=36.,dof=True,focus=eye.length-.012,aperture=10.)
 C.write_text(json.dumps(dict(input_master_SHA256=SRC,views=result),indent=2)+'\n')
 print('Pinned 4 exact cameras.',flush=True)
else:
 pack=json.loads(C.read_text());assert pack['input_master_SHA256']==SRC
 for name in names:
  if (D/(name+'.png')).exists()and(D/(name+'.json')).exists():continue
  q=pack['views'][name];s=scene(q['tag'],q['frame']);R=s.render
  rig=bpy.data.cameras.new('Same low fork')
  rig.lens=q['focal_length'];rig.sensor_width=q['sensor'];rig.sensor_fit='HORIZONTAL';rig.clip_start=.001
  rig.dof.use_dof=q['dof'];rig.dof.focus_distance=q['focus'];rig.dof.aperture_fstop=q['aperture']
  camera=bpy.data.objects.new('Same low fork',rig);s.collection.objects.link(camera)
  camera.matrix_world=Matrix(q['matrix']);s.camera=camera
  R.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True
  s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.seed=46;s.cycles.use_animated_seed=False
  s.cycles.adaptive_threshold=.036;s.cycles.adaptive_min_samples=5
  s.cycles.samples={'trial':8,'match':16}[mode]
  W=(384 if mode=='trial'else 608);R.resolution_x=R.resolution_y=W;R.resolution_percentage=100
  R.film_transparent=False;R.use_stamp=False;R.use_stamp_filename=False;R.use_persistent_data=False
  R.image_settings.file_format='PNG';R.image_settings.color_depth='8';R.image_settings.color_mode='RGB'
  R.filepath=str(D/(name+'.png'))
  print('Photo',name,q['frame'],mode,W,flush=True)
  bpy.ops.render.render(write_still=True)
  (D/(name+'.json')).write_text(json.dumps({**q,'file_sha256':SHA,'size':[W,W],'samples':s.cycles.samples,'seed':46},indent=2)+'\n')
