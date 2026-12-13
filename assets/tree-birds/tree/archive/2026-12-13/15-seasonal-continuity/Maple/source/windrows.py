"""Windrows | From the moving leaf in One Bark to the grass and the following spring.
Use the archived One Bark file and a new name for the destination. No handlers or caches.
"""
from pathlib import Path
import hashlib,json,bpy,sys,numpy as np
from mathutils import Vector as V
here=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(here))
from shelter import Meadow,rollout
D=bpy.data;C=D.collections;s=bpy.context.scene
src=Path(D.filepath).resolve();dst=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert src!=dst and not dst.exists()
assert len([o for o in C['Source woody axes'].objects])==2889 and s['sleeve_fits']==84
pin=hashlib.sha256(src.read_bytes()).hexdigest()
assert pin=='f1e517fe58683d129e1d78621824d3f68c38080e7d0dcee735a7e04074e136e1'
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.edit.use_global_undo=False
s['starting_commit']='4c786797b60d79a737ec65b3dea40b87efcac4b3'
s['parent_maple_sha256']=pin
s.name='Maple | Windrows'
def log(*a):print('MEADOW',*a,flush=True)
def attach(g,n,k,value):
    if hasattr(value,'node'):g.links.new(value,n.inputs[k])
    elif value is not None:n.inputs[k].default_value=value
def new(g,kind,name,x,y):
    n=g.nodes.new(kind);n.name=n.label=name;n.location=(x,y);return n
def op(g,kind,a,b,name,x,y):
    n=new(g,'ShaderNodeMath',name,x,y);n.operation=kind
    attach(g,n,0,a);attach(g,n,1,b)
    return n.outputs[0]
def vec(g,kind,a,b,name,x,y):
    n=new(g,'ShaderNodeVectorMath',name,x,y);n.operation=kind
    attach(g,n,0,a);attach(g,n,'Scale' if kind=='SCALE' else 1,b)
    return n.outputs[0]
def ramp(g,a,lo,hi,start,end,name,x,y):
    n=new(g,'ShaderNodeMapRange',name,x,y);n.clamp=True;n.interpolation_type='SMOOTHSTEP'
    for ix,q in enumerate([a,lo,hi,start,end]):attach(g,n,ix,q)
    return n.outputs[0]
def blend(g,t,lo,hi,name,x,y,mode='MIX'):
    n=new(g,'ShaderNodeMixRGB',name,x,y);n.blend_type=mode
    for ix,q in enumerate([t,lo,hi]):attach(g,n,ix,q)
    return n.outputs[0]
def attr(g,tag,mode,x,y):
    n=new(g,'GeometryNodeInputNamedAttribute',tag,x,y);n.data_type=mode;n.inputs['Name'].default_value=tag
    return n.outputs['Attribute']
def sample(o,i):
    k=o.data.shape_keys.key_blocks[i];v=np.empty(len(k.data)*3,'f');k.data.foreach_get('co',v)
    return v.reshape(-1,3).astype(float)
def at(o,t):
    block=o.data.shape_keys
    p=sample(o,0)
    act=block.animation_data.action
    for i,k in enumerate(block.key_blocks):
        if i==0 or k.mute:continue
        f=act.fcurves.find(k.path_from_id('value'))
        p+=(f.evaluate(t) if f else k.value)*(sample(o,i)-sample(o,k.relative_key.name))
    return p
pal=sorted(C['07 | Inherited leaf palette · hidden in scene'].objects,key=lambda o:o.name)
assert len(pal)==19
dry=C.new('21 | In the litter · nineteen folded fans')
# The weathered membrane still carries its sculpted primary veins and
# inherited directional grain. It no longer uses the new spring colour of
# the attached blades. The old and the new leaf can therefore coexist.
mat=pal[0].data.materials[0].copy();mat.name='Windrows | a winter on the lawn'
g=mat.node_tree;N=g.nodes
def pigment(name,x,y):
    p=new(g,'ShaderNodeAttribute',name,x,y);p.attribute_type='INSTANCER';p.attribute_name=name;return p.outputs['Fac']
