"""Blender 4.3 shared native flower geometry node author module only.
No bpy launch or file save. Instance helper isolation and actual evaluated
per-actor local geometry must pass an independent guarded stock pilot
before any full scene author slot. No per-actor native donor copies.
"""
import bpy, numpy as np
from mathutils import Matrix
FIELD_NAME=('Anthesis exact compact local donor offset','Anthesis exact local opening begin','Anthesis exact local opening end')
DEFORM_NAME='Source flower living local opening field v1'
INSTANCE_NAME='Source flower shared opening instance v1'
PROTOTYPE_COLLECTION='Hidden exact original donor opening cohorts v1'
PHASE_NAME='Exact original donor opening phase'
GATE_PATHS=('show_render','show_viewport')
def socket(tree,name,in_out,kind):
 return tree.interface.new_socket(name=name,in_out=in_out,socket_type=kind)
def base(name):
 assert name not in bpy.data.node_groups
 t=bpy.data.node_groups.new(name,'GeometryNodeTree');t.is_modifier=True
 socket(t,'Geometry','INPUT','NodeSocketGeometry');socket(t,'Geometry','OUTPUT','NodeSocketGeometry')
 return t,t.nodes,t.links
def deform_group():
 t,n,l=base(DEFORM_NAME);phase=socket(t,PHASE_NAME,'INPUT','NodeSocketFloat');phase.min_value=0.;phase.max_value=1.;phase.default_value=1.
 i=n.new('NodeGroupInput');o=n.new('NodeGroupOutput')
 d,b,e=[n.new('GeometryNodeInputNamedAttribute')for _ in FIELD_NAME]
 for a,typ,k in zip((d,b,e),('FLOAT_VECTOR','FLOAT','FLOAT'),FIELD_NAME):
  a.data_type=typ;a.inputs['Name'].default_value=k
 s=n.new('ShaderNodeMapRange');s.data_type='FLOAT';s.interpolation_type='SMOOTHSTEP';s.clamp=True
 s.inputs['To Min'].default_value=1.;s.inputs['To Max'].default_value=0.
 l.new(i.outputs[PHASE_NAME],s.inputs['Value']);l.new(b.outputs['Attribute'],s.inputs['From Min']);l.new(e.outputs['Attribute'],s.inputs['From Max'])
 v=n.new('ShaderNodeVectorMath');v.operation='SCALE';l.new(d.outputs['Attribute'],v.inputs[0]);l.new(s.outputs['Result'],v.inputs['Scale'])
 p=n.new('GeometryNodeSetPosition');p.inputs['Selection'].default_value=True;l.new(i.outputs['Geometry'],p.inputs['Geometry']);l.new(v.outputs['Vector'],p.inputs['Offset']);l.new(p.outputs['Geometry'],o.inputs['Geometry'])
 return t,phase.identifier
def instance_group():
 t,n,l=base(INSTANCE_NAME);target=socket(t,'Local donor cohort','INPUT','NodeSocketObject');i=n.new('NodeGroupInput');o=n.new('NodeGroupOutput');f=n.new('GeometryNodeObjectInfo');f.transform_space='ORIGINAL';f.inputs['As Instance'].default_value=True;l.new(i.outputs['Local donor cohort'],f.inputs['Object']);l.new(f.outputs['Geometry'],o.inputs['Geometry']);return t,target.identifier
def validate_deform_group(t):
 assert t.name==DEFORM_NAME and t.bl_idname=='GeometryNodeTree' and t.is_modifier
 assert len(t.nodes)==8 and len(t.links)==8
 m=next(x for x in t.nodes if x.bl_idname=='ShaderNodeMapRange');assert m.data_type=='FLOAT' and m.interpolation_type=='SMOOTHSTEP' and m.clamp and m.inputs['To Min'].default_value==1. and m.inputs['To Max'].default_value==0.
 a={x.inputs['Name'].default_value:x.data_type for x in t.nodes if x.bl_idname=='GeometryNodeInputNamedAttribute'};assert a==dict(zip(FIELD_NAME,('FLOAT_VECTOR','FLOAT','FLOAT')))
 return next(s.identifier for s in t.interface.items_tree if s.item_type=='SOCKET' and s.in_out=='INPUT' and s.name==PHASE_NAME)
def validate_instance_group(t):
 assert t.name==INSTANCE_NAME and t.bl_idname=='GeometryNodeTree'and t.is_modifier and len(t.nodes)==3 and len(t.links)==2
 f=next(x for x in t.nodes if x.bl_idname=='GeometryNodeObjectInfo')
 assert f.transform_space=='ORIGINAL'and f.inputs['As Instance'].default_value and f.inputs['Object'].is_linked and f.outputs['Geometry'].is_linked
 return next(s.identifier for s in t.interface.items_tree if s.item_type=='SOCKET'and s.in_out=='INPUT'and s.name=='Local donor cohort')
