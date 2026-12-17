"""Read the real native fruit with identical authored optics on both sides."""
import bpy,hashlib,json,runpy,sys,struct,zlib
from pathlib import Path
D=bpy.data;W=bpy.context.window;R=Path(__file__).resolve().parent
P=Path(D.filepath);H=lambda q:hashlib.file_digest(Path(q).open('rb'),'sha256').hexdigest()
BASE='8543e4de4adbb2b559628827b6fc8df01462bcbbcb1c9945f9cf4a6e4c9704c3'
role,dest,cfg,baseline,*shots=sys.argv[sys.argv.index('--')+1:]
Q=Path(dest);Q.mkdir(parents=True,exist_ok=True)
view=json.loads(Path(cfg).read_text());assert view['parent_sha256']==BASE
assert role in ('before','trial','after') and shots and H(P)==(BASE if role in ('before','trial') else json.loads(Path(baseline).read_text())['archive_sha256'])
assert not bpy.utils.blend_paths(absolute=False,packed=False)
S=D.scenes['Maple | Between the Lobes'];L=view['layer'];W.scene=S;W.view_layer=S.view_layers[L]
for q in S.view_layers:q.use=q.name==L
archive=[D.collections[k]for k in ('Permanent leaf scars','Editable leaf organs')if k in D.collections]
def check(l,x=True):
 e=x and not l.exclude and not l.collection.hide_render
 if l.collection in archive:assert not e or all(o.hide_render for o in l.collection.all_objects)
 for j in l.children:check(j,e)
check(S.view_layers[L].layer_collection)
spare={o for c in archive for o in c.objects};assert all(all(j in archive for j in o.users_collection)or o.hide_render for o in spare)
D.batch_remove(ids=list(spare));D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
if role=='trial':
 m=runpy.run_path(str(R/'threads_before_the_wind.py'))
 m['edit'](Path(baseline))
def capture(mode):
 row=view['poses'][mode];f=row['frame'];c=S.objects[row['camera']];assert c.type=='CAMERA'
 S.camera=c;S.frame_set(int(f),subframe=f-int(f))
 r=S.render;r.engine='CYCLES';r.resolution_x,r.resolution_y,r.resolution_percentage=(*row['resolution'],100)
 r.use_persistent_data=False;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.use_stamp=False
 for k in ('use_stamp_filename','use_stamp_file','use_stamp_hostname','use_stamp_date'):
  if hasattr(r,k):setattr(r,k,False)
 cc=S.cycles;cc.samples=row['samples'];cc.use_denoising=True;cc.denoiser='OPENIMAGEDENOISE';cc.use_animated_seed=False
 cc.max_bounces=3;cc.diffuse_bounces=2;cc.glossy_bounces=1;cc.pixel_filter_type='BLACKMAN_HARRIS';cc.filter_width=1.05
 fn=Q/(mode+'.png');jj=fn.with_suffix('.json');assert not fn.exists()and not jj.exists()
 r.filepath=str(fn);print('NATIVE WING PREVIEW',role,mode,f,c.name,flush=True)
 bpy.ops.render.render(write_still=True,layer=L)
 b=fn.read_bytes();assert b.startswith(b'\x89PNG\r\n\x1a\n');a=8;parts=[b[:8]]
 while a<len(b):
  n,t=struct.unpack_from('>I4s',b,a);e=a+12+n;v=b[a+8:e-4]
  assert zlib.crc32(t+v)==struct.unpack_from('>I',b,e-4)[0]
  if t not in (b'tEXt',b'zTXt',b'iTXt')or v.split(b'\0',1)[0]not in (b'File',b'Hostname',b'Date'):parts.append(b[a:e])
  a=e
 assert a==len(b)
 if sum(map(len,parts))!=len(b):fn.write_bytes(b''.join(parts))
 v=c.evaluated_get(bpy.context.evaluated_depsgraph_get());m=v.data
 jj.write_text(json.dumps(dict(role=role,source_sha256=H(P),png_sha256=H(fn),settings=dict(pose=mode,frame=f,camera=c.name,view=L,
   scene=S.name,matrix=[list(t)for t in v.matrix_world],lens=m.lens,ortho=m.ortho_scale,shift=[m.shift_x,m.shift_y],depth_of_field=m.dof.use_dof,
   focus_distance=m.dof.focus_distance,aperture=m.dof.aperture_fstop,resolution=row['resolution'],samples=row['samples'])),ensure_ascii=False,indent=2)+'\n')
 print('NATIVE WING CAPTURED',role,mode,flush=True)
for q in shots:capture(q)
