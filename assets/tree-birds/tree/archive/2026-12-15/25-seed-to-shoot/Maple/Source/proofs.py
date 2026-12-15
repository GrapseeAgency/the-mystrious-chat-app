"""Render the native origin and original lifecycle, without touching either saved scene."""
import bpy,sys,time,json,math,struct,zlib
from pathlib import Path
from mathutils import Vector
mode,folder,*rr=sys.argv[sys.argv.index('--')+1:]
D=bpy.data;w=bpy.context.window;main=bpy.context.scene
new=next(o for o in D.scenes if o.get('origin_parent_sha256'))
assert main.name=='Maple | Between the Lobes' and main.frame_end==3120 and new.frame_end==168
for sc in (main,new):
    sc.render.resolution_percentage=100;sc.render.use_persistent_data=True
    sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.use_animated_seed=False
    sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=0
    sc.cycles.pixel_filter_type='BLACKMAN_HARRIS';sc.cycles.filter_width=1.16
    sc.render.image_settings.file_format='PNG'
    for n in ('use_stamp_filename','use_stamp_file','use_stamp_hostname','use_stamp_date'):
        if hasattr(sc.render,n):setattr(sc.render,n,False)
# These original collections remain in the editable, but are not
# needed to render the photographic pass.
D.batch_remove(ids=[o for name in ('Permanent leaf scars','Editable leaf organs')for o in D.collections[name].objects])
D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
known=(b'/workspace/',b'/home/agent/',b'/mnt/data/',b'/tmp/',b'/Users/',b'\\Users\\',b'ccarenv_',b'libfile_')
def privacy(path):
    data=path.read_bytes();assert data.startswith(b'\x89PNG\r\n\x1a\n')
    cursor=8;clean=[data[:8]];dropped=0
    while cursor<len(data):
        lng,kind=struct.unpack_from('>I4s',data,cursor)
        G=data[cursor+8:cursor+8+lng];tail=cursor+lng+12
        assert struct.unpack_from('>I',data,tail-4)[0]==zlib.crc32(kind+G)
        if kind in (b'tEXt',b'iTXt',b'zTXt'):
            label=G.split(b'\0',1)[0]
            if label in (b'File',b'Hostname'):
                dropped+=1;cursor=tail;continue
            assert not any(s in G for s in known),(path.name,label)
        clean.append(data[cursor:tail]);cursor=tail
    if dropped:path.write_bytes(b''.join(clean))

