"""Matched inherited portrait and a proof-only fixed lens on an actual developing juvenile stem."""
from pathlib import Path
import bpy,sys,json,hashlib,struct,zlib
from mathutils import Vector
D=bpy.data;W=bpy.context.window
role,mode,folder,proof=sys.argv[sys.argv.index('--')+1:]
assert role in ('before','after') and mode in ('close','phone','both')
P=Path(folder);P.mkdir(parents=True,exist_ok=True)
R=json.loads(Path(proof).read_text());expected=R['parent_sha256']if role=='before'else R['editable_sha256']
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(D.filepath)==expected and not bpy.utils.blend_paths(absolute=False,packed=False)
S=D.scenes['Maple | Between the Lobes'];W.scene=S
L='Maple portrait · first fork to crown';W.view_layer=S.view_layers[L]
for v in S.view_layers:v.use=v.name==L
# These archived legacy reference duplicates are disabled in the selected view; do not discard any source file.
archive=[D.collections[k]for k in ('Permanent leaf scars','Editable leaf organs')if k in D.collections]
def proof_layer(layer,outer=True):
 enabled=outer and not layer.exclude and not layer.collection.hide_render
 if layer.collection in archive:assert not enabled or all(o.hide_render for o in layer.collection.all_objects)
 for c in layer.children:proof_layer(c,enabled)
proof_layer(S.view_layers[L].layer_collection)
spare={o for c in archive for o in c.objects};assert all(all(c in archive for c in o.users_collection)or o.hide_render for o in spare)
D.batch_remove(ids=list(spare));D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
a=R['actual_native_target_for_review'];frame=a['frame']
def capture(opt):
 if opt=='phone':
  C=next(o for o in S.objects if o.type=='CAMERA'and o.name.startswith('Maple | In the Same Clearing · MC ·'));wh=(300,650,5)
 else:
  # This proof-only lens is fixed between before and after, rather than following the moving twig.
  tip=Vector(a['baseline_tip']);root=Vector(a['root']);aim=root.lerp(tip,.65)
  span=(tip-root).normalized();side=span.cross(Vector((0.,0.,1.)))
  if side.length<.28:side=Vector((.22,-.97,0.))
  if side.y>0.:side=-side
  back=(-side.normalized()+Vector((0.,0.,.13))).normalized()
  l=D.cameras.new('Unstored juvenile branch oblique review lens');l.type='PERSP';l.sensor_fit='HORIZONTAL';l.lens=85.
  l.clip_start=.0004;l.clip_end=65.;l.dof.use_dof=False
  C=D.objects.new(l.name,l);S.collection.objects.link(C)
  C.location=aim+back*(.229*l.lens/36.);C.rotation_mode='QUATERNION';C.rotation_quaternion=(aim-C.location).to_track_quat('-Z','Y')
  l.dof.focus_distance=(C.location-aim).length;wh=(520,390,5)
 S.camera=C;S.frame_set(int(frame),subframe=frame-int(frame))
 r=S.render;r.engine='CYCLES';r.resolution_x,r.resolution_y,S.cycles.samples=wh;r.resolution_percentage=100;r.use_persistent_data=False
 r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.use_stamp=False
 for k in ('use_stamp_filename','use_stamp_file','use_stamp_hostname','use_stamp_date'):
  if hasattr(r,k):setattr(r,k,False)
 c=S.cycles;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.use_animated_seed=False;c.max_bounces=2;c.diffuse_bounces=1;c.glossy_bounces=0;c.pixel_filter_type='BLACKMAN_HARRIS';c.filter_width=1.12
 Q=P/(opt+'.png');J=Q.with_suffix('.json');assert not Q.exists()
 r.filepath=str(Q)
 print('JUVENILE PREVIEW START',role,opt,frame,flush=True)
 bpy.ops.render.render(write_still=True,layer=L)
 b=Q.read_bytes();assert b.startswith(b'\x89PNG\r\n\x1a\n');at=8;parts=[b[:8]]
 while at<len(b):
  n,k=struct.unpack_from('>I4s',b,at);end=at+12+n;v=b[at+8:end-4]
  assert zlib.crc32(k+v)==struct.unpack_from('>I',b,end-4)[0]
  if k not in (b'tEXt',b'zTXt',b'iTXt')or v.split(b'\0',1)[0]not in (b'File',b'Hostname',b'Date'):parts.append(b[at:end])
  at=end
 if sum(map(len,parts))!=len(b):Q.write_bytes(b''.join(parts))
 cc=C.evaluated_get(bpy.context.evaluated_depsgraph_get());d=cc.data
 J.write_text(json.dumps(dict(source_master_sha256=expected,role=role,png=sha(Q),settings=dict(scene=S.name,frame=frame,layer=L,camera=C.name,
       matrix=[list(x)for x in cc.matrix_world],lens=d.lens,ortho=d.ortho_scale,focus=d.dof.focus_distance,aperture=d.dof.aperture_fstop,shift=[d.shift_x,d.shift_y],size=wh,exposure=S.view_settings.exposure)),indent=2,ensure_ascii=False)+'\n')
 print('JUVENILE PREVIEW CAPTURED',role,opt,frame,flush=True)

for opt in ('close','phone')if mode=='both'else(mode,):capture(opt)
