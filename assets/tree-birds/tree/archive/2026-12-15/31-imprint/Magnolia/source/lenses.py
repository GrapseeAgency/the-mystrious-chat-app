"""Read-only native comparison, with a camera locked to the old material chart."""
import bpy,sys,numpy as np,json,hashlib,math
from pathlib import Path
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:]
D=Path(argv[0]).resolve();D.mkdir(parents=True,exist_ok=True)
E=Path(argv[1]);A=json.loads((E/'imprint-authoring.json').read_text())
MODE=argv[2];keys=argv[3:]
SRC=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
assert SRC in (A['parent_SHA256'],A['master_SHA256'])
MAIN='01';PROFILE='04'
FOCUS='trunk-1-late1-3-2'
def proof(s,t):
 v=A['scopes'][s]
 if t=='seedling':return v[0]
 if t=='receiver':return v[1]
 if t=='mature':return next(r for r in v if r.get('axis')==FOCUS)
 if t in ('8','16'):return next((r for r in v if r.get('sample_year')==int(t)),None)
 raise ValueError(t)
# The cut uses optics whose target is the exact branch positions in the parent controls.
# Scene and frame are the same when comparing old vs new. Only temporary camera data change.
K={
 'First-Shoot':(MAIN,978,'First Wood •',None,0),
 'First-Summer':(MAIN,1070,'First Wood •',None,0),
 'New-Skin':(MAIN,1058,'macro','seedling',3),
 'First-Bare':(MAIN,1144,'macro','seedling',3),
 'First-Handoff':(MAIN,1145,'macro','receiver',3),
 'First-Renewal':(MAIN,1251,'macro','receiver',3),
 'Early-Crown':(MAIN,3516,'Years •',None,0),
 'Early-Bark':(MAIN,3699,'macro','8',2),
 'Middle-Crown':(MAIN,6436,'Years •',None,0),
 'Middle-Bark':(MAIN,6619,'macro','16',1),
 'Trace-Face':(MAIN,9539,'face','mature',2),
 'Old-Scar':(MAIN,9539,'macro','mature',2),
 'Old-After':(MAIN,9540,'macro','mature',2),
 'Tepal-and-Twig':(MAIN,9617,'bloom','mature',3),
 'Tepal-Previous':(MAIN,9581,'bloom','mature',3),
 'Crown-Bloom':(MAIN,9617,'Years •',None,0),
 'Crown-Summer':(MAIN,9721,'Years •',None,0),
 'Crown-Autumn':(MAIN,9826,'Years •',None,0),
 'Crown-Winter':(MAIN,9904,'Years •',None,0),
 'Trained-Scar':(PROFILE,9539,'macro','mature',2),
 'Trained-Bloom':(PROFILE,9617,'bloom','mature',3),
 'Phone-First':(PROFILE,989,'Seedbed',None,0),
 'Phone-Form':(PROFILE,3516,'Grove • full profile',None,0),
 'Phone-Blossom':(PROFILE,9617,'Grove • full profile',None,0),
 'Phone-Autumn':(PROFILE,9826,'Grove • full profile',None,0),
 'Phone-Winter':(PROFILE,9904,'Grove • full profile',None,0),
}
for f in range(1140,1150):
 K['Cross-'+str(f)]=(MAIN,f,'fixed-first','seedling'if f<=1144 else 'receiver',3)
def arr(seq,kind='co'):
 v=np.empty(len(seq)*3,'f');seq.foreach_get(kind,v);return v.reshape(-1,3)
def cross(o,dg,z):
 w=o.evaluated_get(dg);m=w.data;C=arr(m.attributes['FW Cork coordinates'].data,'vector')
 P=arr(m.vertices);M=np.array(w.matrix_world);W=P@M[:3,:3].T+M[:3,3]
 e=np.empty(len(m.edges)*2,'i');m.edges.foreach_get('vertices',e);e=e.reshape(-1,2)
 q=C[e,2];E=e[(q.min(1)<=z)&(q.max(1)>z)]
 assert len(E)>4,(o.name,z,len(E))
 q=C[E,2];t=(z-q[:,0])/(q[:,1]-q[:,0]);q=W[E[:,0]]*(1-t[:,None])+W[E[:,1]]*t[:,None]
 u=C[E[:,0]]*(1-t[:,None])+C[E[:,1]]*t[:,None]
 return q,u
