"""Cycles camera F. Read the saved scene, render native poses, exit without saving.
Usage: blender -b ... FILE -P source/render.py -- [photos|film|contact] OUTPUT [first_index [last_index_exclusive]]
"""
from pathlib import Path
import bpy,sys,time,json,math
mode,folder,*limits=sys.argv[sys.argv.index('--')+1:]
folder=Path(folder).resolve();folder.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
assert s.camera.name.startswith('F ·') and s.frame_end==2772
s.render.resolution_percentage=100;s.render.use_persistent_data=True
s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.use_animated_seed=False
s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=0
s.cycles.pixel_filter_type='BLACKMAN_HARRIS';s.cycles.filter_width=1.20
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
def snap(t,name,w,h,ns):
    path=folder/(name+'.png')
    if path.exists()and path.stat().st_size>8192:return
    start=time.perf_counter()
    k=math.floor(t);s.frame_set(k,subframe=t-k)
    s.render.resolution_x=w;s.render.resolution_y=h;s.cycles.samples=ns
    s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
    print('FRAME',name,t,round(time.perf_counter()-start,2),flush=True)
# Release minute scar marks for the wide views. The original 3,678 individual
# blades are only visible in the first inherited season. Keep them if needed.
names=['Permanent leaf scars']
if mode!='contact':names+=['Editable leaf organs']
bpy.data.batch_remove(ids=[o for name in names for o in bpy.data.collections[name].objects])
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
if mode=='photos':
    for f in [760,1,82,365,1260,2190,2596,2645]:
        snap(f,'Maple-%04d'%f,960,720,9 if f==760 else 5 if f in (1,82,2596)else 3)
elif mode=='contact':
    snap(1801,'Maple-1801',960,720,3)
elif mode=='film':
    def span(a,b,n):return [round(a+(b-a)*j/(n-1),4) for j in range(n)]
    # A sustained first flush, then summer match cuts through the years,
    # slowing once more for colour, fall, winter and returning spring.
    seq=span(1,42,28)
    for a,b in [(166,212),(342,390),(525,570),(703,758),(899,940),(1075,1120),(1250,1302),(1434,1483),(1618,1657),(1988,2031),(2174,2210),(2360,2396)]:
        seq.extend(span(a,b,4))
    seq+=span(2548,2587,12)+span(2589,2620,19)+span(2623,2675,19)
    assert len(seq)==126 and all(x<y for x,y in zip(seq,seq[1:]))
    (folder/'timeline.json').write_text(json.dumps(seq))
    first=int(limits[0])if limits else 0;end=int(limits[1])if len(limits)>1 else len(seq)
    for i,t in enumerate(seq):
        if first<=i<end:snap(t,'maple-%03d'%i,512,384,2)
else:raise RuntimeError(mode)
