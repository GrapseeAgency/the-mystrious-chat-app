"""Read a sealed native tree back in Blender; sample actual geometry and render exact native evidence."""
import array, hashlib, json, math, os, sys
from pathlib import Path
import bpy
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]; base=Path(bpy.data.filepath)
R=json.loads(base.with_suffix('.author.json').read_text()); S=bpy.context.scene; D=bpy.data
with base.open('rb')as p:dig=hashlib.file_digest(p,'sha256').hexdigest()
assert R['sha256']==dig and not D.libraries
assert S.frame_start==1 and S.frame_end==840 and R['full_profile_camera']==S.camera.name
assert len([c for c in D.objects if c.type=='CAMERA'])==6
def ring(o,d,g):
 o=o.evaluated_get(g);v=o.data.vertices;n=13 if d<=2 else 9;k=11 if d<=1 else 7
 assert len(v)==n*k
 a=[]
 for i in range(n):
  a.append(sum((o.matrix_world@v[i*k+j].co for j in range(k)),Vector((0,0,0)))/k)
 return a
def point(list0,t):
 s0=t*(len(list0)-1);i=min(len(list0)-2,int(s0));p=list0[i].lerp(list0[i+1],s0-i);return p
def sketch(path):
 w={}
 for row in R['stable_axis_history']:
  n=D.objects[row['native_object']]
  assert int(n['Parent axis ID'])==(row['parent']if row['parent'] is not None else -1)
  assert abs(float(n['Fixed parent material station'])-row['parent_station'])<2.e-7
  assert n.data.shape_keys and not n.data.shape_keys.use_relative
  w[row['id']]=(row,n)
 assert min(w)==0 and all(row['parent'] is None or row['parent']<i for i,(row,o) in w.items())
 A=R['species'].startswith('Albizia'); witnesses={}
 slots=(30,175,380,534 if A else 510,594,666,738 if A else 774,822)
 cohorts={k:[(z,D.objects[z['name']])for z in R[n]]for k,n in (
  ('leaves','leaf_anchor_witnesses'),('flowers','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses'))}
 depth={0:0}
 for i,(z,_)in w.items():
  if i:depth[i]=depth[z['parent']]+1
 for f in slots:
  S.frame_set(f);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get();st={}
  woody=[(i,z,n)for i,(z,n)in w.items()if not n.hide_render and z['born']<=f]
  a=ring(D.objects[w[0][0]['native_object']],0,g)
  for mode,pool in cohorts.items():
   active=[(v,n)for v,n in pool if not n.hide_render and n.scale[0]>.06 and v['axis'] in w and w[v['axis']][0]['born']<=f]
   points=[]
   for z,n in active[::max(1,len(active)//34)]:
    i=z['axis'];an=w[i][1]
    if an.hide_render:continue
    v=ring(an,depth[i],g)
    e=n.evaluated_get(g); seat=point(v,z['station'])
    # This is the discretized radius-axis witness, not a proof every ground or adjacent leaf is collision free.
    points.append((e.matrix_world.translation-seat).length*1000.)
   st[mode]=dict(visible_geometry_count=len(active),sampled_attachment_count=len(points),worst_attachment_axis_residual_mm=max(points,default=0.0))
  witnesses[f]=dict(living_wood_axis_count=len(woody),trunk_tip_m=a[-1].z,stem_root_z_m=a[0].z,
   portrait_ortho_scale_m=S.camera.data.ortho_scale,organs=st)
 assert witnesses[30]['living_wood_axis_count']<witnesses[175]['living_wood_axis_count']<witnesses[380]['living_wood_axis_count']
 assert witnesses[30]['trunk_tip_m']<witnesses[175]['trunk_tip_m']<witnesses[380]['trunk_tip_m']
 assert witnesses[slots[3]]['organs']['flowers']['visible_geometry_count']>100
 assert witnesses[594]['organs']['leaves']['visible_geometry_count']>120
 assert witnesses[738 if A else 774]['organs']['leaves']['visible_geometry_count']<.25*witnesses[594]['organs']['leaves']['visible_geometry_count']
 out=dict(native_master_sha256=dig,stock_version=bpy.app.version_string,scientific_basis=R['species'],native_identity_status=R['status'],
  source_counts=R['summary'],true_native_sample_frames=list(slots),source_owns_textures_and_geometry=True,geometry_witnesses=witnesses,
  scope='Stock native world evaluation, not inferred stills. Real root and shared persistent tree, separate seasonal foliage/flower/fruit pose measurements. Far from the camera, organ scale thresholds exclude latent objects. Reported radius-axis residuals include polygonal and sampled station approximation; no full-scene collision or app check.')
 with Path(path).open('x')as p:p.write(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 print('NATIVE REOPEN AND GROWTH PASS',R['species'],json.dumps(witnesses),flush=True)
if args[0]=='audit':
 sketch(args[1])
else:
 out=Path(args[1]);o=args[2]
 for q in args[3:]:
  f=int(q);S.frame_set(f);bpy.context.view_layer.update()
  S.camera=D.objects[o]if o!='profile'else D.objects[R['full_profile_camera']]
  S.camera.data.dof.use_dof=False;S.render.resolution_x=360;S.render.resolution_y=612
  S.cycles.samples=10;S.cycles.use_denoising=True;S.cycles.seed=579
  S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.film_transparent=False
  z=out/(('profile'if o=='profile'else 'macro')+'-%04i.png'%f);assert not z.exists();S.render.filepath=str(z)
  bpy.ops.render.render(write_still=True)
  with z.open('rb')as p:hh=hashlib.file_digest(p,'sha256').hexdigest()
  with z.with_suffix('.json').open('x')as p:p.write(json.dumps(dict(native_sha256=dig,camera=S.camera.name,frame=f,file=z.name,sha256=hh,stock=bpy.app.version_string,renderer='Cycles',size=[360,612]),ensure_ascii=False,indent=2)+'\n')
  print('EXACT NATIVE IMAGE',f,z,hh,flush=True)
