"""Render direct Blender Cycles views. Only the loaded copy is slimmed, never the master."""
import bpy,sys,time,json,math
from pathlib import Path
mode,folder,*limits=sys.argv[sys.argv.index('--')+1:]
folder=Path(folder).resolve();folder.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene;D=bpy.data
assert s.camera.name.startswith('F ·') and s.frame_end==2772 and s['tip_scales']>0 and s['summer_shoots']>0
s.render.resolution_percentage=100;s.render.use_persistent_data=True
s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.use_animated_seed=False
s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=0
s.cycles.pixel_filter_type='BLACKMAN_HARRIS';s.cycles.filter_width=1.16
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
unload=['Permanent leaf scars','Editable leaf organs']
if mode!='fixed':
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
if mode=='fixed':
    lens=next(o for o in s.objects if o.name.startswith('A ·'))
    assert lens.data.type=='ORTHO'
    locks=[];s.render.use_persistent_data=False
    for f in [1,760,1260,1801,2190,2596]:
        s.frame_set(f)
        locks.append(dict(matrix=[list(row) for row in lens.matrix_world],span=lens.data.ortho_scale,
            shift=[lens.data.shift_x,lens.data.shift_y],width=760,height=576))
        assert locks[0]==locks[-1]
        snap(f,'Fixed-%04d'%f,760,576,4,'A')
    (folder.parent/'checks/fixed.json').write_text(json.dumps(dict(frames=[1,760,1260,1801,2190,2596],
        lock=locks[0],camera=lens.name,unchanged=True,unloaded_objects=0),indent=2))
elif mode=='prior':
    # Borrow the new observation lenses only. The loaded One Bark model
    # stays unaltered; as in the other modes the file is never re-saved.
    assert Path(D.filepath).resolve()!=Path(limits[0]).resolve()
    with D.libraries.load(str(Path(limits[0]).resolve()),link=False)as(lib,add):
        add.objects=[n for n in lib.objects if n.startswith(('Y ·','Z ·'))]
    for o in add.objects:
        assert o.type=='CAMERA'
        s.collection.objects.link(o)
    assert len(add.objects)==2
    snap(2645,'One-Bark-Y-2645',960,720,7,'Y')
    snap(2632,'One-Bark-Z-2632',936,702,8,'Z')
elif mode=='preview':
    for f,lens in [(2622,'Z'),(2630,'Y'),(2645,'AB'),(2645,'F'),(2670,'Y'),(2669,'AA')]:
        snap(f,'%s%04d'%(lens,f),480,360,3,lens)
elif mode=='photos':
    for f in [1,760,2596,2618,2645,2670]:snap(f,'Maple-%04d'%f,960,720,6 if f in (1,760,2596) else 4)
    for f in (2596,2618,2631,2645,2669,2700):
        snap(f,'Windrow-%04d'%f,960,720,7,'Y')
    for f,lens in [(2621,'Z'),(2632,'Z'),(2645,'Z'),(2669,'Z'),(2636,'AA'),(2645,'AB'),(2670,'AC')]:
        snap(f,'Study-%s-%04d'%(lens,f),936,702,8,lens)
elif mode=='film':
    def segment(a,b,n,cam='F'):return [(round(a+(b-a)*k/(n-1),4),cam)for k in range(n)]
    seq=segment(1,32,4)
    for f in [150,701,1064,1600,2149]:seq+=segment(f,f+29,2)
    seq+=segment(2546,2603,9)+segment(2604,2616,11)+segment(2617,2627,16,'Y')
    seq+=segment(2628,2634,13,'Z')+segment(2635,2644,9,'AA')+segment(2645,2657,9,'Y')+segment(2658,2693,15)
    assert len(seq)==96 and all(x[0]<y[0]for x,y in zip(seq,seq[1:]))
    (folder/'timeline.json').write_text(json.dumps(seq))
    first=int(limits[0])if limits else 0;end=int(limits[1])if len(limits)>1 else len(seq)
    for i,(t,cam) in enumerate(seq):
        if first<=i<end:snap(t,'maple-%03d'%i,512,384,3 if cam!='F' else 2,cam)
else:raise RuntimeError(mode)

