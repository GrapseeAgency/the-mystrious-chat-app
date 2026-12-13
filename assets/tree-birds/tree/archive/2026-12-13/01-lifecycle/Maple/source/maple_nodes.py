"""Blender 4.3.2 native node and keyframe construction. No handlers or drivers."""
import bpy, math
from mathutils import Vector
from math import pi
SPRINGS=[129+180*i for i in range(5)]
FINAL=972
def seasonal(keys):
    return [(s+p,v) for s in [-51]+SPRINGS for p,v in keys]
def set_curve(o,path,keys,idx=None,kind='LINEAR'):
    # Shared actions for the very large original wood hierarchy are assigned
    # separately. Node value, transform and shape tracks remain directly editable.
    for t,val in keys:
        if idx is None:
            setattr(o,path,val);o.keyframe_insert(data_path=path,frame=t)
        else:
            getattr(o,path)[idx]=val;o.keyframe_insert(data_path=path,index=idx,frame=t)
    holder=o.id_data
    if holder.animation_data and holder.animation_data.action:
        for fc in holder.animation_data.action.fcurves:
            if fc.data_path!=o.path_from_id(path):continue
            for k in fc.keyframe_points:k.interpolation=kind
class Nodes:
    def __init__(self,nt):
        self.nt=nt
    def n(self,kind,x,y,label=''):
        n=self.nt.nodes.new(kind);n.location=(x,y)
        if label:n.label=label;n.name=label
        return n
    def put(self,node,port,val):
        sock=node.inputs[port]
        if isinstance(val,bpy.types.NodeSocket):self.nt.links.new(val,sock)
        else:sock.default_value=val
    def math(self,op,a,b,x,y,label=''):
        n=self.n('ShaderNodeMath',x,y,label);n.operation=op
        self.put(n,0,a);self.put(n,1,b);return n.outputs[0]
    def add(self,a,b,x,y,label=''):return self.math('ADD',a,b,x,y,label)
    def mul(self,a,b,x,y,label=''):return self.math('MULTIPLY',a,b,x,y,label)
    def sub(self,a,b,x,y,label=''):return self.math('SUBTRACT',a,b,x,y,label)
    def vec(self,op,a,b,x,y,label=''):
        n=self.n('ShaderNodeVectorMath',x,y,label);n.operation=op
        self.put(n,0,a);self.put(n,'Scale' if op=='SCALE' else 1,b);return n.outputs[0]
    def combine(self,a,b,c,x,y,label=''):
        n=self.n('ShaderNodeCombineXYZ',x,y,label)
        for i,t in enumerate((a,b,c)):self.put(n,i,t)
        return n.outputs[0]
    def smooth(self,value,lo,hi,x,y,a=0.,b=1.,label=''):
        n=self.n('ShaderNodeMapRange',x,y,label);n.clamp=True;n.interpolation_type='SMOOTHERSTEP'
        for i,t in enumerate([value,lo,hi,a,b]):self.put(n,i,t)
        return n.outputs[0]
    def attr(self,name,x,y,kind='FLOAT'):
        n=self.n('GeometryNodeInputNamedAttribute',x,y,name);n.data_type=kind;n.inputs['Name'].default_value=name
        return n.outputs['Attribute']
    def mix(self,f,a,b,x,y,label='',mode='MIX'):
        n=self.n('ShaderNodeMixRGB',x,y,label);n.blend_type=mode
        self.put(n,0,f);self.put(n,1,a);self.put(n,2,b);return n.outputs[0]
    def time(self,x,y,name,keys=None):
        n=self.n('ShaderNodeValue',x,y,name)
        if keys:set_curve(n.outputs[0],'default_value',keys)
        return n.outputs[0]

