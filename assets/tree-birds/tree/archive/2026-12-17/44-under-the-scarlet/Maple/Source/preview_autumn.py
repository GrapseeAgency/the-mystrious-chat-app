"""One exact native camera, comparing canopy exposure at existing authored dates."""
from pathlib import Path
import bpy,sys,json,hashlib,struct,zlib
D=bpy.data;W=bpy.context.window;sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from under_the_scarlet import edit,sha,BASE,SCENE
role,folder,control,amp,*shot=sys.argv[sys.argv.index('--')+1:];p=Path(folder);p.mkdir(parents=True,exist_ok=True)
assert role in ('before','trial','after')and shot
S=D.scenes[SCENE];W.scene=S
if role in ('before','trial'):
 assert sha(D.filepath)==BASE
 if role=='trial':edit(Path(control),float(amp))
else:assert sha(D.filepath)==json.loads(Path(control).read_text())['archive_sha256']
assert not bpy.utils.blend_paths(absolute=False,packed=False)
L='Maple portrait · first fork to crown';W.view_layer=S.view_layers[L]
for q in S.view_layers:q.use=q.name==L
archive=[D.collections[k]for k in ('Permanent leaf scars','Editable leaf organs')if k in D.collections]
def check(l,x=True):
 e=x and not l.exclude and not l.collection.hide_render
 if l.collection in archive:assert not e or all(o.hide_render for o in l.collection.all_objects)
 for j in l.children:check(j,e)
check(S.view_layers[L].layer_collection)
spare={o for c in archive for o in c.objects};assert all(all(j in archive for j in o.users_collection)or o.hide_render for o in spare)
D.batch_remove(ids=list(spare));D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
def capture(frame,opt):
 pref='Maple | In the Same Clearing · MC ·' if opt=='phone'else'F ·'
 C=next(q for q in S.objects if q.type=='CAMERA' and q.name.startswith(pref))
 S.camera=C;S.frame_set(frame)
 r=S.render;r.engine='CYCLES';r.resolution_x,r.resolution_y,S.cycles.samples=(320,690,5)if opt=='phone'else(480,360,5)
 r.resolution_percentage=100;r.use_persistent_data=False;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.use_stamp=False
 for k in ('use_stamp_filename','use_stamp_file','use_stamp_hostname','use_stamp_date'):
  if hasattr(r,k):setattr(r,k,False)
 c=S.cycles;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.use_animated_seed=False;c.max_bounces=2;c.diffuse_bounces=1;c.glossy_bounces=0;c.pixel_filter_type='BLACKMAN_HARRIS';c.filter_width=1.12
 Q=p/(f'{frame}-{opt}.png');J=Q.with_suffix('.json');assert not Q.exists()and not J.exists()
 r.filepath=str(Q);print('AUTUMN PREVIEW START',role,opt,frame,flush=True);bpy.ops.render.render(write_still=True,layer=L)
 b=Q.read_bytes();assert b.startswith(b'\x89PNG\r\n\x1a\n');at=8;parts=[b[:8]]
 while at<len(b):
  j,k=struct.unpack_from('>I4s',b,at);end=at+12+j;v=b[at+8:end-4];assert zlib.crc32(k+v)==struct.unpack_from('>I',b,end-4)[0]
  if k not in (b'tEXt',b'zTXt',b'iTXt')or v.split(b'\0',1)[0]not in (b'File',b'Hostname',b'Date'):parts.append(b[at:end])
  at=end
 assert at==len(b)
 if sum(map(len,parts))!=len(b):Q.write_bytes(b''.join(parts))
 view=C.evaluated_get(bpy.context.evaluated_depsgraph_get());cc=view.data
 J.write_text(json.dumps(dict(media_sha256=sha(Q),source_sha256=sha(D.filepath),role=role,trial_not_saved=role=='trial',settings=dict(frame=frame,optic=opt,scene=S.name,camera=C.name,
      matrix=[list(q)for q in view.matrix_world],lens=cc.lens,ortho=cc.ortho_scale,shift=(cc.shift_x,cc.shift_y),frame_size=[r.resolution_x,r.resolution_y],samples=c.samples,exposure=S.view_settings.exposure)),indent=2,ensure_ascii=False)+'\n')
 print('AUTUMN PREVIEW CAPTURED',role,opt,frame,flush=True)
for item in shot:
 f,opt=item.split(':');assert opt in ('phone','orchard');capture(int(f),opt)
