"""Matched Cycles lenses on the original leader, its age states, and native portrait."""
import bpy,sys,json,time,struct,zlib
from pathlib import Path
from mathutils import Vector
mode,folder,*ends=sys.argv[sys.argv.index('--')+1:]
P=Path(folder);P.mkdir(exist_ok=True,parents=True)
D=bpy.data;W=bpy.context.window
S=D.scenes['Maple | Between the Lobes'];O=D.scenes['Maple | Where the Wing Fell · origin'];T=D.scenes['Maple | One continuous life']
assert [q.frame_end for q in (O,S,T)]==[168,3120,3287]
if mode not in ('control','old-trial'):assert S.get('through_grain_parent_sha256')
for q in (S,O,T):
    r=q.render;r.engine='CYCLES';r.use_persistent_data=False
    r.resolution_percentage=100;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.use_stamp=False
    for name in ('use_stamp_filename','use_stamp_file','use_stamp_hostname','use_stamp_date'):
        if hasattr(r,name):setattr(r,name,False)
    q.cycles.use_denoising=True;q.cycles.denoiser='OPENIMAGEDENOISE';q.cycles.use_animated_seed=False
    q.cycles.max_bounces=2;q.cycles.diffuse_bounces=1;q.cycles.glossy_bounces=0
    q.cycles.pixel_filter_type='BLACKMAN_HARRIS';q.cycles.filter_width=1.16
# Proof preparation only; the editable archive itself keeps these original data.
D.batch_remove(ids=[o for name in ('Permanent leaf scars','Editable leaf organs')for o in D.collections[name].objects])
if mode!='sequence':D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
newcam={}
def camera(c,centre,facing,span):
    d=D.cameras.new('Native grain comparison only | '+c);d.type='PERSP';d.lens=81.;d.clip_start=.00015;d.clip_end=65.
    x=D.objects.new(d.name,d);S.collection.objects.link(x)
    aim=Vector(centre);x.location=aim+Vector(facing).normalized()*(span*81/36)
    x.rotation_euler=(aim-x.location).to_track_quat('-Z','Y').to_euler()
    d.dof.use_dof=False;d.dof.focus_distance=(aim-x.location).length
    return x
CZ={
 'JA':((-.011,-.002,.215),(-.35,-.91,.22),.116),
 'G0':((-.001,-.002,.127),(.24,-.97,.07),.104),
 'G1':((.005,-.003,.208),(-.19,-.98,.08),.149),
 'G2':((.003,-.011,.275),(-.31,-.94,.16),.185),
 'G3':((.017,-.010,.335),(.21,-.95,.20),.281),
 'GM':((.000,-.007,.238),(-.30,-.94,.16),.264),
 'GB':((.011,-.003,.206),(.24,-.95,.22),.431),
}
B=[('G0',365,'Same lower trunk at the young age'),('JA',365,'Same first trunk transition'),('G1',760,'Same young silver wood growing'),('G2',760,'An unchanged higher trunk section'),
   ('G1',1260,'The developing bole'),('G3',1801,'An older living core of the trunk')]
G={
 'trial':[B[1],B[2],B[4],B[5]],
 'old-trial':[B[1],B[2],B[4],B[5]],
 'control':B,
 'close':B,
 'older':[('GB',1801,'Maturing skin and inherited branches'),('GB',2972,'Old bark in the autumn clearing'),('GB',3004,'The same bare winter wood'),
           ('F',2972,'Mature autumn canopy'),('F',3004,'Mature winter canopy'),('F',3098,'Mature return')],
 'motion':[('GM',f,'Same wood through all of its original stages')for f in (123,180,270,365,500,610,760,900,1080,1260,1430,1620,1801)],
 'phone':[('PL',760,'The juvenile form'),('PL',1801,'The mature silhouette beginning'),('PL',2972,'Autumn canopy'),('PL',3004,'Bare winter'),
          ('PL',3098,'Green returns on the same skeleton')],
 'sequence':[('VSE',168,'The exact established first frame'),('VSE',927,'The same young tree in the native reading'),('VSE',3139,'Summer-aged wood in mature autumn')],
}
for j,(c,f,title) in enumerate(G[mode]):
    if ends and not int(ends[0])<=j<int(ends[1]):continue
    n=P/('%s-%02d-%s%04d.png'%(mode,j,c,f));audit=n.with_suffix('.json')
    if n.exists()and audit.exists():continue
    s=T if c=='VSE'else S;W.scene=s
    for v in s.view_layers:
        if c=='PL':v.use=v.name=='Whole maple portrait'
        else:v.use=v.name not in ('Explanatory section','Whole maple portrait','Whole origin portrait')
    if c in CZ:
        if c not in newcam:newcam[c]=camera(c,*CZ[c])
        S.camera=newcam[c]
    elif c!='VSE':
        key={'PL':'Still Under the Sky | PL ·'}.get(c,c+' ·')
        S.camera=next(o for o in S.objects if o.type=='CAMERA'and o.name.startswith(key))
    else:
        for q in (S,O):
            q.render.resolution_x=480;q.render.resolution_y=360;q.cycles.samples=4;q.render.resolution_percentage=100
    s.frame_set(f)
    if c=='VSE':dims=(480,360,4)
    elif mode in ('trial','old-trial'):dims=(510,382,4)
    elif mode=='motion':dims=(480,360,3)
    elif c=='PL':dims=(390,844,5)
    else:dims=(810,608,6)
    r=s.render;r.resolution_x,r.resolution_y,s.cycles.samples=dims;r.filepath=str(n)
    print('GRAIN RENDER START',mode,j,c,f,flush=True)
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
    else:d.update(mapped_source=S.name,mapped_native_frame=f-167)
    audit.write_text(json.dumps(d,indent=2,ensure_ascii=False))
    print('GRAIN FRAME',mode,j,c,f,d['elapsed'],flush=True)
