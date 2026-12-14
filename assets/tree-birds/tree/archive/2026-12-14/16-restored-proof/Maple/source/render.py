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
    here=Path(__file__).resolve().parent
    sys.dont_write_bytecode=True;sys.path.insert(0,str(here))
    from close_focus import bud_lens,floret,existing_arm
    assert Path(D.filepath).resolve()!=Path(limits[0]).resolve()
    with D.libraries.load(str(Path(limits[0]).resolve()),link=False)as(lib,add):
        add.texts=['First green | lens record','First green | branch optics']
    cfg=json.loads(add.texts[0].as_string())
    folder0=D.collections.new('Matching controls');s.collection.children.link(folder0)
    ad=bud_lens(s,folder0,cfg['idx'],cfg['front'])
    ag=floret(s,folder0)
    cfg2=json.loads(add.texts[1].as_string());ae=existing_arm(folder0,cfg2)
    st=float(ad['break'])
    for f,lens in [(round(st),'AD'),(round(st)+9,'AD'),(2486,'AG'),(2546,'V'),(round(cfg2['start']+1.14*cfg2['duration']),'AE')]:
        snap(f,'Windrows-%s-%04d'%(lens,f),936,702,8,lens)
elif mode=='optics':
    line=json.loads(D.texts['First green | new wood ledger'].as_string())['points'][s['fg_line']]
    for u in (0.,.58,1.14):
        f=round(line['start']+u*line['duration'])
        snap(f,'Sky%04d'%f,476,357,4,'AE')
elif mode=='preview':
    c=next(o for o in s.objects if o.name.startswith('AD ·'))
    st=round(c['break'])
    book=json.loads(D.texts['First green | new wood ledger'].as_string())['points'][s['fg_line']]
    u=round(book['start']+.58*book['duration'])
    for f,lens in [(st,'AD'),(st+9,'AD'),(st+25,'AD'),(2486,'AG'),(u,'AE'),(2726,'AE'),(2726,'AF'),(2546,'V')]:
        snap(f,'%s%04d'%(lens,f),340,255,3,lens)
elif mode=='photos':
    c=next(o for o in s.objects if o.name.startswith('AD ·'));st=round(c['break'])
    line=json.loads(D.texts['First green | new wood ledger'].as_string())['points'][s['fg_line']]
    t=line['start'];dt=line['duration']
    for f in (1,760,1260,1801,2486,2546,2596,2645,2670,2727):
        snap(f,'Maple-%04d'%f,960,720,6 if f in (1,760,2596) else 4)
    for lens,times in [
            ('V',[1260,1801,2190,2546]),('AI',[2546]),
            ('AG',[2479,2483,2486,2492,2495]),
            ('O',[2486,2502,2522,2561]),
            ('AD',[st-5,st,st+5,st+9,st+14,st+24]),
            ('AE',[round(t+u*dt)for u in (0.,.29,.48,.67,.86,1.14)]),
            ('AF',[2726]),('AH',[2512,2561,2596,2606,2645,2693])]:
        for f in times:snap(f,'Study-%s-%04d'%(lens,f),936,702,8,lens)
elif mode=='film':
    def section(a,b,n,cam='F'):
        return [(round(a+(b-a)*k/(n-1),4),cam)for k in range(n)]
    c=next(o for o in s.objects if o.name.startswith('AD ·'))
    st=round(c['break'])
    line=json.loads(D.texts['First green | new wood ledger'].as_string())['points'][s['fg_line']]
    a=line['start'];b=line['duration']
    seq=section(1,32,5)
    for f in (150,365,545):seq+=section(f,f+19,2)
    seq+=section(707,767,10)+[(905,'F'),(1081,'F'),(1260,'F')]
    seq+=section(1272,2280,11,'V')
    seq+=section(2467,2477,4)+section(2478,2495,16,'AG')
    seq+=section(2496,2554,12,'O')+section(2556,2601,9)
    seq+=section(2602,2619,13,'Q')+section(2622,2645,7,'Y')
    seq+=section(2647,st-5,4)
    seq+=section(st-4,st+18,19,'AD')
    seq+=section(max(st+19,a+.28*b),a+1.19*b,15,'AE')+section(2736,2772,6)
    assert len(seq)==140 and all(x[0]<y[0]for x,y in zip(seq,seq[1:])),seq
    (folder/'timeline.json').write_text(json.dumps(seq))
    first=int(limits[0])if limits else 0;end=int(limits[1])if len(limits)>1 else len(seq)
    for i,(t,cam) in enumerate(seq):
        if first<=i<end:snap(t,'maple-%03d'%i,512,384,6 if cam=='AE' else 4 if cam in ('AD','AG') else 3 if cam!='F' else 2,cam)
else:raise RuntimeError(mode)

