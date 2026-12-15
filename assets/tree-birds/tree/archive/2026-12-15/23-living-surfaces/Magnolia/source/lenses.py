"""Matched Cycles proofs in fresh Blender processes, using one explicit brief.
Render-specific lenses/live metadata exist in memory only."""
import bpy,sys,math,json,collections,hashlib,os
import numpy as np
from mathutils import Vector
from pathlib import Path
D=Path(sys.argv[sys.argv.index('--')+1]).resolve()
MODE=sys.argv[sys.argv.index('--')+2]
names=sys.argv[sys.argv.index('--')+3:]
REF='040983f04a3ecd8ccc7fbdb573403c2a3648868d41e832914bc5247f161ab707'
def xyz(v):
 x=np.empty(len(v)*3,'f');v.foreach_get('co',x)
 return x.reshape(-1,3).astype('d')
def vec(a):return Vector(tuple(a))
def xyz_world(o,dg):
 q=o.evaluated_get(dg);p=xyz(q.data.vertices);m=np.array(q.matrix_world)
 return p@m[:3,:3].T+m[:3,3]
def where(y,d):return 1144+365*(y-2)+d
def dial(s,dg,who,axis_z=None,look=(.4,-1.,.19),span=.25):
 if who=='Preceding stem':
  o=s.objects['01 / First Wood / Leader'];X=xyz_world(o,dg)
  # Framing follows the real geometry's local centre, not scene origin.
  z=np.ptp(X[:,2]);use=X[(X[:,2]>=X[:,2].max()-span*.42)&(X[:,2]<=X[:,2].max()-span*.26)]
  if not len(use):use=X[np.argsort(abs(X[:,2]-X[:,2].max()+span*.32))[:20]]
  focus=use.mean(0);focus[2]+=span*.11
 elif who=='Established stem':
  o=s.objects['trunk'];X=xyz_world(o,dg);assert len(X)>0
  top=X[:,2].max()
  z=top-span*.46 if axis_z is None else axis_z
  use=X[np.argsort(abs(X[:,2]-z))[:max(28,int(len(X)*.007))]]
  focus=use.mean(0);focus[2]=z+span*.12
 elif who=='Fork':
  o=next(o for o in s.objects if o.get('V67 ID')=='trunk-lateSkirtLeft')
  p=xyz(o.data.shape_keys.key_blocks[-1].data)
  k=16
  q=xyz_world(o,dg);r0=q[:k].mean(0)
  support=xyz_world(s.objects['trunk'],dg);t=support[np.argsort(abs(support[:,2]-r0[2]))[:33]]
  trunk=t.mean(0);trunk[2]=r0[2]
  outward=r0-trunk;outward[2]=0
  if np.linalg.norm(outward)>.002:
   toward=outward/np.linalg.norm(outward);across=np.array([toward[1],-toward[0],0.])
   look=tuple(.63*toward+.64*across+np.array([0.,0.,.19]))
  focus=r0*.69+trunk*.31;focus[2]+=.08*span
 elif who=='Basal':
  o=s.objects['trunk'];X=xyz_world(o,dg)
  h=float(axis_z or .37);use=X[np.argsort(abs(X[:,2]-h))[:60]]
  focus=use.mean(0);focus[2]=h
 else:raise ValueError(who)
 rig=bpy.data.cameras.new('Bark witness');rig.lens=72.;rig.sensor_width=36;rig.sensor_fit='HORIZONTAL';rig.clip_start=.001
 # The two comparison files share more than framing: focus, geometry,
 # world, colour management, lighting, and fixed render seed are equal.
 rig.dof.use_dof=True;rig.dof.aperture_fstop=7.1
 C=bpy.data.objects.new('Bark witness',rig);s.collection.objects.link(C)
 d=Vector(look).normalized()*span*rig.lens/rig.sensor_width
 aim=vec(focus)
 C.location=aim+d
 C.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
 rig.dof.focus_distance=(d.length - (.012 if who=='Fork' else .0))
 return C
