"""Native image ledger for the same maple from a wing to a mature portrait."""
import bpy,sys,time,json,struct,zlib
from pathlib import Path
mode,folder,*limits=sys.argv[sys.argv.index('--')+1:]
dst=Path(folder);dst.mkdir(parents=True,exist_ok=True)
D=bpy.data;w=bpy.context.window;S=bpy.context.scene
O=next(s for s in D.scenes if s.get('origin_parent_sha256'))
signature='2ed22554dabf4c01eb6197d76d16bd06fd7d6460009a8102aa518cd44d4e438f'
author=O.get('still_under_the_sky_parent_sha256')==signature
assert S.frame_end==3120 and O.frame_end==168
for s in (S,O):
    s.render.engine='CYCLES';s.render.use_persistent_data=mode!='portrait'
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.use_animated_seed=False
    s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=0
    s.cycles.pixel_filter_type='BLACKMAN_HARRIS';s.cycles.filter_width=1.16
    s.render.use_stamp=False
    for k in ('use_stamp_filename','use_stamp_file','use_stamp_hostname','use_stamp_date'):
        if hasattr(s.render,k):setattr(s.render,k,False)
D.batch_remove(ids=[o for name in ('Permanent leaf scars','Editable leaf organs')for o in D.collections[name].objects])

D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
shot=lambda c,f,q:(c,f,q)
m={
 'trial':[shot('OA',1,'The wing in the real clearing'),shot('OA',65,'The rooted seed leaves'),shot('OA',112,'Early tissue in air'),shot('OA',145,'The edge of the larger clearing'),shot('OA',154,'The intact young tree after the overlap'),shot('PO',1,'The wing in portrait'),shot('PL',760,'Young crown'),shot('PL',3098,'Mature whole crown')],
 'ground':[shot('OA',1,'The wing inside the moss gap'),shot('OC',32,'Root under the seedbed'),shot('OA',66,'Opposite seed leaves'),shot('OA',91,'True leaves begin'),shot('OA',113,'A bend in the same clearing'),shot('OA',136,'The larger clearing enters the frame'),shot('OA',145,'The edge of the larger clearing'),shot('OA',153,'The grass and seedbed overlap'),shot('OA',168,'The exact established shoot')],
 'controls':[shot('OA',1,'Matched wing'),shot('OA',113,'Matched young motion'),shot('OA',145,'Matched pullback'),shot('OA',153,'Matched ground join')],
 'portrait':[shot('PO',1,'A settled wing'),shot('PO',67,'An opening seedling'),shot('PO',122,'The first branching shoot'),shot('PO',168,'End of the origin'),
             shot('PL',1,'Beginning of the unchanged tree'),shot('PL',760,'Earlier young tree'),shot('PL',1801,'Intermediate wood'),
             shot('PL',2972,'Mature autumn'),shot('PL',3004,'Mature winter'),shot('PL',3026,'Flowers returning within the crown'),shot('PL',3098,'Mature summer')],
 'motion':[shot('OA',f,'Native young wood and leaves shift together')for f in range(90,114,2)]}
assert mode in m
for q,(cam,f,description) in enumerate(m[mode]):
    if limits and not int(limits[0])<=q<int(limits[1]):continue
    if mode=='portrait' and q==9:continue  # spring flowers remain in the signed matched macro, not a tiny portrait detail
    if cam in ('PL','PO')and not author:raise AssertionError('portrait requires the new native track')
    s=O if cam in ('OA','OC','OP','PO')else S
    d=dst/('%s-%02d-%s%04d.png'%(mode,q,cam,f));j=d.with_suffix('.json')
    if d.exists()and j.exists():continue
    w.scene=s
    for v in s.view_layers:
        if cam in ('PL','PO'):v.use=v.name==('Whole maple portrait' if cam=='PL' else 'Whole origin portrait')
        elif cam=='OC':v.use=v.name=='Explanatory section'
        else:v.use=v.name not in ('Explanatory section','Whole maple portrait','Whole origin portrait')
    lens={'OA':'Where the Wing Fell | OA ·','OC':'OC ·','PL':'Still Under the Sky | PL ·','PO':'Still Under the Sky | PO ·'}.get(cam,cam+' ·')
    s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(lens))
    s.frame_set(f)
    r=s.render
    r.resolution_x,r.resolution_y,s.cycles.samples=((290,628,3)if mode=='trial' else (390,844,5))if cam in ('PL','PO')else ((420,315,3) if mode=='trial'else(480,360,3)if mode=='motion'else(840,630,6))
    print('SKY RENDER START',mode,q,cam,f,flush=True)
    r.filepath=str(d);t=time.monotonic()
    bpy.ops.render.render(write_still=True)
    data=d.read_bytes();assert data.startswith(b'\x89PNG\r\n\x1a\n')
    cursor=8;keep=[data[:8]]
    while cursor<len(data):
        a,b=struct.unpack_from('>I4s',data,cursor);P=data[cursor+8:cursor+a+8];q0=cursor+12+a
        assert struct.unpack_from('>I',data,q0-4)[0]==zlib.crc32(b+P)
        if b in (b'tEXt',b'zTXt',b'iTXt') and P.split(b'\0',1)[0] in (b'File',b'Hostname'):
            cursor=q0;continue
        keep.append(data[cursor:q0]);cursor=q0
    if sum(map(len,keep))!=len(data):d.write_bytes(b''.join(keep))
    c=s.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
    j.write_text(json.dumps(dict(author=author,frame=f,scene=s.name,label=description,camera=cam,world=[list(x)for x in c.matrix_world],
        lens=c.data.lens,ortho_scale=c.data.ortho_scale,focus=c.data.dof.focus_distance,resolution=[r.resolution_x,r.resolution_y],
        samples=s.cycles.samples,exposure=s.view_settings.exposure,section=(cam=='OC')),indent=2))
    print('SKY FRAME',mode,q,cam,f,round(time.monotonic()-t,2),flush=True)
