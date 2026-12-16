"""Pinned cameras come from named old lenses or explicit ground/forest views.
Proofs do not save or otherwise add render-only cameras to the editable."""
import bpy,sys,hashlib,json,math
from pathlib import Path
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]
D=Path(a[0]);D.mkdir(parents=True,exist_ok=True)
P=json.loads(Path(a[1]).read_text()) if a[1]!='-' else {}
mode=a[2]
sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
S={
'Pioneer':('01',978,'First Wood •'),
'July':('01',1070,'First Wood •'),
'Leaf-flight':('01',1102,'first-floor'),
'Late-settling':('01',1124,'first-floor'),
'First-winter':('01',1144,'first-floor'),
'First-winter-tree':('01',1144,'first-stem'),
'First-fall-tree':('01',1102,'first-stem'),
'Year2-new-tip':('01',1259,'first-stem'),
'Second-day':('01',1145,'first-floor'),
'New-stalk':('01',1278,'first-floor'),
'Year2':('01',1326,'Years •'),
'Year8':('01',3516,'Years •'),
'Year16':('01',6436,'Years •'),
'Year2-Winter':('01',1509,'nursery-floor'),
'Year3-Day1':('01',1510,'nursery-floor'),
'Year3-Spring':('01',1628,'nursery-floor'),
'Last-Summer':('01',9721,'Years •'),
'Last-Autumn':('01',9826,'Years •'),
'Last-Winter':('01',9904,'Years •'),
'Mature-rest':('01',9539,'mature-floor'),
'Mature-wake':('01',9540,'mature-floor'),
'Mature-bloom-ground':('01',9617,'mature-floor'),
'Mature-bloom':('01',9617,'Years •'),
'Winter-ground':('01',9904,'last-floor'),
'Phone-first':('04',989,'Seedbed'),
'Phone-season2':('04',1326,'Seedbed'),
'Phone-spring':('04',9617,'Grove • full profile'),
'Phone-autumn':('04',9826,'Grove • full profile'),
'Phone-winter':('04',9904,'Grove • full profile'),
}
for f in range(1096,1129):S['Stay-'+str(f)]=('01',f,'first-floor')
def lens(s,n):
    if n not in ('first-floor','nursery-floor','mature-floor','last-floor','first-stem','low-trial','high-trial'):
        return next(o for o in s.objects if o.type=='CAMERA' and (o.name.startswith(n) or ('Hedge' in o.name if n=='First Wood •' else False)))
    installed=s.objects.get(n)
    if installed is not None and installed.get('Afterlight capture-only lens'):return installed
    value=P.get(n)
    if not value and n in ('first-floor','nursery-floor'):
        value=dict(target=[0.,0.,.012],offset=[.07,-.20,.25],lens=47.,focus=18.)
    if not value and n in ('mature-floor','last-floor'):
        value=dict(target=[0.,0.,.085],offset=[.61,-.82,.66],lens=55.,focus=16.)
    if not value and n=='first-stem':value=dict(target=[0.,0.,.102],offset=[.07,-.46,.21],lens=45.,focus=16.)
    if n=='low-trial':value=dict(target=[-.02,0,.028],offset=[.028,-.29,.13],lens=49.,focus=22.)
    if n=='high-trial':value=dict(target=[-.02,0,.018],offset=[.015,-.07,.31],lens=54.,focus=22.)
    C=bpy.data.cameras.new(n);C.lens=value['lens'];C.sensor_width=36;C.sensor_fit='HORIZONTAL'
    C.dof.use_dof=True;C.dof.aperture_fstop=value['focus'];C.dof.focus_distance=Vector(value['offset']).length
    o=bpy.data.objects.new(n,C);s.collection.objects.link(o);o['Afterlight capture-only lens']=True
    o.location=Vector(value['target'])+Vector(value['offset'])
    o.rotation_euler=(-Vector(value['offset'])).to_track_quat('-Z','Y').to_euler()
    return o
def render(k):
    sid,f,n=S.get(k,('01',1128,k))
    s=next(x for x in bpy.data.scenes if x.name.startswith(sid));bpy.context.window.scene=s
    s.frame_set(f);c=lens(s,n)
    s.camera=c;s.render.engine='CYCLES';s.cycles.device='CPU'
    s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.seed=51;s.cycles.use_animated_seed=False
    s.cycles.adaptive_threshold=.045;s.cycles.adaptive_min_samples=5
    mob=sid=='04';s.cycles.samples=8 if mode=='trial' else 17 if mode=='motion' else 21
    w,h=(752,1482)if mob else ((420,420)if mode=='motion'else(560,560))
    if mode=='trial':w,h=(266,525)if mob else(338,338)
    R=s.render;R.image_settings.file_format='PNG';R.image_settings.color_depth='8'
    R.image_settings.color_mode='RGBA'if mob else 'RGB';R.film_transparent=mob
    R.resolution_x=w;R.resolution_y=h;R.resolution_percentage=100
    R.use_stamp=False;R.use_stamp_filename=False;R.use_persistent_data=False
    f0=D/(k+'.png');R.filepath=str(f0)
    bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get();cam=c.evaluated_get(g)
    out=dict(input_SHA256=sha,key=k,frame=f,scene=s.name,camera=cam.name,projection=cam.data.type,lens=cam.data.lens,matrix=[list(row)for row in cam.matrix_world],
          ortho=cam.data.ortho_scale,focus=cam.data.dof.focus_distance,aperture_fstop=cam.data.dof.aperture_fstop,dof=cam.data.dof.use_dof,
          shift=[cam.data.shift_x,cam.data.shift_y],samples=s.cycles.samples,seed=s.cycles.seed,dimensions=[w,h],transparent=mob)
    print('Afterlight photo',mode,k,f,w,h,flush=True)
    bpy.ops.render.render(write_still=True)
    out['PNG_SHA256']=hashlib.sha256(f0.read_bytes()).hexdigest()
    (D/(k+'.json')).write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
for k in a[3:]:
    if not (D/(k+'.png')).exists() or not (D/(k+'.json')).exists():render(k)
