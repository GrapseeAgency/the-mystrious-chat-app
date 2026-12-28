from pathlib import Path
import hashlib,json
import numpy as np
from native_age_specific_strata_from_exact_fields_v50 import helpers
from native_install_v61_temporally_separated_host_bound_cortex import att
from verify_native_v611_actual_host_bound_cortex_cached import attr as readattr
from native_v706_current_f423_three_lip_specimen import clock_screen,rawhash,readmesh,actor_rows,NAME as OLD_OFFSET
from derive_v709_actual_host_bound_paper_weather_fields import derive,H
FIELD='V709 actual host coherent paper weather'
PROTOTYPE='V63 literal physical inset torn cortex source'
PAPER='V61 actual host bound cortical paper shells'
ROLES=('outer','underside','torn edge')
OLD=['V64 real metric longitudinal paper fibre '+x for x in ROLES]
NEW=['V709 actual host coherent old paper '+x for x in ROLES]
FIELD_SHA='b786f3dc8e09d1fc6673ebfb3c8cfdb9ee7e8ccb673e5208f51606cc605eb6f3'
def linked(s):assert len(s.links)==1;return s.links[0].from_socket
def scalar_mul(s,node,constant):
 z=s.node;assert z.bl_idname=='ShaderNodeMath'and z.operation=='MULTIPLY'and linked(z.inputs[0]).node==node and abs(z.inputs[1].default_value-constant)<1e-6;return z

def role_graph(m,clock,i,changed=False):
 g=m.node_tree;P=[n for n in g.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled'];assert len(P)==1;P=P[0]
 O=[n for n in g.nodes if n.bl_idname=='ShaderNodeOutputMaterial'and n.is_active_output];assert len(O)==1;opacity=linked(O[0].inputs['Surface']).node;assert opacity.bl_idname=='ShaderNodeMixShader'and linked(opacity.inputs[0]).node.attribute_name=='actual_v61_cortex_opacity'and linked(opacity.inputs[1]).node.bl_idname=='ShaderNodeBsdfTransparent'and linked(opacity.inputs[2]).node==P
 day=[n for n in g.nodes if n.bl_idname=='ShaderNodeValue'];assert len(day)==1;f=[d for d in g.animation_data.drivers if d.data_path==day[0].outputs[0].path_from_id('default_value')];assert len(f)==1 and f[0].driver.is_simple_expression and f[0].driver.expression=='d/365+1' and len(f[0].driver.variables)==1;v=f[0].driver.variables[0];assert v.name=='d'and v.type=='SINGLE_PROP'and v.targets[0].id==clock and v.targets[0].data_path=='["Day"]'
 final=linked(P.inputs['Base Color']).node;assert final.bl_idname=='ShaderNodeMixRGB'and final.blend_type=='MIX';fine=linked(final.inputs[1]).node;assert fine.bl_idname=='ShaderNodeMixRGB'and fine.blend_type=='MULTIPLY';stain=linked(fine.inputs[1]).node;assert stain.bl_idname=='ShaderNodeMixRGB'and stain.blend_type=='MIX';pal=linked(stain.inputs[1]).node;assert pal.bl_idname=='ShaderNodeValToRGB'and pal.label=='Actual same old cortex phase, warm oxidized surface';age=linked(pal.inputs[0]);assert age.node.bl_idname=='ShaderNodeMath'and age.node.operation=='FRACT'
 bump=linked(P.inputs['Normal']).node;assert bump.bl_idname=='ShaderNodeBump'and bump.label=='True paper-fibre optical microrelief'and abs(bump.inputs['Distance'].default_value-(.00018 if i==2 else .00034))<1e-7
 rough=linked(P.inputs['Roughness']).node;assert rough.operation=='MINIMUM';add=linked(rough.inputs[1]).node;assert add.operation=='ADD'and abs(add.inputs[0].default_value-(.74 if i==0 else .82))<1e-6;terms=linked(add.inputs[1]).node;assert terms.operation=='ADD';rw=linked(terms.inputs[0]).node;ra=linked(terms.inputs[1]).node;assert rw.operation==ra.operation=='MULTIPLY'and abs(rw.inputs[1].default_value-.15)<1e-6 and abs(ra.inputs[1].default_value-.09)<1e-6
 powderMul=linked(final.inputs[0]).node;assert powderMul.operation=='MULTIPLY'and abs(powderMul.inputs[1].default_value-(.66 if i==0 else .37))<1e-6
 if not changed:
  weather=linked(rw.inputs[0]);assert weather.node.bl_idname=='ShaderNodeTexNoise'and weather.node.label=='Broken older paper weathering along actual strip';stainMul=scalar_mul(linked(stain.inputs[0]),weather.node,.32 if i==0 else .13);powder=linked(ra.inputs[0]);assert linked(powderMul.inputs[0])==powder and powder.node.operation=='MULTIPLY'
  assert {l.to_socket.as_pointer()for l in weather.links}=={rw.inputs[0].as_pointer(),stainMul.inputs[0].as_pointer()};assert {l.to_socket.as_pointer()for l in powder.links}=={ra.inputs[0].as_pointer(),powderMul.inputs[0].as_pointer()}
 else:
  assert linked(rw.inputs[0]).node.label=='V709 actual old tissue stain gate'and linked(stain.inputs[0]).node.label=='V709 actual role stain blend';assert linked(ra.inputs[0])==linked(powderMul.inputs[0])and linked(ra.inputs[0]).node.label=='V709 exact host-bound retained paper source channels'
 return g,P,age,stain,rw,ra,powderMul
def graph_sig(m):
 g=m.node_tree
 def value(v):
  if v is None or isinstance(v,(str,bool,int,float)):return v
  if hasattr(v,'name_full'):return [type(v).__name__,v.name_full]
  if hasattr(v,'__iter__'):return [value(x)for x in v]
  raise AssertionError(type(v))
 nodes=[]
 for n in sorted(g.nodes,key=lambda x:x.name):
  p={k:value(getattr(n,k))for k in ('operation','blend_type','attribute_name','attribute_type','image','uv_map','interpolation','extension','use_clamp','noise_dimensions','noise_type','normalize')if hasattr(n,k)}
  if hasattr(n,'color_ramp'):p['ramp']=[n.color_ramp.interpolation,[(x.position,tuple(x.color))for x in n.color_ramp.elements]]
  nodes.append([n.name,n.bl_idname,n.label,p,[(s.identifier,value(s.default_value))for s in n.inputs if hasattr(s,'default_value')]])
 drivers=[]
 for f in g.animation_data.drivers:
  drivers.append([f.data_path,f.array_index,f.driver.expression,[(v.name,v.type,[(value(t.id),t.data_path)for t in v.targets])for v in f.driver.variables]])
 links=sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in g.links);return H(json.dumps([nodes,sorted(drivers,key=lambda a:(a[0],a[1])),links],sort_keys=True,separators=(',',':'),allow_nan=False).encode())
