"""Render four native 390 × 844 views on the old B camera. Do not save this working copy.
blender -b -t 2 --disable-autoexec Maple-Paired-Buds.blend --python-exit-code 2 -P source/portrait.py -- proof
"""
from pathlib import Path
import bpy,sys,time
folder=Path(sys.argv[sys.argv.index('--')+1]).resolve();folder.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
assert s.frame_end==2772
s.render.resolution_x=390;s.render.resolution_y=844;s.render.resolution_percentage=100
s.render.use_persistent_data=True
s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.use_animated_seed=False
s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=0
s.cycles.pixel_filter_type='BLACKMAN_HARRIS';s.cycles.filter_width=1.16;s.cycles.samples=3
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.film_transparent=True
s.camera=next(o for o in s.objects if o.name.startswith('B · Profile 390'))
C=bpy.data.collections
for c in C:
    if c.name.startswith(('14 |','12 |','19 |')):c.hide_render=True
for o in s.objects:
    if o.type=='MESH' and o.name in ('Unbroken soil, distant woodland blur','Native distant shaded garden','Nursery loam'):o.hide_render=True
for o in C['04 | Support rig and loam'].objects:
    if o.type=='MESH':o.hide_render=True
bpy.data.batch_remove(ids=[o for name in ('Permanent leaf scars','Editable leaf organs')for o in C[name].objects])
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
for t in (760,1260,2596,2670):
    path=folder/('Registered-%04d.png'%t)
    if path.exists() and path.stat().st_size>800:continue
    start=time.perf_counter();s.cycles.samples=7 if t==760 else 4;s.frame_set(t);s.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    print('FRAME',path.name,t,round(time.perf_counter()-start,2),flush=True)







