"""Photo, motion and live scene-strip witnesses for the native continuity."""
import bpy,sys,json,time,struct,zlib
from pathlib import Path
from mathutils import Vector
mode,folder,*ends=sys.argv[sys.argv.index('--')+1:]
P=Path(folder);P.mkdir(exist_ok=True,parents=True)
D=bpy.data;W=bpy.context.window
S=next(x for x in D.scenes if x.name=='Maple | Between the Lobes')
O=next(x for x in D.scenes if x.get('origin_parent_sha256'))
T=D.scenes.get('Maple | One continuous life')
author=bool(T and S.get('living_tip_parent_sha256'))
assert S.frame_end==3120 and O.frame_end==168
for q in (S,O,*([T]if T else [])):
    r=q.render;r.engine='CYCLES';r.use_persistent_data=mode not in ('sequence','phone')
    r.resolution_percentage=100;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.use_stamp=False
    for name in ('use_stamp_filename','use_stamp_file','use_stamp_hostname','use_stamp_date'):
        if hasattr(r,name):setattr(r,name,False)
    q.cycles.use_denoising=True;q.cycles.denoiser='OPENIMAGEDENOISE';q.cycles.use_animated_seed=False
    q.cycles.max_bounces=2;q.cycles.diffuse_bounces=1;q.cycles.glossy_bounces=0
    q.cycles.pixel_filter_type='BLACKMAN_HARRIS';q.cycles.filter_width=1.16
D.batch_remove(ids=[o for name in ('Permanent leaf scars','Editable leaf organs')for o in D.collections[name].objects])
if mode!='sequence':D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
newcam={}
def camera(name,centre,facing,span,focus):
    d=D.cameras.new('Native witness only | '+name);d.type='PERSP';d.lens=81.;d.clip_start=.00015;d.clip_end=45.
    x=D.objects.new(d.name,d);O.collection.objects.link(x)
    aim=Vector(centre);x.location=aim+Vector(facing).normalized()*(span*81/36)
    x.rotation_euler=(aim-x.location).to_track_quat('-Z','Y').to_euler()
    d.dof.use_dof=True;d.dof.aperture_fstop=focus;d.dof.focus_distance=(aim-x.location).length
    return x
pick=lambda cam,t,n:(cam,t,n)
groups={
 'trial':[pick('OA',66,'The living tip above the fixed seed-leaf pair'),pick('AP',66,'The tip at the first shoot'),
          pick('LF',137,'A seed leaf in flight'),pick('LF',155,'The first triangular leaves release'),
          pick('LF',164,'The old leaf tissue in the clearing'),pick('PO',168,'Exact silhouette at the handoff'),
          pick('PL',1,'Same silhouette and same carried litter')],
 'early':[pick('OA',56,'The shoot unbends'),pick('OA',66,'The younger stem grows above the seed leaves'),pick('AP',66,'Living apex in close view'),
          pick('OA',78,'The first true blade begins'),pick('OA',91,'Triangular leaves and the first branches'),pick('OA',113,'The opening palmate foliage')],
 'ground':[pick('LF',132,'Still attached at its old node'),pick('LF',135,'The first seed leaf in air'),pick('LF',139,'The second releases'),
           pick('LF',146,'Two small seed leaves come to rest'),pick('LF',151,'The first triangular leaf lifts away'),
           pick('LF',155,'The two true leaves no longer on the stem'),pick('LF',162,'The four leaves settle near the stem'),
           pick('LF',168,'The very same litter at the seam')],
 'motion':[pick('LF',f,'Actual continuous leaf release and balance')for f in (130,132,133,134,135,137,139,141,145,149,150,151,153,155,159,162)],
 'phone':[pick('PO',67,'Fixed seed-leaf pair'),pick('PO',135,'A seed leaf lets go'),pick('PO',168,'End of origin'),
          pick('PL',1,'The same first frame and litter'),pick('PL',12,'Young tissue continuing')],
 'sequence':[pick('VSE',1,'Native first scene strip'),pick('VSE',167,'Last sample before the inherited scene'),pick('VSE',168,'First sample of inherited scene'),pick('VSE',3139,'Mature autumn in the live reading')]
}
for j,(c,f,title) in enumerate(groups[mode]):
    if ends and not int(ends[0])<=j<int(ends[1]):continue
    n=P/('%s-%02d-%s%04d.png'%(mode,j,c,f));audit=n.with_suffix('.json')
    if n.exists() and audit.exists():continue
    assert author
    s=T if c=='VSE'else S if c in ('F','PL')else O
    W.scene=s
    for v in s.view_layers:
        if c in ('PL','PO'):v.use=v.name==('Whole maple portrait'if c=='PL'else'Whole origin portrait')
        else:v.use=v.name not in ('Explanatory section','Whole maple portrait','Whole origin portrait')
    if c in ('AP','LF'):
        if c not in newcam:
            newcam[c]=camera(c,(.002,0.,.049),(.29,-.937,.46),.070,19.) if c=='AP'else camera(c,(.006,-.001,.049),(.429,-.797,.54),.169,34.)
        s.camera=newcam[c]
    elif c!='VSE':
        prefix={'OA':'Where the Wing Fell | OA ·','PO':'Still Under the Sky | PO ·','PL':'Still Under the Sky | PL ·'}.get(c,c+' ·')
        s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(prefix))
    s.frame_set(f)
    r=s.render
    if c=='VSE':
        dims=(448,336,3)
        for o in (S,O):
            o.render.resolution_x=448;o.render.resolution_y=336;o.cycles.samples=3;o.render.resolution_percentage=100
    elif mode=='trial':dims=(270,584,3)if c in ('PO','PL')else(432,324,3)
    elif mode=='motion':dims=(480,360,3)
    elif c in ('PO','PL'):dims=(390,844,5)
    else:dims=(840,630,6)
    r.resolution_x,r.resolution_y,s.cycles.samples=dims
    r.filepath=str(n)
    print('TIP RENDER START',mode,j,c,f,flush=True)
    st=time.monotonic()
    bpy.ops.render.render(write_still=True)
    raw=n.read_bytes();assert raw.startswith(b'\x89PNG\r\n\x1a\n')
    u=8;clean=[raw[:8]]
    while u<len(raw):
        z,tag=struct.unpack_from('>I4s',raw,u);pay=raw[u+8:u+8+z];v=u+12+z
        assert zlib.crc32(tag+pay)==struct.unpack_from('>I',raw,v-4)[0]
        if tag in (b'tEXt',b'zTXt',b'iTXt')and pay.split(b'\0',1)[0]in(b'File',b'Hostname'):
            u=v;continue
        clean.append(raw[u:v]);u=v
    if sum(map(len,clean))!=len(raw):n.write_bytes(b''.join(clean))
    c0=s.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())if s.camera else None
    report=dict(frame=f,scene=s.name,label=title,camera=c,resolution=list(dims[:2]),samples=dims[2],elapsed=round(time.monotonic()-st,2))
    if c0:
        report.update(world=[list(o)for o in c0.matrix_world],lens=c0.data.lens,ortho_scale=c0.data.ortho_scale,focus=c0.data.dof.focus_distance,exposure=s.view_settings.exposure)
    else:
        report.update(mapped_native_frame=f if f<168 else f-167,mapped_source=O.name if f<168 else S.name)
    audit.write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print('TIP FRAME',mode,j,c,f,report['elapsed'],flush=True)
