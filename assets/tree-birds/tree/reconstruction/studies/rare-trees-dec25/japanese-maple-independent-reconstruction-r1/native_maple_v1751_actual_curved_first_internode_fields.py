"""Actual closed curved visible shaft replacement on V174 exact raw source
ring endpoints, merged to old visible mesh only at literal endpoint IDs.
No changing original raw shape-key source or original first leaf attachment."""
import json,hashlib,math
from pathlib import Path
import numpy as np
from native_maple_v14_leaf_fields import *
def H(b):return hashlib.sha256(b).hexdigest()
def val(g,op,a,b=None):
 n=g.nodes.new('ShaderNodeVectorMath');n.operation=op;link(g,a,n.inputs[0])
 if b is not None:link(g,b,n.inputs[1])
 return n.outputs['Value']
def add(g,a,b):return mathnode(g,'ADD',a,b)
def clamp(g,x,a,b):return mathnode(g,'MAXIMUM',a,mathnode(g,'MINIMUM',b,x))
def install(bpy,S,clock,raw,visible,source,face_count,woodmat):
 r=(source/'source-proof.json').read_bytes();q=json.loads(r);b=(source/'actual-curved-internode-native-source.json').read_bytes();assert q['actual_candidate_ready']and H(b)==q['actual_curved_internode_source_sha256'];P=json.loads(b);A=P['actual_source_old_lower_ring3_ids'];B=P['actual_source_old_upper_ring4_ids'];Q=P['actual_source_old_ring2_ids'];N=P['actual_source_new_original_vertex_offset'];ids=[A]+[[N+j*16+k for k in range(16)]for j in range(7)]+[B];flat=[i for row in ids for i in row];local={i:j for j,i in enumerate(flat)};F=[tuple(local[i]for i in f)for f in P['actual_source_new_faces']]
 v0=np.empty(len(raw.data.vertices)*3,'f4');raw.data.vertices.foreach_get('co',v0);v0=v0.reshape(-1,3);V=np.concatenate([v0[A]*(1-t)+v0[B]*t for t in np.linspace(0,1,9)]);donor=geometry(bpy,S,'V175 literal first internode physical subdivision source',V,F,woodmat);donor.hide_render=True;donor.hide_set(True);me=donor.data;attr(me,'V175 internode axial row','FLOAT','POINT',np.repeat(np.arange(9),16));attr(me,'V175 lower living ring vertex','INT','POINT',A*9);attr(me,'V175 upper living ring vertex','INT','POINT',B*9);attr(me,'source_vertex_id','INT','POINT',flat);attr(me,'source_face_id','INT','FACE',list(range(face_count,face_count+len(F))))
 for f in me.polygons:f.use_smooth=True
 g=visible.modifiers[0].node_group;go=next(n for n in g.nodes if n.bl_idname=='NodeGroupOutput');out=go.inputs['Geometry'];old=out.links[0].from_socket;g.links.remove(out.links[0]);a=g.nodes.new('ShaderNodeValue');clock_driver(a.outputs[0],clock,'Years');age=a.outputs[0];leaf=P['actual_actual_first_source_node'];birth=leaf['actual_original_birth_age'];active=multiply(g,mathnode(g,'GREATER_THAN',age,birth),mathnode(g,'LESS_THAN',age,2.6));f0=field(g,'source_face_id','INT');selected=0.
 for i in P['actual_source_replaced_face_schedule_ids']:selected=mathnode(g,'MAXIMUM',selected,mathnode(g,'LESS_THAN',mathnode(g,'ABSOLUTE',subtract(g,f0,i)),.1))
 old=delete(g,old,multiply(g,selected,active),'FACE')
 info=g.nodes.new('GeometryNodeObjectInfo');info.transform_space='ORIGINAL';info.inputs['Object'].default_value=donor;geo=info.outputs['Geometry'];r0=field(g,'V175 internode axial row','FLOAT');u=window(g,age,leaf['actual_leader_birth'],leaf['actual_leader_extension']);tn=clamp(g,quotient(g,leaf['actual_source_axial_station']-leaf['actual_source_edge_start_fraction'],mathnode(g,'MAXIMUM',1e-12,subtract(g,mathnode(g,'MINIMUM',u,leaf['actual_source_edge_end_fraction']),leaf['actual_source_edge_start_fraction']))),.025,.93)
 t=add(g,multiply(g,multiply(g,mathnode(g,'MINIMUM',r0,2.),.5),tn),multiply(g,quotient(g,mathnode(g,'MAXIMUM',0.,subtract(g,r0,2.)),6.),subtract(g,1.,tn)));ampfrac=clamp(g,quotient(g,subtract(g,t,tn),subtract(g,1.,tn)),0.,1.);sn=mathnode(g,'SINE',multiply(g,math.pi,ampfrac));gain=multiply(g,sn,sn)
 def center(rr):
  P=get_pos(g,raw,rr[0])
  for j in rr[1:]:P=vector(g,'ADD',P,get_pos(g,raw,j))
  return vector(g,'SCALE',P,1/len(rr))
 c2,c3,c4=center(Q),center(A),center(B);axis=vector(g,'SUBTRACT',c4,c3);axis_norm=g.nodes.new('ShaderNodeVectorMath');axis_norm.operation='NORMALIZE';link(g,axis,axis_norm.inputs[0]);axis_norm=axis_norm.outputs[0];lower=vector(g,'SUBTRACT',c3,c2);norm=g.nodes.new('ShaderNodeVectorMath');norm.operation='NORMALIZE';link(g,lower,norm.inputs[0]);lower=norm.outputs[0];bend=vector(g,'SUBTRACT',lower,vector(g,'SCALE',axis_norm,val(g,'DOT_PRODUCT',lower,axis_norm)));small=mathnode(g,'LESS_THAN',val(g,'LENGTH',bend),1e-9);backup=vector(g,'SUBTRACT',(0.,1.,0.),vector(g,'SCALE',axis_norm,val(g,'DOT_PRODUCT',(0.,1.,0.),axis_norm)));bend=vector(g,'ADD',vector(g,'SCALE',bend,subtract(g,1.,small)),vector(g,'SCALE',backup,small));norm=g.nodes.new('ShaderNodeVectorMath');norm.operation='NORMALIZE';link(g,bend,norm.inputs[0]);bend=norm.outputs[0]
 amp=multiply(g,mathnode(g,'MINIMUM',.0032,multiply(g,.055,val(g,'LENGTH',axis))),multiply(g,window(g,age,birth,.025),subtract(g,1.,window(g,age,1.15,1.45))));a0=get_pos(g,raw,field(g,'V175 lower living ring vertex','INT'));a1=get_pos(g,raw,field(g,'V175 upper living ring vertex','INT'));p0=vector(g,'ADD',vector(g,'ADD',vector(g,'SCALE',a0,subtract(g,1.,t)),vector(g,'SCALE',a1,t)),vector(g,'SCALE',bend,multiply(g,amp,gain)))
 sp=g.nodes.new('GeometryNodeSetPosition');link(g,geo,sp.inputs['Geometry']);link(g,p0,sp.inputs['Position']);new=delete(g,sp.outputs[0],subtract(g,1.,active),'POINT')
 join=g.nodes.new('GeometryNodeJoinGeometry');link(g,old,join.inputs[0]);link(g,new,join.inputs[0]);id0=field(g,'source_vertex_id','INT');endpoint=multiply(g,mathnode(g,'GREATER_THAN',id0,min(A)-.5),mathnode(g,'LESS_THAN',id0,max(B)+.5));merge=g.nodes.new('GeometryNodeMergeByDistance');merge.mode='ALL';merge.inputs['Distance'].default_value=1e-7;link(g,join.outputs[0],merge.inputs['Geometry']);link(g,endpoint,merge.inputs['Selection']);link(g,merge.outputs['Geometry'],out)
 S['actual_v1751_curved_internode_source_receipt_sha256']=H(r);return donor
