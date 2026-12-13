"""Create a temporary Blender profile study with the approved Verge under the actual tree.
No edits are written to either input. Run with -- /path/to/Anuxeve-Verge-Front.blend /path/to/fonts /output [test or editor]"""
import bpy,sys,json,math,hashlib
from mathutils import Vector as V,Matrix
from pathlib import Path
from math import pi,sin,cos
argv=sys.argv[sys.argv.index('--')+1:]
verge=Path(argv[0]).resolve();fdr=Path(argv[1]).resolve();out=Path(argv[2]).resolve();out.mkdir(parents=True,exist_ok=True)
test='test' in argv;editor='editor'in argv
S=bpy.context.scene;D=bpy.data;src=Path(bpy.data.filepath)
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before=[h(verge),h(src)]
assert before[0]=='741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476'
with D.libraries.load(str(verge),link=False)as (a,b):
 b.collections=[c for c in a.collections if c.startswith('VERGE')]
bank=b.collections[0];S.collection.children.link(bank)
D.collections['80 | Removable ground and forest litter'].hide_render=True
root=D.objects.new('Verge | placement only',None);S.collection.objects.link(root)
for o in bank.all_objects:
 if not o.parent:o.parent=root
fonts=[]
for name in ['DMSans_400Regular.ttf','DMSans_700Bold.ttf']:
 fonts.append(D.fonts.load(str(fdr/name))if (fdr/name).exists()else D.fonts[0])
mats=[]
for i,c in enumerate([(1.43,1.346,1.277),(.0017,.0029,.0020),(.013,.021,.018),(.003,.23,.077),(1.19,1.09,.96),(1.47,1.47,1.47),(.84,.637,.438),(.06,.112,.092),(.202,.29,.26),(.59,.704,.53)]):
 m=D.materials.new('Print | %d'%i);m.use_nodes=True;m.diffuse_color=(*c,1.)
 ns=m.node_tree.nodes;wire=m.node_tree.links.new
 ink=ns.new('ShaderNodeEmission');ink.inputs[0].default_value=(*c,1)
 wire(ink.outputs[0],ns['Material Output'].inputs[0]);mats.append(m)
 if i==8:
  tex=ns.new('ShaderNodeTexCoord');noi=ns.new('ShaderNodeTexNoise');noise=ns.new('ShaderNodeValToRGB')
  noi.inputs['Scale'].default_value=2.9;noi.inputs['Detail'].default_value=1.74
  noise.color_ramp.elements[0].position=.16;noise.color_ramp.elements[0].color=(.026,.102,.084,1)
  noise.color_ramp.elements[1].position=.86;noise.color_ramp.elements[1].color=(.39,.45,.22,1)
  wire(tex.outputs['Generated'],noi.inputs['Vector']);wire(noi.outputs[0],noise.inputs[0]);wire(noise.outputs[0],ink.inputs[0])
