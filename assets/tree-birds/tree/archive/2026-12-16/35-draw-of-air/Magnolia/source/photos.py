"""Fixed optics on the same old branches; temporary camera objects only."""
import bpy,sys,hashlib,json,math,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
R=sys.argv[sys.argv.index('--')+1:]
D,A,P=map(Path,R[:3]);qmode=R[3]
D.mkdir(parents=True,exist_ok=True)
h=json.loads((A/'draw-of-air-authoring.json').read_text())
def sha(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
src=sha(bpy.data.filepath);assert src in (h['parent_SHA256'],h['master_SHA256'])
registry={};accepted={}
for tag in ('01','04'):
 a=json.loads((P/f'old-leaf-register-{tag}.json').read_text())
 registry[tag]={k:v for g in a['entries'].values()for k,v in g['photos'].items()}
 b=json.loads((P/f'clear-optics-{tag}.json').read_text())
 accepted[tag]=b['views']
def old(tag,key):
 p=registry[tag][key]
 if key in accepted[tag] and (key.startswith('Mature')or key.startswith('Ease-')or key=='Older-Full'):
  return dict(p,**accepted[tag][key])
 return p
S={
 'First-Edge':('01',1014,'first',None),
 'Sapling':('01',1058,'First Wood •',None),
 'Nursery-Return':('01',1326,'Years •',None),
 'Grown-Crown':('01',9721,'Years •',None),
 'Late-Autumn':('01',9826,'Years •',None),
 'Bare-Crown':('01',9904,'Years •',None),
 'Middle-Branch':('01',old('01','Middle-Opening')['actual_frame']+5,'hold-stock','Middle-Opening'),
 'Older-Branch':('01',old('01','Mature-Opening')['actual_frame'],'stock','Mature-Opening'),
 'After-the-Branch':('01',old('01','Mature-Settling')['actual_frame'],'stock','Mature-Settling'),
 'Trained-Twig':('04',old('04','Trained-Opening')['actual_frame'],'stock','Trained-Opening'),
 'Phone-First':('04',1058,'Seedbed •',None),
 'Phone-Adult':('04',9721,'Grove • full profile',None),
 'Phone-Winter':('04',9904,'Grove • full profile',None)
}
c=old('01','Middle-Opening');f0=c['actual_frame']
for f in range(f0-1,f0+8):S[f'Flex-{f}']=('01',f,'hold-stock','Middle-Opening')
for f in range(1011,1018):S[f'Fine-{f}']=('01',f,'first',None)
def stage_camera(sc,name,ms,lens,dist,stop):
 d=bpy.data.cameras.new('Draw of Air locked '+name);d.lens=lens;d.sensor_width=36;d.sensor_fit='HORIZONTAL'
 d.clip_start=.0005;d.clip_end=200.;d.dof.use_dof=True;d.dof.focus_distance=dist;d.dof.aperture_fstop=stop
 o=bpy.data.objects.new(d.name,d);sc.collection.objects.link(o);o.matrix_world=ms
 return o
def first(sc,f,name):
 sc.frame_set(1014);bpy.context.view_layer.update()
 a=sc.objects['01 / First Wood / Leaf 02'];o=a.evaluated_get(bpy.context.evaluated_depsgraph_get())
 m=o.matrix_world.copy()
 x,y,z=[v.normalized()for v in m.to_3x3().col]
 e=(.86*z-.31*y+.44*x).normalized()
 p=m@Vector((.106,0.,.0008))
 L=.087*65/36
 k=e.to_track_quat('Z','Y').to_matrix().to_4x4();k.translation=p+L*e
 sc.frame_set(f);bpy.context.view_layer.update()
 return stage_camera(sc,name,k,65.,L,22.)
def stock(sc,tag,kind,k,name):
 r=old(tag,k);q=Matrix(r['view_matrix']);d=r['focus'];e=q.to_3x3().col[2].normalized()
 if kind=='hold-stock':
  # Same camera both seasons and files: keep the growing tip in frame.
  # After the native proof showed the later expanding tip would clip, widen
  # the motion framing and lower the target; both parent and output use this
  # exact locked camera, no tracking. The artwork's own cameras stay stock.
  q.translation+=e*d*.69-q.to_3x3().col[1].normalized()*d*.16;d*=1.69
 return stage_camera(sc,name,q,r['lens'],d,23.)
def pic(k):
 t,f,kind,q=S[k];sc=next(s for s in bpy.data.scenes if s.name.startswith(t));bpy.context.window.scene=sc;sc.frame_set(f)
 bpy.context.view_layer.update()
 cam=(first(sc,f,k)if kind=='first'else stock(sc,t,kind,q,k)if kind in ('stock','hold-stock')else
       next(a for a in sc.objects if a.type=='CAMERA'and a.name.startswith(kind)))
 sc.camera=cam;sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE'
 cy.seed=133;cy.use_animated_seed=False;cy.adaptive_threshold=.035;cy.adaptive_min_samples=5
 mobile=k.startswith('Phone-')
 W,H=(752,1482)if mobile else ((444,444)if qmode=='motion' else (580,580))
 cy.samples=19 if mobile else (17 if qmode=='motion'else 24)
 if qmode=='trial':W,H=336,336;cy.samples=9
 r=sc.render;r.image_settings.file_format='PNG';r.image_settings.color_depth='8';r.image_settings.color_mode='RGBA'if mobile else'RGB'
 r.resolution_x=W;r.resolution_y=H;r.resolution_percentage=100;r.film_transparent=mobile
 r.use_stamp=False;r.use_stamp_filename=False;r.use_persistent_data=False
 p=D/(k+'.png');r.filepath=str(p)
 bpy.context.view_layer.update();v=cam.evaluated_get(bpy.context.evaluated_depsgraph_get())
 m=np.asarray(v.matrix_world);assert np.isfinite(m).all()
 meta=dict(input_SHA256=src,key=k,frame=f,scene=sc.name,camera=v.name,matrix=m.tolist(),projection=v.data.type,lens=v.data.lens,
       ortho=v.data.ortho_scale,focus=v.data.dof.focus_distance,aperture_fstop=v.data.dof.aperture_fstop,dimensions=[W,H],
       samples=cy.samples,transparent=mobile,seed=cy.seed)
 print('Draw of Air image',k,f,flush=True)
 bpy.ops.render.render(write_still=True);meta['PNG_SHA256']=sha(p)
 (D/(k+'.json')).write_text(json.dumps(meta,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
for k in R[4:]:
 if not ((D/(k+'.png')).exists()and (D/(k+'.json')).exists()):pic(k)
