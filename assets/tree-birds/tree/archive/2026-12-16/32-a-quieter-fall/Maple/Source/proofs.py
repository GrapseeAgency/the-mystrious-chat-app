"""Same open portrait, same body, same native foliage and landing beds."""
import bpy,sys,json,time,struct,zlib
from pathlib import Path
from mathutils import Vector
mode,path,*bits=sys.argv[sys.argv.index('--')+1:];P=Path(path);P.mkdir(parents=True,exist_ok=True)
D=bpy.data;W=bpy.context.window;S=D.scenes['Maple | Between the Lobes'];O=D.scenes['Maple | Where the Wing Fell · origin']
old=M='Maple | In the Same Clearing · '
p=lambda key,name:next(o for o in key.objects if o.type=='CAMERA'and o.name.startswith(name))
field='Maple portrait · first fork to crown'
closeplan=Path(__file__).parent/'close-plan.json'
MCP=json.loads(closeplan.read_text())
def eye(des):
 d=D.cameras.new('Proof camera only | '+des['key']);d.type='PERSP';d.sensor_fit='HORIZONTAL';d.lens=70.;d.clip_start=.001;d.clip_end=65.;d.dof.use_dof=False
 a=D.objects.new(d.name,d);S.collection.objects.link(a)
 centre=Vector(des['centre']);b=Vector(des['facing']).normalized()
 a.location=centre+b*des['span']*d.lens/36.
 a.rotation_euler=(centre-a.location).to_track_quat('-Z','Y').to_euler();d.dof.focus_distance=(a.location-centre).length
 return a
q0=p(S,M+'MC ·');camset={'MC':q0}
bands={
 'trial':[('MC',2975,'The still attached crown'),('MC',2982,'Leaves moving through the old clearing'),('MC',2986,'A little less dense in the air'),('LC',2982,'Near the same ground'),('LC',2988,'Close to the original arrival')],
 'match':[('MC',2982,'Matched native fall 1'),('MC',2986,'Matched native fall 2'),('MC',2990,'Matched native fall 3'),('MC',2994,'Matched native fall 4'),('MC',2998,'Matched native fall 5'),('MC',3002,'Matched native fall 6')],
 'close-match':[('LC',2979,'The same close native view before and after'),('LC',2984,'The same close native view before and after'),('LC',2989,'The same close native view before and after')],
 'outcome':[('MC',2930,'Before the original autumn leaf renewal'),('MC',3004,'Same settled winter'),('MC',3026,'Same returning spring')],
 'motion':[('MC',v,'An original mature maple leaf falls into the clearing')for v in range(2976,2988)],
 'close-motion':[('LC',v,'The same native low fall, turning and reaching its old ground')for v in range(2978,2990)],
 'mature-fall':[('MC',2609,'The original earlier mature autumn'),('MC',2792,'The next original mature autumn')]
}
assert mode in bands
D.batch_remove(ids=[o for n in ('Permanent leaf scars','Editable leaf organs')if n in D.collections for o in D.collections[n].objects])
D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
for g in list(S.view_layers):
 if g.name!=field:S.view_layers.remove(g)
W.scene=S;W.view_layer=S.view_layers[field];W.view_layer.use=True
r=S.render;r.resolution_percentage=100;r.use_persistent_data=False;r.engine='CYCLES';r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.use_stamp=False
for k in ('use_stamp_filename','use_stamp_file','use_stamp_hostname','use_stamp_date'):
 if hasattr(r,k):setattr(r,k,False)
z=S.cycles;z.use_denoising=True;z.denoiser='OPENIMAGEDENOISE';z.use_animated_seed=False;z.max_bounces=2;z.diffuse_bounces=1;z.glossy_bounces=0
z.pixel_filter_type='BLACKMAN_HARRIS';z.filter_width=1.12
for i,(k,f,label)in enumerate(bands[mode]):
 if bits and not int(bits[0])<=i<int(bits[1]):continue
 U=P/('%s-%02d-%s%04d.png'%(mode,i,k,f));J=U.with_suffix('.json')
 if U.exists()and J.exists():continue
 if k not in camset:camset[k]=eye(MCP[k])
 S.camera=camset[k]
 S.frame_set(f)
 if mode=='trial':x,y,n=((280,606,4)if k=='MC'else(560,420,4))
 elif mode=='motion':x,y,n=294,636,4
 elif mode=='close-motion':x,y,n=480,360,4
 elif k=='LC':x,y,n=720,540,6
 else:x,y,n=390,844,7
 r.resolution_x,r.resolution_y,z.samples=x,y,n;r.filepath=str(U)
 print('QUIET RENDER START',mode,i,k,f,flush=True)
 start=time.monotonic();bpy.ops.render.render(write_still=True)
 data=U.read_bytes();assert data.startswith(b'\x89PNG\r\n\x1a\n');at=8;q=[data[:8]]
 while at<len(data):
  size,k0=struct.unpack_from('>I4s',data,at);nx=at+12+size;t=data[at+8:nx-4];c=struct.unpack_from('>I',data,nx-4)[0]
  assert c==zlib.crc32(k0+t)
  if k0 not in (b'tEXt',b'zTXt',b'iTXt')or t.split(b'\0',1)[0]not in (b'File',b'Hostname'):q.append(data[at:nx])
  at=nx
 if sum(map(len,q))!=len(data):U.write_bytes(b''.join(q))
 ob=S.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
 J.write_text(json.dumps(dict(camera=k,frame=f,scene=S.name,view=field,label=label,resolution=[x,y],ortho=ob.data.ortho_scale,lens=ob.data.lens,
   world=[list(q)for q in ob.matrix_world],fstop=ob.data.dof.aperture_fstop,use_dof=ob.data.dof.use_dof,exposure=S.view_settings.exposure,
   samples=n,elapsed=round(time.monotonic()-start,3),excluded_other_photo_layers_in_unsaved_render=True),indent=2))
 print('QUIET FRAME',mode,i,k,f,round(time.monotonic()-start,2),flush=True)
