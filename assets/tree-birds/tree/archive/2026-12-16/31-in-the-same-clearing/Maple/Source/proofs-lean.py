"""Render the identical native anatomy through two opt-in cameras; detach unused dependency graphs only in the unsaved proof session."""
import bpy,sys,json,time,struct,zlib
from pathlib import Path
from mathutils import Vector
mode,path,*args=sys.argv[sys.argv.index('--')+1:];P=Path(path);P.mkdir(parents=True,exist_ok=True)
D=bpy.data;W=bpy.context.window
S=D.scenes['Maple | Between the Lobes'];O=D.scenes['Maple | Where the Wing Fell · origin']
N='Maple | In the Same Clearing · '
assert (O.frame_end,S.frame_end)==(168,3120)
for sc in (O,S):
 r=sc.render;r.resolution_percentage=100;r.use_persistent_data=False;r.engine='CYCLES';r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.use_stamp=False
 for k in ('use_stamp_filename','use_stamp_file','use_stamp_hostname','use_stamp_date'):
  if hasattr(r,k):setattr(r,k,False)
 z=sc.cycles;z.use_denoising=True;z.denoiser='OPENIMAGEDENOISE';z.use_animated_seed=False;z.max_bounces=2;z.diffuse_bounces=1;z.glossy_bounces=0
 z.pixel_filter_type='BLACKMAN_HARRIS';z.filter_width=1.12
