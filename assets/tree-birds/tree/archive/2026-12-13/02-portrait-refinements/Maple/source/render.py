"""Native Cycles proof frames. No interpolation, texture stand-ins or compositing."""
import bpy,json,sys,time,math
from pathlib import Path
arg=sys.argv[sys.argv.index('--')+1:]
mode=arg[0];folder=Path(arg[1]).resolve();folder.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
s.render.use_persistent_data=True
s.cycles.use_denoising=True
s.cycles.denoiser='OPENIMAGEDENOISE'
s.cycles.use_animated_seed=False
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.color_depth='8'
def setcam(w,h):
    s.camera=bpy.data.objects['Profile %d × %d'%(w,h)]
    s.render.resolution_x=w;s.render.resolution_y=h
def shoot(f,name,count):
    path=folder/(name+'.png')
    if path.exists() and path.stat().st_size>10000:return
    start=time.perf_counter()
    t=math.floor(f)
    s.frame_set(t,subframe=f-t);s.cycles.samples=count
    s.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    print('FRAME',name,round(f,3),round(time.perf_counter()-start,3),flush=True)
if mode=='proof':
    for w,h in [(390,844),(360,640),(430,932)]:
        setcam(w,h);shoot(803,'Maple-%dx%d'%(w,h),8)
    setcam(390,844)
    for f in [1,390,752,837,869]:shoot(f,'Maple-%03d'%f,6)
elif mode=='motion':
    # Native two-sample Cycles; skip sub-pixel, buried historic scar geometry
    # in this compact clip only. No changes to visible wood, blades or animation.
    for name in ('Permanent leaf scars','Editable leaf organs'):
        C=bpy.data.collections[name];C.hide_render=True;C.hide_viewport=True
    setcam(390,844);s.render.resolution_x=270;s.render.resolution_y=584
    s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=0
    first=int(arg[2]) if len(arg)>2 else 0
    last=int(arg[3]) if len(arg)>3 else 9999
    # A single chronological time compression without cross-fades or hold frames.
    # Summer canopy, autumn/release, bare wood, next bud break and renewal.
    sequence=[670+i*2.5 for i in range(28)]+[740+2*i for i in range(18)]+[776+i for i in range(64)]+[840+1.7*i for i in range(33)]
    (folder/'timeline.json').write_text(json.dumps(sequence))
    for i,f in enumerate(sequence):
        if first<=i<last:shoot(f,'frame-%04d'%i,2)
