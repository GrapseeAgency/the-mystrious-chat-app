"""Shared leaf mesh and Geometry Nodes construction helpers."""
import bpy
import numpy as np
from mathutils import Vector

def arr(v,key,dim=3,dtype='f'):
    a=np.empty(len(v)*dim,dtype=dtype);v.foreach_get(key,a);return a.reshape(-1,dim)

def attribute(mesh,n,values,typ='FLOAT'):
    assert n not in mesh.attributes
    a=mesh.attributes.new(name=n,type=typ,domain='POINT')
    a.data.foreach_set('vector' if typ=='FLOAT_VECTOR' else 'value', np.ascontiguousarray(values,'f').ravel())
    return a

def schema(group,name,kind='NodeSocketGeometry',io='INPUT',default=None):
    s=group.interface.new_socket(name=name,in_out=io,socket_type=kind)
    if default is not None:s.default_value=default
    return s

class Nodes:
    def __init__(self,group):
        self.group=group;self.links=group.links;self.nodes=group.nodes
    def add(self,tag,label,x=0,y=0):
        n=self.nodes.new(tag);n.label=label;n.location=(x,y);return n
    def feed(self,src,dst):
        if isinstance(src,bpy.types.NodeSocket):self.links.new(src,dst)
        else:dst.default_value=src
    def math(self,op,a,b,label,x=0,y=0):
        n=self.add('ShaderNodeMath',label,x,y);n.operation=op
        self.feed(a,n.inputs[0]);self.feed(b,n.inputs[1]);return n.outputs[0]
    def vector(self,op,a,b,label,x=0,y=0):
        n=self.add('ShaderNodeVectorMath',label,x,y);n.operation=op
        self.feed(a,n.inputs[0])
        if b is not None:self.feed(b,n.inputs['Scale'] if op=='SCALE' else n.inputs[1])
        return n.outputs['Value' if op in ('DOT_PRODUCT','DISTANCE','LENGTH') else 'Vector']
    def map(self,a,lo,hi,begin,end,label,x=0,y=0,curve='SMOOTHERSTEP'):
        n=self.add('ShaderNodeMapRange',label,x,y);n.interpolation_type=curve;n.clamp=True
        for src,key in zip([a,lo,hi,begin,end],['Value','From Min','From Max','To Min','To Max']):self.feed(src,n.inputs[key])
        return n.outputs['Result']
    def attr(self,key,label,x=0,y=0,typ='FLOAT'):
        n=self.add('GeometryNodeInputNamedAttribute',label,x,y);n.data_type=typ;n.inputs['Name'].default_value=key
        return n.outputs['Attribute']
    def store(self,g,key,v,label,x=0,y=0,typ='FLOAT',domain='POINT'):
        n=self.add('GeometryNodeStoreNamedAttribute',label,x,y);n.data_type=typ;n.domain=domain;n.inputs['Name'].default_value=key
        self.feed(g,n.inputs['Geometry']);self.feed(v,n.inputs['Value']);return n.outputs['Geometry']
    def xyz(self,x0,y0,z0,label,x=0,y=0):
        n=self.add('ShaderNodeCombineXYZ',label,x,y)
        for q,v in zip('XYZ',(x0,y0,z0)):self.feed(v,n.inputs[q])
        return n.outputs[0]

def smooth(v):
    x=np.clip(v,0,1)
    return x*x*x*(x*(6*x-15)+10)
