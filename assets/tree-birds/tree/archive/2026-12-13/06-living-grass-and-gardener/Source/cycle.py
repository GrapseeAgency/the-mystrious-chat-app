"""Anuxeve / fieldwork. Start from the verified forward meadow; never overwrite it."""
from pathlib import Path
import bpy,bmesh,math,sys,os,numpy as np,random,hashlib,json,time
from mathutils import Matrix as M,Vector as V,Quaternion as Q
from mathutils.bvhtree import BVHTree
from math import sin,cos,exp,pi,tau,radians,sqrt,atan2
D=bpy.data;S=bpy.context.scene
S.render.threads_mode='AUTO';S.frame_start=1;S.frame_end=428;S.render.fps=24;S.render.fps_base=1.
args=sys.argv[sys.argv.index('--')+1:];folder=Path(args[0]).resolve();folder.mkdir(exist_ok=True,parents=True)
src=Path(bpy.data.filepath).resolve();script=Path(__file__).resolve().parent
dest=folder/'Anuxeve-Fieldwork.blend'
assert not dest.exists(),'Select a new output folder'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
incoming=sha(src);assert incoming=='741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476'
bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
S.name='Fieldwork  |  Thirst and renewal';S['Incoming SHA256']=incoming
t0=time.time();W=6.24;cx=-.366*W
def note(*args):print('FIELD',round(time.time()-t0,1),*args,flush=True)
random.seed(11247);U=random.uniform;R=random.random;pick=random.choice
def cl(t):return max(0.,min(1.,t))
def ease(t):t=cl(t);return t*t*(3-2*t)
def ramp(t,a,b):return ease((t-a)/(b-a))
def mix(a,b,u):return a+(b-a)*u
def interp(seq,f):
    if f<=seq[0][0]:return seq[0][1]
    for (a,x),(b,y) in zip(seq,seq[1:]):
        if f<=b:return mix(x,y,cl((f-a)/(b-a)))
    return seq[-1][1]
def group(name,num=4,parent=None):
    c=D.collections.new(name);(parent or S.collection).children.link(c);c.color_tag=f'COLOR_0{num}';return c
def empty(label,col,parent=None,at=(0,0,0)):
    o=D.objects.new(label,None);col.objects.link(o);o.empty_display_size=.066;o.parent=parent;o.location=at;return o
def key(o,prop,f,v):
    if prop.startswith('['):o[prop[2:-2]]=v
    else:setattr(o,prop,v)
    o.keyframe_insert(data_path=prop,frame=f)
def hide(o,start,end):
    for f,v in [(1,True),(start-1,True),(start,False),(end,False),(end+1,True)]:
        for p in ('hide_render','hide_viewport'):key(o,p,f,v)
def linear(block):
    if block.animation_data and block.animation_data.action:
        for curve in block.animation_data.action.fcurves:
            if 'hide_' in curve.data_path:continue
            for k in curve.keyframe_points:k.interpolation='LINEAR'
def inherit(o,col,parent=None):
    for c in list(o.users_collection):c.objects.unlink(o)
    col.objects.link(o);o.parent=parent
    return o
