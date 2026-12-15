"""Render direct Blender Cycles views. Only the loaded copy is slimmed, never the master."""
import bpy,sys,time,json,math
from pathlib import Path
mode,folder,*limits=sys.argv[sys.argv.index('--')+1:]
folder=Path(folder).resolve();folder.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene;D=bpy.data
assert s.camera.name.startswith('F ·') and s.frame_end==2940 and s['tip_scales']>0 and s['summer_shoots']>0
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
if mode=='trial':
    for key in limits or ['AU2824','AX2836','AV2844','AY2855','AW2868','AZ2940','AG2846','O2899','F2782','F2824','F2940']:
        cam,t=key[:-4],int(key[-4:])
        snap(t,key,424,318,2,cam)
elif mode=='photos':
    for f in (1,760,1260,1801,2772,2781,2797,2824,2897,2940):
        snap(f,'Maple-%04d'%f,960,720,(6 if f in (1,760) else 4))
    for lens,times in [
            ('AO',[2772]),('AU',[2824]),('AX',[2836]),
            ('AV',[2843]),('AW',[2853,2864]),('AG',[2846]),('O',[2897])]:
        for f in times:snap(f,'Study-%s-%04d'%(lens,f),936,702,8 if lens=='AO' and f==2772 else 6,lens)
elif mode=='film':
    # Nine full-size stills from the same file are interleaved at encoding.
    seq=[(t,'F')for t in (2775,2786,2792,2804,2813)]
    seq+=[(t,'AX')for t in (2826,2828,2830,2832,2834,2837)]
    seq+=[(t,'AV')for t in (2838,2839.5,2841,2842,2844.5)]
    seq+=[(t,'AW')for t in (2846,2849,2856,2860,2868)]
    seq+=[(t,'F')for t in (2876,2914,2932)]
    assert len(seq)==24
    assert all(x[0]<y[0]for x,y in zip(seq,seq[1:])),seq
    (folder/'timeline.json').write_text(json.dumps(seq))
    first=int(limits[0])if limits else 0;end=int(limits[1])if len(limits)>1 else len(seq)
    for i,(t,cam) in enumerate(seq):
        if first<=i<end:
            samples=4 if cam!='F' else 3
            snap(t,'maple-%03d'%i,512,384,samples,cam)
else:raise RuntimeError(mode)