def batch(mode,folder,rr):
    p=Path(folder).resolve();p.mkdir(exist_ok=True,parents=True)
    for sc in (main,new):
        sc.render.image_settings.color_mode='RGBA' if mode=='phone' else 'RGB'
    and_phone=(mode=='phone')
    if and_phone:
        for sc in (main,new):sc.render.film_transparent=True
        for group in D.collections:
            if group.name.startswith(('14 |','12 |','19 |','Where the Wing Fell | Published clearing','Where the Wing Fell | Seedbed surface',
                                      'Where the Wing Fell | Small meadow','Where the Wing Fell | Litter and grit','Where the Wing Fell | Radicle and laterals')):
                group.hide_render=True
        for o in list(main.objects):
            if o.type=='MESH' and o.name in ('Unbroken soil, distant woodland blur','Native distant shaded garden','Nursery loam'):o.hide_render=True
        for o in D.collections['04 | Support rig and loam'].objects:
            if o.type=='MESH':o.hide_render=True
    Z=lambda cam,f,title:(cam,f,title)
    wi,he,spp=880,660,5
    if mode=='trial':
        wi,he,spp=432,324,3
        frames=[('OA',1,'A settled samara'),('OC',32,'The radicle below the seam'),('OA',66,'The seed leaves rise'),('OA',100,'The first palmate leaves'),('OA',168,'Inherited first shoot')];rr=[]
    elif mode=='origin':
        frames=[Z('OA',1,'The settled wing'),Z('OA',21,'A seam at the seed coat'),Z('OC',32,'A root below the bed'),Z('OA',66,'The opposite seed leaves'),
                Z('OT',90,'The triangular first true leaves, macro'),Z('OA',102,'The later palmate pair unfolds'),Z('OA',128,'True leaves beyond the seed leaves'),Z('OA',168,'The published first shoot')]
    elif mode=='whole':
        frames=[Z('F',1,'The master’s first frame'),Z('F',760,'The young tree'),Z('F',1801,'Living wood in the middle years'),
                Z('F',2972,'The whole crown in autumn'),Z('F',3004,'The bare mature form'),Z('AG',3026,'Flowers return'),Z('O',3064,'The following seed key'),Z('F',3098,'A mature green crown')]
    elif mode=='motion':
        wi,he,spp=480,360,3
        frames=[Z('OA',f,'Early native shoot')for f in (1,14,22,29,36,42,48,54,62,72,83,95,111,128,145,168)]
    elif mode=='phone':
        wi,he,spp=390,844,4
        frames=[Z('OP',102,'Growing in the fixed profile'),Z('OP',168,'First shoot at the handoff'),Z('B',1,'First shoot of the signed scene'),
                Z('B',760,'Young tree'),Z('B',3004,'Mature winter'),Z('B',3098,'Mature summer')]
    else:raise ValueError(mode)
    range0=range(int(rr[0]),int(rr[1]))if rr else range(len(frames))
    for q,(cam,f,desc) in enumerate(frames):
        if q not in range0:continue
        out=p/('%s-%02d-%s%03d.png'%(mode,q,cam,f));meta=out.with_suffix('.json')
        if out.exists() and meta.exists():continue
        s=new if cam in ('OA','OC','OP','OT')else main
        w.scene=s
        for v in s.view_layers:v.use=(v.name=='Explanatory section')==(cam=='OC')
        prefix={'OA':'Where the Wing Fell | OA ·','OP':'Where the Wing Fell | OP ·','OC':'OC ·'}.get(cam,cam+' ·')
        if cam=='OT':
            # A proof-only lens observes the actual native first pair,
            # without changing their forms or adding an authored camera.
            s.frame_set(f)
            dg=bpy.context.evaluated_depsgraph_get()
            objs=[D.objects['Where the Wing Fell | Triangular first leaf '+k].evaluated_get(dg)for k in ('L','R')]
            points=[o.matrix_world@v.co for o in objs for v in o.data.vertices]
            centre=sum(points,Vector())/len(points)
            lens=D.cameras.new('OT · First true leaf evidence')
            lens.lens=70.;lens.clip_start=.00015;lens.clip_end=10.
            o=D.objects.new(lens.name,lens);s.collection.objects.link(o)
            o.location=centre+.119*Vector((.606,-.682,.515)).normalized()
            o.rotation_euler=(centre-o.location).to_track_quat('-Z','Y').to_euler()
            lens.dof.use_dof=True;lens.dof.focus_distance=(o.location-centre).length;lens.dof.aperture_fstop=18.0
            s.camera=o
        else:
            s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(prefix))
            s.frame_set(f)
        s.render.resolution_x=wi;s.render.resolution_y=he;s.cycles.samples=spp;s.render.filepath=str(out)
        start=time.monotonic()
        bpy.ops.render.render(write_still=True);privacy(out)
        c=s.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
        meta.write_text(json.dumps(dict(scene=s.name,camera=cam,frame=f,title=desc,world=[list(row)for row in c.matrix_world],
            lens=c.data.lens,ortho=c.data.ortho_scale,focus=c.data.dof.focus_distance,resolution=[wi,he],samples=spp,
            section_only=(cam=='OC'),exposure=s.view_settings.exposure),indent=2))
        print('WING FRAME',mode,q,cam,f,round(time.monotonic()-start,2),flush=True)

if mode=='new-plates':
    for kind in ('origin','motion','phone'):
        args=('0','2') if kind=='phone' else ()
        batch(kind,Path(folder)/kind,args)
else:
    batch(mode,folder,rr)
