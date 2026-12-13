"""Cycles proofs. For the profile plates the saved tree is rendered with alpha."""
from pathlib import Path
from mathutils import Vector as V, Quaternion as Q
import bpy,sys,time,json,math
s=bpy.context.scene
mode,folder,*opts=sys.argv[sys.argv.index('--')+1:];folder=Path(folder).resolve();folder.mkdir(parents=True,exist_ok=True)
s.render.use_persistent_data=True;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
s.cycles.use_animated_seed=False;s.render.resolution_percentage=100
s.cycles.pixel_filter_type='BLACKMAN_HARRIS';s.cycles.filter_width=1.16
s.render.image_settings.file_format='PNG'
def dim(prefix,w,h):
    s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(prefix))
    s.render.resolution_x=w;s.render.resolution_y=h
def shoot(f,name,count):
    path=folder/(name+'.png')
    if path.exists() and path.stat().st_size>8000:return
    start=time.perf_counter();k=math.floor(f);s.frame_set(k,subframe=f-k)
    s.render.filepath=str(path);s.cycles.samples=count;bpy.ops.render.render(write_still=True)
    print('FRAME',name,f,round(time.perf_counter()-start,2),flush=True)
def quick():
    for name in ('Permanent leaf scars','Editable leaf organs'):
        C=bpy.data.collections[name];C.hide_render=True;C.hide_viewport=True
    # No file is saved from this read-only render job. Release the two
    # already-hidden object sets from memory on smaller render hosts.
    bpy.data.batch_remove(ids=[o for name in ('Permanent leaf scars','Editable leaf organs') for o in bpy.data.collections[name].objects])
    bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
    s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=0
def profile():
    bpy.data.collections['12 | Garden · the moss under the collar'].hide_render=True
    s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA'
    for o in s.objects:
        if o.type=='MESH' and o.name in ('Unbroken soil, distant woodland blur','Native distant shaded garden','Nursery loam'):o.hide_render=True
    C=bpy.data.collections['04 | Support rig and loam']
    for o in C.objects:
        if o.type=='MESH':o.hide_render=True
if mode=='quick':
    quick();dim('A ·',640,486);shoot(796,'wide',3)
    profile();dim('B · Profile 390',390,844);shoot(796,'right',3)
    dim('C ·',630,420);shoot(796,'leaf',3)
elif mode=='motion':
    quick();dim('A ·',480,364)
    seq=[round(670+2.75*i,4) for i in range(36)]+[769+i*1.25 for i in range(56)]+[839+1.67*i for i in range(34)]
    (folder/'timeline.json').write_text(json.dumps(seq))
    first=int(opts[0]) if opts else 0;end=int(opts[1]) if len(opts)>1 else len(seq)
    for i,t in enumerate(seq):
        if first<=i<end:shoot(t,'maple-%03d'%i,2)
elif mode=='proof':
    dim('A ·',1520,1152);shoot(796,'Maple-Garden',7)
    dim('A ·',960,728)
    for t in [1,390,752,845,869]:shoot(t,'Maple-%03d'%t,4)
    dim('C ·',1280,856);shoot(796,'Maple-Detail',5)
    dim('D ·',940,1175);shoot(752,'Maple-Fork',5)
elif mode=='profile':
    quick();profile()
    # An exact 752 × 1482 crop inside the supplied profile reference. Keep
    # all proportions by shifting the camera centre, not the specimen.
    from math import radians,cos,sin
    w,h=752,1482;dim('B · Profile 390',w,h)
    old=s.camera;c=old.copy();c.data=old.data.copy();s.collection.objects.link(c)
    u=c.rotation_quaternion@V((1,0,0));v=c.rotation_quaternion@V((0,1,0))
    delta=w/h-390/844
    c.location-= (.366*u+.164*v)*delta*c.data.ortho_scale
    s.camera=c;shoot(796,'Tree-Reference',5)
    for w,h in [(390,844),(360,640),(430,932)]:
        dim('B · Profile %d'%w,2*w,2*h);shoot(796,'Tree-%dx%d'%(w,h),3)
    dim('B · Profile 390',780,1688);shoot(752,'Tree-Summer',3)
