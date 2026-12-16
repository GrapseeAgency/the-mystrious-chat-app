"""The same young wood before and after, plus original view proof through maturity."""
import bpy,sys,json,time,struct,zlib
from pathlib import Path
from mathutils import Vector
mode,folder,*ends=sys.argv[sys.argv.index('--')+1:]
P=Path(folder);P.mkdir(exist_ok=True,parents=True)
D=bpy.data;W=bpy.context.window
S=D.scenes['Maple | Between the Lobes'];O=D.scenes['Maple | Where the Wing Fell · origin'];T=D.scenes['Maple | One continuous life']
assert [q.frame_end for q in (O,S,T)]==[168,3120,3287]
if mode not in ('control','old-trial'):assert S.get('finding_the_crown_parent_sha256')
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
    d=D.cameras.new('Native cohort comparison only | '+c);d.type='PERSP';d.lens=81.;d.clip_start=.00015;d.clip_end=65.
    x=D.objects.new(d.name,d);S.collection.objects.link(x)
    aim=Vector(centre);x.location=aim+Vector(facing).normalized()*(span*81/36)
    x.rotation_euler=(aim-x.location).to_track_quat('-Z','Y').to_euler()
    d.dof.use_dof=False;d.dof.focus_distance=(aim-x.location).length
    return x
V=json.loads((Path(__file__).parent/'view-plan.json').read_text())
TAGS=V['shots']
CZ={k['tag']:(k['centre'],k['direction'],k['span'])for k in TAGS}
def frame(k,d,title):return k['tag'],k['first_frame']+d,title
before=[frame(k,i,'Same old shoot and own leaf seat')for k in TAGS for i in (3,5)]
G={
 'trial':before,
 'old-trial':before,
 'control':before,
 'close':[frame(k,i,title)for k in TAGS for i,title in ((0,'A small start on the actual parent'),(3,'The same branch begins to extend'),
                      (5,'The original leaves follow'),(k['duration'],'This wood rejoins the established track'))],
 'motion':[frame(k,i,'An original young shoot extending from its own branch')for k in TAGS
           for i in range(k['duration']+1)],
 'ages':[('F',123,'First winter pause'),('F',220,'After the next flush'),('F',365,'The same young tree through its seasons'),
        ('F',760,'Juvenile branch shape'),('F',1801,'Maturing framework'),('F',2972,'Mature autumn'),('F',3004,'Bare winter form'),('F',3098,'Mature green return')],
 'phone':[('PL',45,'First cohort in the dedicated phone optics'),('PL',180,'The following flush in the same portrait'),
         ('PL',365,'A larger young form'),('PL',760,'Young crown in the same glass'),('PL',1801,'Maturing silhouette'),('PL',2972,'Mature autumn'),
         ('PL',3004,'Bare winter'),('PL',3098,'Green crown')],
 'sequence':[('VSE',168,'The original first inherited pose'),
          ('VSE',167+TAGS[0]['first_frame']+3,'First cohort appears on the original living strips'),
          ('VSE',167+TAGS[1]['first_frame']+5,'The same inherited tree in the next flush'),
          ('VSE',3139,'Autumn in the same native live reading')]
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
    print('CROWN RENDER START',mode,j,c,f,flush=True)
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
    print('CROWN FRAME',mode,j,c,f,d['elapsed'],flush=True)