def annual_instances(templates,bud):
    nt=bpy.data.node_groups.new('Acer | yearly flush · flutter · release · winter buds','GeometryNodeTree')
    nt.interface.new_socket(name='Stations',in_out='INPUT',socket_type='NodeSocketGeometry')
    nt.interface.new_socket(name='Visible shoots',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    g=Nodes(nt);n=g.n
    orig=n('NodeGroupInput',-2030,1340);end=n('NodeGroupOutput',3040,1200)
    frame=n('GeometryNodeInputSceneTime',-2200,830,'Synthetic day').outputs['Frame']
    phase=g.math('FLOORED_MODULO',g.add(frame,51,-2010,800),180,-1790,800,'Season · 0 → 180')
    first=g.attr('first_flush',-2010,480); last=g.attr('last_flush',-2010,260)
    after=g.math('GREATER_THAN',frame,first,-1770,490);before=g.math('LESS_THAN',frame,last,-1770,300)
    alive=g.mul(after,before,-1530,440,'Active on this shoot')
    opening=g.sub(phase,g.attr('bud_break',-1780,20),-1540,110)
    exp=g.smooth(opening,0,21,-1300,155,label='Unfold opposite pairs')
    elapsed=g.sub(phase,g.attr('abscission',-1780,-360),-1540,-220,'Days since release')
    fall=g.smooth(elapsed,0,g.attr('float_days',-1540,-510),-1280,-230,label='Detach and settle')
    rot=g.attr('rest_facing',-1240,-850,'FLOAT_VECTOR')
    # Flutter is local to the petiole. The decay leaves a sparse winter litter,
    # rather than distributing a field of intact blades uniformly across the soil.
    swing=g.add(g.mul(frame,.34,-1240,-1300),g.attr('sway',-1240,-1510),-1040,-1270)
    wind=g.mul(g.math('SINE',swing,0,-860,-1290),g.attr('amplitude',-870,-1540),-630,-1310)
    lean=g.smooth(opening,0,20,-970,-840,.80,0.,'Bud opens towards light')
    incline=g.add(lean,wind,-625,-920)
    rest=g.vec('ADD',rot,g.combine(incline,0,0,-370,-935),-155,-875)
    spin=g.vec('SCALE',g.vec('SUBTRACT',g.attr('ground_facing',-380,-650,'FLOAT_VECTOR'),rest,80,-730),fall,315,-720)
    spin=g.vec('ADD',rest,spin,540,-760,'Flutter in descent')
    drift=g.vec('SCALE',g.attr('landing_delta',-840,-380,'FLOAT_VECTOR'),fall,-590,-310)
    flutter=g.math('SINE',g.mul(fall,pi,-820,-570),0,-610,-510)
    sway=g.mul(g.math('COSINE',swing,0,-370,-450),g.mul(.17,flutter,-390,-280),-155,-350)
    v=g.combine(sway,g.mul(.06,flutter,-160,-560),0,55,-310)
    drift=g.vec('ADD',drift,v,275,-305,'Lateral drift')
    die=g.smooth(elapsed,g.attr('retention',-1040,250),g.add(g.attr('retention',-1040,70),4,-830,70),-610,260,1.,0.,'Litter breakdown')
    die=g.mul(die,g.smooth(phase,171,179,-605,580,1.,0.),-355,310)
    size=g.mul(g.mul(exp,alive,-825,840),g.attr('chord_m',-825,1040),-600,865)
    size=g.mul(size,die,-350,865,'Live chord')
    show=g.math('GREATER_THAN',size,.00025,-110,890)
    pts=n('GeometryNodeSetPosition',720,1290,'Release only after abscission');g.put(pts,'Geometry',orig.outputs[0]);g.put(pts,'Offset',drift)
    lib=n('GeometryNodeCollectionInfo',875,650,'19 original palmate prototypes')
    lib.inputs['Collection'].default_value=templates;lib.inputs['Separate Children'].default_value=True;lib.inputs['Reset Children'].default_value=True
    leaf=n('GeometryNodeInstanceOnPoints',1280,1250,'Current cohort · never realize')
    g.put(leaf,'Points',pts.outputs[0]);g.put(leaf,'Selection',show);g.put(leaf,'Instance',lib.outputs[0])
    leaf.inputs['Pick Instance'].default_value=True
    g.put(leaf,'Instance Index',g.attr('variant',900,380,'INT'));g.put(leaf,'Rotation',spin);g.put(leaf,'Scale',size)
    budsource=n('GeometryNodeObjectInfo',900,2050,'Terminal scale bud');g.put(budsource,'Object',bud)
    b=n('GeometryNodeInstanceOnPoints',1290,2000,'Persistent axillary buds')
    g.put(b,'Points',orig.outputs[0]);g.put(b,'Instance',budsource.outputs['Geometry'])
    budsel=g.math('GREATER_THAN',frame,g.attr('bud_birth',-350,1940),-125,1940)
    budsel=g.mul(budsel,g.attr('bud_mask',-120,1680),105,1900)
    g.put(b,'Selection',budsel);g.put(b,'Rotation',g.attr('bud_facing',910,1660,'FLOAT_VECTOR'))
    g.put(b,'Scale',g.smooth(opening,0,15,670,1960,1.3,1.,'Swell'))
    join=n('GeometryNodeJoinGeometry',2180,1275)
    g.put(join,0,b.outputs[0]);g.put(join,0,leaf.outputs[0]);g.put(end,0,join.outputs[0])
    return nt

def colors(material,bark,scene):
    # Retain original front/back tissue and bump. Pigment varies by leaf, branch
    # exposure, and cell, not as a global title-card color swap.
    g=Nodes(material.node_tree);n=g.n
    base=next(o for o in g.nt.nodes if o.type=='BSDF_PRINCIPLED')
    trans=next(o for o in g.nt.nodes if o.type=='BSDF_TRANSLUCENT')
    coord=n('ShaderNodeNewGeometry',-2620,-2150).outputs['Position']
    ran=n('ShaderNodeObjectInfo',-2610,-1850).outputs['Random']
    noise=n('ShaderNodeTexNoise',-2390,-2170,'Branch microclimate')
    g.put(noise,'Vector',coord);g.put(noise,'Scale',1.64);g.put(noise,'Detail',2.6)
    mott=g.add(g.mul(noise.outputs['Fac'],.85,-2120,-2170),g.mul(ran,.32,-2120,-1990),-1850,-2040)
    spring=g.time(-1880,-1710,'Young leaves',seasonal([(0,1),(14,1),(42,0),(179,0)]))
    autumn=g.time(-1880,-2340,'Autumn · pigment spread',seasonal([(0,-1),(105,-.68),(117,-.34),(126,-.05),(136,.155),(150,.42),(179,.52)]))
    pigment=g.add(mott,autumn,-1630,-2250)
    summer=g.mix(mott,(.012,.062,.009,1),(.135,.34,.034,1),-1380,-1670,'Summer chlorophyll')
    new=g.mix(ran,(.72,.18,.053,1),(.48,.70,.095,1),-1390,-1400,'Copper bud flush')
    green=g.mix(spring,summer,new,-1110,-1530)
    gold=g.mix(ran,(.64,.062,.004,1),(.96,.42,.012,1),-1070,-1920)
    red=g.mix(mott,(.095,.002,.001,1),(.71,.012,.003,1),-1070,-2150)
    amber=g.smooth(pigment,.28,.56,-1390,-2470)
    coral=g.smooth(pigment,.59,.86,-1080,-2470)
    tint=g.mix(coral,gold,red,-810,-2110,'Vermilion tips')
    body=g.mix(amber,green,tint,-560,-1830,'Lamina · seasonal')
    ns=n('ShaderNodeTexNoise',-540,-2220,'Fine mottling')
    g.put(ns,'Vector',coord);g.put(ns,'Scale',91.);g.put(ns,'Detail',2.2)
    gain=g.mix(ns.outputs[0],(.58,.56,.51,1),(1.31,1.21,1.08,1),-280,-2240)
    body=g.mix(.68,body,gain,0,-1800,'Tissue variation','MULTIPLY')
    lit=g.mix(.78,body,(1.18,1.25,.93,1),240,-2050,'Backlit membranes','MULTIPLY')
    level=n('ShaderNodeSeparateXYZ',-271,-2810,'Ground proximity')
    g.put(level,0,coord)
    winter=g.time(-22,-2630,'Drying in winter',seasonal([(0,0.),(135,0.),(147,.34),(162,.88),(172,1.),(179,1.)]))
    ground=g.mul(g.smooth(level.outputs[2],.02,.13,0,-2900,1.,0.),winter,242,-2660)
    ochre=g.mix(ran,(.057,.017,.004,1),(.44,.151,.021,1),220,-2900,'Dry russet litter')
    body=g.mix(ground,body,ochre,477,-2650)
    lit=g.mix(ground,lit,ochre,477,-2910)
    g.put(base,'Base Color',body);g.put(trans,'Color',lit)
    # In Solid mode the material colour is also keyed for easy scrubbing.
    set_curve(material,'diffuse_color',seasonal([(0,(.52,.24,.069,1)),(26,(.35,.60,.09,1)),(52,(.062,.25,.022,1)),(112,(.062,.25,.022,1)),(125,(.79,.25,.033,1)),(134,(.83,.044,.012,1)),(161,(.38,.055,.014,1)),(179,(.20,.034,.015,1))]))
    bark.diffuse_color=(.125,.069,.042,1)
    g=Nodes(bark.node_tree);n=g.n
    base=next(o for o in g.nt.nodes if o.type=='BSDF_PRINCIPLED')
    previous=base.inputs['Base Color'].links[0].from_socket
    previous_n=base.inputs['Normal'].links[0].from_socket
    pos=n('ShaderNodeNewGeometry',-1860,-1400).outputs['Position']
    c=g.vec('MULTIPLY',pos,(46,46,10),-1650,-1420)
    fib=n('ShaderNodeTexNoise',-1390,-1480,'Fine longitudinal bark ridges')
    g.put(fib,'Vector',c);g.put(fib,'Detail',4.5);g.put(fib,'Scale',1.6)
    tone=g.smooth(fib.outputs[0],.32,.59,-1090,-1600)
    patina=g.mix(tone,(.031,.019,.015,1),(.222,.15,.098,1),-785,-1520)
    bark_amount=g.time(-760,-1250,'Cortex ages with the branch',[(1,.02),(240,.31),(415,.5),(610,.72),(770,.82)])
    g.put(base,'Base Color',g.mix(bark_amount,previous,patina,-535,-1390))
    bump=n('ShaderNodeBump',-495,-1750,'Developing grain on old wood')
    g.put(bump,'Height',tone);g.put(bump,'Normal',previous_n);g.put(bump,'Strength',bark_amount);g.put(bump,'Distance',.00095)
    g.put(base,'Normal',bump.outputs[0])
