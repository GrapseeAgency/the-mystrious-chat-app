"""Native evidence photographs, direct close motion, and the preserved live Blender reading."""
import bpy,sys,json,time,struct,zlib
from pathlib import Path
from mathutils import Vector
mode,folder,*ends=sys.argv[sys.argv.index('--')+1:]
P=Path(folder);P.mkdir(exist_ok=True,parents=True)
D=bpy.data;W=bpy.context.window
S=D.scenes['Maple | Between the Lobes'];O=D.scenes['Maple | Where the Wing Fell · origin'];T=D.scenes['Maple | One continuous life']
assert [p.frame_end for p in (O,S,T)]==[168,3120,3287]
if mode not in ('control','mid-control'):assert S.get('same_fork_parent_sha256')
for q in (S,O,T):
    r=q.render;r.engine='CYCLES';r.use_persistent_data=mode not in ('sequence','phone','season')
    r.resolution_percentage=100;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.use_stamp=False
    for name in ('use_stamp_filename','use_stamp_file','use_stamp_hostname','use_stamp_date'):
        if hasattr(r,name):setattr(r,name,False)
    q.cycles.use_denoising=True;q.cycles.denoiser='OPENIMAGEDENOISE';q.cycles.use_animated_seed=False
    q.cycles.max_bounces=2;q.cycles.diffuse_bounces=1;q.cycles.glossy_bounces=0
    q.cycles.pixel_filter_type='BLACKMAN_HARRIS';q.cycles.filter_width=1.16
# It is only proof preparation. The original hidden authoring forms stay
# in the released editable and are verified separately, not exported here.
D.batch_remove(ids=[o for name in ('Permanent leaf scars','Editable leaf organs')for o in D.collections[name].objects])
if mode!='sequence':D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
newcam={}
def camera(scene,name,centre,facing,span,focus):
    d=D.cameras.new('Native fork proof only | '+name);d.type='PERSP';d.lens=81.;d.clip_start=.00015;d.clip_end=80.
    x=D.objects.new(d.name,d);scene.collection.objects.link(x)
    aim=Vector(centre);x.location=aim+Vector(facing).normalized()*(span*81/36)
    x.rotation_euler=(aim-x.location).to_track_quat('-Z','Y').to_euler()
    d.dof.use_dof=False;d.dof.aperture_fstop=focus;d.dof.focus_distance=(aim-x.location).length
    return x
