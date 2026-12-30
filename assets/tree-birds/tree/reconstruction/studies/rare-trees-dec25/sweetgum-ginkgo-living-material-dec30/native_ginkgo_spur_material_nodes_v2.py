"""Distinct Ginkgo V2 root-only source adapter for Blender 4.3.2, never auto-launched.
Live original leaf hosts are sampled from the *evaluated* growing/wind wood;
fall/settlement is separate from attached physiology. Source-only at delivery.
"""
from math import pi
import bpy
import numpy as np
from botanical_nodes import G,AGE,YEAR,socket

def un(g,op,x):
    n=g.node('ShaderNodeVectorMath');n.operation=op;g.set(n.inputs[0],x);return n.outputs['Vector']
def scalar(g,op,a,b=None):
    n=g.node('ShaderNodeVectorMath');n.operation=op;g.set(n.inputs[0],a)
    if b is not None:g.set(n.inputs[1],b)
    return n.outputs['Value']
def normalize(g,x):return un(g,'NORMALIZE',x)
def add(g,a,b):return g.V('ADD',a,b)
def sub(g,a,b):return g.V('SUBTRACT',a,b)
def mul(g,a,k):return g.V('SCALE',a,k)
def cross(g,a,b):return g.V('CROSS_PRODUCT',a,b)
def dot(g,a,b):return scalar(g,'DOT_PRODUCT',a,b)
def arctan2(g,a,b):return g.M('ARCTAN2',a,b)
def shortest(g,a,b,t):
    d=g.minus(b,a);d=arctan2(g,g.sin(d),g.M('COSINE',d))
    return g.plus(a,g.times(t,d))
def sample(g,wood_geometry,index):
    n=g.node('GeometryNodeSampleIndex','Actual source wood point, not an invented guide')
    n.data_type='FLOAT_VECTOR';n.domain='POINT';n.clamp=False
    g.set(n.inputs['Geometry'],wood_geometry);g.set(socket(n.inputs,'Value','VECTOR'),g.pos());g.set(n.inputs['Index'],index)
    return socket(n.outputs,'Value','VECTOR')

def attach_attributes(o,rows):
    """Original row object already holds exact actor identities and source hosts."""
    if not rows:return o
    assert len(o.data.vertices)==len(rows) and all('material_bias' in r for r in rows)
    def attr(n,t,data):
        a=o.data.attributes.new(name=n,type=t,domain='POINT')
        x=np.asarray(data,dtype=np.int32 if t=='INT' else np.float32)
        a.data.foreach_set('vector' if t=='FLOAT_VECTOR' else 'value',x.reshape(-1))
    attr("material_host","INT",[r["material_host"] for r in rows])
    for i in range(2):
        attr(f'material_radial_{i}','INT',[r['material_radial_refs'][i] for r in rows])
        attr(f'material_axial_{i}','INT',[r['material_axial_refs'][i] for r in rows])
    attr('material_bias','FLOAT_VECTOR',[r['material_bias'] for r in rows])
    attr('supported_ground_seat','FLOAT_VECTOR',[r['supported_ground_seat'] for r in rows]);attr('supported_ground_euler','FLOAT_VECTOR',[r['supported_ground_euler'] for r in rows])
    return o

def frame(g,wood,phase,t):
    geometry=g.obj(wood);seat=sample(g,geometry,g.attr('material_host','INT'))
    o0,o1=[sample(g,geometry,g.attr(f'material_radial_{i}','INT')) for i in range(2)]
    a0,a1=[sample(g,geometry,g.attr(f'material_axial_{i}','INT')) for i in range(2)]
    radial=normalize(g,sub(g,seat,mul(g,add(g,o0,o1),.5)))
    along=sub(g,a1,a0);axis=normalize(g,sub(g,along,mul(g,radial,dot(g,along,radial))))
    side=normalize(g,cross(g,axis,radial));axis=normalize(g,cross(g,radial,side))
    ca,cb,roll=g.split(g.attr('material_bias','FLOAT_VECTOR'))
    theta=g.plus(g.times(t,4.8),g.times(phase,12.0));ca=g.plus(ca,g.times(.065,g.sin(theta)));cb=g.plus(cb,g.times(.085,g.sin(g.plus(theta,.71))))
    d=normalize(g,add(g,radial,add(g,mul(g,axis,ca),mul(g,side,cb))))
    horizontal=cross(g,d,(0.,0.,1.));fallback=normalize(g,sub(g,side,mul(g,d,dot(g,side,d))))
    # For nearly vertical tender petioles, use the actual transported branch side.
    # Align fallback sign with the true horizontal reference to prevent flip.
    sign=g.M('SIGN',dot(g,fallback,horizontal));sg=g.M('GREATER_THAN',sign,-.5);sign=g.minus(g.times(sg,2.),1.)
    fallback=mul(g,fallback,sign);blend=g.smooth(scalar(g,'LENGTH',horizontal),.012,.08)
    X=normalize(g,g.mix(fallback,normalize(g,horizontal),blend));Z=normalize(g,cross(g,X,d))
    tw=g.plus(roll,g.times(.075,g.sin(g.plus(theta,1.13))))
    cs=g.M('COSINE',tw);sn=g.sin(tw)
    X1=sub(g,mul(g,X,cs),mul(g,Z,sn));Z1=add(g,mul(g,X,sn),mul(g,Z,cs))
    xx,xy,xz=g.split(X1);_,_,yz=g.split(d);_,_,zz=g.split(Z1)
    rx=arctan2(g,yz,zz);ry=arctan2(g,g.times(-1.,xz),g.M('SQRT',g.plus(g.times(xx,xx),g.times(xy,xy))));rz=arctan2(g,xy,xx)
    return seat,(rx,ry,rz),theta

