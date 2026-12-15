"""Direct Cycles proofs from the final editable; output is kept in a separate folder."""
import bpy,sys,time,math,json
from pathlib import Path
form,folder,*select=sys.argv[sys.argv.index('--')+1:]
folder=Path(folder).resolve();folder.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene;D=bpy.data
s.render.resolution_percentage=100;s.render.use_persistent_data=True
s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.use_animated_seed=False
s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=0
s.cycles.pixel_filter_type='BLACKMAN_HARRIS';s.cycles.filter_width=1.16
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA' if form=='profile' else 'RGB'
assert s.frame_end in (2940,3120)
if form not in ('trial','fixed'):assert s.get('sw_revision')==2
D.batch_remove(ids=[o for n in ('Permanent leaf scars','Editable leaf organs')for o in D.collections[n].objects])
if form=='profile':
    s.render.film_transparent=True
    for c in D.collections:
        if c.name.startswith(('14 |','12 |','19 |')):c.hide_render=True
    for o in s.objects:
        if o.type=='MESH' and o.name in ('Unbroken soil, distant woodland blur','Native distant shaded garden','Nursery loam'):o.hide_render=True
    for o in D.collections['04 | Support rig and loam'].objects:
        if o.type=='MESH':o.hide_render=True
D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
still=[('F',1,'First shoot'),('F',760,'Juvenile'),('F',1801,'The permanent fork'),('F',2940,'The signed last summer'),
       ('F',2972,'Old autumn'),('F',3004,'Leafless crown'),('F',3033,'Return to leaf'),('F',3089,'Summer at full spread'),
       ('BA',2970,'An amber petiole over the bud'),('BA',3004,'The leaf scar in winter'),('BA',3019,'The scales open'),
       ('BB',3029,'Young leaves opening over the bark'),('BC',3044,'A new bough at the same site'),('BC',3083,'Hardening'),
       ('AG',3026,'Small new flowers'),('O',3064,'Red wings in the foliage'),('F',3120,'Next year in the axils')]
motion=[('F',x,'The same crown')for x in (2945,2954,2963,2972,2980,2993,3004)]
motion+=[('BA',x,'The exposed scar')for x in (3006,3010,3013,3015.5,3017.5,3020)]
motion+=[('BB',x,'The new leaves')for x in (3021,3022.7,3024.6,3026,3028.7,3031,3033.5,3035)]
motion+=[('BC',x,'The old bough and new shoots')for x in (3039,3042.5,3048,3056)]

photos=still
w,h,spp=858,644,5
if form=='motion':photos=motion;w,h,spp=480,360,3
if form=='profile':
    photos=[('B',1,'Sapling'),('B',760,'Juvenile'),('B',2972,'Autumn'),('B',3004,'Winter'),('B',3029,'Spring'),('B',3098,'Summer')]
    w,h,spp=390,844,4
if form=='trial':
    keys=select or ['BA3004','BA3019','BB3029','BC3044','AG3026','O3064','F3004','F3098']
    photos=[(k[:-4],int(k[-4:]),k)for k in keys];select=[];w,h,spp=432,324,2
if form=='fixed':
    photos=[('F',1,'First shoot'),('F',760,'Young growth'),('F',1801,'Permanent fork'),('F',2940,'Endpoint'),('AW',2864,'Tracked pair')]
    w,h,spp=512,384,4
limit=range(int(select[0]),int(select[1]))if select else range(len(photos))
for i,(cam,t,title) in enumerate(photos):
    if i not in limit:continue
    path=folder/('%s-%02d-%s%s.png'%(form,i,cam,str(t).replace('.','p')))
    man=path.with_suffix('.json')
    if path.exists() and man.exists():continue
    s.camera=next(o for o in s.objects if o.name.startswith(cam+' ·'))
    s.frame_set(math.floor(t),subframe=t-math.floor(t))
    s.render.resolution_x=w;s.render.resolution_y=h;s.cycles.samples=spp
    s.render.filepath=str(path)
    started=time.monotonic()
    bpy.ops.render.render(write_still=True)
    camera=s.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
    man.write_text(json.dumps(dict(title=title,frame=t,lens=cam,world=[tuple(r)for r in camera.matrix_world],
        span=camera.data.ortho_scale,focal=camera.data.lens,aperture=camera.data.dof.aperture_fstop,
        focus=camera.data.dof.focus_distance,resolution=[w,h],samples=spp,source_scene=s.name),indent=2))
    print('MAPLE RENDER',i,cam,t,round(time.monotonic()-started,2),flush=True)