def layout(c,w,h):
 ui=D.collections.new('Reference layout | %d'%w);S.collection.children.link(ui)
 px=c.data.ortho_scale/h;factor=w/390
 boxes=[]
 def show(dat,x,y,a,z):
  o=D.objects.new('Interface',dat);ui.objects.link(o);dat.materials.append(mats[a])
  o.location=c.matrix_world@V(((x-w/2)*px,(h/2-y)*px,-z));o.rotation_euler=c.rotation_euler
  o.visible_shadow=False;o.visible_glossy=False;o.visible_diffuse=False;o.visible_transmission=False;o.visible_volume_scatter=False
  return o
 def label(x,y,t,size,a=1,em=False,align='LEFT',limit=0):
  dat=D.curves.new('Type | '+t,'FONT');dat.font=fonts[int(em)];dat.body=t;dat.align_x=align;dat.align_y='CENTER';dat.size=size*px*factor*1.30;dat.resolution_u=6
  ob=show(dat,x,y,a,2);ob.name='Label | '+t
  bpy.context.view_layer.update()
  width=ob.dimensions.x/px
  if limit and width>limit:ob.scale=(limit/width,)*3;width=limit
  boxes.append((t,round(x,2),round(y,2),round(width,2)))
  return ob
 def flat(x,y,pts,m,depth):
  dat=D.meshes.new('Plane');dat.from_pydata([(a*px,-b*px,0)for a,b in pts],[],[tuple(range(len(pts)))])
  return show(dat,x,y,m,depth)
 def rect(x,y,l,g,m,z=3):return flat(x,y,[(0,0),(l,0),(l,g),(0,g)],m,z)
 def oval(x,y,a,b,m,z=3):
  return flat(x,y,[(a*cos(i*pi/48),b*sin(i*pi/48))for i in range(96)],m,z)
 def pill(x,y,l,d,m,z=3):
  rect(x+d/2,y,l-d,d,m,z);oval(x+d/2,y+d/2,d/2,d/2,m,z-.025);oval(x+l-d/2,y+d/2,d/2,d/2,m,z-.025)
 # Top, avatar seam and the left-aligned information column follow the supplied reference.
 rect(-4,-4,w+8,h+8,0,36);rect(-3,.038*h,w+6,.266*h,8,34.5)
 rect(-2,-2,w+4,.039*h+2,5,3.8)
 label(.045*w,.019*h,'9:16',14.6,1,True)
 for i in range(4):rect(w*(.854+.0095*i),h*.024-(i+1)*2.14*factor,2.2*factor,(i+1)*2.14*factor,1)
 pill(.91*w,h*.019-4.45*factor,17.8*factor,8.9*factor,1);rect(.955*w,.019*h-1.7*factor,1.6*factor,3.4*factor,1)
 a=.15*w;b=.304*h;r=.114*w
 oval(a,b,r,r,5,3.8);oval(a,b,r*.914,r*.914,4,3.77)
 oval(a,b-.17*r,r*.356,r*.414,6,3.71);oval(a,b+.44*r,r*.53,r*.31,6,3.62)
 label(.286*w,.327*h,'User Name',18.,1,True,limit=w*.32)
 label(.286*w,.354*h,'Name',13.7,2)
 for x,t,width in [(.058,'Info',.093),(.184,'Posts',.114),(.327,'Collection',.19),(.54,'Achievements',.21)]:label(x*w,.394*h,t,13.8,3 if t=='Info'else 1,t=='Info',limit=w*width)
 pill(.05*w,.41*h,.086*w,1.75*factor,3)
 label(.078*w,.445*h,'Profile Info',17,1,True)
 label(.078*w,.471*h,'User Profile Stuff',13.9,2)
 extent=min(.883,1.-w/h*.235)
 for i,t in enumerate(['Profile Details','Bio','User Stats','Posts / activity','Social Links','Profile Widgets','Saved Items','Achievements','Settings','Notifications','Privacy']):
  label(w*.078,h*(.51+i*(extent-.51)/10.),t,13.75,1)
 pill(.375*w,h-12*factor,.25*w,4*factor,5)
 if editor:
  # A translucent feather along the text column, in camera space. No clipping of the
  # source tree or the Verge. Leave the right-hand trunk, entire header and foot visible.
  shade=rect(0,.304*h,w,h*(.925-.304),0,5.3)
  shade.name='Reading light | foliage behind type'
  mat=mats[0].copy();mat.name='Feathered paper | portrait motion only'
  shade.data.materials[0]=mat
  nt=mat.node_tree;ns=nt.nodes;link=nt.links.new
  def connect(a,b):
   if isinstance(a,(float,int)):b.default_value=a
   else:link(a,b)
  def calc(op,a,b):
   n=ns.new('ShaderNodeMath');n.operation=op
   connect(a,n.inputs[0]);connect(b,n.inputs[1]);return n.outputs[0]
  def sweep(vec,start,finish):
   n=ns.new('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP';n.clamp=True
   link(vec,n.inputs[0]);n.inputs[1].default_value=start;n.inputs[2].default_value=finish
   return n.outputs[0]
  tex=ns.new('ShaderNodeTexCoord');sep=ns.new('ShaderNodeSeparateXYZ');link(tex.outputs['Generated'],sep.inputs[0])
  x=sep.outputs[0]
  y=calc('SUBTRACT',.925,calc('MULTIPLY',.621,sep.outputs[1]))
  a=calc('MULTIPLY',sweep(x,.71,.543),sweep(y,.434,.371))
  b=calc('MULTIPLY',sweep(x,.855,.75),calc('MULTIPLY',sweep(y,.323,.387),sweep(y,.454,.400)))
  g=calc('MULTIPLY',sweep(x,.671,.39),sweep(y,.925,.895))
  opacity=calc('MAXIMUM',calc('MAXIMUM',a,b),g)
  tr=ns.new('ShaderNodeBsdfTransparent');mix=ns.new('ShaderNodeMixShader')
  link(opacity,mix.inputs[0]);link(tr.outputs[0],mix.inputs[1]);link(ns.get('Emission').outputs[0],mix.inputs[2]);link(mix.outputs[0],ns['Material Output'].inputs[0])
 return ui,boxes
S.view_settings.view_transform="Standard";S.view_settings.look="None";S.view_settings.exposure=-.55;S.render.resolution_percentage=100;S.cycles.samples=3 if test else 8;S.cycles.max_bounces=2;S.cycles.use_denoising=True;S.render.use_persistent_data=True;S.cycles.filter_width=1.05
result={}
for w,hgt in ([(390,844)] if test or editor else [(360,640),(390,844),(430,932)]):
 c=D.objects[f'Profile | {w} × {hgt}'];S.camera=c
 scale=c['ground_scale'];root.scale=(scale,)*3;root.rotation_euler.z=math.radians(c['yaw_deg']);root.location.z=.022/math.cos(math.radians(16))
 S.render.resolution_x=w*(1 if test else 2);S.render.resolution_y=hgt*(1 if test else 2)
 S.frame_set(440);ui,boxes=layout(c,w,hgt)
 result[str(w)]={'height':hgt,'ground_scale':scale,'labels':boxes}
 if editor:
  # Convert only the illustrative labels into editable outlines, so the optional native
  # portrait has no dependency on installed fonts, linked records or network services.
  p=out/'Yoshino-Wind-Profile.blend';assert not p.exists()
  bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
  labels=[]
  for ob in list(ui.objects):
   if ob.type!='FONT':continue
   me=D.meshes.new_from_object(ob.evaluated_get(g),preserve_all_data_layers=True,depsgraph=g)
   labels.append((ob,me,ob.matrix_world.copy(),ob.name))
  for ob,me,t,name in labels:
   prev=ob.data;D.objects.remove(ob,do_unlink=True)
   if not prev.users:D.curves.remove(prev)
   mesh=D.objects.new(name,me);ui.objects.link(mesh);mesh.matrix_world=t
   mesh.visible_shadow=False;mesh.visible_glossy=False;mesh.visible_diffuse=False;mesh.visible_transmission=False;mesh.visible_volume_scatter=False
  for fo in fonts:
   if fo.name!='Bfont':D.fonts.remove(fo,do_unlink=True)
  S.render.filepath='//Profile/Yoshino-';S.render.resolution_percentage=50
  S.name='Yoshino | Native 390 portrait'
  S['study_note']='Temporary portrait illustration. Labels are editable outlines, not a live profile. The tree and approved grass are independent collections.'
  S['study_scene_source_sha256']=before[1];S['grass_source_sha256']=before[0]
  guide=D.texts['READ ME • Yoshino'];old=guide.as_string();guide.clear()
  guide.write('PROFILE CAMERA   /   390 × 844\nFrame 440 is full bloom. F12 renders the profile. Switch resolution percentage to 100 for 2×.\n'+S['study_note']+'\nThe original ground is hidden in 80. The appended Verge foreground and Reference layout are separate.\n\n'+old)
  S.frame_set(440);bpy.context.view_layer.update();bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
  print('EDITOR',p.name,len(labels),h(p),flush=True)
  break
 for f in ([440]if test or w!=390 else [440,514,625]):
  S.frame_set(f);S.render.filepath=str(out/f'Profile-{w}-{f}.png')
  bpy.ops.render.render(write_still=True)
 ui.hide_render=True
assert before==[h(verge),h(src)]
(out/'layout.json').write_text(json.dumps(result,indent=2))