age=pigment('windrow_days',-3020,-11100)
lee=pigment('wr_shelter',-3020,-11350)
soft=op(g,'MULTIPLY',lee,8.,'The damper side',-2690,-11300)
weeks=op(g,'ADD',age,soft,'Frost and rain',-2470,-11170)
paper=N['Palette | living ribs'].outputs['Vector']
tips=new(g,'ShaderNodeSeparateXYZ','Out along the teeth',-3010,-11650);attach(g,tips,0,paper)
spot=new(g,'ShaderNodeTexNoise','Rain stipple',-2680,-11650)
attach(g,spot,'Vector',paper);attach(g,spot,'Scale',13.3);attach(g,spot,'Detail',4.6);attach(g,spot,'Roughness',.65)
touch=op(g,'MULTIPLY',spot.outputs['Fac'],17.,'Small patches',-2370,-11600)
side=op(g,'MULTIPLY',tips.outputs[1],8.,'First to fade',-2330,-11850)
a=op(g,'ADD',touch,side,'At the margin',-2100,-11630)
days=op(g,'ADD',a,weeks,'A stain follows a vein',-1880,-11310)
mature=ramp(g,days,14.,45.,.05,1.,'A folded rust-red edge',-1630,-11200)
ash=ramp(g,days,40.,93.,0.,.92,'Sepia at the stem',-1610,-11530)
bias=N['Object Info.001'].outputs['Random']
newfall=blend(g,bias,(.211,.005,.002,1.),(.692,.179,.012,1.),'A little of the old red',-1420,-12000)
tobacco=blend(g,bias,(.076,.018,.004,1.),(.43,.164,.033,1.),'Russet to ochre',-1220,-11500)
late=blend(g,bias,(.026,.012,.006,1.),(.144,.091,.036,1.),'After the frost',-930,-11800)
dryer=blend(g,mature,newfall,tobacco,'Under October light',-920,-11100)
russet=blend(g,ash,dryer,late,'The spring below the new leaves',-640,-11460)
mottle=blend(g,spot.outputs['Fac'],(.24,.19,.098,1),(1.35,1.1,.82,1),'Wet paper',-630,-11810)
coated=blend(g,.84,russet,mottle,'Gathered leaves',-360,-11480,'MULTIPLY')
rib=ramp(g,N['Combine palmate veins'].outputs[0],.16,.84,0.,.54,'Pale rays',-230,-11900)
unlit=blend(g,rib,coated,(.486,.221,.063,1.),'Remaining fibres',-30,-11510)
for obj in ('Principled BSDF','Translucent BSDF'):attach(g,N[obj],0,unlit)
attach(g,N['Principled BSDF'],'Roughness',.711)
stalk=pal[0].data.materials[1].copy();stalk.name='Windrows | faded petiole'
stalk.use_nodes=True
for v in stalk.node_tree.nodes:
    if v.type=='BSDF_PRINCIPLED':v.inputs['Base Color'].default_value=(.217,.061,.009,1.)
# Capture the real late-season folds at different dates. The exact same
# mesh indices and vein paths are available separately for further edits.
memos=[]
for i,o in enumerate(pal):
    co=at(o,2609+(i*3)%17)
    m=o.data.copy();m.name='After release · %02d'%i
    q=D.objects.new('Windrow · %02d'%i,m);dry.objects.link(q)
    if m.shape_keys:
        assert m.shape_keys!=o.data.shape_keys
        q.shape_key_clear()
    m.vertices.foreach_set('co',np.asarray(co,'f').ravel());m.materials[0]=mat;m.materials[1]=stalk
    m.update()
    q['from_lamina']=o.name;q['variant_id']=i;q['fold_pose']=2609+(i*3)%17
    memos.append(co)
log('preserved variants',len(memos))
# Elevate each petiole by the depth of the very same turned blade.
s.frame_set(2645)
deps=bpy.context.evaluated_depsgraph_get()
terrain=Meadow(D,deps)
log('grass',terrain.observations)
fields=sorted([o for o in s.objects if o.type=='MESH' and o.data.attributes.get('first_flush')],key=lambda o:o.name)
records={};groups={}
seed=np.random.default_rng(142518)
for o in fields:
    result=rollout(o,seed,memos,terrain);records[o.name]=result
    graph=o.modifiers[-1].node_group
    groups[graph.name]=graph
    log(o.name,result)
assert len(records)==9
s['carried_leaves']=sum(e['points']for e in records.values())
s['autumn_groundclock']='Days measured from each recorded drop, not from January. Old fans and new buds overlap.'
D.texts.new('Windrows | from a socket to turf').from_string(json.dumps(dict(observations=terrain.observations,stations=records,
    variant=[o.name for o in pal],year=180,method='Local maximum of turf vertices under the blade with distance falloff, compressed by shelter. Not collision solving.'),ensure_ascii=False,indent=2))