D.batch_remove(ids=[o for name in ('Permanent leaf scars','Editable leaf organs')if name in D.collections for o in D.collections[name].objects])
D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
F={
 'trial':[('MO',1,'Wing in the existing seedbed'),('MO',104,'The early fork'),('MO',168,'Native handoff'),('MC',1,'First inherited pose'),('MC',610,'Original near-edge branch now readable'),('MC',1801,'The mature framework'),('MC',2972,'Mature autumn'),('MC',3004,'Mature winter'),('MC',3098,'Mature green crown')],
 'compare-old':[('PO',168,'Original origin optics'),('PL',1,'Original established start'),('PL',610,'Original clipping risk'),('PL',760,'Original juvenile phone'),('PL',1801,'Original middle age'),('PL',2972,'Original autumn'),('PL',3004,'Original winter'),('PL',3098,'Original green')],
 'compare-new':[('MO',168,'Maple entering the same clearing'),('MC',1,'Exactly matching new camera'),('MC',610,'Branch stays inside portrait'),('MC',760,'Juvenile crown'),('MC',1801,'Older structure'),('MC',2972,'Autumn crown'),('MC',3004,'Same bare crown'),('MC',3098,'Same crown turning green')],
 'rank':[('MO',1,'The wing in the same clearing'),('MO',66,'The rooted seed leaves'),('MO',104,'Living first forks'),('MO',142,'The clearing comes into view'),('MC',27,'The slower original new shoots grow'),('MC',123,'An early winter pause'),('MC',186,'The next original lateral flush'),('MC',365,'A young tree has found its form'),('MC',900,'The juvenile outline'),('MC',2400,'The mature scaffold takes shape'),('MC',3026,'Native spring with flowers'),('MC',3098,'A green crown')],
 'old-apron':[('QC',610,'Same new lens, previous foreground'),('QC',1801,'Same new lens, previous foreground'),('QC',3004,'Same new lens, previous foreground')],
 'new-apron':[('MC',610,'Same new lens, continuous foreground'),('MC',1801,'Same new lens, continuous foreground'),('MC',3004,'Same new lens, continuous foreground')],
 'wind-o':[('MO',x,'The inherited air around the first shoot')for x in range(101,109)],
 'wind-y':[('MC',x,'Original second-flush young wood, leaf, and air')for x in range(183,191)],
 'wind-spring':[('MC',x,'The same mature portrait, native spring motion')for x in range(3024,3032)],
 'wind-summer':[('MC',x,'The same mature portrait, native green crown')for x in range(3089,3097)],
 'wind-autumn':[('MC',x,'The same mature portrait, native autumn canopy')for x in range(2973,2981)],
 'wind-winter':[('MC',x,'The same mature portrait, native bare wood')for x in range(3004,3012)],
 'fall':[('MC',x,'The mature still lens while the original leaves leave the tree')for x in range(2982,3004,4)],
 'outdoor':[('F',365,'Original landscape, same lens and scene')],
 'root-controls':[('OA',104,'Original close camera, young leaf and branch unchanged')]
}
for j,(k,t,cue) in enumerate(F[mode]):
 if args and not int(args[0])<=j<int(args[1]):continue
 a=P/('%s-%02d-%s%04d.png'%(mode,j,k,t));b=a.with_suffix('.json')
 if a.exists()and b.exists():continue
 sc=O if k in ('MO','PO','OA')else S
 if k in ('MO','MC'):
  layer='Maple portrait · wing to first fork'if k=='MO'else'Maple portrait · first fork to crown'
 elif k in ('PO','PL','QC'):
  layer='Whole origin portrait'if k=='PO'else'Whole maple portrait'
 elif k=='OA':layer='Above the soil'
 else:layer=next(q.name for q in sc.view_layers if q.use and q.name not in ('Whole maple portrait','Maple portrait · first fork to crown'))
 # All these stills need only this original/opt-in photography layer. An
 # unrelated graph of the rest of the same tree must not evaluate twice,
 # notably when the fully rendered spring flower actors first appear.
 for v in list(sc.view_layers):
  if v.name!=layer:sc.view_layers.remove(v)
 W.scene=sc
 W.view_layer=sc.view_layers[layer];W.view_layer.use=True
 prefix={'MO':N+'MO ·','MC':N+'MC ·','QC':N+'MC ·','PO':'Still Under the Sky | PO ·','PL':'Still Under the Sky | PL ·',
        'OA':'Where the Wing Fell | OA ·','F':'F ·'}[k]
 sc.camera=next(q for q in sc.objects if q.type=='CAMERA'and q.name.startswith(prefix))
 sc.frame_set(t);r=sc.render
 x,y,n=(280,606,4)if mode=='trial'else (294,636,3)if mode.startswith('wind')else(720,540,6)if k in ('F','OA')else(390,844,7)
 r.resolution_x,r.resolution_y,sc.cycles.samples=x,y,n;r.filepath=str(a)
 print('CLEARING RENDER START',mode,j,k,t,flush=True)
 start=time.monotonic()
 bpy.ops.render.render(write_still=True)
 data=a.read_bytes();assert data.startswith(b'\x89PNG\r\n\x1a\n')
 end=8;q=[data[:8]]
 while end<len(data):
  size,key=struct.unpack_from('>I4s',data,end);now=end+12+size;v=data[end+8:now-4]
  assert struct.unpack_from('>I',data,now-4)[0]==zlib.crc32(key+v)
  if key not in (b'tEXt',b'zTXt',b'iTXt')or v.split(b'\0',1)[0]not in (b'File',b'Hostname'):q.append(data[end:now])
  end=now
 if sum(map(len,q))!=len(data):a.write_bytes(b''.join(q))
 ob=sc.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
 b.write_text(json.dumps(dict(camera=k,frame=t,scene=sc.name,view=layer,label=cue,resolution=[x,y],ortho=ob.data.ortho_scale,lens=ob.data.lens,
   world=[list(q)for q in ob.matrix_world],fstop=ob.data.dof.aperture_fstop,use_dof=ob.data.dof.use_dof,exposure=sc.view_settings.exposure,samples=n,excluded_other_photo_layers_in_unsaved_render=True,elapsed=round(time.monotonic()-start,3)),indent=2))
 print('CLEARING FRAME',mode,j,k,t,round(time.monotonic()-start,2),flush=True)
