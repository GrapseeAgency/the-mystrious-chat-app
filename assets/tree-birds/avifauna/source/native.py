"""Blender 4.3.2: import the exact exported GLB, preserve its skin/morphs/actions,
add a separate non-export studio perch and render a true mesh portrait. Usage:
blender -b --factory-startup -t 4 --python source/native.py -- SLUG [...]
"""
import bpy,sys,math,json,pathlib
from mathutils import Vector,Matrix
ROOT=pathlib.Path(__file__).resolve().parent.parent
args=sys.argv[sys.argv.index('--')+1:]; renderonly='--portrait-only' in args;newargs=[x for x in args if not x.startswith('--')]
def clear_animation():
 for obj in bpy.data.objects:
  for owner in (obj, getattr(getattr(obj,'data',None),'shape_keys',None)):
   ad=getattr(owner,'animation_data',None)
   if ad:
    ad.action=None
    for tr in ad.nla_tracks:tr.mute=True
  if obj.type=='ARMATURE':
   for b in obj.pose.bones:b.matrix_basis=Matrix.Identity(4)
  if obj.type=='MESH' and obj.data.shape_keys:
   for key in obj.data.shape_keys.key_blocks[1:]:key.value=0.
 bpy.context.scene.frame_set(0); bpy.context.view_layer.update()
def moveTo(o,col):
 for cc in list(o.users_collection):cc.objects.unlink(o)
 col.objects.link(o)
