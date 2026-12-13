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
elif mode=='preview':
    for f,lens in [(2546,'R'),(2546,'S'),(2546,'T'),(2546,'U'),(2605,'D'),(2561,'O'),(2619,'Q'),(2624,'Q')]:
        snap(f,'%s%04d'%(lens,f),464,348,2,lens)
elif mode=='photos':
    for f in [1,760,1260,2596,2645,2670]:snap(f,'Maple-%04d'%f,960,720,6 if f in (1,760,2596) else 4)
    for f,lens in [(2605,'D'),(2561,'O'),(2619,'Q'),(2624,'Q')]:
        w,h=(800,1000) if lens=='D' else (944,708)
        snap(f,'Study-%s-%04d'%(lens,f),w,h,7 if lens=='D' else 8,lens)
    for f in (1260,1801,2190,2546):snap(f,'Collar-%04d'%f,932,699,6,'R')
elif mode=='film':
    def segment(a,b,n,cam='F'):return [(round(a+(b-a)*k/(n-1),4),cam)for k in range(n)]
    seq=segment(1,42,5)
    for f in (530,710,1090):seq+=segment(f,f+31,3)
    for f in (1240,1600,1790,1985,2170,2360):seq+=segment(f,f+42,3,'R')
    seq+=segment(2480,2496,5,'O')+segment(2500,2561,7,'O')+segment(2565,2601,6,'O')
    seq+=segment(2602,2618,18,'Q')+segment(2618.55,2624.5,14,'Q')+segment(2625,2645,8)+segment(2648,2685,6)
    # Use the preceding edition’s exact subframe for the matched landing.
    seq[69]=(2619.0261,'Q')
    assert len(seq)==96 and all(x[0]<y[0]for x,y in zip(seq,seq[1:]))
    (folder/'timeline.json').write_text(json.dumps(seq))
    first=int(limits[0])if limits else 0;end=int(limits[1])if len(limits)>1 else len(seq)
    for i,(t,cam) in enumerate(seq):
        if first<=i<end:snap(t,'maple-%03d'%i,512,384,3 if cam!='F' else 2,cam)
else:raise RuntimeError(mode)
