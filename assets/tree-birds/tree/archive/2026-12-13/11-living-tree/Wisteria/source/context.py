# Ephemeral, native Blender proof geometry. Reconstruct the supplied layout's
# content coordinates, without embedding the reference bitmap in this scene.
assert c.name.startswith('21 ·')
ground=Path(os.environ.get('GROUND','Anuxeve-Verge-Front.blend')).resolve()
sha=hashlib.sha256(ground.read_bytes()).hexdigest()
print('Profile ground SHA-256',sha,flush=True)
with D.libraries.load(str(ground),link=False) as (source,dest):
 dest.collections=[name for name in source.collections if name.startswith('VERGE')]
terrain=dest.collections[0];s.collection.children.link(terrain)
assert len(dest.collections)==1
root=D.objects.new('Temporary Verge alignment',None);s.collection.objects.link(root)
for obj in terrain.all_objects:
 if obj.parent is None:obj.parent=root
w,h=c['Width'],c['Height'];k=c.data.ortho_scale/h;ratio=k*w/6.24
root.scale=(ratio,)*3;root.rotation_euler.x=radians(8)
root.location.z=.028
for o in s.objects:
 if o.name.startswith('Sweep ·'):o.hide_render=True
group=D.collections.new('Reference profile mockup');s.collection.children.link(group)
col=[(3.8,3.38,3.13),(.009,.011,.009),(.025,.025,.023),(.007,.238,.068),(1.94,1.54,1.18),(12,12,12),(.751,.567,.377),(1.26,.95,.69),(1.645,1.812,1.48),(.947,1.58,1.16)]
mats=[]
for item in col:
 ma=D.materials.new('Profile ink');ma.use_nodes=True;mat=ma.node_tree
 bs=mat.nodes.new('ShaderNodeEmission');bs.inputs[0].default_value=(*item,1);mat.links.new(bs.outputs[0],mat.nodes['Material Output'].inputs[0])
 ma.cycles.emission_sampling='NONE';mats.append(ma)
fm=Path(os.environ.get('PROFILE_FONTS','/usr/share/fonts/truetype/liberation'))
fonts=[D.fonts.load(str(fm/('LiberationSans-'+x+'.ttf'))) for x in ['Regular','Bold']]
def position(dat,x,y,m,z):
 o=D.objects.new('Reference-only UI',dat);group.objects.link(o);dat.materials.append(mats[m])
 o.location=c.matrix_world@V(((x-w/2)*k,(h/2-y)*k,-z));o.rotation_euler=c.rotation_euler
 o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False;o.visible_transmission=False
 return o
def shape(x,y,pts,m,z):
 dat=D.meshes.new('Layout geometry');dat.from_pydata([(a*k,-b*k,0) for a,b in pts],[],[list(range(len(pts)))]);return position(dat,x,y,m,z)
def rect(x,y,width,height,m,z=3.5):return shape(x,y,[(0,0),(width,0),(width,height),(0,height)],m,z)
def oval(x,y,rx,ry,m,z=3):return shape(x,y,[(cos(i*pi/44)*rx,sin(i*pi/44)*ry) for i in range(88)],m,z)
def sign(x,y,text,size,m=1,bold=False,center=False):
 dat=D.curves.new('Label','FONT');dat.body=text;dat.font=fonts[int(bold)];dat.size=size*k*1.276;dat.align_x='CENTER' if center else 'LEFT';dat.align_y='CENTER';dat.resolution_u=9
 return position(dat,x,y,m,2.4)
def pill(x,y,w,h,m,z=3.6):
 rect(x+h/2,y,w-h,h,m,z);oval(x+h/2,y+h/2,h/2,h/2,m,z-.05);oval(x+w-h/2,y+h/2,h/2,h/2,m,z-.05)
rect(-2,-2,w+4,h+4,0,42);rect(-2,-2,w+4,61,5,39)
rect(-2,59,w+4,390,9,38.8)
nt=mats[9].node_tree;n=nt.nodes;lk=nt.links;em=next(z for z in n if z.type=='EMISSION')
tc=n.new('ShaderNodeTexCoord');split=n.new('ShaderNodeSeparateXYZ');lk.new(tc.outputs['Generated'],split.inputs[0])
ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(2.37,3.07,1.824,1);ramp.color_ramp.elements[1].color=(.562,1.153,.887,1)
lk.new(split.outputs[1],ramp.inputs[0]);lk.new(ramp.outputs[0],em.inputs[0])
sign(34,29,'9:16',24,1,True)
shape(638,37,[(0,0),(-13,-14),(-8,-17),(0,-18),(8,-17),(13,-14)],1,3)
shape(655,37,[(0,0),(19,-18),(19,0)],1,3)
rect(685,19,29,17,1);rect(687,21,25,13,5,3.35);rect(689,23,21,9,1,3.2);rect(715,24,2,6,1)
oval(114,450,86,86,5,3.94);oval(114,450,78,78,4,3.87)
oval(114,432,31,31,6,3.81);oval(114,443,25,31,7,3.74);oval(114,487,57,30,6,3.68)
sign(215,487,'User Name',29,1,True);sign(215,522,'Name',24,2)
for x,text in [(45,'Info'),(138,'Posts'),(245,'Collection'),(405,'Achievements')]:sign(x,584,text,25,3 if x==45 else 1,x==45)
rect(35,599,65,3,3)
sign(61,653,'Profile Info',29,1,True);sign(61,691,'User Profile Stuff',23.5,2)
for i,text in enumerate(['Profile Details','Bio','User Stats','Posts/activity','Social Links','Profile Widgets','Saved Items','Achievements','Settings','Notifications','Privacy']):
 sign(61,750+54.7*i,text,25)
pill(281,1460,191,8,5)
assert hashlib.sha256(ground.read_bytes()).hexdigest()==sha
