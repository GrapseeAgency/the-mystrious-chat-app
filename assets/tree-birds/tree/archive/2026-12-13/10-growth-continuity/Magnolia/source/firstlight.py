"""Magnolia × soulangeana / First Light. Extend the living year on top of the exact Almanac.
Blender 4.3.2. See REPRODUCE.md for the exact input. The input is never overwritten.
"""
import bpy, numpy as np, sys, math, time, hashlib, collections, json
from pathlib import Path
from mathutils import Vector as V
from math import sin, cos, pi
OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve()
OUT.mkdir(exist_ok=True,parents=True)
CHECK='72bb79a50d89495d85cb1542dee765bfec24fc4e1e9380d09d36c02dcd2e691c'
REF='3f5d78c907c66c0b7a4d6830b2bf0eca940a1c2b'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==CHECK
bpy.context.preferences.edit.use_global_undo=False
bpy.context.preferences.filepaths.save_version=0
s,bank,p=(next(sc for sc in bpy.data.scenes if sc.name.startswith(k))for k in ('01','03','04'))
assert s['Edition'].startswith('A Year at a Time')
t0=time.time()
def log(*a): print('YEARS',round(time.time()-t0,2),*a,flush=True)
g=np.random.default_rng(249004)
def ar(v,field='co'):
 q=np.empty(len(v)*3,dtype='f');v.foreach_get(field,q);return q.reshape(-1,3).astype('d')
def put(v,q,field='co'):
 assert np.isfinite(q).all(); v.foreach_set(field,np.asarray(q,dtype='f').ravel())
def attr(ob,k):
 a=ob.data.attributes[k].data;x=np.empty(len(a),dtype='f');a.foreach_get('value',x);return x.astype('d')
def xyz(ob,k):return ar(ob.data.attributes[k].data,'vector')
def add(ob,k,x):
 v=np.ndim(x)==2
 if k not in ob.data.attributes:ob.data.attributes.new(k,'FLOAT_VECTOR' if v else 'FLOAT','POINT')
 ob.data.attributes[k].data.foreach_set('vector' if v else 'value',np.asarray(x,dtype='f').ravel())
def bind(t,node,i,x):
 if isinstance(x,bpy.types.NodeSocket):t.links.new(x,node.inputs[i])
 else:node.inputs[i].default_value=x
def node(t,typ,title,x,y,*inputs):
 n=t.nodes.new(typ);n.label=n.name=title;n.location=(x,y)
 for i,v in inputs:bind(t,n,i,v)
 return n
def mathn(t,op,a,b,title,x,y):
 n=node(t,'ShaderNodeMath',title,x,y,(0,a),(1,b));n.operation=op;return n.outputs[0]
def vec(t,op,a,b,title,x,y):
 n=node(t,'ShaderNodeVectorMath',title,x,y,(0,a),(3 if op=='SCALE' else 1,b));n.operation=op
 return n.outputs['Value' if op=='DOT_PRODUCT' else 'Vector']
def att(t,key,x,y,vector=False):
 n=node(t,'GeometryNodeInputNamedAttribute',key,x,y,('Name',key))
 n.data_type='FLOAT_VECTOR' if vector else 'FLOAT';return n.outputs['Attribute']
def ramp(t,a,L,H,A,B,title,x,y):
 n=node(t,'ShaderNodeMapRange',title,x,y,(0,a),(1,L),(2,H),(3,A),(4,B));n.interpolation_type='SMOOTHSTEP';return n.outputs[0]
def mix(t,f,a,b,name,x,y,mode='MIX'):
 n=node(t,'ShaderNodeMixRGB',name,x,y,(0,f),(1,a),(2,b));n.blend_type=mode;return n.outputs[0]
def newgeom(name):
 t=bpy.data.node_groups.new(name,'GeometryNodeTree')
 t.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 t.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 return t
def keyed(socket,values):
 for f,v in values:socket.default_value=v;socket.keyframe_insert(data_path='default_value',frame=f)
def pad(fc,pairs,eased=False):
 if not pairs:return
 n=len(fc.keyframe_points);fc.keyframe_points.add(len(pairs))
 for j,(fr,val) in enumerate(pairs):
  k=fc.keyframe_points[n+j];k.co=(fr,val)
  k.interpolation='BEZIER' if eased else 'LINEAR'
  if eased:k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
 fc.update()
def calendar(year,day):return 1144+(year-2)*365+day
def relief(tbs,height,strength,distance,label):
 t=tbs.id_data;n=node(t,'ShaderNodeBump',label,1279,-521,('Height',height),('Strength',strength),('Distance',distance))
 if tbs.inputs['Normal'].links:bind(t,n,'Normal',tbs.inputs['Normal'].links[0].from_socket)
 bind(t,tbs,'Normal',n.outputs[0])