F={
 'Pioneer':('01',978,'First Wood •'),
 'Soft':('01',995,('Preceding stem',None,(.25,-1.,.28),.083)),
 'Sapling':('01',1069,'First Wood •'),
 'Bark-First':('01',1133,('Preceding stem',None,(.38,-1.,.13),.095)),
 'Bark-Year2':('01',1145,('Established stem',None,(.38,-1.,.13),.095)),
 'Sheath':('01',1285,'Sprig •'),
 'Below':('01',1319,'Underside •'),
 'Tender-Leaf':('01',1434,'Underside •'),
 'Young-Fork':('01',where(7,356),('Fork',None,None,.30)),
 'Crown-Fork':('01',where(14,357),('Fork',None,None,.46)),
 'Silver-Fork':('01',where(25,357),('Fork',None,None,.61)),
 'Silver-Collar':('01',where(25,357),('Basal',.25,(.32,-1.,.11),.85)),
 'Opening-Cup':('01',481,'April •'),
 'First-Early':('01',1145,'Years •'),
 'Year2':('01',1326,'Years •'),
 'Year3':('01',1691,'Years •'),
 'Year4':('01',2056,'Years •'),
 'Year7':('01',3151,'Years •'),
 'Year10':('01',4246,'Years •'),
 'Year12':('01',4976,'Years •'),
 'Year16':('01',6436,'Years •'),
 'Year20':('01',7896,'Years •'),
 'Year23':('01',8991,'Years •'),
 'Bloom':('01',9617,'Years •'),
 'Summer':('01',9721,'Years •'),
 'Autumn':('01',9826,'Years •'),
 'Winter':('01',9904,'Years •'),
 'Phone-Begin':('04',989,'Grove •'),
 'Phone-Young':('04',1326,'Grove •'),
 'Phone-Form':('04',3516,'Grove •'),
 'Phone-Bloom':('04',9617,'Grove •'),
 'Phone-Summer':('04',9721,'Grove •'),
 'Phone-Autumn':('04',9826,'Grove •'),
 'Phone-Winter':('04',9904,'Grove •'),
}
def shot(name):
 sc,frame,request=F[name]
 s=next(s for s in bpy.data.scenes if s.name.startswith(sc));bpy.context.window.scene=s
 s.frame_set(frame);dg=bpy.context.evaluated_depsgraph_get()
 if isinstance(request,tuple):
  n,z,look,span=request
  s.camera=dial(s,dg,n,z,look=look,span=span)
 else:
  C=[o for o in s.objects if o.type=='CAMERA' if o.name.startswith(request)]
  if not C:C=[o for o in s.objects if o.type=='CAMERA' if o.name.startswith(request.split(' •')[0])]
  assert len(C)==1,(s.name,request,[o.name for o in C]);s.camera=C[0]
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True
 s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.seed=46;s.cycles.use_animated_seed=False
 s.cycles.adaptive_threshold=.033;s.cycles.adaptive_min_samples=5;s.cycles.samples={'trial':10,'native':32,'story':16,'portrait':20}[MODE]
 mobile=sc=='04'
 w,h=((752,1482) if mobile else (720,720))
 if MODE=='trial':w,h=(245,482)if mobile else (400,400)
 if MODE=='story' and not mobile:w=h=600
 R=s.render
 R.film_transparent=mobile;R.use_persistent_data=False;R.image_settings.file_format='PNG'
 R.image_settings.color_mode='RGBA' if mobile else 'RGB';R.image_settings.color_depth='8'
 R.resolution_x=w;R.resolution_y=h;R.resolution_percentage=100
 R.use_stamp=False;R.use_stamp_filename=False
 p=D/(name+'.png');R.filepath=str(p)
 bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
 q=s.camera.evaluated_get(g)
 print('SHOOT',name,mode if (mode:=MODE) else 'full',q.name,frame,w,h,str(q.matrix_world),flush=True)
 info=dict(source=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),scene=s.name,frame=frame,width=w,height=h,matrix=[list(x)for x in q.matrix_world],lens=q.data.lens,ortho_scale=q.data.ortho_scale,shift=[q.data.shift_x,q.data.shift_y],focus_m=q.data.dof.focus_distance,dof=q.data.dof.use_dof,samples=s.cycles.samples,seed=s.cycles.seed,camera=q.name,transparent=mobile)
 bpy.ops.render.render(write_still=True)
 (D/(name+'.json')).write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n')
for name in names:
 if not (D/(name+'.png')).exists() or not (D/(name+'.json')).exists():shot(name)
