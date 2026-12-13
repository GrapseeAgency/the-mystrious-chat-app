"""Render direct Blender Cycles views. Only the loaded copy is slimmed, never the master."""
import bpy,sys,time,json,math
from pathlib import Path
mode,folder,*limits=sys.argv[sys.argv.index('--')+1:]
folder=Path(folder).resolve();folder.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene;D=bpy.data
assert s.camera.name.startswith('F ·') and s.frame_end==2772 and s['tip_scales']>0
s.render.resolution_percentage=100;s.render.use_persistent_data=True
s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.use_animated_seed=False
s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=0
s.cycles.pixel_filter_type='BLACKMAN_HARRIS';s.cycles.filter_width=1.16
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
unload=['Permanent leaf scars','Editable leaf organs']
D.batch_remove(ids=[o for name in unload for o in D.collections[name].objects])
D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
def snap(t,name,w,h,ns,lens='F'):
    path=folder/(name+'.png')
    if path.exists() and path.stat().st_size>8096:return
    s.camera=next(o for o in s.objects if o.name.startswith(lens+' ·'))
    k=math.floor(t);start=time.perf_counter();s.frame_set(k,subframe=t-k)
    s.render.resolution_x=w;s.render.resolution_y=h;s.cycles.samples=ns
    s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
    print('FRAME',name,t,round(time.perf_counter()-start,2),flush=True)
if mode=='preview':
    for f,lens in [(1,'G'),(1,'F'),(760,'F'),(2596,'F'),(2645,'F'),(2586,'C'),(2605,'D'),(1260,'F'),(2682,'F')]:
        snap(f,'%s%04d'%(lens,f),584,438,3,lens)
elif mode=='photos':
    for f in [1,760,1260,2552,2596,2612,2645,2670]:
        snap(f,'Maple-%04d'%f,960,720,6 if f in (1,760,2596) else 4)
    for f,lens,w,h in [(1,'G',1040,780),(2592,'C',1056,706),(2605,'D',800,1000)]:
        snap(f,'Study-%s-%04d'%(lens,f),w,h,7,lens)
elif mode=='film':
    def segment(a,b,n):return [round(a+(b-a)*k/(n-1),4)for k in range(n)]
    # First leaves in their own time; reach through successive growing
    # seasons; then crest of colour, wind, shedding and the next spring.
    seq=segment(1,33,16)
    for f in [172,365,548,744,907,1090,1260,1460,1620,1973,2174,2363]:
        seq.extend(segment(f,f+22,3))
    seq+=segment(2548,2585,10)+segment(2587,2620,23)+segment(2623,2673,15)
    assert len(seq)==100 and all(x<y for x,y in zip(seq,seq[1:]))
    (folder/'timeline.json').write_text(json.dumps(seq))
    first=int(limits[0])if limits else 0;end=int(limits[1])if len(limits)>1 else len(seq)
    for i,t in enumerate(seq):
        if first<=i<end:snap(t,'maple-%03d'%i,512,384,2)
else:raise RuntimeError(mode)

