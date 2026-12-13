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
def peek():
    g=bpy.context.evaluated_depsgraph_get()
    for f in [2486,2561]:
        s.frame_set(f)
        for i in [0,3,7,11]:
            p=D.objects['Fruit site %02d'%i]
            active=D.objects['Coral peduncle %02d'%i]
            camera=D.objects['Stigma seat %02d/00'%i]
            print('SITE',f,i,tuple(round(q,4)for q in p.evaluated_get(g).matrix_world.translation),tuple(round(q,4)for q in camera.evaluated_get(g).matrix_world.translation),flush=True)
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
    peek()
    a,b=s['follow_launch'],s['follow_landing']
    for f,lens in [(2561,'L'),(2561,'M'),(2561,'N'),(2561,'O'),(2561,'P'),(2486,'L'),(2486,'N'),(2486,'O'),(a,'Q'),((a+b)//2,'Q'),(b,'Q')]:
        snap(f,'%s%04d'%(lens,f),484,364,2,lens)
elif mode=='photos':
    for f in [1,760,1260,2596,2645,2670]:snap(f,'Maple-%04d'%f,960,720,6 if f in (1,760,2596) else 4)
    for f,lens,w,h in [(2592,'C',1056,706),(2605,'D',800,1000)]:snap(f,'Study-%s-%04d'%(lens,f),w,h,7,lens)
    for f in (2478,2486,2500,2561,2615,2666):snap(f,'Study-M-%04d'%f,944,708,10 if f in (2486,2561) else 6,'O')
elif mode=='film':
    def segment(a,b,n,cam='F'):return [(round(a+(b-a)*k/(n-1),4),cam)for k in range(n)]
    seq=segment(1,38,5)
    for f in [172,363,710,910,1250,1620,2180]:seq.extend(segment(f,f+25,3))
    a,b=s['follow_launch'],s['follow_landing']
    seq+=segment(2474,2494,11,'O')+segment(2496,2546,9,'O')+segment(2550,a-1,6,'O')
    seq+=segment(a,b+.8,24,'Q')+segment(b+1.1,2628,10)+segment(2629,2647,5)+segment(2649,2684,5)
    assert len(seq)==96 and all(x[0]<y[0]for x,y in zip(seq,seq[1:]))
    (folder/'timeline.json').write_text(json.dumps(seq))
    first=int(limits[0])if limits else 0;end=int(limits[1])if len(limits)>1 else len(seq)
    for i,(t,cam) in enumerate(seq):
        if first<=i<end:snap(t,'maple-%03d'%i,512,384,3 if cam!='F' else 2,cam)
else:raise RuntimeError(mode)

