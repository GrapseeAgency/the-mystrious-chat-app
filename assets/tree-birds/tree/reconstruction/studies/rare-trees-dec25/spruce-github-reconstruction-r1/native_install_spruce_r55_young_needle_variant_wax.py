"""Native source-only helper for an actual verified R54 candidate. Adds
only young realized needle physical offsets and true local wax fields.
Original donor ledger, base rotation/scale/clock and all adult meshes untouched."""
import json,hashlib,math
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def attr(g,name,t):
 n=g.nodes.new('GeometryNodeInputNamedAttribute');n.data_type=t;n.inputs['Name'].default_value=name;return n.outputs['Attribute']
def put(g,x,y):
 if hasattr(x,'is_output'):g.links.new(x,y)
 else:y.default_value=x
def mn(g,op,a,b=0.):
 n=g.nodes.new('ShaderNodeMath');n.operation=op;put(g,a,n.inputs[0]);put(g,b,n.inputs[1]);return n.outputs[0]
def sm(g,x,start,width):
 t=mn(g,'MINIMUM',1.,mn(g,'MAXIMUM',0.,mn(g,'DIVIDE',mn(g,'SUBTRACT',x,start),width)));return mn(g,'MULTIPLY',mn(g,'MULTIPLY',t,t),mn(g,'SUBTRACT',3.,mn(g,'MULTIPLY',2.,t)))
def vs(g,vec,scale):
 n=g.nodes.new('ShaderNodeVectorMath');n.operation='SCALE';put(g,vec,n.inputs[0]);put(g,scale,n.inputs['Scale']);return n.outputs['Vector']
def store(g,geometry,name,t,v):
 n=g.nodes.new('GeometryNodeStoreNamedAttribute');n.data_type=t;n.domain='POINT';n.inputs['Name'].default_value=name;put(g,geometry,n.inputs['Geometry']);put(g,v,n.inputs['Value']);return n.outputs['Geometry']
def source(p):
 b=(p/'source-proof.json').read_bytes();p0=json.loads(b);raw=(p/'actual-juvenile-needle-shape-wax-source.json').read_bytes();assert p0['actual_candidate_ready']and H(raw)==p0['actual_source_geometry_sha256'];return b,json.loads(raw)
