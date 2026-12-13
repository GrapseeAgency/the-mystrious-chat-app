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
def quick(light=True):
    for name in ('Permanent leaf scars','Editable leaf organs'):
        C=bpy.data.collections[name];C.hide_render=True;C.hide_viewport=True
    # No file is saved from this read-only render job. Release the two
    # already-hidden object sets from memory on smaller render hosts.
    bpy.data.batch_remove(ids=[o for name in ('Permanent leaf scars','Editable leaf organs') for o in bpy.data.collections[name].objects])
    bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
    if not light:return
    s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=0
def profile():
    next(c for c in bpy.data.collections if c.name.startswith('14 |')).hide_render=True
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
    dim('E ·',560,420);shoot(792,'keys',3)
elif mode=='motion':
    quick();dim('A ·',548,416)
    # Piecewise-cubic monotone remap of authored Blender time, slowing
    # briefly into the fall. No image interpolation or still holds.
    cues=[(0,669.5,1.01),(21,703.,2.4),(47,767.,1.57),(71,796.,.82),(98,820.,1.06),(116,845.,1.43),(143,887.,1.11)]
    seq=[]
    for (a,t,m),(b,v,n) in zip(cues,cues[1:]):
        for j in range(a,b):
            f=(j-a)/(b-a)
            seq.append(round((2*f-3)*f*f*(t-v)+t+(b-a)*f*(1-f)*(m*(1-f)-n*f),5))
    seq.append(cues[-1][1])
    assert len(seq)==144 and all(a<b for a,b in zip(seq,seq[1:]))
    (folder/'timeline.json').write_text(json.dumps(seq))
    first=int(opts[0]) if opts else 0;end=int(opts[1]) if len(opts)>1 else len(seq)
    for i,t in enumerate(seq):
        if first<=i<end:shoot(t,'maple-%03d'%i,2)
elif mode=='young':
    # Keep all 3,678 first leaves. Unload the minute permanent scar marks,
    # which are under secondary wood or beyond this proof's pixel resolution.
    c=bpy.data.collections['Permanent leaf scars']
    c.hide_render=True;c.hide_viewport=True
    bpy.data.batch_remove(ids=list(c.objects))
    bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
    dim('A ·',960,728);shoot(1,'Maple-001',4)
elif mode=='proof':
    # On constrained CPUs remove retired leaf objects and the buried scar
    # collection in memory only. Frame 1 retains all original leaves.
    quick(False)
    dim('A ·',1520,1152);shoot(796,'Maple-Garden',7)
    dim('E ·',1104,828);shoot(792,'Maple-Keys',9)
    dim('A ·',960,728)
    for t in [390,752,845,869]:shoot(t,'Maple-%03d'%t,4)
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
elif mode=='portrait_motion':
    # Keep the authored 18 fps timing in this crop; the 24 fps proof evaluates
    # fractional frames in Blender to show the lighter air on the low branches.
    quick();profile();dim('B · Profile 390',390,844)
    seq=[779.+.75*i for i in range(48)]
    (folder/'timeline.json').write_text(json.dumps(seq))
    for i,t in enumerate(seq):shoot(t,'maple-%03d'%i,2)
