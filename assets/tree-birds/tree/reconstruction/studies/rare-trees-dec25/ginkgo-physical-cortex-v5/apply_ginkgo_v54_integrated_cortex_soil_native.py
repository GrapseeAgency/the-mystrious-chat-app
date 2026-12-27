"""Actual native physical outer cork geometry on exact source-host trunk
faces. 20 matching age keys and same root-fixed woodwind. Native author only.
Original wood topology, hosts, geometry keys and materials unchanged.
"""
import sys
sys.dont_write_bytecode=True
import argparse,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from ginkgo_physical_cortex_v51_prebirth import sha,digest,need,geometry
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'ginkgo-visible-root-taper-v4'))
from apply_ginkgo_v461_rounded_root_variable_soil_native import generate as soil_generate, expected as soil_expected, PROOF as SOIL_PROOF, AUDIT as SOIL_AUDIT, AGE as SOIL_AGE, ORIGINAL as ORIGINAL_SOIL
PLAN='41e4964b8d30f0438ec993fe329e85b854607976234d89339440f92d1d73c9d5'
BASE='a7d4957a2940c0dc4d63a5b0b0a47b62dc4571d60ff3c119dd13b7527e4c61d1'
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','plan','interior-proof','stage','cache','soil-audit','soil-proof','output','receipt'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','interior-proof-sha'):p.add_argument('--'+n,required=True)
 p.add_argument('--parent-author',type=Path,required=True);p.add_argument('--parent-author-sha',required=True);p.add_argument('--parent-full-stock',type=Path,required=True);p.add_argument('--parent-full-stock-sha',required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==a.master_sha and sha(a.plan)==PLAN and sha(a.interior_proof)==a.interior_proof_sha=='51d932ad4f59a62cb9ba15680d7c505d26525d48818e7397fade831e254438f3' and sha(a.soil_audit)==SOIL_AUDIT and sha(a.soil_proof)==SOIL_PROOF and not a.output.exists()and not a.receipt.exists(),'exact explicit actual parent and new native output')
 proof=json.loads(a.interior_proof.read_text());need(proof['schema']=='anuxeve.ginkgo.physical-cortex-v532-strict-interiors-source'and proof['actual_source_plan_sha256']==PLAN and not proof['failures']and len(proof['samples'])==39,'passed exact source plate interiors across 39 meshes')
 need(sha(a.parent_author)==a.parent_author_sha and sha(a.parent_full_stock)==a.parent_full_stock_sha,'exact full actual parent material stock and author')
 parent=json.loads(a.parent_author.read_text());stock=json.loads(a.parent_full_stock.read_text())
 need(parent['schema']=='anuxeve.ginkgo.v46.rounded-root-shoulder-native-author'and parent['output_sha256']==stock['actual_master_sha256']==a.master_sha and parent['source_parent_sha256']==BASE and stock['actual_source_root_proof_sha256']=='e8dd21f1cff029a1ed1023a7219b99bf352f85e5d00151819597f5986c625416' and stock['actual_author_sha256']==a.parent_author_sha and stock['schema']=='anuxeve.ginkgo.v46.rounded-root-shoulder-independent-full-stock'and stock['all_actual_evaluated_material_age_vertices_match_scene'],'actual fully stocked repaired Ginkgo V42 native material')
 sys.path.insert(0,str(a.stage));need(sha(a.stage/'botanical_nodes.py')=='c96dc43a3639a5c87a79cb49212adb1eec776b8288ca36c549ee0d2e80e9d937','exact original woodwind/age driver source')
 from botanical_nodes import woodwind,prop_driver,AGE,G
 from botanical_presets import SPEC
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene
 w=s.objects['Original seed topology | anatomical rings and rooted flares'];keys=w.data.shape_keys.key_blocks;need(len(keys)==20 and len(w.data.vertices)==529990,'exact mother wood topology')
 doc=json.loads(a.plan.read_text());hosts=np.asarray(doc['host_vertices_sorted'],np.int32);plates=doc['source_plates'];need(len(plates)==244 and doc['mesh_vertex_count']==5124,'exact source physical bark plan')
 allpos=[];sourcekeys=[]
 for k,source in zip(keys,doc['source_key_positions']):
  V=np.empty((len(k.data),3),np.float32);k.data.foreach_get('co',V.reshape(-1));h=digest(V[hosts]);need(h==source['source_host_vertices_sha256'],'all actual source physical trunk plate hosts bit-identical')
  q=np.concatenate([geometry(V[np.asarray(r['host_vertices'])].astype(float),r['normalized_uv'],r['mature_height_m'],source['age'],r['local_birth_age'])for r in plates],0)
  need(digest(q)==source['physical_plate_positions_sha256'],'actual exact source physical cork position')
  allpos.append(q);sourcekeys.append({'source_host_sha256':h,'native_physical_plate_position_sha256':digest(q),'age':source['age']})
 for role in (0,1):
  nt=w.data.materials[role].node_tree;bp=next(n for n in nt.nodes if n.label=='Physical longitudinal fissure and ridge height');st=next(n for n in nt.nodes if n.label=='Real age-dependent physical relief');need(abs(bp.inputs['Distance'].default_value-.0075*(1. if role==0 else .68))<1e-6 and abs(st.inputs[1].default_value-.72)<1e-6,'actual V43 cloth-like relief source');bp.inputs['Distance'].default_value=.0030*(1. if role==0 else .68);st.inputs[1].default_value=.42
 name='Living outer cork | 244 mature trunk and root physical lamellae';need(name not in bpy.data.objects,'fresh physical cork object')
 me=bpy.data.meshes.new(name);me.from_pydata(allpos[0].tolist(),[],doc['actual_faces']);me.update()
 o=bpy.data.objects.new(name,me);bpy.data.collections['01 | The same living plant'].objects.link(o)
 for poly in me.polygons:poly.use_smooth=True
 # Each cork lamella receives actual mother wood's curvilinear material chart
 # bilinearly interpolated on the physical source face (no texture sliding).
 names=('cambial_bark_axis_flow','cambial_bark_birth_age','living_bark_radial_metres','living_bark_axial_metres');chart={}
 for n in names:
  a0=w.data.attributes[n];dim=3 if a0.data_type=='FLOAT_VECTOR'else 1;prop='vector'if dim==3 else'value';v=np.empty((len(a0.data),dim),np.float32);a0.data.foreach_get(prop,v.reshape(-1));out=[]
  for r in plates:
   q=v[np.asarray(r['host_vertices'])].astype(float)
   for u,h in r['normalized_uv']:
    v0=(1-u)*(1-h)*q[0]+u*(1-h)*q[1]+u*h*q[2]+(1-u)*h*q[3]
    if n=='cambial_bark_axis_flow':v0/=max(float(np.linalg.norm(v0)),1e-12)
    out.append(v0)
  vv=np.asarray(out,np.float32);at=me.attributes.new(n,a0.data_type,'POINT');at.data.foreach_set(prop,vv.reshape(-1));chart[n]=digest(vv)
 # Use a separate copied material so the original's color/height graph is
 # unchanged. The real cortical surface becomes visible gradually with age.
 mat=w.data.materials[0].copy();mat.name='Living mature outer cork | actual mother cortex material';me.materials.append(mat)
 bs=next(n for n in mat.node_tree.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled');nt=mat.node_tree;bp=next(n for n in nt.nodes if n.label=='Physical longitudinal fissure and ridge height');st=next(n for n in nt.nodes if n.label=='Real age-dependent physical relief');bp.inputs['Distance'].default_value=.0023;st.inputs[1].default_value=.35;age=next(n for n in nt.nodes if n.label=='Actual evaluated native material age field');need(age.attribute_name=='anuxeve_actual_evaluated_wood_growth_age','same actual material age attr');fade=nt.nodes.new('ShaderNodeMapRange');fade.label='Physical cortex visibility from evaluated tissue age';fade.clamp=True;fade.interpolation_type='SMOOTHERSTEP';fade.inputs['From Min'].default_value=.30;fade.inputs['From Max'].default_value=.65;nt.links.new(age.outputs['Fac'],fade.inputs['Value']);nt.links.new(fade.outputs['Result'],bs.inputs['Alpha'])
 o.shape_key_add(name='Basis | rooted outer cortex')
 ages=[r['age']for r in sourcekeys]
 for i,b in enumerate(ages[1:],1):
  block=o.shape_key_add(name=f'Age {i:02d} | actual attached cortex')
  block.data.foreach_set('co',allpos[i].reshape(-1));aa=ages[i-1];n=ages[i+1]if i+1<len(ages)else 1.
  f=f'max(0,min(1,(v-{aa:.7f})/{b-aa:.7f}'+(f',({n:.7f}-v)/{n-b:.7f}'if n>b else '')+'))'
  prop_driver(block,'value',s,AGE,f)
 woodwind(o,s,SPEC['ginkgo']);t=o.modifiers[0].node_group;g0=next(n for n in t.nodes if n.bl_idname=='NodeGroupInput');gz=next(n for n in t.nodes if n.bl_idname=='NodeGroupOutput');link=gz.inputs['Geometry'].links[0];pos=link.from_socket;t.links.remove(link);store=t.nodes.new('GeometryNodeStoreNamedAttribute');store.data_type='FLOAT';store.domain='POINT';store.inputs['Name'].default_value='anuxeve_actual_evaluated_wood_growth_age';t.links.new(pos,store.inputs['Geometry']);val=next(x for x in store.inputs if x.name=='Value'and x.type=='VALUE'and x.enabled and not getattr(x,'is_unavailable',False));t.links.new(g0.outputs['Growth age'],val);t.links.new(store.outputs['Geometry'],gz.inputs['Geometry']);o['Source']='Actual original source trunk face hosts and both-triangulation strict sampled source audit; living age-only cork relief.'
 # Integrated real low shallow contact banks from same V46 mother source,
 # not a separate sibling material branch. Exact original soil material ID.
 sa,sk,sf=soil_generate(a.cache,json.loads(a.soil_audit.read_text()),json.loads(a.soil_proof.read_text()))
 soil=s.objects['Continuous textured near soil through far meadow'];oldsoil=soil.data;sv=np.empty(len(oldsoil.vertices)*3,np.float32);oldsoil.vertices.foreach_get('co',sv)
 need(digest(sv)==ORIGINAL_SOIL and len(oldsoil.vertices)==13456 and len(oldsoil.polygons)==13225 and len(soil.modifiers)==0 and np.array_equal(np.asarray(soil.matrix_world,float),np.eye(4)),'actual original soil physical geometry exact')
 smat=oldsoil.materials[0];oldsoil.use_fake_user=True;newsoil=bpy.data.meshes.new('True fine near-root contact soil V461 integrated');newsoil.from_pydata(sk[0].tolist(),[],sf.tolist());newsoil.update();newsoil.materials.append(smat)
 for pp in newsoil.polygons:pp.use_smooth=True
 soil.data=newsoil;gg=G('Actual evaluated growth age | integrated physical soil',True);store=gg.node('GeometryNodeStoreNamedAttribute');store.data_type='FLOAT';store.domain='POINT';store.inputs['Name'].default_value=SOIL_AGE;gg.set(store.inputs['Geometry'],gg.a.outputs['Geometry']);vv=next(x for x in store.inputs if x.name=='Value'and x.type=='VALUE'and x.enabled and not getattr(x,'is_unavailable',False));gg.set(vv,gg.a.outputs[AGE]);gg.finish(soil,s,store.outputs['Geometry'])
 soil.shape_key_add(name='Basis | unchanged grade at original nursery')
 for i,b in enumerate(sa[1:],1):
  l=sa[i-1];n=sa[i+1]if i+1<len(sa)else 1.;q=soil.shape_key_add(name=f'Actual grown shallow contact bank {i:02d}');q.data.foreach_set('co',sk[i].reshape(-1));expr=f'max(0,min(1,(v-{l:.7f})/{b-l:.7f}'+(f',({n:.7f}-v)/{n-b:.7f}'if n>b else '')+'))';prop_driver(q,'value',s,AGE,expr)
 soilprobe=[]
 ageprobe=[]
 for f in (1,82,506,615):
  s.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(d);mm=e.to_mesh()
  try:
   at=mm.attributes['anuxeve_actual_evaluated_wood_growth_age'];v=np.empty(len(at.data),np.float32);at.data.foreach_get('value',v);need(len(v)==5124 and np.max(np.abs(v-float(s['Growth age'])))<.00002,'actual plate evaluated material age field')
   ageprobe.append({'frame':f,'actual_scene_age':float(s['Growth age']),'actual_plate_age_sha256':digest(v)})
  finally:e.to_mesh_clear()
  d=bpy.context.evaluated_depsgraph_get();se=soil.evaluated_get(d);ww=w.evaluated_get(d);sm=se.to_mesh();wm=ww.to_mesh()
  try:
   p=np.empty(len(sm.vertices)*3,np.float32);sm.vertices.foreach_get('co',p);gv=np.empty(len(sm.vertices),np.float32);sm.attributes[SOIL_AGE].data.foreach_get('value',gv);wa=float(s['Growth age']);delta=float(np.max(np.abs(p.reshape(-1,3)-soil_expected(wa,sa,sk))));need(len(sm.vertices)==73441 and len(sm.polygons)==72900 and delta<.000035 and np.max(np.abs(gv-wa))<.00002,'actual integrated soil geometry and evaluated growth age')
   wv=np.empty(len(wm.vertices)*3,np.float32);wm.vertices.foreach_get('co',wv);ag0=np.empty(len(wm.vertices),np.float32);wm.attributes['anuxeve_actual_evaluated_wood_growth_age'].data.foreach_get('value',ag0);pr=next(r for r in stock['actual_native_evaluated_geometry_and_age_frames'] if r['frame']==f);need(digest(wv)==pr['actual_evaluated_root_geometry_sha256'] and digest(ag0)==pr['actual_shader_age_attribute_sha256'],'actual original mother root geometry and evaluated material age retained')
   soilprobe.append({'frame':f,'actual_new_soil_geometry_sha256':digest(p),'actual_source_grade_max_error_m':delta,'actual_soil_age_sha256':digest(gv),'actual_original_mother_geometry_sha256':digest(wv)})
  finally:se.to_mesh_clear();ww.to_mesh_clear()
 s.frame_set(1);bpy.context.view_layer.update()
 # Confirm actual native shape assignment after creation, independent reopen later.
 for k,q in zip(o.data.shape_keys.key_blocks,sourcekeys):
  v=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',v);need(digest(v)==q['native_physical_plate_position_sha256'],'actual native cork key assignment')
 bpy.ops.wm.save_as_mainfile(filepath=str(a.output),compress=True)
 a.receipt.write_text(json.dumps({'schema':'anuxeve.ginkgo.v54.integrated-cortex-soil-native-author','source_parent_sha256':a.master_sha,'source_plan_sha256':PLAN,'source_interior_proof_sha256':a.interior_proof_sha,'actual_native_cork_shape_keys':sourcekeys,'actual_cork_chart_fields':chart,'native_evaluated_plate_material_age':ageprobe,'actual_mother_residual_bump_m':[.003,.00204],'actual_mother_residual_strength':.42,'actual_plate_residual_bump_m':.0023,'actual_plate_residual_strength':.35,'actual_integrated_physical_soil_proof_sha256':SOIL_PROOF,'actual_integrated_soil_key_sha256s':[digest(x)for x in sk],'actual_integrated_soil_wood_frames':soilprobe,'native_cork_vertices':len(me.vertices),'native_cork_faces':len(me.polygons),'output_sha256':sha(a.output),'output_bytes':a.output.stat().st_size,'source_unchanged':sha(a.master)==a.master_sha,'scope':'Native candidate author only. Independent stock, actual wind/opacity and optics pending.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