def source_target(D,stats):
 o=D.objects[PROTOTYPE];me=o.data;assert me.name==PROTOTYPE and len(me.vertices)==67362 and len(me.polygons)==127828
 ids=readattr(me,'V63 actual source shell patch','i4');loc=readattr(me,'V63 actual source shell local','i4');j=0;offset={}
 for row in stats:
  n=row['count'];i=row['id'];assert np.all(ids[j:j+n]==i)and np.array_equal(loc[j:j+n],np.arange(n,dtype='i4'));offset[i]=(j,n);j+=n
 assert j==len(ids) and len(offset)==45;assert H(readattr(me,OLD_OFFSET,'f4',3).astype('<f4').tobytes())=='3ece273dd81e572f544082bed617e67bd2a023737258b25f65a9b9dcb77542c1';return o,offset

def field_readback(bpy,D,raw,stats):
 o,offset=source_target(D,stats);values=np.frombuffer(raw,'<f4').reshape(-1,3);a=o.data.attributes[FIELD];assert a.data_type=='FLOAT_VECTOR'and a.domain=='POINT';actual=readattr(o.data,FIELD,'f4',3);assert np.array_equal(actual,values)and H(actual.astype('<f4').tobytes())==FIELD_SHA
 paper=D.objects[PAPER];dg=bpy.context.evaluated_depsgraph_get();ev=paper.evaluated_get(dg);me=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
 try:
  ids=readattr(me,'V63 actual source shell patch','i4');loc=readattr(me,'V63 actual source shell local','i4');z=readattr(me,FIELD,'f4',3);assert len(me.polygons)==31268 and len(ids)==len(loc)==len(z) and set(ids)=={1000690,1000884,1001314,1001424,1001761,1001875,1002483,1003011,1003234,1003652,1004161};expected=np.empty_like(z)
  for i in sorted(set(ids)):
   k=np.flatnonzero(ids==i);start,n=offset[int(i)];assert np.array_equal(np.sort(loc[k]),np.arange(n,dtype='i4'));expected[k]=values[start+loc[k]]
  assert np.array_equal(z,expected);mats=np.empty(len(me.polygons),'i4');me.polygons.foreach_get('material_index',mats);assert set(mats)=={0,1,2};return {'actual_raw_field_sha256':FIELD_SHA,'actual_evaluated_field_sha256':H(z.astype('<f4').tobytes()),'actual_visible_ids':sorted(int(i)for i in set(ids)),'actual_visible_source_vertices':len(z),'actual_evaluated_face_role_sha256':H(mats.astype('<i4').tobytes()),'actual_visible_faces':len(me.polygons)}
 finally:ev.to_mesh_clear()

