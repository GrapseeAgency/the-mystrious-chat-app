"""Matched native Cycles reviews only. No camera or render changes are saved."""
import bpy,sys,struct,zlib,json,time
from pathlib import Path
from mathutils import Vector
P=Path(sys.argv[sys.argv.index('--')+1]); P.mkdir(parents=True,exist_ok=True)
mode=sys.argv[sys.argv.index('--')+2]; codes=sys.argv[sys.argv.index('--')+3:]
D=bpy.data;W=bpy.context.window
L0='Maple | Where the Wing Fell · origin';L1='Maple | Between the Lobes'
shots={
'origin-young':(L0,'OT',116),'origin-next':(L0,'OT',132),'origin-same':(L0,'OT',154),
'phone-young':(L0,'MO',124),'phone-seam':(L0,'MO',167),'seed-first':(L0,'OA',111),'seed-later':(L0,'OA',119),'seam-old':(L0,'OA',166),
'close-a':(L1,'BB',3027),'close-b':(L1,'BB',3029),'close-c':(L1,'BF',3039),
'crown-a':(L1,'MC',3026),'crown-b':(L1,'MC',3039),
'summer':(L1,'MC',3098),'autumn':(L1,'MC',2982),'winter':(L1,'MC',3004),
'earliest':(L1,'BE',1),'young':(L1,'YG',23),'sapling-flush':(L1,'YC',191),
}
D.batch_remove(ids=[o for n in ('Permanent leaf scars','Editable leaf organs')if n in D.collections for o in D.collections[n].objects])
D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
for name in codes:
    sc,tag,f=shots[name];S=D.scenes[sc];W.scene=S
    L={'MC':'Maple portrait · first fork to crown','MO':'Maple portrait · wing to first fork'}.get(tag,'Above the soil' if sc==L0 else 'ViewLayer')
    W.view_layer=S.view_layers[L]; W.view_layer.use=True
    for g in S.view_layers:
        g.use=(g.name==L)
    if tag=='OT':
        row=json.loads(Path('work/origin-optics.json').read_text())[str(f)]
        aim=Vector(row['centre']); facing=Vector(row['direction']).normalized()
        d=D.cameras.new('Unstored origin tissue lens');d.lens=70.;d.sensor_fit='HORIZONTAL';d.clip_start=.0002;d.clip_end=30.
        c=D.objects.new(d.name,d);S.collection.objects.link(c);c.location=aim+facing*(row['span']*d.lens/36.)
        c.rotation_mode='QUATERNION';c.rotation_quaternion=(aim-c.location).to_track_quat('-Z','Y')
    elif tag=='MO':
        c=next(a for a in S.objects if a.type=='CAMERA' and a.name.startswith('Maple | In the Same Clearing · MO ·'))
    elif tag=='MC':
        c=next(a for a in S.objects if a.type=='CAMERA' and a.name.startswith('Maple | In the Same Clearing · MC ·'))
    elif tag=='YG':
        aim=Vector((-.08210885770618916,.019755187146365642,.28190473241359)); facing=Vector((-.1681622876068296,-.9581836429265662,.1654)).normalized()
        d=D.cameras.new('Unstored same first leaf lens');d.lens=79.;d.sensor_fit='HORIZONTAL';d.clip_start=.00022;d.clip_end=70.
        c=D.objects.new(d.name,d);S.collection.objects.link(c);c.location=aim+facing*(.244*d.lens/36.)
        c.rotation_mode='QUATERNION';c.rotation_quaternion=(aim-c.location).to_track_quat('-Z','Y')
    elif tag=='OA':
        c=next(a for a in S.objects if a.type=='CAMERA' and a.name.startswith('Where the Wing Fell | OA ·'))
    elif tag=='YC':
        c=next(a for a in S.objects if a.type=='CAMERA' and a.name.startswith('F ·'))
    else:
        c=next(a for a in S.objects if a.type=='CAMERA' and a.name.startswith(tag+' ·'))
    S.camera=c; whole=tag in ('MC','MO');S.frame_set(f)
    sizes=((390,844,7) if whole else (560,420,7)) if mode=='full' else ((270,584,3) if whole else (400,300,3))
    r=S.render; r.resolution_x,r.resolution_y,S.cycles.samples=sizes;r.resolution_percentage=100
    r.engine='CYCLES';r.use_persistent_data=False;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'; r.use_stamp=False
    for k in ('use_stamp_filename','use_stamp_file','use_stamp_hostname','use_stamp_date'):
        if hasattr(r,k):setattr(r,k,False)
    z=S.cycles;z.use_denoising=True;z.denoiser='OPENIMAGEDENOISE';z.use_animated_seed=False;z.max_bounces=2;z.diffuse_bounces=1;z.glossy_bounces=0
    z.pixel_filter_type='BLACKMAN_HARRIS';z.filter_width=1.12
    U=P/(name+'.png');J=U.with_suffix('.json');assert not U.exists()
    r.filepath=str(U); start=time.monotonic();print('LEAF START',name,f,tag,flush=True)
    bpy.ops.render.render(write_still=True,layer=L)
    data=U.read_bytes(); assert data.startswith(b'\x89PNG\r\n\x1a\n');at=8;parts=[data[:8]]
    while at<len(data):
        size,k=struct.unpack_from('>I4s',data,at);end=at+12+size;q=data[at+8:end-4]
        assert zlib.crc32(k+q)==struct.unpack_from('>I',data,end-4)[0]
        if k not in (b'tEXt',b'zTXt',b'iTXt')or q.split(b'\0',1)[0]not in (b'File',b'Hostname'):parts.append(data[at:end])
        at=end
    if sum(map(len,parts))!=len(data):U.write_bytes(b''.join(parts))
    cam=c.evaluated_get(bpy.context.evaluated_depsgraph_get());cd=cam.data
    J.write_text(json.dumps(dict(scene=S.name,layer=L,frame=f,camera=tag,world=[list(row)for row in cam.matrix_world],width=sizes[0],height=sizes[1],samples=sizes[2],
        focus=cd.dof.focus_distance,aperture=cd.dof.aperture_fstop,lens=cd.lens,shift_x=cd.shift_x,shift_y=cd.shift_y,scale=cd.ortho_scale,exposure=S.view_settings.exposure),indent=2))
    print('LEAF CAPTURED',name,round(time.monotonic()-start,2),flush=True)