# Winter field. The previous cohort and the following year's unfolding
# leaf must not be mutually exclusive. Back-project the actual release
# date of each station from the last landing, including after year rollover.
winter=D.node_groups.new('Windrows | memory of the last leaf','GeometryNodeTree')
g=winter
for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Autumn',in_out=io,socket_type='NodeSocketGeometry')
start=new(g,'NodeGroupInput','Original living points',-2860,1800)
end=new(g,'NodeGroupOutput','Last year’s paper',2100,1760)
time=new(g,'GeometryNodeInputSceneTime','Clock from the tree',-3100,1260).outputs['Frame']
local=op(g,'SUBTRACT',time,1800.,'One Bark local day',-2810,1260)
year=op(g,'ADD',local,51.,'Winter threshold',-2560,1260)
release=attr(g,'abscission','FLOAT',-2930,910)
duration=attr(g,'float_days','FLOAT',-2930,580)
land=op(g,'ADD',release,duration,'Arrivals',-2600,760)
offset=op(g,'SUBTRACT',year,land,'Against the calendar',-2340,1220)
elapsed=op(g,'FLOORED_MODULO',offset,180.,'Days on the grass',-2070,1290)
settled=op(g,'SUBTRACT',local,elapsed,'Absolute landing day',-1790,1000)
lost=op(g,'SUBTRACT',settled,duration,'This blade came free',-1550,950)
born=attr(g,'first_flush','FLOAT',-1650,630)
old=attr(g,'last_flush','FLOAT',-1660,380)
alive=op(g,'GREATER_THAN',lost,born,'The shoot had opened',-1320,770)
visible=op(g,'LESS_THAN',lost,old,'Before retirement',-1320,490)
valid=op(g,'MULTIPLY',alive,visible,'Only a real cohort',-1080,630)
length=attr(g,'wr_age_limit','FLOAT',-1430,1280)
remain=op(g,'SUBTRACT',length,elapsed,'Time above the duff',-1020,1270)
retain=op(g,'GREATER_THAN',remain,0.,'Before burial',-790,1110)
living=op(g,'MULTIPLY',retain,valid,'Resting on the leaves',-530,900)
stamp=new(g,'GeometryNodeStoreNamedAttribute','Remember the arrival day',-1800,1950)
stamp.domain='POINT';stamp.data_type='FLOAT'
attach(g,stamp,'Geometry',start.outputs[0]);attach(g,stamp,'Name','windrow_days');attach(g,stamp,'Value',elapsed)
# Brief skid, a quieter return and settling beneath the tips of the turf.
# The fan does not shrink. It gradually goes below the neighbouring cover.
touch=attr(g,'wr_touch','FLOAT_VECTOR',-1930,-110)
travel=attr(g,'wr_slide','FLOAT_VECTOR',-1940,-450)
shift=ramp(g,elapsed,0.,2.19,0.,1.,'Glide along the grass',-1570,-370)
slip=vec(g,'SCALE',travel,shift,'Shift in the breeze',-1320,-220)
place=vec(g,'ADD',touch,slip,'The resting point',-1030,-155)
push=ramp(g,elapsed,0.,.49,0.,1.,'Light recoil',-1930,-870)
slow=ramp(g,elapsed,.49,1.93,1.,0.,'The bank catches it',-1670,-1020)
bow=op(g,'MULTIPLY',push,slow,'Bounce',-1390,-810)
chord=attr(g,'chord_m','FLOAT',-1470,-1240)
lift=op(g,'MULTIPLY',bow,chord,'A leaf length',-1150,-810)
hop=op(g,'MULTIPLY',lift,.189,'Brief upturn',-940,-790)
bury=ramp(g,remain,0.,12.,-.119,0.,'Bank takes the paper',-660,-1090)
# Small blades only just arrived must not start already below the turf.
window=op(g,'MULTIPLY',length,.59,'Last occupied part',-1130,-1530)
fade=op(g,'MINIMUM',window,17.,'Gradual weathering',-880,-1570)
attach(g,bury.node,2,fade)
sink=op(g,'ADD',hop,bury,'Height above the moss',-390,-760)
vertical=new(g,'ShaderNodeCombineXYZ','Free of the moving tree',-160,-700);attach(g,vertical,2,sink)
settle=vec(g,'ADD',place,vertical.outputs[0],'Bent grass',150,-270)
final=new(g,'GeometryNodeSetPosition','Over the old floor',50,1970)
attach(g,final,'Geometry',stamp.outputs[0]);attach(g,final,'Position',settle)
ang=attr(g,'ground_facing','FLOAT_VECTOR',30,225)
flip=vec(g,'SCALE',(.184,-.161,.129),bow,'Brief roll',410,-350)
pose=vec(g,'ADD',ang,flip,'Stilling',681,120)
lib=new(g,'GeometryNodeCollectionInfo','Dormant variants',551,1380)
attach(g,lib,'Collection',dry);attach(g,lib,'Separate Children',True);attach(g,lib,'Reset Children',True)
ix=attr(g,'variant','INT',485,900)
instance=new(g,'GeometryNodeInstanceOnPoints','A leaf remains after the tree moves on',1190,1820)
for sk,q in [('Points',final.outputs[0]),('Selection',living),('Instance',lib.outputs[0]),('Pick Instance',True),('Instance Index',ix),('Rotation',pose),('Scale',chord)]:
    attach(g,instance,sk,q)
