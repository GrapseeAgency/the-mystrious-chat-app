"""Before/after photographs on the same existing moving stem and same phone lens."""
from pathlib import Path
import bpy,json,sys,time,math,struct,zlib
mode,folder,*ix=sys.argv[sys.argv.index('--')+1:];P=Path(folder);P.mkdir(parents=True,exist_ok=True)
D=bpy.data;W=bpy.context.window;S=D.scenes['Maple | Between the Lobes'];O=D.scenes['Maple | Where the Wing Fell · origin'];W.scene=S
fullphone='Maple portrait · first fork to crown'
CAM={'SE':'BE','BB':'BB','BF':'BF','CO':'BC','BT':'BB','LP':'BF','MC':'Maple | In the Same Clearing · MC','F':'F'}
lab=lambda frame,x:tuple([frame,x])
plans={
 'trial':[(1,'SE'),(3029,'BT'),(3039,'LP'),(3044,'CO')],
 'close':[(1,'SE'),(3029,'BT'),(3039,'LP'),(3044,'CO')],
 'live':[(f,'BT')for f in range(3027,3035)],
 'cycle':[(760,'MC'),(2930,'MC'),(2982,'MC'),(3004,'MC'),(3032,'MC'),(3098,'MC')],
}
def cam(x):
 a=CAM[x]+' ·'
 return next(q for q in S.objects if q.type=='CAMERA'and q.name.startswith(a))
scope=plans[mode]
D.batch_remove(ids=[o for n in ('Permanent leaf scars','Editable leaf organs')if n in D.collections for o in D.collections[n].objects])
D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
# Keep just the exact old visual layer this proof calls for. The scene is never saved.
layer=fullphone if mode=='cycle' else 'ViewLayer'
for g in list(S.view_layers):
 if g.name!=layer:S.view_layers.remove(g)
W.view_layer=S.view_layers[layer];W.view_layer.use=True
r=S.render;r.resolution_percentage=100;r.use_persistent_data=False;r.engine='CYCLES';r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.use_stamp=False
for k in ('use_stamp_filename','use_stamp_file','use_stamp_hostname','use_stamp_date'):
 if hasattr(r,k):setattr(r,k,False)
z=S.cycles;z.use_denoising=True;z.denoiser='OPENIMAGEDENOISE';z.use_animated_seed=False;z.max_bounces=2;z.diffuse_bounces=1;z.glossy_bounces=0
z.pixel_filter_type='BLACKMAN_HARRIS';z.filter_width=1.12
lenses={}
for i,(f,x)in enumerate(scope):
 if ix and not int(ix[0])<=i<int(ix[1]):continue
 a=cam(x)
 S.frame_set(f)
 if x in ('BT','LP'):
  if x not in lenses:
   c=a.data.copy();c.name='Unstored proof lens '+x;c.animation_data_clear()
   o=D.objects.new(c.name,c);S.collection.objects.link(o);lenses[x]=o
  o=lenses[x];p=a.evaluated_get(bpy.context.evaluated_depsgraph_get())
  # Zoom/shift only the proof lens. Use the original moving branch camera at
  # the same frame, rather than inventing or repositioning the botanical specimen.
  o.matrix_world=p.matrix_world.copy();c=o.data
  zoom=1.57 if x=='BT' else 1.52
  c.lens=p.data.lens*zoom
  c.shift_x=p.data.shift_x*zoom+(.365 if x=='BT'else -.122)
  c.shift_y=p.data.shift_y*zoom+(.040 if x=='BT'else .037)
  c.dof.focus_distance=p.data.dof.focus_distance
  c.dof.aperture_fstop=128.
  a=o
 S.camera=a
 U=P/f'{mode}-{i:02d}-{x}{f:04d}.png';J=U.with_suffix('.json')
 if U.exists()and J.exists():continue
 wh=(448,336,4)if mode in ('trial','live')else (720,540,7)
 if mode=='cycle':wh=(390,844,7)
 r.resolution_x,r.resolution_y,z.samples=wh;r.filepath=str(U)
 start=time.monotonic();print('SEAT RENDER START',mode,i,x,f,flush=True);bpy.ops.render.render(write_still=True)
 data=U.read_bytes();assert data.startswith(b'\x89PNG\r\n\x1a\n');at=8;q=[data[:8]]
 while at<len(data):
  size,k=struct.unpack_from('>I4s',data,at);end=at+12+size;t=data[at+8:end-4]
  assert zlib.crc32(k+t)==struct.unpack_from('>I',data,end-4)[0]
  if k not in (b'tEXt',b'zTXt',b'iTXt')or t.split(b'\0',1)[0]not in (b'File',b'Hostname'):q.append(data[at:end])
  at=end
 if sum(map(len,q))!=len(data):U.write_bytes(b''.join(q))
 k=S.camera.evaluated_get(bpy.context.evaluated_depsgraph_get());c=k.data
 J.write_text(json.dumps(dict(scene=S.name,layer=layer,frame=f,camera=x,world=[list(row)for row in k.matrix_world],width=wh[0],height=wh[1],samples=wh[2],
   focus=c.dof.focus_distance,fstop=c.dof.aperture_fstop,shift_x=c.shift_x,shift_y=c.shift_y,lens=c.lens,scale=c.ortho_scale,exposure=S.view_settings.exposure,
   trim_scope='Only the transient proof process removes the two dormant editor collections and unused alternative view layers.'),indent=2))
 print('SEAT FRAME',mode,i,x,f,round(time.monotonic()-start,2),flush=True)
