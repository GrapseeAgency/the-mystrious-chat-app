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
photo_count=0
def snap(t,name,w,h,ns,lens='F'):
    global photo_count
    if mode=='photos' and limits:
        photo_count+=1
        if not int(limits[0])<=photo_count-1<int(limits[1]):return
    path=folder/(name+'.png')
    if path.exists() and path.stat().st_size>8096:return
    s.camera=next(o for o in s.objects if o.name.startswith(lens+' ·'))
    k=math.floor(t);start=time.perf_counter();s.frame_set(k,subframe=t-k)
    s.render.resolution_x=w;s.render.resolution_y=h;s.cycles.samples=ns
    s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
    if mode in ('prior','photos'):
        mark=folder.parent/'checks'/('sightlines-'+mode+'.json')
        data=json.loads(mark.read_text()) if mark.exists()else {}
        cam=s.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
        data[name]=dict(frame=t,camera=lens,world=[tuple(row)for row in cam.matrix_world],width=w,height=h,
            projection=cam.data.type,focus=cam.data.dof.focus_distance,aperture=cam.data.dof.aperture_fstop,
            lens=cam.data.lens,sensor=cam.data.sensor_width,samples=ns,exposure=s.view_settings.exposure)
        mark.write_text(json.dumps(data,indent=2))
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
    # Optional reproduction only. The delivered controls are the exact signed
    # renders published with Side Veins, not a recreation of those renders.
    for lens,f in [('AG',2486),('AL',2486),('AN',2687),('AN',2705),('AN',2720),('AN',2772),('AK',2720),('AF',2726)]:
        snap(f,'Earlier-%s-%04d'%(lens,f),936,702,8,lens)
elif mode=='trial':
    for lens,t in [('AO',2772),('AT',2772),('AT',2720),('AR',2486)]:
        snap(t,lens+'%04d'%t,328,246,3,lens)
elif mode=='photos':
    for f in (1,760,1260,1801,2486,2546,2596,2645,2670,2727):
        snap(f,'Maple-%04d'%f,960,720,6 if f in (1,760,2596) else 4)
    for lens,times in [
            ('V',[1260,1801,2190,2546]),('AI',[2546]),
            ('AG',[2479,2486,2495]),('AL',[2486]),
            ('O',[2522,2561]),
            ('AD',[2657,2666,2671,2681]),
            ('AE',[2680,2698,2720]),('AK',[2720]),
            ('AN',[2687,2705,2720,2772]),('AF',[2726]),
            ('AH',[2561,2596,2606,2645,2693]),
            ('AO',[2705,2720,2740,2772]),('AP',[2720,2772]),
            ('AQ',[2486]),('AR',[2486]),('AS',[2486])]:
        for f in times:snap(f,'Study-%s-%04d'%(lens,f),936,702,8,lens)
elif mode=='film':
    def section(a,b,n,cam='F'):
        return [(round(a+(b-a)*k/(n-1),4),cam)for k in range(n)]
    seq=section(1,67,4)+[(t,'F')for t in (142,327,495,682,719,744,760,965,1081,1260)]
    seq+=section(1272,2250,10,'V')
    seq+=section(2477,2495,12,'AQ')+section(2497,2526,8,'O')
    seq+=section(2531,2583,10)+section(2584,2605,10,'AH')
    seq+=section(2607,2645,8)+section(2649,2675,10,'AD')
    seq+=section(2677,2703,10,'AE')+section(2705,2732,9,'AN')
    seq+=section(2734,2772,11,'AO')
    assert len(seq)==112 and all(x[0]<y[0]for x,y in zip(seq,seq[1:])),seq
    (folder/'timeline.json').write_text(json.dumps(seq))
    first=int(limits[0])if limits else 0;end=int(limits[1])if len(limits)>1 else len(seq)
    for i,(t,cam) in enumerate(seq):
        if first<=i<end:
            samples=5 if cam in ('AE','AK','AN','AQ','AO')else 4 if cam in ('AD','AG','AL','AH','AJ') else 3
            snap(t,'maple-%03d'%i,512,384,samples,cam)
else:raise RuntimeError(mode)