attach(g,end,0,instance.outputs[0])
for gname,g in groups.items():
    N=g.nodes
    assert N.get('Live chord')and N.get('Resting point in soil')
    # The original petiole, timing, crown movement and rotation remain.
    # The old term that shrank some leaves before contact is no longer
    # responsible for ending a blade's time in the air.
    point=attr(g,'wr_touch','FLOAT_VECTOR',-1640,-3970)
    attach(g,N['Release from the moving stem'],0,point)
    phase=N['Days since release'].outputs[0];t=N['float_days'].outputs['Attribute']
    still=op(g,'LESS_THAN',phase,t,'Airborne until its own arrival',-395,159)
    attach(g,N['Live chord'],1,still)
    # A travelling wind front, with a separate light gust at the
    # moment a cluster crosses it. No movement before release or after.
    time=N['Local frame · retain the clearing calendar'].outputs[0]
    w=op(g,'MULTIPLY',time,.174,'Eddy | a wind across October',-1510,-4270)
    angle=op(g,'ADD',w,N['sway'].outputs['Attribute'],'Eddy | behind the fork',-1240,-4270)
    local=op(g,'SINE',angle,None,'Eddy | swept and returned',-965,-4280)
    free=op(g,'MULTIPLY',local,N['Math.010'].outputs[0],'Eddy | only off the branch',-727,-4310)
    x=op(g,'MULTIPLY',free,.13,'Eddy | along the opening',-497,-4280)
    hook=vec(g,'SCALE',(1.,.33,.49),x,'Eddy | an uneven arc',-257,-4270)
    current=vec(g,'ADD',N['Lateral drift'].outputs[0],hook,'A sliding current',86,-4300)
    attach(g,N['Release only after abscission'],'Offset',current)
    stain=new(g,'GeometryNodeGroup','The previous leaf is still here',1060,2850);stain.node_tree=winter
    previous=len(N['Join Geometry'].inputs[0].links)
    attach(g,stain,0,N['Group Input'].outputs[0]);attach(g,N['Join Geometry'],0,stain.outputs[0])
    assert len(N['Join Geometry'].inputs[0].links)>previous
    log('mounted',gname)
photos=C.new('22 | Beside the grass · litter views');s.collection.children.link(photos)
def camera(label,target,eye,lens,fstop,bias):
    t=V(target);p=V(eye);rot=(t-p).to_track_quat('-Z','Y')
    d=D.cameras.new(label);d.lens=lens;d.clip_start=.001;d.clip_end=65.
    d.dof.use_dof=True;d.dof.aperture_blades=8;d.dof.aperture_fstop=fstop;d.dof.focus_distance=(t-p).length+bias
    a=D.objects.new(label,d);photos.objects.link(a)
    a.rotation_mode='QUATERNION';a.rotation_quaternion=rot;a.location=p
camera('Y · Just below the bough',(.028,-.383,.093),(.683,-2.92,.962),55.,17.,-.15)
camera('Z · A fan in old grass',(.32,-.624,.028),(-.221,-.91,.29),63.,16.,-.025)
camera('AA · A pool of copper',(.47,-.38,.042),(.76,-.81,2.28),44.,16.,-.035)
camera('AB · Shelter',(.433,-.711,.031),(.27,-1.32,.123),78.,21.,-.012)
camera('AC · The last colour',(.31,-.36,.27),(-2.26,-4.62,1.67),54.,22.,-.28)
s.render.filepath='//frames/Windrows-'
for frame,label in [(2601,'The first drift'),(2619,'Below the bough'),(2635,'The lee of the bank'),(2649,'Frost in the grass'),(2670,'Two seasons together')]:
    s.timeline_markers.new(label,frame=frame)
D.texts.new('Windrows | field guide').from_string("""Under the first fork compare camera Y at 2596, 2619, 2635, 2649 and 2670. Z and AB are low views, AA looks down, AC further back.
The source station owns both its attached leaf and the earlier one below it. Change wr_touch, wr_slide, wr_shelter and wr_age_limit on it to move its resting place or exposure.
Windrows | memory of the last leaf handles the transition. The original clearance, branch, flight and bark controls remain.
Timing, the grass envelope and burial are artistic interpretations, not a physical simulation.
""")
for fname in ('shelter.py','windrows.py'):D.texts.new('Windrows | '+fname).from_string((here/fname).read_text())
s.frame_set(1);bpy.context.view_layer.update()
log('saving',s['carried_leaves'])
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
log('saved',dst.stat().st_size)

