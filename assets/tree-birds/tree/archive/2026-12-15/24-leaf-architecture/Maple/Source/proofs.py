"""Render native views; only the loaded working copy is thinned."""
import bpy,sys,time,math,json,struct,zlib
from pathlib import Path
form,folder,*rr=sys.argv[sys.argv.index('--')+1:]
out=Path(folder).resolve();out.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene;D=bpy.data
assert s.frame_end==3120
if form not in ('before','trial'):assert s['bl_templates']==38
s.render.resolution_percentage=100;s.render.use_persistent_data=True
s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.use_animated_seed=False
s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=0
s.cycles.pixel_filter_type='BLACKMAN_HARRIS';s.cycles.filter_width=1.16
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA'if form=='profile'else'RGB'
for label in ('use_stamp_filename','use_stamp_file','use_stamp_hostname','use_stamp_date'):
    if hasattr(s.render,label):setattr(s.render,label,False)
if form=='profile':
    s.render.film_transparent=True
    for c in D.collections:
        if c.name.startswith(('14 |','12 |','19 |')):c.hide_render=True
    for o in s.objects:
        if o.type=='MESH' and o.name in ('Unbroken soil, distant woodland blur','Native distant shaded garden','Nursery loam'):o.hide_render=True
    for o in D.collections['04 | Support rig and loam'].objects:
        if o.type=='MESH':o.hide_render=True
D.batch_remove(ids=[o for n in ('Permanent leaf scars','Editable leaf organs')for o in D.collections[n].objects])
D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
w,h,sp=882,662,5
frames=[('F',1,'The first shoot'),('BE',1,'An actual seedling petiole'),('F',760,'An open young crown'),('F',1801,'Older wood, same permanent forks'),
        ('BA',2970,'The autumn leaf base'),('F',2972,'Early autumn'),('F',3004,'The bare tree'),('AG',3026,'The returning flower'),
        ('BB',3029,'The most recent young leaves'),('BF',3039,'The mature branch with its new pair'),('BC',3044,'The wider leaves'),
        ('O',3064,'Paired wings'),('F',3098,'The full green crown'),('F',3120,'The next autumn')]
if form in ('before','after'):
    w,h,sp=600,450,5
    frames=[('BA',2970,'Autumn stalk'),('BB',3029,'The newly unfolded stalk'),('BC',3044,'Leaning in the light')]
if form=='profile':
    w,h,sp=390,844,4
    frames=[('B',1,'First shoot'),('B',760,'Young tree'),('B',3004,'Mature winter'),('B',3098,'Mature summer')]
if form=='tall':
    w,h,sp=390,844,4
    frames=[('BD',760,'Young crown, no layout'),('BD',3004,'Full winter form, no layout'),('BD',3098,'Whole green tree, no layout')]
if form=='motion':
    w,h,sp=480,360,3
    frames=[('F',t,'The inherited crown')for t in (2946,2956,2971,2986,3004)]
    frames.extend([('BA',t,'The same bud')for t in (3013,3016,3019,3022)])
    frames.extend([('BB',t,'The fork and new leaves')for t in (3023.5,3026,3028.5,3031,3034)])
    frames=frames[:12]
if form=='trial':
    w,h,sp=452,340,2
    frames=[(q[:-4],int(q[-4:]),q)for q in rr];rr=[]
ix=range(int(rr[0]),int(rr[1]))if rr else range(len(frames))
def scan(p):
    b=p.read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n'
    at=8;kept=[b[:8]];removed=0
    while at<len(b):
        x,k=struct.unpack_from('>I4s',b,at)
        t=b[at+8:at+8+x]
        assert zlib.crc32(k+t)==struct.unpack_from('>I',b,at+8+x)[0]
        if k in (b'tEXt',b'iTXt',b'zTXt'):
            label=t.split(b'\0',1)[0]
            if label in (b'File',b'Hostname'):
                removed+=1;at+=12+x;continue
            assert not any(y in t for y in (b'/workspace/',b'/home/agent/',b'/tmp/',b'/Users/',b'\\Users\\')),(p.name,label)
        kept.append(b[at:at+x+12]);at+=12+x
    if removed:
        p.write_bytes(b''.join(kept))
for i,(cam,t,title) in enumerate(frames):
    if i not in ix:continue
    tag='%s-%02d-%s%s'%(form,i,cam,str(t).replace('.','p'))
    p=out/(tag+'.png');receipt=out/(tag+'.json')
    if p.exists() and receipt.exists():continue
    s.camera=next(o for o in s.objects if o.name.startswith(cam+' ·'))
    if cam=='BD':s.camera.data.shift_y=.44
    f=math.floor(t);s.frame_set(f,subframe=t-f)
    iw,ih=(312,676)if form=='trial' and cam=='BD'else(w,h)
    s.render.resolution_x=iw;s.render.resolution_y=ih;s.cycles.samples=sp
    s.render.filepath=str(p);start=time.monotonic()
    bpy.ops.render.render(write_still=True);scan(p)
    o=s.camera.evaluated_get(bpy.context.evaluated_depsgraph_get());c=o.data
    receipt.write_text(json.dumps(dict(scene=s.name,frame=t,camera=cam,title=title,world=[list(row)for row in o.matrix_world],
           focus=c.dof.focus_distance,aperture=c.dof.aperture_fstop,type=c.type,lens=c.lens,fit=c.sensor_fit,scale=c.ortho_scale,shift_x=c.shift_x,shift_y=c.shift_y,w=iw,h=ih,samples=sp,
           exposure=s.view_settings.exposure,white_balance_temperature=getattr(s.view_settings,"white_balance_temperature",None)),ensure_ascii=False,indent=2))
    print('LEAF FRAME',form,i,cam,t,round(time.monotonic()-start,2),flush=True)