def install(bpy,S,D,cache,stock):
 clock=clock_screen(bpy,S,D);raw,stats=derive(cache,stock);assert H(raw)==FIELD_SHA;o,_=source_target(D,stats);me=o.data;assert me.attributes.get(FIELD)is None and [x.name for x in me.materials]==OLD and all(D.materials.get(n)is None for n in NEW)
 assert all(all(x is None or x.name not in OLD for x in m.materials)for m in D.meshes if m!=me)
 old_sigs={};new_sigs={};changes=[]
 for i,name in enumerate(OLD):
  old=me.materials[i];role_graph(old,clock,i);old_sigs[name]=graph_sig(old);old.use_fake_user=True;m=old.copy();m.name=NEW[i];assert m.name==NEW[i];g,P,age,stain,rw,ra,powderMul=role_graph(m,clock,i)
  mn,mix,sm,stretch,noise,tex,attr=helpers(g);src=g.nodes.new('ShaderNodeAttribute');src.attribute_name=FIELD;src.attribute_type='GEOMETRY';q=g.nodes.new('ShaderNodeSeparateXYZ');q.label='V709 exact host-bound retained paper source channels';g.links.new(src.outputs['Vector'],q.inputs['Vector']);oxide,mineral,abrasion=q.outputs[:3]
  weather=mn('MULTIPLY',oxide,mn('MULTIPLY',mn('ADD',.45,mn('MULTIPLY',.55,mineral)),sm(age,.47,.88)));weather.node.label='V709 actual old tissue stain gate';s=mn('ADD',.05,mn('MULTIPLY',.35,weather));s=mn('MULTIPLY',s,1. if i==0 else .4);s.node.label='V709 actual role stain blend'
  g.links.new(s,stain.inputs[0]);g.links.new(weather,rw.inputs[0]);g.links.new(abrasion,ra.inputs[0]);g.links.new(abrasion,powderMul.inputs[0]);role_graph(m,clock,i,True);assert graph_sig(old)==old_sigs[name];new_sigs[m.name]=graph_sig(m);me.materials[i]=m;changes.append((me.name,i,name,m.name))
 att(me,FIELD,'FLOAT_VECTOR',np.frombuffer(raw,'<f4').reshape(-1,3));bpy.context.view_layer.update();read=field_readback(bpy,D,raw,stats);return {'scope':'Actual retained paper material-only source candidate; unchanged physical geometry and clock, no native/art acceptance until independent stock.','old_material_graphs':old_sigs,'new_material_graphs':new_sigs,'changed_slots':changes,'source_field_readback':read,'actual_45_source_field_rows_sha256':H((json.dumps(stats,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()),'actual_native_or_art_accepted':False}
def verify_install(bpy,S,D,cache,stock,auth):
 clock=clock_screen(bpy,S,D);raw,stats=derive(cache,stock);o,_=source_target(D,stats);me=o.data;assert [x.name for x in me.materials]==NEW and auth['changed_slots']==[[me.name,i,OLD[i],NEW[i]]for i in range(3)]
 for i,n in enumerate(OLD):
  old=D.materials[n];assert old.use_fake_user and graph_sig(old)==auth['old_material_graphs'][n];role_graph(old,clock,i)
  m=me.materials[i];role_graph(m,clock,i,True);assert graph_sig(m)==auth['new_material_graphs'][m.name]
 assert field_readback(bpy,D,raw,stats)==auth['source_field_readback'];return True