terrain=next(c for c in S.collection.children if c.name.startswith('VERGE'))
ctrlgrp=group('00    Weather and care',6,terrain)
control=empty('FIELD  /  Care · animate these values',ctrlgrp,None,(cx,1,.25));control.empty_display_type='CIRCLE';control.empty_display_size=.22
# The exposed values are editable reserve states and treatment progress, not meteorological measurements.
lanes={
'Root water':[(1,.97),(20,.95),(44,.60),(64,.29),(83,.065),(181,.065),(194,.136),(213,.29),(225,.43),(248,.87),(266,1.),(300,.968),(358,.91),(401,.88),(428,.94)],
'Food reserve':[(1,.58),(31,.54),(78,.28),(152,.26),(160,.39),(174,.87),(214,.94),(272,.87),(305,.74),(392,.59),(428,.55)],
'Days uncut':[(1,0.),(43,.055),(88,.086),(213,.086),(235,.105),(259,.26),(289,.77),(304,1.),(398,1.),(399,0.),(428,.015)],
'Under leaves':[(1,0.),(38,.01),(57,.37),(75,.94),(121,1.),(140,.94),(210,.84),(253,.59),(276,.34),(302,.03),(390,0.)],
'Rain sheen':[(1,0.),(176,0.),(191,.29),(209,.61),(222,.79),(242,.32),(276,0.)],
'Mower X':[(1,-6.6),(308,-6.6),(396,1.7),(398,1.7),(399,1.7),(420,1.7),(421,-6.6),(428,-6.6)],
'Trim strength':[(1,0.),(308,1.),(398,1.),(418,.18),(423,0.)],
'Breeze phase':[(1,0.),(104,8.7),(212,17.2),(302,24.3),(403,34.0),(428,35.6)]}
for title,seq in lanes.items():
    low,high=(-8.,4.) if title=='Mower X' else (0.,80.) if title=='Breeze phase' else (0.,1.)
    path='["'+title+'"]';control[title]=float(seq[0][1]);control.id_properties_ui(title).update(min=low,max=high,soft_min=low,soft_max=high,description='Animated field response. Change this channel in the Graph Editor.')
    for f,val in seq:key(control,path,f,float(val))
linear(control)
manual=empty('FIELD  /  Manual overrides · select me',ctrlgrp,None,(cx+.41,1,.25))
manual.empty_display_type='SPHERE';manual.empty_display_size=.139
manual['Use overrides']=0.
manual.id_properties_ui('Use overrides').update(min=0.,max=1.,description='0 = animated care story, 1 = your manual field conditions. For manual edits, use the empty verge at frame 1.')
for title in ('Root water','Food reserve','Days uncut','Under leaves','Trim strength','Mower X','Rain sheen'):
    low,high=(-7.,2.) if title=='Mower X' else (0.,1.)
    manual[title]=float(lanes[title][0][1]) if title!='Mower X' else 1.6
    manual.id_properties_ui(title).update(min=low,max=high,description='Live growth parameter. Set Use overrides to 1 and inspect the verge at frame 1.')

for f,label in [(1,'Established'),(24,'Falling leaves'),(52,'Thirst'),(85,'Thinning under litter'),(93,'Rake'),(143,'Feed'),(175,'Water the verge and roots'),(226,'New shoots'),(272,'Uncut'),(304,'Overgrown'),(309,'Mow'),(399,'Tidy'),(428,'Regrowth')]:
    S.timeline_markers.new(label,frame=f)
def value_driver(socket,name):
    fc=socket.driver_add('default_value');driver=fc.driver;driver.type='AVERAGE'
    v=driver.variables.new();v.name='signal';v.type='SINGLE_PROP';v.targets[0].id=control;v.targets[0].data_path='["'+name+'"]'
    if name!='Breeze phase':
        driver.type='SCRIPTED'
        for label,keyname in [('manual','Use overrides'),('alternate',name)]:
            var=driver.variables.new();var.name=label;var.type='SINGLE_PROP';var.targets[0].id=manual;var.targets[0].data_path='["'+keyname+'"]'
        driver.expression='signal*(1-manual)+alternate*manual'
def body(id):return next(o for o in terrain.all_objects if o.name.startswith('%02d   /'%id))
ground=[BVHTree.FromObject(body(i),bpy.context.evaluated_depsgraph_get()) for i in [1,15]]
def land(x,y):
    z=-1.1
    for b in ground:
        p=b.ray_cast((x,y,1.0),(0,0,-1.))[0]
        if p is not None:z=max(z,p.z)
    return z
def imprint(x,y):
    return np.clip(1.345*np.exp(-((x+2.63)/.70)**2-((y+.83)/.92)**2)+.66*np.exp(-((x+1.72)/.41)**2-((y+.47)/.67)**2)+.14*np.cos(y*14)*np.sin(x*11),0,1)