def tint(mat,pigment,glow=False):
 t=mat.node_tree
 for n in t.nodes:
  if n.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT'):bind(t,n,0,pigment)
  if glow and n.type=='BSDF_PRINCIPLED':bind(t,n,'Emission Color',pigment)
def noise(t,co,scale,detail,label,x,y):
 q=node(t,'ShaderNodeTexNoise',label,x,y,('Vector',co),('Scale',scale),('Detail',detail))
 return q.outputs['Fac']
def mat(name,col,r=.5,sheen=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF']
 bs.inputs['Roughness'].default_value=r;bs.inputs[0].default_value=(*col,1)
 bs.inputs['Sheen Weight'].default_value=sheen;return m
# Spring and autumn do not recur on an identical date. Keep the original
# summer cross section and winter boundary, and move the organ events,
# shape transitions, changes in bark and the shooting interval together.
# Preserve the two survey clocks unchanged for backward comparisons.
def yearweather(y):
    spring=round(5.3*sin(y*1.74+1.91)+3.*cos(y*2.51+.13))
    fall=round(6.8*sin(y*2.43+1.6)+1.6*cos(y*.688))
    # Leave first and last summer and the customary gallery views dated.
    if y in (2,6,14,25):spring=0
    if y in (2,25):fall=0
    return spring,fall
def rhythm(y):
    b,a=yearweather(y)
    return [(1,1),(38,38+b),(92,92+b),(145,145+b*.45),(182,182),(230,230),(265,265+a),(335,335+a),(365,365)]
def tick(y,d):
    v=np.array(rhythm(y));return float(np.interp(d,v[:,0],v[:,1]))
def retime():
    stats=collections.Counter()
    for action in list(bpy.data.actions):
        for f in list(action.fcurves):
            if f.keyframe_points[-1].co[0]<1145:continue
            # Annual and organ remapping calls for an exact inverse clock in
            # the native graphs, not a cross-fade between years.
            if 'Season • day of year' in f.data_path:
                old=[(k.co.x,k.co.y) for k in f.keyframe_points if k.co[0]<1145]
                pairs=old+[(calendar(y,t),d) for y in range(2,26) for d,t in rhythm(y)]
                f.keyframe_points.clear();pad(f,pairs)
                for k in f.keyframe_points:
                    if k.co[0] in (414.,779.,1144.) or k.co[0]>1144 and ((k.co.x-1144)%365)==0:k.interpolation='CONSTANT'
                f.update();stats["plant clocks"]+=1;continue
            # Solar orbit remains the actual calendar, independent of bud timing.
            if action.name.startswith("Raking daylight"):continue
            for k in f.keyframe_points:
                t=k.co.x
                if t<1145:continue
                y=2+int((t-1145)//365);d=t-calendar(y,0)
                k.co.x=calendar(y,tick(y,d))
            f.update()
            stats['organ channels']+=1
    return stats
schedule=retime()
log('retimed channels',schedule)
# Preserve the unbent control wood. Add a low-amplitude shared gust with
# a longer rest and a shorter recovery. Juvenile stems give a little more.
def newwind():
    t=bpy.data.node_groups['Wind • through the crown']
    v=t.nodes['Wind • strength'].outputs[0]
    strength=[(1,1.72),(11,1.66),(31,1.47),(71,1.24),(131,1.12),(231,1.0)]
    for y in range(2,26):
        q=1.+.74*np.exp(-(y-2)*.18)
        for d,x in [(1,.88),(61,.93),(115,1.04),(182,1.05),(237,.79),(287,1.17),(316,1.33),(350,.89),(365,.88)]:strength.append((calendar(y,d),q*x))
    keyed(v,strength)
    h=t.nodes['Pin root flare'].outputs[0];fixture=t.nodes['Bend'].inputs['Offset']
    original=fixture.links[0].from_socket
    phase=t.nodes['Now'].outputs['Frame']
    slow=mathn(t,'MULTIPLY',phase,.047,'Gentle gust',-2780,-1686)
    wave=mathn(t,'SINE',slow,0,'Pause',-2535,-1680)
    breeze=ramp(t,wave,-.46,.96,.12,1.,'Gust envelope',-2322,-1662)
    pos=t.nodes['Growing wood'].outputs[0]
    it=vec(t,'DOT_PRODUCT',pos,(.115,.321,.31),'Wavefront',-2581,-2186)
    lead=mathn(t,'ADD',mathn(t,'MULTIPLY',phase,.273,'Fast response',-2620,-1992),it,'Travel',-2231,-1963)
    flex=mathn(t,'SINE',lead,0,'Oscillation',-2016,-1840)
    alt=mathn(t,'COSINE',mathn(t,'MULTIPLY',lead,1.49,'Rebound',-2003,-2066),0,'Secondary',-1774,-2072)
    ease=ramp(t,h,0.,.38,0.,1.,'Anchored collar',-1495,-1767)
    main=mathn(t,'MULTIPLY',flex,breeze,'Quick flex',-1786,-1750)
    angle=mathn(t,'MULTIPLY',v,ease,'Whip bends readily',-1217,-1838)
    hand=vec(t,'SCALE',(.0058,.0022,.0005),main,'Leader gives',-1152,-1602)
    recoil=vec(t,'SCALE',(-.00095,.00111,.00031),alt,'Tip springback',-1119,-2074)
    response=vec(t,'ADD',hand,recoil,'Young wood bias',-868,-1697)
    motion=vec(t,'SCALE',response,angle,'Stem rebound',-650,-1697)
    bind(t,t.nodes['Bend'],'Offset',vec(t,'ADD',original,motion,'With the whole crown',-206,-909))
newwind()
# Existing orchard blades, five vertices per blade. A wave crosses the
# near bank; use the same gust rhythm as the leader. Two root vertices stay
# planted per blade. The foreground image used in the profile is unchanged.
def sward():
    ob=s.objects['Hummocks • 01 only']
    assert len(ob.data.vertices)==5*ob['blades']
    t=newgeom('Breeze • in the orchard grass')
    geo=node(t,'NodeGroupInput','Current meadow',-2474,435).outputs[0]
    point=node(t,'GeometryNodeInputPosition','At this blade',-2474,-104).outputs[0]
    frac=mathn(t,'MODULO',node(t,'GeometryNodeInputIndex','Vertex on blade',-2429,-434).outputs[0],5.,'Foot to tip',-2266,-422)
    knot=ramp(t,frac,1.,2.,0.,.312,'Knee',-2037,-272)
    edge=ramp(t,frac,3.,4.,0.,.688,'Tip',-2036,-617)
    weight=mathn(t,'ADD',knot,edge,'Leaf bend',-1789,-442)
    f=node(t,'GeometryNodeInputSceneTime','Day',-2344,-848).outputs['Frame']
    speed=mathn(t,'MULTIPLY',f,.273,'Same quick gust',-2132,-1149)
    q=vec(t,'DOT_PRODUCT',point,(1.711,.912,0.),'Front',-1899,-160)
    th=mathn(t,'ADD',q,speed,'Local wave',-1608,-208)
    near=mathn(t,'SINE',th,0,'Wave',-1269,-183)
    pause=mathn(t,'SINE',mathn(t,'MULTIPLY',f,.047,'Long pulse',-1858,-779),0,'Slow beat',-1577,-742)
    strength=ramp(t,pause,-.48,.93,.19,1.,'Gust over grass',-1326,-521)
    v=mathn(t,'MULTIPLY',strength,weight,'Root stays fixed',-904,-306)
    u=mathn(t,'MULTIPLY',v,near,'Yield',-634,-477)
    amt=vec(t,'SCALE',(.0157,.0062,-.0016),u,'Slow flex',-407,-405)
    put=node(t,'GeometryNodeSetPosition','Press with gust',-198,-60,('Geometry',geo),('Offset',amt))
    node(t,'NodeGroupOutput','Grass in air',58,-42,(0,put.outputs[0]))
    ob.modifiers.new('Grass • travelling breeze','NODES').node_group=t
sward()
# Tip roles belong to each year's wood, not to unrelated decorative buds.
# Until it is ready to bear a flower, a terminal carries the thinner folded
# leaf shoot for longer. It opens later than the large silky winter bud.
def winter(sc):
    pre='Field / ' if sc==s else 'Profile / '
    buds=sc.objects[pre+'Young tips'];cups=sc.objects[pre+'Early cups']
    n=len(buds.data.vertices)
    start=np.full(n,40.);end=start.copy()
    i=attr(cups,'young tip').astype(int)
    start[i]=attr(cups,'first spring');end[i]=attr(cups,'last spring')
    add(buds,'flowers from',start);add(buds,'flowers until',end)
    t=buds.modifiers[0].node_group
    age=t.nodes['Age • years'].outputs[0]
    first=att(t,'flowers from',-2326,-2114);last=att(t,'flowers until',-2327,-2418)
    dt=mathn(t,'SUBTRACT',age,first,'Supports a cup',-2087,-2116)
    span=mathn(t,'SUBTRACT',last,age,'Current shoot',-2087,-2446)
    start=ramp(t,dt,0.,.386,0.,1.,'Old enough',-1850,-2038)
    still=ramp(t,span,0.,.402,0.,1.,'Still woody',-1850,-2351)
    q=mathn(t,'MULTIPLY',start,still,'Flower bud',-1504,-2206)
    other=mathn(t,'SUBTRACT',1.,q,'Leaf bud',-1280,-2133)
    inst=next(n for n in t.nodes if n.type=='INSTANCE_ON_POINTS')
    old=inst.inputs['Scale'].links[0].from_socket
    shape=vec(t,'SCALE',(-.791,-.772,-.611),other,'Small tapered leaf buds',-941,-2173)
    wh=vec(t,'ADD',(1.,1.,1.),shape,'Fold around tip',-685,-2025)
    bind(t,inst,'Scale',vec(t,'SCALE',wh,old,'Two bud forms',-348,-2004))
    cover=t.nodes['Silvery envelope']
    day=t.nodes['Season • day of year'].outputs[0]
    prev=cover.inputs[0].links[0].from_socket
    off=mathn(t,'SUBTRACT',day,106.,'Leaf tips open in light',-1862,-2926)
    sync=mathn(t,'MULTIPLY',q,prev,'Spring flowers',-1507,-2630)
    veg=mathn(t,'MULTIPLY',other,off,'Later leaf tips',-1507,-2900)
    bind(t,cover,0,mathn(t,'ADD',sync,veg,'Change at separate times',-1262,-2802))
    # New casings should look like buttons when young, not fat buds on
    # the entire summer canopy.
    late=t.nodes['New casings']
    late.inputs[1].default_value=151.;late.inputs[2].default_value=294.
    return n
for sc in (s,p):winter(sc)
# A few of the original main and auxiliary carriers are active even
# before the first permanent arm. Keep their blades on the ground as well.
for sc,stem,pre in [(s,'','Field / '),(p,'P / ','Profile / ')]:
    for carrier in [sc.objects[stem+'Leaf • living calendar'],sc.objects[pre+'Soft terminal leaves']]:
        b=attr(carrier,'born')
        short=(b<9.05)
        flags=attr(carrier,'airborne')
        flags[short]=1.
        add(carrier,'airborne',flags)
        w=xyz(carrier,'drift');w[short,:2]*=.26 if sc==s else .13
        add(carrier,'drift',w)
# The earlier annual keys held the high-summer colour and form, but the
# smallest twenty blades never actually travelled to the floor. Preserve
# their identities and make the full path visible, in both existing poses.
def extend_nursery(sc):
    pre='Field / ' if sc==s else 'Profile / '
    o=sc.objects[pre+'Nursery flush']
    t=o.modifiers[0].node_group.copy();t.name=pre+'Stipules • first leaves in air'
    o.modifiers[0].node_group=t
    n=len(o.data.vertices)
    az=g.uniform(-pi,pi,n);r=g.uniform(.13,.54,n)
    # Shorter throws for the trained form; the orchard has room for a spiral.
    xy=np.column_stack([np.cos(az)*r+.106,np.sin(az)*r,np.zeros(n)])
    if sc==p:xy[:,:2]*=.36
    add(o,'drift',xy);add(o,'airborne',np.ones(n))
    # Preserve some blades for a few weeks in the grass. The actual final
    # trajectory stays anchored to ground height, not mature tip height.
    add(o,'rest height',g.uniform(.023,.045,n) if sc==s else g.uniform(.014,.027,n))
    w=xyz(o,'spin');a=xyz(o,'axis')
    w[:,0]=g.choice((-1.,1.),n)*2*pi-a[:,0]+g.uniform(-.122,.122,n)
    w[:,1]=-a[:,1]+g.uniform(-.109,.106,n);w[:,2]=g.uniform(-3.02,3.09,n)
    add(o,'spin',w)
    form=attr(o,'form')
    # Acropetal flushing: the outer nodes open in sequence rather than all
    # unfolding at once. Keep the mature spread by the summer key.
    shoot=attr(o,'shoot index').astype(int)
    u=attr(o,'insertion');z=np.where(shoot>=0,np.clip(u/8.,0.,1.),np.mod(u,.56)/.56)
    d=np.clip(106.+form*.579+8.8*z+g.normal(0,1.62,n),104.,126.)
    add(o,'start',d)
    add(o,'end',np.clip(279.+2.49*form+g.normal(0,2.82,n),273.,322.))
    add(o,'spring angle',g.uniform(.54,1.11,n));add(o,'veer',g.uniform(-.37,.37,n))
    add(o,'wind delay',g.uniform(-.62,.61,n));add(o,'fall duration',g.uniform(11.,15.9,n))
    ns=t.nodes;inst=next(n for n in ns if n.type=='INSTANCE_ON_POINTS')
    age=ns['Age • years'].outputs[0];day=ns['Season • day of year'].outputs[0]
    # Bend from the petiole hinge. Flatten only after the blade has grown
    # long enough; keep its base at the exact original insertion.
    dist=ns['Unfurl'].inputs[0].links[0].from_socket
    angle=att(t,'spring angle',-2411,-3693)
    dewarping=ramp(t,dist,4.,39.,1.,0.,'First leaves lean upward',-2408,-3417)
    emergence=ramp(t,dist,1.,28.,.22,1.,'Margin relaxes',-2180,-3198)
    factor=mathn(t,'MULTIPLY',dewarping,angle,'Fold at leaf base',-1919,-3571)
    dang=vec(t,'SCALE',(.226,-1.,.06),factor,'Lift and release',-1545,-3431)
    narrow=node(t,'ShaderNodeCombineXYZ','Unpleat across midrib',-1421,-3126,(0,1.),(1,emergence),(2,1.))
    old=inst.inputs['Scale'].links[0].from_socket
    gate=vec(t,'SCALE',narrow.outputs[0],old,'Living leaf size',-1126,-3048)
    bind(t,inst,'Scale',gate)
    # Local wind torque weakens as the petiole falls. In flight the blade
    # rolls about the descending tangent, then lies motionless among the grass.
    t0=ns['Detach'].outputs[0]
    bind(t,ns['Detach'],2,att(t,'fall duration',-1430,-3995))
    arc=mathn(t,'SINE',mathn(t,'MULTIPLY',t0,pi,'Descending phase',-1456,-4262),0,'Free in air',-1173,-4130)
    slope=mathn(t,'MULTIPLY',t0,13.438,'Turns in air',-1288,-4581)
    side=mathn(t,'ADD',slope,att(t,'wind delay',-1251,-4887),'Release angle',-1000,-4522)
    gust=mathn(t,'MULTIPLY',arc,mathn(t,'SINE',side,0,'Side roll',-772,-4592),'Only in flight',-470,-4458)
    roll=vec(t,'SCALE',(.75,.56,.913),gust,'Tumble',-225,-4331)
    rot=inst.inputs['Rotation'].links[0].from_socket
    bind(t,inst,'Rotation',vec(t,'ADD',vec(t,'ADD',rot,dang,'Petiole rotation',-793,-3435),roll,'Torsion throughout fall',-325,-3586))
    # There is less time to drift when the branch is only a handspan high.
    h=ns['Release elevation'].outputs['Z']
    across=ramp(t,h,.134,2.52,.42,1.,'Time aloft',-779,-5200)
    pulse=mathn(t,'MULTIPLY',arc,arc,'Settle gently',-377,-5244)
    shove=mathn(t,'MULTIPLY',att(t,'veer',-444,-5423),pulse,'Swirl',-142,-5404)
    path=ns['Release & settle'];old=path.inputs['Offset'].links[0].from_socket
    xy=node(t,'ShaderNodeCombineXYZ','Less drift on low branches',25,-4809,(0,across),(1,across),(2,1.))
    base=vec(t,'MULTIPLY',old,xy.outputs[0],'Short paths from low limbs',303,-4794)
    swing=vec(t,'SCALE',(.168,-.102,.014),shove,'Wake',262,-5236)
    bind(t,path,'Offset',vec(t,'ADD',base,swing,'Weight and wind',628,-4784))
    ns['Wind clears the ground'].inputs[1].default_value=23.
    ns['Wind clears the ground'].inputs[2].default_value=42.
    ns['Unfurl'].inputs[2].default_value=26.
    return o,t
nurseries=[extend_nursery(sc) for sc in (s,p)]
# Leaf-bearing nodes retain their existing centre and axis on every yearly
# pose. Each pair of sheaths encloses a folded blade, parts along the long
# seam and relaxes as the emerging petiole advances. A tiny pale keel on
# each scale catches grazing light. Instancing uses the original sockets.
russet=mat('Stipule • winter umber',(.191,.071,.033),.593,.25)
gold=mat('Stipule • seam',(.439,.269,.104),.601,.31)
green=mat('Stipule • new growth',(.228,.278,.061),.509,.24)
def stipule(side):
    verts=[];polys=[];inks=[];cols=11;rows=15
    for ring in range(rows):
        t=ring/(rows-1)
        for i in range(cols):
            phi=(i/(cols-1)-.5)*pi*1.057
            axial=.0241*t+.00091*cos(phi)*sin(t*pi)
            r=.00017+.00537*sin(pi*(.155+.845*t))**.751*(1.-t*.512)
            sweep=.00213*t*t
            verts.append((axial,side*r*cos(phi)+.0004*sin(pi*t),r*sin(phi)+sweep))
            idx=len(verts)-1
            if i and ring:
                ids=[idx-cols-1,idx-1,idx,idx-cols]
                polys.append(ids if side==1 else ids[::-1]);inks.append(1 if i in (1,10) else 2 if ring<6 else 0)
    me=bpy.data.meshes.new('Vegetative scale • longitudinal seam')
    me.from_pydata(verts,[],polys);me.update()
    for m in (russet,gold,green):me.materials.append(m)
    for face,ink in zip(me.polygons,inks):
        face.material_index=ink;face.use_smooth=True
    ob=bpy.data.objects.new('Stipule '+('A' if side==1 else 'B')+' • paired protection',me)
    bank.collection.objects.link(ob);ob.location=(1.265,.06*side,0.)
    hold=ob.modifiers.new('Rim • 0.11 mm','SOLIDIFY')
    hold.thickness=.00011;hold.offset=-1.
    return ob
cases=[stipule(1),stipule(-1)]
def shelve(o,t):
    ns=t.nodes
    day=ns['Season • day of year'].outputs[0];age=ns['Math.004'].outputs[0]
    size=ns['size'].outputs['Attribute']
    dt=ns['Unfurl'].inputs[0].links[0].from_socket
    winter=ramp(t,dt,-1.,13.,1.,0.,'First split',-2363,2483)
    fall=ramp(t,day,224.,305.,0.,1.,'Late buds',-2364,2173)
    show=mathn(t,'MAXIMUM',winter,fall,'Protect until split',-2029,2481)
    wt=mathn(t,'MULTIPLY',show,age,'Only existing nodes',-1632,2491)
    tip=mathn(t,'MULTIPLY',wt,size,'Size at the node',-1309,2192)
    grow=ramp(t,dt,-32.,6.,.317,1.,'Swell to show green',-2075,1960)
    w=mathn(t,'MULTIPLY',tip,mathn(t,'MINIMUM',grow,winter,'Spring swelling',-1789,1880),'Open in spring',-1447,1760)
    late=mathn(t,'MULTIPLY',fall,.317,'Next winter casing size',-2056,1613)
    a=mathn(t,'MULTIPLY',tip,late,'Small bud',-1706,1612)
    b=mathn(t,'MAXIMUM',w,a,'Seasonal scale',-1179,1812)
    active=mathn(t,'GREATER_THAN',b,.016,'Live cases',-866,1868)
    raw=ns['Group Input'].outputs[0]
    sway=node(t,'GeometryNodeGroup','Sheaths on the same moving arms',-401,2762)
    sway.node_tree=bpy.data.node_groups['Wind • through the crown']
    bind(t,sway,0,raw)
    inst=ns['Rooted to the branch']
    twist=vec(t,'ADD',ns['axis'].outputs['Attribute'],ns['Lift and release'].outputs[0],'Emergence axis',-610,2267)
    # The high season's angle should be held for next winter's pointed bud.
    bias=vec(t,'SCALE',(.14,-.811,.0),fall,'Close under next leaf',-691,1488)
    twist=vec(t,'ADD',twist,bias,'Bud tilt',-299,1942)
    part=ramp(t,dt,-2.,9.,.0,1.,'Green point emerges',-624,1173)
    use=mathn(t,'MULTIPLY',winter,part,'Seam opens',-259,1358)
    join=node(t,'GeometryNodeJoinGeometry','Young blades and stipules',2060,934,('Geometry',inst.outputs['Instances']))
    for j,ob in enumerate(cases):
        off=1 if j==0 else -1
        y=2570-j*788
        delta=vec(t,'SCALE',(.40*off,.257,-.83*off),use,'Sheath opens '+str(j),41,y)
        q=vec(t,'ADD',twist,delta,'Shell angle '+str(j),328,y-201)
        sample=node(t,'GeometryNodeObjectInfo','Scale '+str(j),754,y)
        sample.transform_space='ORIGINAL';bind(t,sample,'Object',ob)
        layer=node(t,'GeometryNodeInstanceOnPoints','Pair '+str(j),1283,y,('Points',sway.outputs[0]),('Selection',active),('Instance',sample.outputs['Geometry']),('Scale',b),('Rotation',q))
        bind(t,join,'Geometry',layer.outputs['Instances'])
    bind(t,ns['Group Output'],0,join.outputs[0]);ns['Group Output'].location=(2363,937)
for o,t in nurseries:shelve(o,t)
# A restrained ring and pale lenticels on exposed young leaders. This is a
# material response indexed by the inherited stem heights, not floating rings.
def bark():
    trunks=[s.objects['trunk'],p.objects['P / trunk']]
    for tr in trunks:add(tr,'juvenile leader',np.ones(len(tr.data.vertices)))
    m=bpy.data.materials['Bark • silver umber'];t=m.node_tree
    pos=t.nodes['Bark position'].outputs['Object'];bs=t.nodes['Principled BSDF']
    cur=bs.inputs[0].links[0].from_socket
    z=node(t,'ShaderNodeSeparateXYZ','Along the growing leader',-1630,2637,(0,pos)).outputs['Z']
    q=mathn(t,'SUBTRACT',z,.143,'First leaf',-1430,2667)
    e=noise(t,pos,19.,2.,'Irregular scar',-1527,2178)
    wobble=mathn(t,'MULTIPLY',e,.0037,'Slanted node',-1189,2280)
    knot=mathn(t,'ADD',q,wobble,'Sheath height',-972,2579)
    dist=mathn(t,'PINGPONG',knot,.026,'Stipule scar every internode',-703,2697)
    rim=ramp(t,dist,.00028,.00138,1.,.0,'Fine pale line',-449,2691)
    allow=ramp(t,z,.111,.14,0.,1.,'Above the base',-574,2259)
    scar=mathn(t,'MULTIPLY',rim,allow,'No bands on root',-236,2403)
    tangent=node(t,'ShaderNodeAttribute','Stem only',-652,1861);tangent.attribute_name='juvenile leader'
    amp=mathn(t,'SUBTRACT',1.,t.nodes['Periderm • first summers'].outputs[0],'Before older bark',-352,1958)
    gate=mathn(t,'MULTIPLY',amp,tangent.outputs['Fac'],'Stem in youth',-83,1978)
    parts=vec(t,'MULTIPLY',pos,(.86,.86,2.45),'Short pores',41,1740)
    visual=noise(t,parts,95.,2.,'Small cork patches',316,1698)
    pores=ramp(t,visual,.635,.708,.0,.85,'Pale lenticels',544,1824)
    shade=mix(t,mathn(t,'MULTIPLY',gate,e,'Warm stalk',136,2203),cur,(.147,.057,.026,1.),'New bark',433,2478)
    line=mathn(t,'MAXIMUM',scar,pores,'Pores and leaf scars',861,2403)
    high=mathn(t,'MULTIPLY',line,gate,'Fresh cork',1153,2077)
    plate=mix(t,high,shade,(.419,.296,.146,1.),'Weathered rings',1423,2443)
    tint(m,plate);relief(bs,high,.25,.00032,'Early cork')
bark()
# Swing through release, not a uniform disappearance. A detached tepal
# descends sooner from a lower branch. Surface flutter decays at grade.
def shedding():
    t=s.objects['Falling tepals • spring'].modifiers[0].node_group
    ns=t.nodes
    z=ns['Release elevation'].outputs['Z'];phase=ns['wind phase'].outputs['Attribute']
    time=ramp(t,z,.2,7.7,7.,13.6,'From the height of this branch',-1780,-3279)
    drag=mathn(t,'MULTIPLY',phase,.85,'Unequal drags',-1752,-3648)
    span=mathn(t,'ADD',drag,time,'Wind carries a light tepal',-1458,-3326)
    bind(t,ns['Float down'],2,span)
    ns['Clear'].inputs[1].default_value=17.;ns['Clear'].inputs[2].default_value=30.
    arc=ns['Arc'].outputs[0]
    twist=mathn(t,'MULTIPLY',ns['Float down'].outputs[0],12.56637,'Sails through two turns',-989,-3411)
    roll=mathn(t,'ADD',phase,twist,'Air pocket',-657,-3364)
    flutter=mathn(t,'MULTIPLY',mathn(t,'SINE',roll,0.,'Tepal beat',-451,-3402),arc,'Release then settle',-212,-3287)
    acc=vec(t,'SCALE',(.056,-.066,.014),flutter,'Secondary wave',-68,-3029)
    spin=vec(t,'SCALE',(.606,-.992,.861),flutter,'Tumble in a curl',-28,-3500)
    bind(t,ns['Wind off the branch'],'Offset',vec(t,'ADD',ns['Curved path'].outputs[0],acc,'Carry in air',204,-2677))
    bind(t,ns['Tepals in flight'],'Rotation',vec(t,'ADD',ns['Flutter axis'].outputs[0],spin,'Weight in each petal',337,-3314))
    # Keep fine terminal wood visible against the sky even when it carries
    # only a single flower. Do not alter station geometry or annual growth.
    for sc,pre in ((s,'Field / '),(p,'Profile / ')):
        o=sc.objects[pre+'Spur wood']
        q=attr(o,'wood radius')
        add(o,'wood radius',q+.00086*(1.-np.exp(-q/.0013))*np.exp(-q/.008))
shedding()
def close(name,direction,aim,w,f=12.,lens=77.):
    template=s.camera;c=template.copy();c.data=template.data.copy()
    c.animation_data_clear();c.data.animation_data_clear()
    c.name=c.data.name=name;template.users_collection[0].objects.link(c)
    for k in list(c.keys()):del c[k]
    c.data.type='PERSP';c.data.sensor_width=36.;c.data.sensor_fit='HORIZONTAL'
    c.data.lens=lens;c.data.clip_start=.001;c.data.clip_end=200.
    c.data.dof.use_dof=True;c.data.dof.focus_distance=w*lens/36.
    c.data.dof.aperture_fstop=f;c.data.dof.aperture_blades=9
    u=V(direction).normalized();c.location=V(aim)+u*c.data.dof.focus_distance
    c.rotation_euler=(-u).to_track_quat('-Z','Y').to_euler();c['Fixed field width (m)']=w
    return c
close('First summer • seedling portrait',(.589,-1,.162),(-.018,-.026,.268),.726,15.)
close('First frost • leaf fall',(.515,-1,.467),(-.016,-.048,.234),.828,15.8)
close('Whip • one distance through year four',(.265,-1,.094),(-.013,-.058,.78),2.172,8.21)
close('Grove • one distance through year ten',(-.139,-1,.031),(-.076,-.09,2.437),6.928,2.45)
close('New cups • year six',(.367,-.95,.176),(-.041,-.088,1.9),1.338,7.73)
# Study an individual petiole on an actual juvenile node, with camera
# framing independent of later tree growth.
seeds=nurseries[0][0]
shoots=attr(seeds,'shoot index');by=attr(seeds,'born');u=attr(seeds,'insertion')
sites=np.where((shoots==-1.)&(by<1.6)&(u<.401))[0]
groups=[]
for j in sites:
    point=seeds.matrix_world@V(ar(seeds.data.shape_keys.key_blocks[0].data)[j])
    ang=xyz(seeds,'axis')[j][2]+pi
    groups.append((int(j),tuple(point),float(ang),float(attr(seeds,'start')[j]),float(attr(seeds,'end')[j])))
for ix,(j,pt,az,day0,day1) in enumerate(groups):
    if ix not in (1,3,4):continue
    u=V((cos(az),sin(az),0.))
    v=V((sin(az),-cos(az),.22))
    c=close('A leaf %02d • case to blade'%j,v+u*.18,V(pt)+u*.049+V((.0,0.,.043)),.212,15.7,94.)
    c['Leaf number']=j;c['Flush (phenological day)']=day0;c['Release (phenological day)']=day1
    o=close('Split %02d • stipule'%j,v+u*.22,V(pt)+u*.010+V((0.,0.,.011)),.0702,22.8,107.)
    o['Leaf number']=j
log('First node candidates',groups)
for sc in (s,p):
    sc['Edition']='First Light / Magnolia • 01'
    sc['Previous native SHA256']=CHECK;sc['Git source']=REF
    sc['Season key']='Civil day linked to an annual early or late flush; see Year timings. Field and Profile share the year.'
    sc.frame_set(485)
    sc.timeline_markers.new('Early leaf buds',frame=calendar(2,104))
    sc.timeline_markers.new('The first flush',frame=calendar(2,129))
    sc.timeline_markers.new('Leaves in the breeze',frame=calendar(2,196))
    sc.timeline_markers.new('First fall',frame=calendar(2,306))
    sc.timeline_markers.new('A new leader',frame=calendar(3,156))
    sc.timeline_markers.new('First sparse flowers',frame=calendar(6,78))
    for y in range(2,26):
        sc.timeline_markers['%02d · Cup season'%y].frame=round(calendar(y,tick(y,77)))
        sc.timeline_markers['%02d · Turn'%y].frame=round(calendar(y,tick(y,287)))
doc={'baseline Git':REF,'prior file SHA256':CHECK,'method':'Pairs: phenological day, civil day. Interpolate the civil column onto the phase column to read plant time. Sun keeps civil time. Designed seasons, not observed weather.', 'source group':'Field / Nursery flush', 'early leaf index, first world location, azimuth, open, detach':groups,'clock':{str(y):rhythm(y) for y in range(2,26)}}
tx=bpy.data.texts.new('Year timings');tx.write(json.dumps(doc,indent=2,ensure_ascii=False)+'\n')
(OUT/'timings.json').write_text(tx.as_string())
text=bpy.data.texts['00  READ ME'];notes=text.as_string();text.clear();text.write("""MAGNOLIA × SOULANGEANA    /    First Light
01    First summer is a fixed portrait of this tree in year 2, frames 1145–1509.
      Whip holds the view through year 4. Grove holds it through year 10.
      Years follows the leader to year 25, as before. Field never moves.
04    Original trained view, now sharing the same cool and warm years.
03    Native organs now include paired stipular sheaths.
Year 2: 1248 shoots stir, 1273 leaf flush, 1326 summer, 1450 falling blades.
Year 6: 2682 sparse bloom. Final summer at 9721, winter at 9904.
The calendar below is retained. The new Year timings records the seasonal offsets.
__________________________________________________________________________________
"""+notes)
bpy.context.window.scene=s
log('Saving')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Magnolia-First-Light.blend'),compress=True)
log('All done')