def living_organ(o,s,wood,donor,spec,mode):
    assert mode in ('leaf','nursery','litter','nursery_litter')
    g=G('Material frame | lifecycle | '+o.name,True)
    age=g.a.outputs[AGE];yr=g.a.outputs[YEAR];p=g.M('FRACT',yr);t=g.tm()
    phase=g.attr('leaf_phase','FLOAT');sz=g.attr('leaf_scale','FLOAT');born=g.attr('born_age','FLOAT')
    ground=g.attr('supported_ground_seat','FLOAT_VECTOR');rest=g.split(g.attr('supported_ground_euler','FLOAT_VECTOR'))
    seat,r,theta=frame(g,wood,phase,t);z=g.split(seat)[2]
    nursery=mode in ('nursery','nursery_litter')
    enable=g.invert(g.smooth(age,.30,.50)) if nursery else g.times(g.smooth(age,born,g.plus(born,.071)),g.smooth(z,.055,.175))
    drop=g.plus(spec['fall_base'],g.times(phase,spec['fall_spread']));dt=g.plus(spec['fall_time']*.76,g.times(phase,spec['fall_time']*.24));f=g.unit(g.divide(g.minus(p,drop),dt))
    budtime=g.plus(spec['flush'],g.times(phase,spec['flush_spread']));leaf=g.smooth(p,budtime,g.plus(budtime,.068))
    # Same stable actor becomes physically grounded. Current attached/falling
    # and settled representations use mutually exclusive selection; no overlap.
    # A previous-year dry leaf separately persists while the next living cohort
    # emerges. At transfer the original scale and pose are exactly shared.
    release=g.smooth(f,0.,.94);settling=g.smooth(f,.78,.94)
    flight=g.times(g.sin(g.times(pi,release)),g.sin(g.plus(g.times(release,10.3),g.times(phase,14.3))))
    pos=g.V('ADD',g.mix(seat,ground,release),g.c(g.times(.42,flight),g.times(.24,flight),0.))
    spin=(g.plus(r[0],g.times(1.9,g.sin(g.times(f,8.2)))),g.plus(r[1],g.times(2.5,g.sin(g.times(f,6.4)))),g.plus(r[2],g.times(5.2,f)))
    # Exact pose before visible release: no growing attached leaf rotation jump.
    spin=tuple(shortest(g,o,v,g.smooth(f,0.,.075)) for o,v in zip(r,spin));r=tuple(shortest(g,v,o,settling) for v,o in zip(spin,rest))
    if mode in ('leaf','nursery'):
        selection=g.M('LESS_THAN',f,.985);weight=leaf
    else:
        # At the transition f=.985, earlier actor already at final exact pose.
        current=g.times(g.invert(g.M('LESS_THAN',f,.985)),leaf)
        prev=g.times(g.M('GREATER_THAN',yr,.995),g.invert(g.smooth(p,.135,.32)))
        weight=g.M('MAXIMUM',current,prev);selection=1.;pos=ground;r=rest
    fac=g.times(sz,g.times(enable,weight));n=g.node('GeometryNodeSetPosition','Original source material seat or own terrain-supported fallen pose')
    g.set(n.inputs['Geometry'],g.a.outputs['Geometry']);g.set(n.inputs['Position'],pos)
    rr=g.node('FunctionNodeEulerToRotation');g.set(socket(rr.inputs,'Euler'),g.c(*r))
    inst=g.node('GeometryNodeInstanceOnPoints','Exact original donor, no primitive foilage replacement')
    g.set(inst.inputs['Points'],n.outputs['Geometry']);g.set(inst.inputs['Instance'],g.obj(donor))
    on=g.times(selection,g.M('GREATER_THAN',fac,.018));g.set(inst.inputs['Selection'],on);g.set(inst.inputs['Scale'],g.c(fac,fac,fac));g.set(inst.inputs['Rotation'],socket(rr.outputs,'Rotation'))
    return g.finish(o,s,inst.outputs['Instances'])