g=D.node_groups.new('FIELD  /  Rooted response · moisture, cover, mowing','GeometryNodeTree')
g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
def node(kind,label,x,y):
    o=g.nodes.new(kind);o.location=(x,y);o.label=label;o.name=label;return o
def seti(sock,x):
    if isinstance(x,bpy.types.NodeSocket):g.links.new(x,sock)
    else:sock.default_value=x
def mathnode(op,a,b=None,name=None):
    o=node('ShaderNodeMath',name or op,0,0);o.operation=op;seti(o.inputs[0],a)
    if b is not None:seti(o.inputs[1],b)
    return o.outputs[0]
def plus(a,b):return mathnode('ADD',a,b)
def minus(a,b):return mathnode('SUBTRACT',a,b)
def mul(a,b):return mathnode('MULTIPLY',a,b)
def clamp(v):return mathnode('MINIMUM',1.,mathnode('MAXIMUM',0.,v))
def channel(title):
    o=node('ShaderNodeValue',title,0,0);value_driver(o.outputs[0],title);return o.outputs[0]
def vec(op,a,b):
    o=node('ShaderNodeVectorMath',op,0,0);o.operation=op;seti(o.inputs[0],a);seti(o.inputs[3 if op=='SCALE' else 1],b);return o.outputs[0]
def xyz(pos):
    o=node('ShaderNodeSeparateXYZ','Split',0,0);seti(o.inputs[0],pos);return o.outputs[:]
def join(x,y,z):
    o=node('ShaderNodeCombineXYZ','Displacement',0,0);seti(o.inputs[0],x);seti(o.inputs[1],y);seti(o.inputs[2],z);return o.outputs[0]
def attr(k,ty):
    o=node('GeometryNodeInputNamedAttribute',k,0,0);o.data_type=ty;o.inputs['Name'].default_value=k;return o.outputs['Attribute']
def tint(original,target,f,label):
    o=node('ShaderNodeMixRGB',label,0,0);seti(o.inputs[0],f);seti(o.inputs[1],original);seti(o.inputs[2],target);return o.outputs[0]
geo=node('NodeGroupInput','Rooted meshes',0,0).outputs['Geometry']
water,food,age,mat,wet,cutoff,trim,phase=[channel(q) for q in lanes]
root=attr('Root site','FLOAT_VECTOR');rx,ry,rz=xyz(root)
wgt,shade,stress=xyz(attr('Habitat','FLOAT_VECTOR'))
pos=node('GeometryNodeInputPosition','Rest position',0,0).outputs[0]
delta=vec('SUBTRACT',pos,root);dx,dy,z=xyz(delta)
# Water deficit depends on local resilience. Covered patches stay damaged until the mat decays.
dry=clamp(plus(mul(minus(1.,water),stress),mul(shade,mat)))
dormant=clamp(mul(minus(dry,.76),4.35))
tall=mul(mul(mul(wgt,age),mul(water,plus(.26,mul(1.24,food)))),minus(1.,dry))
scale=mul(plus(1.,mul(1.65,tall)),minus(minus(1.,mul(.294,dry)),mul(.405,dormant)))
grow=mul(scale,z)
sweep=mul(trim,clamp(mul(minus(cutoff,rx),28.)))
cap=plus(.05,mul(wgt,.025));clipped=mathnode('MINIMUM',grow,cap)
height=plus(grow,mul(sweep,minus(clipped,grow)))
ratio=mathnode('DIVIDE',height,mathnode('MAXIMUM',.0001,z))
# The attachment line is immutable. Height reduction and bending are evaluated in blade space.
shrunk=mul(minus(1.,mul(.12,dry)),mathnode('MINIMUM',1.2,mathnode('MAXIMUM',.045,ratio)))
swish=mathnode('SINE',plus(phase,plus(mul(4.15,rx),mul(3.91,ry))))
bend=mul(mul(height,height),plus(.18,mul(.342,swish)))
shoot=join(plus(mul(dx,shrunk),bend),mul(dy,shrunk),height)
target=vec('ADD',root,shoot)
# Preserve both attachment vertices, including the fold, and keep buried bases in place.
pickpos=node('GeometryNodeSwitch','No motion at or below soil',0,0);pickpos.input_type='VECTOR'
seti(pickpos.inputs[0],mathnode('GREATER_THAN',z,.00001));seti(pickpos.inputs[1],pos);seti(pickpos.inputs[2],target);target=pickpos.outputs[0]
source=attr('Pigment','FLOAT_COLOR')
gold=vec('SCALE',(1.,.614,.224),plus(.029,mul(xyz(source)[1],1.38)))
hue=tint(source,gold,clamp(mul(dry,1.23)),'Bleached tips')
hue=tint(hue,vec('SCALE',hue,.61),wet,'Damp after watering')
save=node('GeometryNodeStoreNamedAttribute','Living pigment',0,0);save.domain='POINT';save.data_type='BYTE_COLOR'
seti(save.inputs['Geometry'],geo);save.inputs['Name'].default_value='Pigment';seti(save.inputs['Value'],hue)
place=node('GeometryNodeSetPosition','Pinned shoot growth',0,0);seti(place.inputs['Geometry'],save.outputs[0]);seti(place.inputs['Position'],target)
seti(node('NodeGroupOutput','Live verge',0,0).inputs['Geometry'],place.outputs[0])
# Backward dependency depth keeps the field graph editable.
heights={};columns={}
def depth(nd):
    if nd.name not in heights:heights[nd.name]=1+max([depth(link.from_node) for ip in nd.inputs for link in ip.links]+[-1])
    return heights[nd.name]