def install(bpy,S,D,source_dir):
 proof,P=source(Path(source_dir));q=json.loads(D.texts['R21 actual native original station-preserving direction repair'].as_string());assert q['actual_first_flush_additive_source']['actual_all_1570_direct_source_rows_sha256']==P['actual_juvenile_source_rows_sha256'];assert len([x for x in S.objects if 'shared_distal_site_owner'in x])==5488
 proto=D.objects['D6 locally realized genuine needle prototype'];old=proto.data;v=np.empty(len(old.vertices)*3,'f4');old.vertices.foreach_get('co',v);assert np.array_equal(v.reshape(-1,3),np.asarray(P['actual_original_needle_prototype_vertices'],'f4'));assert all(tuple(p.vertices)==tuple(f)for p,f in zip(old.polygons,P['actual_original_prototype_faces']))
 # Keep actual old juvenile and original adult prototype mesh bytes; only
 # the isolated early material slot gets a new source-specific wax shader.
 prior=old.materials[0];M=prior.copy();M.name='R55 true young needle local developing glaucous wax';prior.use_fake_user=True;old.materials[0]=M;G=M.node_tree;bsdf=G.nodes.get('Principled BSDF');original=bsdf.inputs['Base Color'].links[0].from_socket
 def field(name):
  n=G.nodes.new('ShaderNodeAttribute');n.attribute_name=name;n.attribute_type='GEOMETRY';return n.outputs['Fac']
 wax=field('R55 physical needle wax');fresh=field('R55 true newest tissue');mix=G.nodes.new('ShaderNodeMixRGB');mix.label='Small living green bias only on actually newly opened needles';put(G,mn(G,'MULTIPLY',fresh,.13),mix.inputs[0]);put(G,original,mix.inputs[1]);mix.inputs[2].default_value=(.16,.295,.145,1)
 w=G.nodes.new('ShaderNodeMixRGB');w.label='Individual wax glaucous coat, not colour replacement';put(G,mn(G,'MULTIPLY',wax,.42),w.inputs[0]);put(G,mix.outputs[0],w.inputs[1]);w.inputs[2].default_value=(.205,.318,.324,1);put(G,w.outputs[0],bsdf.inputs['Base Color']);put(G,mn(G,'ADD',.56,mn(G,'MULTIPLY',.18,wax)),bsdf.inputs['Roughness']);put(G,mn(G,'SUBTRACT',.24,mn(G,'MULTIPLY',.10,wax)),bsdf.inputs['Specular IOR Level'])
 # Literal normalized delta vertex storage shared across all juvenile
 # owner graphs. Same 24 original prototype point IDs are untouched.
 V=np.asarray([q for r in P['actual_physical_variants']for q in r['actual_exact_old_local_delta']],'f4');mesh=D.meshes.new('R55 literal physical young needle shape offsets');mesh.vertices.add(len(V));mesh.vertices.foreach_set('co',V.ravel());mesh.update();source=D.objects.new(mesh.name,mesh);S.collection.objects.link(source);source.hide_render=True;source.hide_set(True);table={}
 for r in P['actual_literal_station_variant_records']:table.setdefault(r['actual_axis'],{})[r['actual_persistent_station']]=r
 report=[]
 for o in [x for x in S.objects if 'd6_actual_juvenile_surface_owner'in x]:
  i=int(o['d6_actual_juvenile_surface_owner']);rr=table[i];n=len(o.data.vertices);assert set(rr)==set(range(n));m=o.data
  for name,typ,val in (('R55 fixed physical needle family','INT',[rr[j]['actual_shape_variant_id']for j in range(n)]),('R55 fixed individual wax potential','FLOAT',[rr[j]['actual_wax_seed']for j in range(n)])):
   a=m.attributes.new(name,typ,'POINT');a.data.foreach_set('value',val)
  g=o.modifiers[0].node_group;assert g.name.endswith('live juvenile cambium');Jnode=next(v for v in g.nodes if v.bl_idname=='GeometryNodeInstanceOnPoints');Real=next(v for v in g.nodes if v.bl_idname=='GeometryNodeRealizeInstances');out=next(v for v in g.nodes if v.bl_idname=='NodeGroupOutput');I=next(v for v in g.nodes if v.bl_idname=='NodeGroupInput');width=next(v for v in g.nodes if v.label=='Measured length at maturity');elapsed=next(v for v in g.nodes if v.label=='Time since this actual station opened')
  point=Jnode.inputs['Points'].links[0].from_socket;g.links.remove(Jnode.inputs['Points'].links[0]);point=store(g,point,'R55 actual original opening metric scale','FLOAT',width.outputs[0]);point=store(g,point,'R55 actual old local needle rotation','FLOAT_VECTOR',attr(g,'organ_rotation','FLOAT_VECTOR'));point=store(g,point,'R55 actual elapsed needle age','FLOAT',elapsed.outputs[0]);point=store(g,point,'R55 fixed physical needle family','INT',attr(g,'R55 fixed physical needle family','INT'));point=store(g,point,'R55 fixed individual wax potential','FLOAT',attr(g,'R55 fixed individual wax potential','FLOAT'));put(g,point,Jnode.inputs['Points'])
  clock=attr(g,'R55 actual elapsed needle age','FLOAT');scale=attr(g,'R55 actual original opening metric scale','FLOAT');rotation=attr(g,'R55 actual old local needle rotation','FLOAT_VECTOR');family=attr(g,'R55 fixed physical needle family','INT');idx=attr(g,'d6_prototype_vertex_index','INT')
  ob=g.nodes.new('GeometryNodeObjectInfo');ob.transform_space='ORIGINAL';ob.inputs['Object'].default_value=source;pos=g.nodes.new('GeometryNodeInputPosition');n0=g.nodes.new('GeometryNodeSampleIndex');n0.data_type='FLOAT_VECTOR';n0.domain='POINT';n0.clamp=False;put(g,ob.outputs['Geometry'],n0.inputs['Geometry']);v0=[s for s in n0.inputs if s.name=='Value' and s.enabled and not getattr(s,'is_unavailable',False)];assert len(v0)==1;put(g,pos.outputs[0],v0[0]);put(g,mn(g,'ADD',mn(g,'MULTIPLY',family,24.),idx),n0.inputs['Index']);v1=[s for s in n0.outputs if s.name=='Value'and s.enabled and not getattr(s,'is_unavailable',False)];assert len(v1)==1
  delta=vs(g,v1[0],mn(g,'MULTIPLY',scale,sm(g,clock,.06,.62)));rotate=g.nodes.new('ShaderNodeVectorRotate');rotate.rotation_type='EULER_XYZ';put(g,delta,rotate.inputs['Vector']);put(g,rotation,rotate.inputs['Rotation']);p0=g.nodes.new('GeometryNodeSetPosition');put(g,Real.outputs['Geometry'],p0.inputs['Geometry']);put(g,rotate.outputs[0],p0.inputs['Offset'])
  # Real age and mild local weather are independent from the untouched
  # crown_tone field; physical needle longitudinal wax varies subtly.
  young=sm(g,clock,.18,1.1);aged=mn(g,'SUBTRACT',1.,mn(g,'MULTIPLY',.20,sm(g,clock,3.5,2.5)));s=mn(g,'DIVIDE',mn(g,'FLOOR',mn(g,'DIVIDE',idx,4.)),5.);surface=mn(g,'ADD',.55,mn(g,'MULTIPLY',.45,mn(g,'POWER',mn(g,'MAXIMUM',0.,mn(g,'SINE',mn(g,'MULTIPLY',math.pi,s))),.8)));seed=attr(g,'R55 fixed individual wax potential','FLOAT');day=I.outputs['Local day'];weather=mn(g,'ADD',1.,mn(g,'MULTIPLY',.04,mn(g,'COSINE',mn(g,'MULTIPLY',math.tau/365.,day))));wax=mn(g,'MULTIPLY',mn(g,'ADD',.10,mn(g,'MULTIPLY',.68,young)),mn(g,'MULTIPLY',aged,mn(g,'MULTIPLY',mn(g,'ADD',.70,mn(g,'MULTIPLY',.30,seed)),mn(g,'MULTIPLY',surface,weather))));wax=mn(g,'MAXIMUM',0.,mn(g,'MINIMUM',1.,wax));geom=store(g,p0.outputs['Geometry'],'R55 physical needle wax','FLOAT',wax);geom=store(g,geom,'R55 true newest tissue','FLOAT',mn(g,'SUBTRACT',1.,young));g.links.remove(out.inputs['Geometry'].links[0]);put(g,geom,out.inputs['Geometry']);report.append(dict(owner=i,actual_original_persistent_stations=n,actual_original_group_retained=True))
 assert sum(x['actual_original_persistent_stations']for x in report)==1570;result=dict(actual_r55_source_proof_sha256=H(proof),actual_all_1570_original_young_station_fields_unchanged=True,actual_original_5488_mature_linked_sprays_unchanged=True,actual_independent_physical_variant_source_rows=report,actual_native_delta_shape_points=len(V));D.texts.new('R55 actual living needle shape and wax source receipt').write(json.dumps(result,sort_keys=True));return result