def optical(s,tag,T,k,index,n):
 R=proof(tag,k);o=s.objects[R['name']]
 rows=R['stations'];q=rows[min(index,len(rows)-1)]
 # Pin the earliest handoff lens to one parent-evaluated pre-handoff position
 # so apparent movement can only come from the plant, not from camera drift.
 target_frame=s.frame_current
 if T=='fixed-first':
  if k!='seedling':R=proof(tag,'seedling');o=s.objects[R['name']]
  s.frame_set(1142);bpy.context.view_layer.update()
 d=bpy.context.evaluated_depsgraph_get();q=R['stations'][min(index,len(R['stations'])-1)]
 z=q['cork'][2];w,c=cross(o,d,z);mid=w.mean(0)
 direction=np.asarray(q['fields']['seat'][:2]);u=c[:,:2]-np.asarray(R['centre'])
 mag=np.maximum(np.linalg.norm(u,axis=1),1e-10);side=np.argmax((u/mag[:,None])@direction)
 radial=w[side]-mid;radial/=np.linalg.norm(radial)
 F=(np.asarray(q['out'])+.39*radial);F/=np.linalg.norm(F)
 # Aim just past the shoulder so the darkest line can be read in grazing light.
 F=np.array(F);F[2]+=(.20 if k in ('seedling','receiver') else .28)
 F/=np.linalg.norm(F)
 if T=='face':
  F=np.asarray(radial)+np.array([0.,0.,.045]);F/=np.linalg.norm(F)
 physical_span= .084 if k in ('seedling','receiver') else (.036 if k=='mature' else .065)
 if T=='face':physical_span=.019
 if T=='bloom':
  ctrl=arr(o.evaluated_get(d).data.vertices);cs=arr(o.evaluated_get(d).data.attributes['FW Cork coordinates'].data,'vector')
  z=cs[:,2];maxz=float(np.max(z));top=ctrl[z>=maxz-max(1e-6,.02*float(np.ptp(z)))]
  assert len(top)>0 and np.isfinite(top).all(),(n,o.name,maxz)
  tip=np.mean(top,axis=0,dtype=np.float64)
  mat=np.asarray(o.evaluated_get(d).matrix_world);tip=tip@mat[:3,:3].T+mat[:3,3]
  move=tip-mid;mid=mid+.61*move+np.array([0.,0.,.019])
  physical_span=max(.191,np.linalg.norm(move)+.145)
  F=.66*F+.34*np.array([.37,-.88,.45]);F/=np.linalg.norm(F)
 if T=='fixed-first':
  s.frame_set(target_frame);bpy.context.view_layer.update()
 lens=70.
 ds=physical_span*lens/36.
 a=bpy.data.cameras.new('Imprint temporary lens '+n);camera=bpy.data.objects.new(a.name,a);s.collection.objects.link(camera)
 a.lens=lens;a.sensor_fit='HORIZONTAL';a.sensor_width=36.
 a.clip_start=.001;a.clip_end=200.
 a.dof.use_dof=T!='face';a.dof.focus_distance=float(ds)
 a.dof.aperture_fstop=14.5 if T=='bloom' else 26.
 assert np.isfinite(mid).all() and np.isfinite(F).all() and math.isfinite(ds),(n,mid,F,ds)
 camera.location=Vector(mid+F*ds);camera.rotation_euler=Vector(-F).to_track_quat('-Z','Y').to_euler()
 return camera
def photo(n):
 tag,f,kind,handle,idx=K[n];s=next(x for x in bpy.data.scenes if x.name.startswith(tag));bpy.context.window.scene=s
 s.frame_set(f);bpy.context.view_layer.update()
 c=optical(s,tag,kind,handle,idx,n) if handle else next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(kind))
 s.camera=c;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
 s.cycles.seed=109;s.cycles.use_animated_seed=False;s.cycles.adaptive_threshold=.042;s.cycles.adaptive_min_samples=6
 mob=n.startswith('Phone-')
 W,H= (752,1482) if mob else ((448,448)if MODE=='motion'else(588,588))
 s.cycles.samples=17 if MODE=='motion' else (23 if mob else 27)
 if MODE=='trial':
  W,H=(280,552)if mob else (360,360)
  s.cycles.samples=8
 R=s.render;R.image_settings.file_format='PNG';R.image_settings.color_depth='8'
 R.image_settings.color_mode='RGBA' if mob else 'RGB';R.film_transparent=mob
 R.use_stamp=False;R.use_stamp_filename=False;R.use_persistent_data=False
 R.resolution_x=W;R.resolution_y=H;R.resolution_percentage=100
 p=D/(n+'.png');R.filepath=str(p)
 bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get();v=c.evaluated_get(g)
 out=dict(input_SHA256=SRC,key=n,frame=f,scene=s.name,camera=v.name,matrix=[list(x)for x in v.matrix_world],
   projection=v.data.type,lens=v.data.lens,sensor=v.data.sensor_width,ortho=v.data.ortho_scale,
   shift=[v.data.shift_x,v.data.shift_y],focus=v.data.dof.focus_distance,aperture_fstop=v.data.dof.aperture_fstop,
   dof=v.data.dof.use_dof,dimensions=[W,H],samples=s.cycles.samples,seed=s.cycles.seed,transparent=mob)
 assert np.isfinite(np.asarray(v.matrix_world)).all(),(n,f,c.name)
 print('Imprint photo',MODE,n,f,tag,flush=True)
 bpy.ops.render.render(write_still=True)
 out['PNG_SHA256']=hashlib.sha256(p.read_bytes()).hexdigest()
 (D/(n+'.json')).write_text(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
for k in keys:
 if not ((D/(k+'.png')).exists() and (D/(k+'.json')).exists()):photo(k)
