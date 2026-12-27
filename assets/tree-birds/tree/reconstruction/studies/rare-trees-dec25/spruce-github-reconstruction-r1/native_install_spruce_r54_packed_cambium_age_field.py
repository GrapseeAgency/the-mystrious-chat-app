"""Distinct editable native literal packed source-age interpolation.
One source point mesh per wood actor and one shared GN age-field modifier,
before legacy hooks. Original native keys and all donor/base IDs unchanged."""
import json,hashlib
from pathlib import Path
import numpy as np
from native_install_spruce_r53_actual_cambium_edges_socket import bind_actual_edge,points
def H(b):return hashlib.sha256(b).hexdigest()
def socket(n,k,out=False):
 s=[s for s in (n.outputs if out else n.inputs)if s.name==k and s.enabled and not getattr(s,'is_unavailable',False)];assert len(s)==1,(n.name,k);return s[0]
def connect(g,x,y):
 if hasattr(x,'is_output'):g.links.new(x,y)
 else:y.default_value=x
def math(g,op,a,b=0):
 n=g.nodes.new('ShaderNodeMath');n.operation=op;connect(g,a,n.inputs[0]);connect(g,b,n.inputs[1]);return n.outputs[0]
def vmath(g,op,a,b):
 n=g.nodes.new('ShaderNodeVectorMath');n.operation=op;connect(g,a,n.inputs[0]);connect(g,b,n.inputs['Scale']if op=='SCALE'else n.inputs[1]);return n.outputs[0]
def choose(g,condition,a,b):
 n=g.nodes.new('GeometryNodeSwitch');n.input_type='FLOAT';connect(g,condition,n.inputs['Switch']);connect(g,a,n.inputs['False']);connect(g,b,n.inputs['True']);return n.outputs[0]
def named(g,name,kind):
 n=g.nodes.new('GeometryNodeInputNamedAttribute');n.data_type=kind;n.inputs['Name'].default_value=name;return socket(n,'Attribute',True)
def sample(g,geometry,typ,val,index):
 n=g.nodes.new('GeometryNodeSampleIndex');n.data_type=typ;n.domain='POINT';n.clamp=False;connect(g,geometry,n.inputs['Geometry']);connect(g,val,socket(n,'Value'));connect(g,index,n.inputs['Index']);return socket(n,'Value',True)
def build_group(D):
 g=D.node_groups.new('R54 literal source wood age binary interpolation · shared and editable','GeometryNodeTree');g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 spec={}
 for name,t in [('Source','NodeSocketObject'),('Years','NodeSocketFloat'),('Vertex count','NodeSocketInt'),('Key count','NodeSocketInt')]:spec[name]=g.interface.new_socket(name=name,in_out='INPUT',socket_type=t).identifier
 gi=g.nodes.new('NodeGroupInput');go=g.nodes.new('NodeGroupOutput');obj=g.nodes.new('GeometryNodeObjectInfo');obj.transform_space='ORIGINAL';connect(g,gi.outputs['Source'],obj.inputs['Object']);geo=obj.outputs['Geometry'];a=gi.outputs['Years'];n=gi.outputs['Vertex count'];k=gi.outputs['Key count'];pos=g.nodes.new('GeometryNodeInputPosition').outputs[0];index=g.nodes.new('GeometryNodeInputIndex').outputs[0];ages=named(g,'R54 literal source age','FLOAT')
 lo=0.;hi=math(g,'SUBTRACT',k,1.)
 for i in range(8):
  mid=math(g,'FLOOR',math(g,'MULTIPLY',math(g,'ADD',lo,hi),.5));age=sample(g,geo,'FLOAT',ages,math(g,'MULTIPLY',mid,n));cond=math(g,'GREATER_THAN',age,a);lo,hi=choose(g,cond,mid,lo),choose(g,cond,hi,mid)
 lo=math(g,'MINIMUM',lo,math(g,'SUBTRACT',k,2.));hi=math(g,'ADD',lo,1.)
 x=math(g,'MULTIPLY',lo,n);y=math(g,'MULTIPLY',hi,n);a0=sample(g,geo,'FLOAT',ages,x);a1=sample(g,geo,'FLOAT',ages,y);t=math(g,'MAXIMUM',0.,math(g,'MINIMUM',1.,math(g,'DIVIDE',math(g,'SUBTRACT',a,a0),math(g,'SUBTRACT',a1,a0))))
 p=sample(g,geo,'FLOAT_VECTOR',pos,math(g,'ADD',x,index));q=sample(g,geo,'FLOAT_VECTOR',pos,math(g,'ADD',y,index));base=named(g,'R54 literal original thin basis','FLOAT_VECTOR');d0=vmath(g,'SUBTRACT',p,base);d1=vmath(g,'SUBTRACT',q,base);delta=vmath(g,'ADD',vmath(g,'SCALE',d0,math(g,'SUBTRACT',1.,t)),vmath(g,'SCALE',d1,t));sp=g.nodes.new('GeometryNodeSetPosition');connect(g,gi.outputs['Geometry'],sp.inputs['Geometry']);connect(g,delta,sp.inputs['Offset']);connect(g,sp.outputs['Geometry'],go.inputs['Geometry']);return g,spec