for nd in g.nodes:
    col=depth(nd);k=columns.get(col,0);nd.location=(col*209,-k*295);columns[col]=k+1
for nd in g.nodes:nd.location.y+=147*(columns[heights[nd.name]]-1)
rng=np.random.default_rng(4321)
def read(m):
    a=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',a);return a.reshape(-1,3)
grassIDs=[6,7,8,9,16,17,18,19,20]
def islands(m):
    links=np.empty(len(m.loops),'i');starts=np.empty(len(m.polygons),'i');m.loops.foreach_get('vertex_index',links);m.polygons.foreach_get('loop_start',starts)
    maxima=np.maximum.accumulate(np.maximum.reduceat(links,starts));begin=np.minimum.reduceat(links,starts)
    return np.concatenate([[0],begin[1:][begin[1:]>maxima[:-1]]])
total=0
sockets={}
for i in grassIDs+[12,22,10,11,13,21]:
    o=body(i);m=o.data;p=read(m)
    starts=islands(m);sizes=np.diff(np.r_[starts,len(p)])
    roots=p[starts].copy()
    if i in grassIDs:
        assert set(sizes).issubset({9,13}),(i,np.unique(sizes))
        roots=(roots+p[starts+1+(sizes==13).astype(int)])*.5;total+=len(roots)
        # In the folded blades, the two outer vertices share the exact attachment plane.
        roots[:,2]=p[starts,2]
    else:
        for a in roots:a[2]=land(*a[:2])-.017
    x,y,z=roots.T
    vigor=rng.uniform(.55,1.45,len(roots))*(1+.115*np.sin(4*x+2*y))
    susceptibility=rng.uniform(.57,1.12,len(roots))*(1+.125*np.cos(x*6-y*3.5)+.07*np.sin(y*13))
    data=np.stack([vigor,imprint(x,y),susceptibility],axis=1)
    if i not in grassIDs:data[:,0]*=.68
    if i in (12,22):
        ends=starts+sizes-1
        sockets[i]=(roots.copy(),data.copy(),p[ends].copy(),sizes)
    if i in (10,13,21):
        parent,habitat,tips,extent=sockets[22 if i==21 else 12]
        valid=np.where(extent>12 if i==13 else extent==12)[0]
        if len(valid):
            distance=np.sum((p[starts,None,:]-tips[None,valid,:])**2,axis=2)
            parent_id=valid[np.argmin(distance,axis=1)]
            roots=parent[parent_id];data=habitat[parent_id]
    for name,vals in [('Root site',roots),('Habitat',data)]:
        a=m.attributes.new(name,'FLOAT_VECTOR','POINT');a.data.foreach_set('vector',np.repeat(vals,sizes,axis=0).astype('f').ravel())
    o.modifiers.new('FIELD  /  Live canopy','NODES').node_group=g
    note(i,len(roots))
