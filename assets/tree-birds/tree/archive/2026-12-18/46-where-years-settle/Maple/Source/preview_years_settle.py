"""Matched native orchard/ground/phone views of the exact original and staged source."""
import bpy,sys,json,hashlib,struct,zlib,runpy
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent;D=bpy.data;W=bpy.context.window
BASE='d206151efa2dda24c0ddd7b582854d541d3d1a5ede8923d30545058c9d2fb77f';H=lambda q:hashlib.file_digest(Path(q).open('rb'),'sha256').hexdigest()
kind,folder,cfg,receipt,*shots=sys.argv[sys.argv.index('--')+1:]
V=json.loads(Path(cfg).read_text());Q=Path(folder);p=Path(D.filepath)
assert V['parent_sha256']==BASE and shots and kind in ('before','after','paired-pilot','trial')
source=H(p);assert source==(json.loads(Path(receipt).read_text())['archive_sha256']if kind=='after'else BASE)
assert not bpy.utils.blend_paths(absolute=False,packed=False)
S=D.scenes['Maple | Between the Lobes'];L='Maple portrait · first fork to crown'
W.scene=S;W.view_layer=S.view_layers[L]
for q in S.view_layers:q.use=q.name==L
archive=[D.collections[k]for k in ('Permanent leaf scars','Editable leaf organs')if k in D.collections]
def check(l,x=True):
 e=x and not l.exclude and not l.collection.hide_render
 if l.collection in archive:assert not e or all(o.hide_render for o in l.collection.all_objects)
 for j in l.children:check(j,e)
check(S.view_layers[L].layer_collection)
spare={o for c in archive for o in c.objects};assert all(all(j in archive for j in o.users_collection)or o.hide_render for o in spare)
D.batch_remove(ids=list(spare));D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
custom=None
def optics(s):
 global custom
 opt=s['optic']
 if opt=='phone':return next(q for q in S.objects if q.type=='CAMERA'and q.name.startswith('Maple | In the Same Clearing · MC ·'))
 if opt=='orchard':return next(q for q in S.objects if q.type=='CAMERA'and q.name.startswith('F ·'))
 if opt=='litter-detail':
  if custom:return custom
  m=D.cameras.new('Review only · near the original winter floor');m.type='PERSP';m.sensor_fit='HORIZONTAL';m.lens=70.;m.clip_start=.0008;m.clip_end=65.;m.dof.use_dof=False
  custom=D.objects.new(m.name,m);S.collection.objects.link(custom)
  c=Vector((.19,-.25,.185));d=Vector((.30,-.94,.27)).normalized();custom.location=c+d*(1.21*m.lens/36.);custom.rotation_euler=(c-custom.location).to_track_quat('-Z','Y').to_euler()
  m.dof.focus_distance=(c-custom.location).length
  return custom
 raise ValueError(opt)
def capture(role,dest,mode):
 row=V['poses'][mode];F=int(row['frame']);C=optics(row);S.camera=C;S.frame_set(F)
 r=S.render;r.engine='CYCLES';r.resolution_x,r.resolution_y=row['size'];r.resolution_percentage=100;r.use_persistent_data=False
 r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.use_stamp=False
 for k in ('use_stamp_filename','use_stamp_file','use_stamp_hostname','use_stamp_date'):
  if hasattr(r,k):setattr(r,k,False)
 t=S.cycles;t.samples=row['samples'];t.use_denoising=True;t.denoiser='OPENIMAGEDENOISE';t.use_animated_seed=False
 t.max_bounces=3;t.diffuse_bounces=1;t.glossy_bounces=0;t.transparent_max_bounces=6;t.pixel_filter_type='BLACKMAN_HARRIS';t.filter_width=1.12
 dest.mkdir(parents=True,exist_ok=True);n=dest/(mode+'.png');j=n.with_suffix('.json');assert not n.exists()and not j.exists()
 r.filepath=str(n)
 print('SETTLED OPTICAL START',role,mode,F,flush=True);bpy.ops.render.render(write_still=True,layer=L)
 b=n.read_bytes();assert b.startswith(b'\x89PNG\r\n\x1a\n');at=8;z=[b[:8]]
 while at<len(b):
  sz,key=struct.unpack_from('>I4s',b,at);end=at+12+sz;v=b[at+8:end-4];assert zlib.crc32(key+v)==struct.unpack_from('>I',b,end-4)[0]
  if key not in (b'tEXt',b'zTXt',b'iTXt')or v.split(b'\0',1)[0]not in (b'File',b'Hostname',b'Date'):z.append(b[at:end])
  at=end
 assert at==len(b)
 if sum(map(len,z))!=len(b):n.write_bytes(b''.join(z))
 o=C.evaluated_get(bpy.context.evaluated_depsgraph_get());m=o.data
 j.write_text(json.dumps(dict(role=role,master_sha256=source,png_sha256=H(n),settings=dict(pose=mode,frame=F,view=L,scene=S.name,camera=C.name,size=row['size'],
   samples=t.samples,lens=m.lens,shift=[m.shift_x,m.shift_y],matrix=[list(q)for q in o.matrix_world],focus=m.dof.focus_distance,depth_of_field=m.dof.use_dof,exposure=S.view_settings.exposure)),ensure_ascii=False,indent=2)+'\n')
 print('SETTLED OPTICAL CAPTURED',role,mode,F,flush=True)
if kind=='paired-pilot':
 for v in shots:capture('before',Q/'before',v)
 m=runpy.run_path(str(R/'where_years_settle.py'));m['edit'](Path(receipt))
 for v in shots:capture('trial',Q/'trial',v)
elif kind=='trial':
 runpy.run_path(str(R/'where_years_settle.py'))['edit'](Path(receipt))
 for v in shots:capture('trial',Q,v)
else:
 for v in shots:capture(kind,Q,v)