def studio(k):
 art=ROOT/'art'/k;row=json.loads((art/'art.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.preferences.filepaths.save_version=0;sc=bpy.context.scene;sc.render.fps=24;sc.unit_settings.system='METRIC'
 res=bpy.ops.import_scene.gltf(filepath=str(art/'detail.glb'),import_pack_images=True)
 if 'FINISHED' not in res:raise Exception('glTF import failed')
 clear_animation();bb=[];forArm=[o for o in bpy.data.objects if o.type=='ARMATURE'];meshes=[o for o in bpy.data.objects if o.type=='MESH' and o.data.shape_keys]
 if len(forArm)!=1 or not meshes:raise ValueError((len(forArm),len(meshes)))
 for obj in meshes:
  for k0 in obj.bound_box:bb.append(obj.matrix_world@Vector(k0))
 rig=forArm[0]; rig.show_in_front=True;rig.data.display_type='STICK'; studio=bpy.data.collections.new('STUDIO ONLY • not part of asset');sc.collection.children.link(studio)
 L=row['artBodyLengthM'];r=row['gripRadiusM']['nominal'];seed=sum(map(ord,k)); nom=L
 def branch(name,rings,opts):
  n=15;v=[];f=[];colors=[];m=bpy.data.meshes.new(name)
  for i,(xx,y,z,rr) in enumerate(rings):
   for l in range(n):
    a=2*math.pi*l/n
    gr=1+opts*.025*math.sin(a*7+xx/L*2.3)+opts*.016*math.sin(a*3+.5)
    v.append((xx,y+rr*gr*math.cos(a),z+rr*gr*math.sin(a)))
    if i:
     A=(i-1)*n+l;B=(i-1)*n+(l+1)%n;C=i*n+(l+1)%n;D=i*n+l;f.append((A,B,C,D))
  m.from_pydata(v,[],f);m.update();o=bpy.data.objects.new(name,m);studio.objects.link(o)
  mat=bpy.data.materials.get('Field perch • walnut and lichen')
  if not mat:
   mat=bpy.data.materials.new('Field perch • walnut and lichen');mat.use_nodes=True;nt=mat.node_tree;pr=nt.nodes.get('Principled BSDF')
   pr.inputs['Roughness'].default_value=.9;tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=29;tex.inputs['Detail'].default_value=3.5;tex.inputs['Roughness'].default_value=.72
   texC=nt.nodes.new('ShaderNodeTexCoord');scale=nt.nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(.36,2.2,2.4);nt.links.new(texC.outputs['Generated'],scale.inputs[0]);nt.links.new(scale.outputs[0],tex.inputs['Vector'])
   ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.19;ramp.color_ramp.elements[0].color=(.045,.039,.030,1);ramp.color_ramp.elements[1].position=.84;ramp.color_ramp.elements[1].color=(.23,.19,.116,1);nt.links.new(tex.outputs['Fac'],ramp.inputs['Fac']);nt.links.new(ramp.outputs[0],pr.inputs['Base Color'])
   bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.18;bump.inputs['Distance'].default_value=.00024;nt.links.new(tex.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],pr.inputs['Normal'])
  o.data.materials.append(mat)
  for po in m.polygons:po.use_smooth=True
  return o
 rings=[]
 for i in range(81):
  u=-2.8+i*5.6/80;xx=L*u;outside=min(1,max(0,(abs(u)-.11)/.45));rr=r*(1+outside*(.12*math.sin(u*2)-.08*u));yy=outside*L*(.06*u+.032*math.sin(u*4));zz=-r+outside*L*(-.065*u*u+.016*u)
  rings.append((xx,yy,zz,rr))
 branch('Specimen rail • nominal foot patch',rings,1)
 # Camera crop calculated from the actual still mesh, never from a drawing or contact shape.
 low=Vector([min(p[i] for p in bb) for i in range(3)]);high=Vector([max(p[i] for p in bb) for i in range(3)])
 # Bounding-box extremes can include the undeformed wings only in basis; calculate evaluated extents for framing.
 deps=bpy.context.evaluated_depsgraph_get();points=[]
 for obj in meshes:
  ev=obj.evaluated_get(deps);me=ev.to_mesh();points.extend([ev.matrix_world@v.co for v in me.vertices]);ev.to_mesh_clear()
 direction=Vector((.92,.46,.125)).normalized()
 camdata=bpy.data.cameras.new('Portrait');cam=bpy.data.objects.new('Portrait',camdata);studio.objects.link(cam);camdata.type='ORTHO';camdata.clip_start=.001;camdata.clip_end=3
 q=(-direction).to_track_quat('-Z','Y');right=q@Vector((1,0,0));up=q@Vector((0,1,0));x=[p.dot(right) for p in points];y=[p.dot(up) for p in points]
 mid=right*((min(x)+max(x))*.5)+up*((min(y)+max(y))*.5);med=sum(p.dot(direction) for p in points)/len(points);mid+=direction*med
 cam.location=mid+direction*(L*3);cam.rotation_euler=q.to_euler();camdata.ortho_scale=max(max(x)-min(x),(max(y)-min(y))*1.29)*1.30;sc.camera=cam
 world=bpy.data.worlds.new('Field plate • ambient');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.56,.60,.64,1);world.node_tree.nodes['Background'].inputs[1].default_value=.36;sc.world=world
 for name,loc,power,size,col in [('North softbox',(.94,.74,1.32),42,1.4,(1,.91,.77)),('Sky fill',(-.71,.45,.7),22,1.25,(.77,.87,1)),('Feather rim',(-.25,-1.06,.91),50,1,(1,.90,.73))]:
  data=bpy.data.lights.new(name,'AREA');data.shape='DISK';data.energy=power*(L/.15)**2*.023;data.size=L*size;data.color=col;o=bpy.data.objects.new(name,data);studio.objects.link(o);o.location=mid+Vector(loc)*L;o.rotation_euler=(mid-o.location).to_track_quat('-Z','Y').to_euler()
 sc.render.engine='CYCLES';sc.cycles.samples=36;sc.cycles.use_denoising=False;sc.cycles.device='CPU';sc.render.threads_mode='FIXED';sc.render.threads=4;sc.render.resolution_x=640;sc.render.resolution_y=496;sc.render.resolution_percentage=100;sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=-.45;sc.render.filepath=str(ROOT/'review'/(k+'.png'))
 sc.frame_start=0;sc.frame_end=135;sc['Usage']='Review light and perch are separate. Stashed NLA clips are muted for neutral PerchStill. Activate one matching clip on BOTH armature and shape keys for playback. Export from original GLB/source.'
 sc['Asset id']=row['assetId'];sc['Source file']='detail.glb';sc['Physical length (m)']=L
 if not renderonly:
  bpy.ops.wm.save_as_mainfile(filepath=str(art/'editable.blend'),compress=True)
 bpy.ops.render.render(write_still=True);print('AVIFAUNA STUDIO',k,'meshes',len(meshes),'actions',[a.name for a in bpy.data.actions],'bones',len(rig.data.bones),'xrange',float(max(x)-min(x)),'yrange',float(max(y)-min(y)),flush=True)
for k in newargs:studio(k)