def preexisting_channels(o):
 a=o.animation_data.action;assert a and a.users==1
 return {(f.data_path,f.array_index)for f in a.fcurves}
def write_curve(o,path,keys,interp,label):
 xy=np.asarray(keys,dtype='f4');assert xy.ndim==2 and xy.shape[1]==2 and np.all(np.diff(xy[:,0])>0)
 assert o.path_resolve(path) is not None
 if not o.animation_data:o.animation_data_create()
 if not o.animation_data.action:o.animation_data.action=bpy.data.actions.new(o.name+' source phase v1')
 a=o.animation_data.action;assert a.users==1 and a.fcurves.find(path,index=0) is None
 f=a.fcurves.new(data_path=path,index=0,action_group=label);f.keyframe_points.add(len(xy));f.keyframe_points.foreach_set('co',xy.reshape(-1))
 for k in f.keyframe_points:k.interpolation=interp
 f.extrapolation='CONSTANT';f.update();assert_curve(f,keys,interp)
 return f
def assert_curve(f,ks,interp):
 xy=np.asarray(ks,dtype='f4');out=np.empty(xy.size,dtype='f4');f.keyframe_points.foreach_get('co',out)
 assert np.array_equal(out.reshape(-1,2),xy) and f.extrapolation=='CONSTANT' and all(k.interpolation==interp for k in f.keyframe_points)
 for a,b in zip(xy[:-1],xy[1:]):
  x=float((a[0]+b[0])*.5);y=float((a[1]+b[1])*.5)if interp=='LINEAR'else float(a[1]);assert abs(f.evaluate(x)-y)<2.e-6
def new_collection(scene):
 assert PROTOTYPE_COLLECTION not in bpy.data.collections
 c=bpy.data.collections.new(PROTOTYPE_COLLECTION);scene.collection.children.link(c);return c
def make_prototype(c,m,row,tree,socket_id):
 assert row['prototype'] not in bpy.data.objects
 o=bpy.data.objects.new(row['prototype'],m);c.objects.link(o)
 o.matrix_world=Matrix.Identity(4);o.hide_render=True;o.hide_set(True)
 n=o.modifiers.new(DEFORM_NAME,'NODES');n.node_group=tree;n[socket_id]=float(row['exact_phase_knots'][0][1])
 p=n.path_from_id()+'["'+socket_id+'"]';assert abs(float(o.path_resolve(p))-float(row['exact_phase_knots'][0][1]))<1.e-6
 write_curve(o,p,row['exact_phase_knots'],'LINEAR','Exact original flowering opening source phase')
 assert o.parent is None and o.data==m and not o.hide_viewport and o.hide_render and o.hide_get()
 return o
def make_actor_instance(o,proto,row,tree,socket_id):
 assert not o.modifiers and len(o.material_slots)==len(proto.material_slots)and all(x.link=='DATA'and x.material==y.material for x,y in zip(o.material_slots,proto.material_slots))
 assert o.data==proto.data;before=preexisting_channels(o)
 n=o.modifiers.new(INSTANCE_NAME,'NODES');n.node_group=tree;n[socket_id]=proto
 paths=[]
 for s in GATE_PATHS:
  setattr(n,s,bool(row['new_modifier_gate_keys'][0][1]));p=n.path_from_id(s);assert bool(o.path_resolve(p))==bool(row['new_modifier_gate_keys'][0][1]);write_curve(o,p,row['new_modifier_gate_keys'],'CONSTANT','Strict source-visible partial flowering modifier only')
  paths.append(p)
 assert set(paths).isdisjoint(p for p,j in before)
 assert preexisting_channels(o)==before|{(p,0)for p in paths}
 return n,tuple(paths)
def temporary_realizer(o):
 """Stock no-save proof only: append one temporary modifier to ONE actual
actor, read local evaluated Instance geometry, remove in finally. No
Realize Instances branch is saved in the master; never realize all actors.
"""
 name='Transient exact one actor native anthesis proof only'
 t,n,l=base(name);i=n.new('NodeGroupInput');out=n.new('NodeGroupOutput');r=n.new('GeometryNodeRealizeInstances');l.new(i.outputs['Geometry'],r.inputs['Geometry']);l.new(r.outputs['Geometry'],out.inputs['Geometry'])
 m=o.modifiers.new(name,'NODES');m.node_group=t;return m,t