assert total==89993
S['Blades on live fields']=total
def cam(label,w,h,width,focus,angle=16):
    c=D.cameras.new(label);o=D.objects.new(label,c);next(z for z in S.collection.children if z.name.startswith('STUDIO')).objects.link(o)
    c.type='ORTHO';c.ortho_scale=width;c.display_size=.25;c.clip_end=100
    a=radians(angle);direction=V((0,-cos(a),sin(a)))
    o.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler();o.location=V(focus)+direction*18
    o['Frame W']=w;o['Frame H']=h;return o
hero=cam('00   /   Fieldwork · 1560 × 800',1560,800,6.24,(cx,0,.57))
care=cam('00   /   Care · 1200 × 920',1200,920,3.43,(-1.155,-.27,.69))
raking=cam('00   /   Litter · 1200 × 920',1200,920,3.43,(-3.135,-.55,.653))
S.camera=hero;S.render.resolution_x=1560;S.render.resolution_y=800;S.render.resolution_percentage=100;S.render.filepath='//Fieldwork.png'
for file in ['forms.py','canopy.py','gardener.py','actions.py']:
    path=script/file
    if path.is_file():exec(compile(path.read_text(),str(path),'exec'))
S.frame_set(211)
S['Rig']='FIELD | 0 for story, 1 for live custom properties on Manual overrides. No add-ons.'
bpy.context.view_layer.objects.active=manual
for o in bpy.context.selected_objects:o.select_set(False)
manual.select_set(True)
for ar in bpy.context.screen.areas:
    if ar.type=='VIEW_3D':
        st=ar.spaces.active;st.region_3d.view_perspective='CAMERA';st.region_3d.view_camera_zoom=7
        st.overlay.show_overlays=False;st.shading.type='SOLID';st.shading.color_type='VERTEX'
        st.shading.studio_light='paint.sl';st.shading.show_specular_highlight=False;st.shading.show_cavity=False
    if ar.type=='PROPERTIES':
        try:ar.spaces.active.context='OBJECT'
        except:pass
info=next(t for t in D.texts if t.name.startswith('READ ME'))
info.name='READ ME  /  Fieldwork'
info.clear();info.write('''FIELDWORK    /    A season in the verge
At frame 1, press Space for the care sequence. In the Timeline, jump to 85 (dry grass),
104 (raking), 154 (feeding), 192 (watering grass), 211 (tree roots), 260 (recovery),
304 (uncut), 356 (mowing) or 403 (short lawn). F12 gives the Cycles view.
Select the FIELD / Manual overrides object in VERGE > 00 Weather and care.
Set Use overrides to 1 at frame 1. Change Root water, Food reserve, Days uncut or Under leaves.
Mower X moves the cut front when Trim strength is nonzero. Use overrides = 0 restores the story.
The 89,993 blades retain their root sites. Each has a local growth and stress response.
Cover injury remains after leaf removal, and recovery lags watering in the timeline.
This is an authored time-lapse and an interactive art rig, not a crop or weather forecast.
The full lawn cut compresses multiple swaths into one visible pass.
STUDY contains a removable static lower trunk, not a full tree. Hide it before using a whole tree.
Select VERGE by itself to reuse the field without the human, demonstration trunk, or tools.
The front stays covered by an actual second sod volume; no image projects the grass.
''')

D.orphans_purge(do_recursive=True)
note('Saving')
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
note('Saved',dest.name,dest.stat().st_size,sha(dest))
