"""Native staged proof for the same two local branch bends; no camera edits are saved."""
from pathlib import Path
import bpy,json,sys,time,math,struct,zlib
from mathutils import Vector
mode,opts,dest,*lim=sys.argv[sys.argv.index('--')+1:];P=Path(dest);P.mkdir(parents=True,exist_ok=True)
C=json.loads(Path(opts).read_text())
D=bpy.data;W=bpy.context.window;S=D.scenes['Maple | Between the Lobes'];W.scene=S
L='Maple portrait · first fork to crown' if mode=='controls' else 'ViewLayer'
bands={
 'trial':[(23,'YG'),(2700,'SW')],
 'young':[(k,'YG')for k in range(20,28)],
 'bough':[(k,'SW')for k in range(2697,2705)],
 'controls':[(2982,'MC'),(3004,'MC')],
}
assert mode in bands
D.batch_remove(ids=[o for n in ('Permanent leaf scars','Editable leaf organs')if n in D.collections for o in D.collections[n].objects])
D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
for g in list(S.view_layers):
 if g.name!=L:S.view_layers.remove(g)
W.view_layer=S.view_layers[L];W.view_layer.use=True
r=S.render;r.resolution_percentage=100;r.use_persistent_data=False;r.engine='CYCLES';r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.use_stamp=False
for k in ('use_stamp_filename','use_stamp_file','use_stamp_hostname','use_stamp_date'):
 if hasattr(r,k):setattr(r,k,False)
z=S.cycles;z.use_denoising=True;z.denoiser='OPENIMAGEDENOISE';z.use_animated_seed=False;z.max_bounces=2;z.diffuse_bounces=1;z.glossy_bounces=0
z.pixel_filter_type='BLACKMAN_HARRIS';z.filter_width=1.12
ops={}
for item,v in C.items():
 c=D.cameras.new('Unstored spring motion lens '+item);c.type='PERSP';c.lens=79.;c.sensor_fit='HORIZONTAL';c.clip_start=.00022;c.clip_end=70.
 cam=D.objects.new(c.name,c);S.collection.objects.link(cam);aim=Vector(v['centre']);facing=Vector(v['direction']).normalized()
 cam.location=aim+facing*(v['span']*c.lens/36.)
 cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(aim-cam.location).to_track_quat('-Z','Y')
 c.dof.use_dof=False;c.dof.focus_distance=(aim-cam.location).length
 ops[item]=cam
ops['MC']=next(a for a in S.objects if a.type=='CAMERA'and a.name.startswith('Maple | In the Same Clearing · MC ·'))
for i,(f,view)in enumerate(bands[mode]):
 if lim and not int(lim[0])<=i<int(lim[1]):continue
 U=P/f'{mode}-{i:02d}-{view}{f:04d}.png';J=U.with_suffix('.json')
 if U.exists()and J.exists():continue
 S.camera=ops[view];S.frame_set(f)
 wh=(520,390,4)if mode=='trial'else(448,336,3)
 if mode=='controls':wh=(390,844,7)
 r.resolution_x,r.resolution_y,z.samples=wh;r.filepath=str(U)
 start=time.monotonic()
 print('FORK PLATE START',mode,i,view,f,flush=True)
 bpy.ops.render.render(write_still=True)
 data=U.read_bytes();assert data.startswith(b'\x89PNG\r\n\x1a\n');at=8;q=[data[:8]]
 while at<len(data):
  size,k=struct.unpack_from('>I4s',data,at);end=at+12+size;t=data[at+8:end-4]
  assert zlib.crc32(k+t)==struct.unpack_from('>I',data,end-4)[0]
  if k not in (b'tEXt',b'zTXt',b'iTXt')or t.split(b'\0',1)[0]not in (b'File',b'Hostname'):q.append(data[at:end])
  at=end
 if sum(map(len,q))!=len(data):U.write_bytes(b''.join(q))
 k=S.camera.evaluated_get(bpy.context.evaluated_depsgraph_get());c=k.data
 J.write_text(json.dumps(dict(scene=S.name,layer=L,frame=f,camera=view,world=[list(row)for row in k.matrix_world],width=wh[0],height=wh[1],samples=wh[2],
   focus=c.dof.focus_distance,aperture=c.dof.aperture_fstop,lens=c.lens,shift_x=c.shift_x,shift_y=c.shift_y,scale=c.ortho_scale,exposure=S.view_settings.exposure),indent=2))
 print('FORK PLATE',mode,i,view,f,round(time.monotonic()-start,2),flush=True)