def add_cambium(bpy,S,D,driver,VA,schedule,witness,socket,packedproof):
 source=Path(schedule);q=(source/'source-proof.json').read_bytes();P=json.loads(q);raw=(source/'bounded-native-relative-keys.f32').read_bytes();w=(Path(witness)/'source-proof.json').read_bytes();W=json.loads(w);pp=Path(packedproof).read_bytes();Q=json.loads(pp)
 assert H(q)=='28634a27277e0612c506d46148bd042246c59562e22a984be06309b6d98ab3cb' and H(raw)==P['actual_native_relative_key_source_sha256']=='f54c42adaf1350b1365b61c839306b99b0d0d71c3e08f404c2b969e9915347c7' and P['actual_candidate_ready'] and W['actual_candidate_ready'] and H(w)=='caa5f50fd5200cfa29f4ca1afdf4b27159a2d92829c8711815d98d1bb4b49e29' and Q['actual_candidate_ready'] and Q['actual_input_schedule_sha256']==H(q) and Q['actual_raw_packed_source_target_sha256']==H(raw)
 g,spec=build_group(D);coll=D.collections.new('R54 literal native per-owner source age points · editable original targets');S.collection.children.link(coll);out=[]
 for r in P['actual_source_object_rows']:
  i=r['axis'];name='Wood continuous bole · shared annual rings'if i==-1 else f'Wood seamless proximal support {i:04d}';o=D.objects[name];K=o.data.shape_keys.key_blocks;old=[points(k)for k in K];basis=old[0];assert H(basis)==r['actual_native_basis_sha256'];src=r['actual_source_keys'];N=len(o.data.vertices);assert 2<=len(src)<=256 and src[-1]['age']==19.5
  packed=[];age=[]
  for x in src:
   b=raw[x['offset']:x['offset']+x['bytes']];assert H(b)==x['sha256'] and len(b)==len(basis);packed.append(b);age.append(x['age'])
  assert packed[-1]==basis;buf=b''.join(packed);v=np.frombuffer(buf,'<f4');me=D.meshes.new(f'R54 literal wood age source {i:04d}');me.vertices.add(len(v)//3);me.vertices.foreach_set('co',v);me.update();p=D.objects.new(me.name,me);coll.objects.link(p);p.hide_render=True;p.hide_set(True);p.display_type='WIRE';a=me.attributes.new('R54 literal source age','FLOAT','POINT');a.data.foreach_set('value',np.repeat(np.asarray(age,'f4'),N));check=np.empty(len(v),'f4');me.vertices.foreach_get('co',check);assert check.tobytes()==buf
  a=o.data.attributes.new('R54 literal original thin basis','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',np.frombuffer(basis,'<f4'));mods=[m.name for m in o.modifiers];md=o.modifiers.new('R54 editable packed native cambial correction before existing hooks','NODES');md.node_group=g;md[spec['Source']]=p;md[spec['Years']]=0.;md[spec['Vertex count']]=N;md[spec['Key count']]=len(src);o.modifiers.move(len(o.modifiers)-1,0);driver(o,md.path_from_id()+'["'+spec['Years']+'"]','a',VA)
  assert [m.name for m in list(o.modifiers)[1:]]==mods and [points(k)for k in K]==old
  out.append(dict(axis=i,actual_original_native_shape_key_hashes=[H(x)for x in old],actual_literal_native_packed_source_sha256=H(buf),actual_packed_source_object=p.name,actual_source_key_rows=len(src),actual_native_original_hook_names=mods))
  if len(out)%20==0:print('R54 packed literal editable native source actor',len(out),flush=True)
 sr=(Path(socket)/'derived-only-proof.json').read_bytes();S0=json.loads(sr);assert H(sr)==W['actual_source_r53_derivation_sha256']=='2b096c324d5b3908c87614195fcea97e637052d270abd2abea11645801a28cec' and S0['actual_parent_r52_derivation_sha256']==P['actual_parent_r52_derivation_sha256'] and S0['actual_all_r52_shape_target_bytes_exact'];rigs={int(x['native_axis_id']):x for x in D.objects if 'native_axis_id'in x};srows=[]
 for r in S0['actual_source_root_socket_rows']:
  i=r['axis'];o=rigs[i];assert 32<=i<=38 and int(o.parent['native_axis_id'])==0 and max(abs(float(x)-y)for x,y in zip(o.location,r['actual_original_root_socket_xyz']))<1e-7
  a=r['actual_original_root_socket_xyz'][2];b=r['actual_early_target_root_socket_z'];u='min(1,max(0,(a-5)/14.5))';v='min(1,max(0,(a-1.1)/1.7))';expr=f'{a:.17g}+({b-a:.17g}+.0025*({v})*({v})*(3-2*({v})))*(1-({u})*({u})*(3-2*({u})))';assert len(expr)<256;driver(o,'location',expr,VA,2);assert o.animation_data.drivers.find('location',index=2).driver.is_simple_expression;o['R53 original root socket z']=a;o['R53 actual young root socket target z']=b;o['R53 established young root crest target z']=b+.0025;srows.append(dict(axis=i,actual_original_local_root_z=a,actual_target_local_root_z=b,actual_driver_expression=expr))
 assert len(srows)==7;edge=bind_actual_edge(D,S);z=dict(actual_R54_packed_source_proof_sha256=H(pp),actual_R53_root_socket_driver_rows=srows,actual_source_schedule_sha256=H(q),actual_independent_early_root_branch_source_sha256=H(w),actual_157_packed_native_wood_rows=out,actual_direct_needle_true_evaluated_edge_owners=edge,actual_candidate_only=True);D.texts.new('R54 literal native packed editable cambium receipt').write(json.dumps(z,sort_keys=True));return z