CZ={
    'LA':(O,(.000,-.004,.173),(.43,-.89,.07),.055,26.),
    'LB':(O,(.026,-.028,.312),(.40,-.90,.09),.067,26.),
    'HA':(O,(.005,-.006,.180),(-.16,-.98,.10),.071,19.),
    'HB':(S,(.005,-.006,.180),(-.16,-.98,.10),.071,19.),
    'JA':(S,(-.011,-.002,.215),(-.35,-.91,.22),.116,22.),
    'JB':(S,(-.020,.001,.233),(-.35,-.91,.22),.232,22.),
    'JC':(S,(-.079,.004,.286),(-.46,-.85,.25),.432,22.)
}
Z=lambda c,t,l:(c,t,l)
G={
 'mid-control':[Z('JA',365,'Matched original young fork')],
 'control':[Z('LA',94,'First lateral on previous exact wood at appearance'),Z('LA',96,'Exact old first fork as its first leaves enter'),
            Z('LB',116,'Second lateral on previous exact wood at appearance'),Z('LB',118,'Exact old second fork as its leaf enters')],
 'close':[Z('LA',94,'The first lateral grows from its own wood'),Z('LA',96,'The signed first pair follows the same living seat'),Z('LA',99,'The first branch and its opening pair'),
          Z('LA',104,'Same old axis beyond the moving seat'),Z('LB',116,'The second lateral at its live point of origin'),Z('LB',118,'Its existing leaf follows its own wood'),
          Z('LB',124,'An established second shoulder'),Z('HA',168,'End of the origin'),Z('HB',1,'Exact first frame of the woodland tree')],
 'season':[Z('JA',365,'Lower fork in the young seasons'),Z('JB',760,'Same early axis thickens'),Z('JC',1260,'The living saddle on thicker wood'),
          Z('F',1801,'Beyond the twig, a maturing crown'),Z('F',2972,'Mature autumn'),Z('F',3004,'Old wood in bare winter')],
 'phone':[Z('PO',94,'Seedling with its first side shoot'),Z('PO',116,'The younger laterals and the same first stem'),Z('PL',1,'The same shoot in the first established frame'),
          Z('PL',760,'A juvenile trunk through the phone portrait'),Z('PL',2972,'Mature autumn inside the same phone portrait'),Z('PL',3004,'Winter silhouette in the phone view')],
 'sequence':[Z('VSE',96,'A new lateral in the existing live sequence'),Z('VSE',167,'Last origin sample'),Z('VSE',168,'First inherited sample'),Z('VSE',3139,'Same editable reading at mature autumn')],
 'motion':[Z('LA',t,'The first original side branch extends')for t in (94,95,96,97,98,99,100,102,104)]           +[Z('LB',t,'The second original side branch extends')for t in (116,117,118,120,122,124,126,128)],
 'trial':[Z('LA',94,'First fork'),Z('LA',96,'First leaf and its fork'),Z('LB',116,'Second live fork'),Z('LA',104,'Shoulder once growth catches up'),Z('JA',365,'Thickening along the same old branch')]
}
for j,(c,f,title) in enumerate(G[mode]):
    if ends and not int(ends[0])<=j<int(ends[1]):continue
    n=P/('%s-%02d-%s%04d.png'%(mode,j,c,f));a=n.with_suffix('.json')
    if n.exists()and a.exists():continue
    s=T if c=='VSE'else CZ[c][0]if c in CZ else S if c in ('F','PL')else O
    W.scene=s
    for v in s.view_layers:
        if c in ('PL','PO'):v.use=v.name==('Whole maple portrait'if c=='PL'else'Whole origin portrait')
        else:v.use=v.name not in ('Explanatory section','Whole maple portrait','Whole origin portrait')
    if c in CZ:
        if c not in newcam:newcam[c]=camera(*CZ[c][:1],c,*CZ[c][1:])
        s.camera=newcam[c]
    elif c!='VSE':
        key={'PO':'Still Under the Sky | PO ·','PL':'Still Under the Sky | PL ·'}.get(c,c+' ·')
        s.camera=next(o for o in s.objects if o.type=='CAMERA'and o.name.startswith(key))
    if c=='VSE':
        for o in (S,O):
            o.render.resolution_x=448;o.render.resolution_y=336;o.cycles.samples=4;o.render.resolution_percentage=100
    s.frame_set(f)
    if c=='VSE':dims=(448,336,4)
    elif mode=='trial':dims=(520,390,4)
    elif mode=='motion':dims=(480,360,3)
    elif c in ('PO','PL'):dims=(390,844,5)
    else:dims=(810,608,6)
    r=s.render;r.resolution_x,r.resolution_y,s.cycles.samples=dims
    r.filepath=str(n)
    print('FORK RENDER START',mode,j,c,f,flush=True)
    now=time.monotonic();bpy.ops.render.render(write_still=True)
    b=n.read_bytes();assert b.startswith(b'\x89PNG\r\n\x1a\n')
    u=8;q=[b[:8]]
    while u<len(b):
        z,k=struct.unpack_from('>I4s',b,u);v=u+12+z;payload=b[u+8:v-4]
        assert zlib.crc32(k+payload)==struct.unpack_from('>I',b,v-4)[0]
        if k not in (b'tEXt',b'zTXt',b'iTXt')or payload.split(b'\0',1)[0]not in(b'File',b'Hostname'):q.append(b[u:v])
        u=v
    if sum(map(len,q))!=len(b):n.write_bytes(b''.join(q))
    q=s.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())if s.camera else None
    d=dict(frame=f,scene=s.name,label=title,camera=c,resolution=list(dims[:2]),samples=dims[2],elapsed=round(time.monotonic()-now,2))
    if q:d.update(world=[list(x)for x in q.matrix_world],lens=q.data.lens,focus=q.data.dof.focus_distance,exposure=s.view_settings.exposure,ortho_scale=q.data.ortho_scale)
    else:d.update(mapped_source=O.name if f<168 else S.name,mapped_native_frame=f if f<168 else f-167)
    a.write_text(json.dumps(d,indent=2,ensure_ascii=False))
    print('FORK FRAME',mode,j,c,f,d['elapsed'],flush=True)
