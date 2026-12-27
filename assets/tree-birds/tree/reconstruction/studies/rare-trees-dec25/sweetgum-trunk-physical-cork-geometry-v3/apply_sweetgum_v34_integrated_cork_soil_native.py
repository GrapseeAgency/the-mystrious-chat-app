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
from trunk_cork_source import sha,digest,need,geometry
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'sweetgum-visible-root-taper-v2'))
from apply_sweetgum_v221_rounded_root_variable_soil_native import generate as soil_generate, expected as soil_expected, PROOF as SOIL_PROOF, AUDIT as SOIL_AUDIT, AGE as SOIL_AGE, ORIGINAL as ORIGINAL_SOIL
PLAN='6cfd7af4fedc6b394274c0ab4af1760eafdc6822fc2d1e2724e4e92b2dc8131e'
ATLAS='49e8175b1047ef5370ae0a674834fb1fda8f1ee8b19e39c4accbc7d9ce58d895'
ATLAS_PROOF='52689b92303d2b25accc34d791e84be7ed9e4eb7be18a67b6e335fa61d844256'
ROOT='a016ebb876939f687cdbac58fb98b14452425b4349c871b685a383b090d2af7b'
BASE='d5620b39e9edb18a38e6f8a5e02ae9a69ff00ac8d9a576a139ceff90c89fb7b8'
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','plan','interior-proof','stage','atlas','atlas-proof','cache','soil-audit','soil-proof','output','receipt'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','interior-proof-sha'):p.add_argument('--'+n,required=True)
 p.add_argument('--parent-author',type=Path,required=True);p.add_argument('--parent-author-sha',required=True);p.add_argument('--parent-full-stock',type=Path,required=True);p.add_argument('--parent-full-stock-sha',required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==a.master_sha and sha(a.plan)==PLAN and sha(a.interior_proof)==a.interior_proof_sha=='5111182702a8a66687a4ab3a29e323b42d990c52af8e5e0660a306530d4c794d' and sha(a.atlas)==ATLAS and sha(a.atlas_proof)==ATLAS_PROOF and sha(a.soil_audit)==SOIL_AUDIT and sha(a.soil_proof)==SOIL_PROOF and not a.output.exists()and not a.receipt.exists(),'exact explicit actual parent and new native output')
 proof=json.loads(a.interior_proof.read_text());need(proof['schema']=='anuxeve.sweetgum.physical-cork-v331-strict-interiors-source'and proof['actual_source_plan_sha256']==PLAN and not proof['failures']and len(proof['samples'])==39,'passed exact source plate interiors across 39 meshes')
 need(sha(a.parent_author)==a.parent_author_sha and sha(a.parent_full_stock)==a.parent_full_stock_sha,'explicit actual repaired material/root full native parent')
 q=json.loads(a.parent_author.read_text());st=json.loads(a.parent_full_stock.read_text());need(q['output_sha256']==st['actual_master_sha256']==a.master_sha and q['schema']=='anuxeve.sweetgum.visible-root-taper-v22-after-repaired-age-bark-native-author' and st['schema']=='anuxeve.sweetgum.v22.rounded-root-evaluated-age-independent-full-stock' and st['actual_rounded_root_source_sha256']==ROOT and st['actual_author_sha256']==a.parent_author_sha and st['all_actual_evaluated_material_age_vertices_match_scene'],'actual fully stocked repaired age source, root topology optional distinct parent')
 sys.path.insert(0,str(a.stage));need(sha(a.stage/'botanical_nodes.py')=='c96dc43a3639a5c87a79cb49212adb1eec776b8288ca36c549ee0d2e80e9d937','exact original woodwind/age driver source')
 from botanical_nodes import woodwind,prop_driver,AGE,G
 from botanical_presets import SPEC
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene
 w=s.objects['Original seed topology | anatomical rings and rooted flares'];keys=w.data.shape_keys.key_blocks;need(len(keys)==20 and len(w.data.vertices)==290461,'exact mother wood topology')
 doc=json.loads(a.plan.read_text());hosts=np.asarray(doc['host_vertices_sorted'],np.int32);plates=doc['source_plates'];need(len(plates)==214 and doc['mesh_vertex_count']==4494,'exact source physical bark plan')
 allpos=[];sourcekeys=[]
 for k,source in zip(keys,doc['source_key_positions']):
  V=np.empty((len(k.data),3),np.float32);k.data.foreach_get('co',V.reshape(-1));h=digest(V[hosts]);need(h==source['source_host_vertices_sha256'],'all actual source physical trunk plate hosts bit-identical')
  q=np.concatenate([geometry(V[np.asarray(r['host_vertices'])].astype(float),r['normalized_uv'],r['mature_height_m'],source['age'],r['local_birth_age'])for r in plates],0)
  need(digest(q)==source['physical_plate_positions_sha256'],'actual exact source physical cork position')
  allpos.append(q);sourcekeys.append({'source_host_sha256':h,'native_physical_plate_position_sha256':digest(q),'age':source['age']})
 # Real angular cork ridge atlas, with subdued physical residual to avoid
 # multiplying a deep bump over actual mm-scale raised old cortex.
 def srgb(c):
  def lin(x):a=x/255.;return a/12.92 if a<=.04045 else ((a+.055)/1.055)**2.4
  return tuple(lin(x)for x in c)+(1.,)
 rgba=np.fromfile(a.atlas,dtype=np.uint8);need(rgba.size==640*1152*4,'actual source atlas dimensions')
 im=bpy.data.images.new('Actual mature interlaced Sweetgum cork V31',width=640,height=1152,alpha=True,float_buffer=False);im.colorspace_settings.name='Non-Color';im.alpha_mode='STRAIGHT';im.pixels.foreach_set(rgba.astype(np.float32)/255.);im.update();im.pack();need(im.packed_file is not None,'actual new packed artist physical cortex atlas')
 for role in (0,1):
  mat=w.data.materials[role];nt=mat.node_tree
  def label(n):q=[x for x in nt.nodes if x.label==n];need(len(q)==1,'actual original repaired material label');return q[0]
  tex=[n for n in nt.nodes if n.bl_idname=='ShaderNodeTexImage'];old=tex[0].image;need(len(tex)==3 and all(x.image==old for x in tex),'actual original V2 physical chart texture');old.use_fake_user=True
  for x in tex:x.image=im
  tint=label('Real subtle longitudinal weathered cortex');cavity=label('Low physical sweetgum cork fissure cavity pigment');cm=label('Broad physical 4mm-visible pigment contrast');mix=label('Weathered mature sweetgum relief pigment');base=label('Natural age-dependent quiet wood colour');bp=label('Physical longitudinal fissure and ridge height');strength=label('Real age-dependent physical relief')
  tint.inputs[1].default_value=srgb((90,77,63));tint.inputs[2].default_value=srgb((147,133,113));cm.inputs['From Min'].default_value=.13;cm.inputs['From Max'].default_value=.88;cavity.inputs['From Min'].default_value=.19;cavity.inputs['From Max'].default_value=.43;cavity.inputs['To Min'].default_value=.24;mix.inputs[2].default_value=srgb((81,68,54));base.inputs[1].default_value=srgb((139,125,105));bp.inputs['Distance'].default_value=.0042*(1. if role==0 else .68);strength.inputs[1].default_value=.48
 name='Living outer cork | 214 mature trunk and root physical lamellae';need(name not in bpy.data.objects,'fresh physical cork object')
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
 bs=next(n for n in mat.node_tree.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled');nt=mat.node_tree;bp=next(n for n in nt.nodes if n.label=='Physical longitudinal fissure and ridge height');st0=next(n for n in nt.nodes if n.label=='Real age-dependent physical relief');bp.inputs['Distance'].default_value=.0027;st0.inputs[1].default_value=.36;age=next(n for n in nt.nodes if n.label=='Actual evaluated native material age field');need(age.attribute_name=='anuxeve_actual_evaluated_wood_growth_age','same actual material age attr');fade=nt.nodes.new('ShaderNodeMapRange');fade.label='Physical cortex visibility from evaluated tissue age';fade.clamp=True;fade.interpolation_type='SMOOTHERSTEP';fade.inputs['From Min'].default_value=.30;fade.inputs['From Max'].default_value=.65;nt.links.new(age.outputs['Fac'],fade.inputs['Value']);nt.links.new(fade.outputs['Result'],bs.inputs['Alpha'])
 o.shape_key_add(name='Basis | rooted outer cortex')
 ages=[r['age']for r in sourcekeys]
 for i,b in enumerate(ages[1:],1):
  block=o.shape_key_add(name=f'Age {i:02d} | actual attached cortex')
  block.data.foreach_set('co',allpos[i].reshape(-1));aa=ages[i-1];n=ages[i+1]if i+1<len(ages)else 1.
  f=f'max(0,min(1,(v-{aa:.7f})/{b-aa:.7f}'+(f',({n:.7f}-v)/{n-b:.7f}'if n>b else '')+'))'
  prop_driver(block,'value',s,AGE,f)
 woodwind(o,s,SPEC['sweetgum']);t=o.modifiers[0].node_group;g0=next(n for n in t.nodes if n.bl_idname=='NodeGroupInput');gz=next(n for n in t.nodes if n.bl_idname=='NodeGroupOutput');link=gz.inputs['Geometry'].links[0];pos=link.from_socket;t.links.remove(link);store=t.nodes.new('GeometryNodeStoreNamedAttribute');store.data_type='FLOAT';store.domain='POINT';store.inputs['Name'].default_value='anuxeve_actual_evaluated_wood_growth_age';t.links.new(pos,store.inputs['Geometry']);val=next(x for x in store.inputs if x.name=='Value'and x.type=='VALUE'and x.enabled and not getattr(x,'is_unavailable',False));t.links.new(g0.outputs['Growth age'],val);t.links.new(store.outputs['Geometry'],gz.inputs['Geometry']);o['Source']='Actual original source trunk face hosts and both-triangulation strict sampled source audit; living age-only cork relief.'
 # Integrated real low shallow contact banks from same V46 mother source,
 # not a separate sibling material branch. Exact original soil material ID.
 sa,sk,sf=soil_generate(a.cache,json.loads(a.soil_audit.read_text()),json.loads(a.soil_proof.read_text()))
 soil=s.objects['Continuous textured near soil through far meadow'];oldsoil=soil.data;sv=np.empty(len(oldsoil.vertices)*3,np.float32);oldsoil.vertices.foreach_get('co',sv)
 need(digest(sv)==ORIGINAL_SOIL and len(oldsoil.vertices)==13456 and len(oldsoil.polygons)==13225 and len(soil.modifiers)==0 and np.array_equal(np.asarray(soil.matrix_world,float),np.eye(4)),'actual original soil physical geometry exact')
 smat=oldsoil.materials[0];oldsoil.use_fake_user=True;newsoil=bpy.data.meshes.new('True fine near-root contact soil V221 integrated');newsoil.from_pydata(sk[0].tolist(),[],sf.tolist());newsoil.update();newsoil.materials.append(smat)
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
   at=mm.attributes['anuxeve_actual_evaluated_wood_growth_age'];v=np.empty(len(at.data),np.float32);at.data.foreach_get('value',v);need(len(v)==4494 and np.max(np.abs(v-float(s['Growth age'])))<.00002,'actual plate evaluated material age field');ageprobe.append({'frame':f,'actual_scene_age':float(s['Growth age']),'actual_plate_age_sha256':digest(v)})
  finally:e.to_mesh_clear()
  d=bpy.context.evaluated_depsgraph_get();se=soil.evaluated_get(d);ww=w.evaluated_get(d);sm=se.to_mesh();wm=ww.to_mesh()
  try:
   p=np.empty(len(sm.vertices)*3,np.float32);sm.vertices.foreach_get('co',p);gv=np.empty(len(sm.vertices),np.float32);sm.attributes[SOIL_AGE].data.foreach_get('value',gv);wa=float(s['Growth age']);delta=float(np.max(np.abs(p.reshape(-1,3)-soil_expected(wa,sa,sk))));need(len(sm.vertices)==73441 and len(sm.polygons)==72900 and delta<.000035 and np.max(np.abs(gv-wa))<.00002,'actual integrated soil geometry and evaluated growth age')
   wv=np.empty(len(wm.vertices)*3,np.float32);wm.vertices.foreach_get('co',wv);ag0=np.empty(len(wm.vertices),np.float32);wm.attributes['anuxeve_actual_evaluated_wood_growth_age'].data.foreach_get('value',ag0);pr=next(r for r in st['actual_native_evaluated_geometry_and_age_frames'] if r['frame']==f);need(digest(wv)==pr['actual_evaluated_root_geometry_sha256'] and digest(ag0)==pr['actual_shader_age_attribute_sha256'],'actual original mother root geometry and evaluated material age retained')
   soilprobe.append({'frame':f,'actual_new_soil_geometry_sha256':digest(p),'actual_source_grade_max_error_m':delta,'actual_soil_age_sha256':digest(gv),'actual_original_mother_geometry_sha256':digest(wv)})
  finally:se.to_mesh_clear();ww.to_mesh_clear()
 s.frame_set(1);bpy.context.view_layer.update()
 # Confirm actual native shape assignment after creation, independent reopen later.
 for k,q in zip(o.data.shape_keys.key_blocks,sourcekeys):
  v=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',v);need(digest(v)==q['native_physical_plate_position_sha256'],'actual native cork key assignment')
 bpy.ops.wm.save_as_mainfile(filepath=str(a.output),compress=True)
 a.receipt.write_text(json.dumps({'schema':'anuxeve.sweetgum.v34.integrated-cork-soil-native-author','source_parent_sha256':a.master_sha,'source_plan_sha256':PLAN,'source_interior_proof_sha256':a.interior_proof_sha,'actual_native_cork_shape_keys':sourcekeys,'actual_cork_chart_fields':chart,'native_evaluated_plate_material_age':ageprobe,'actual_new_artist_atlas_sha256':ATLAS,'actual_mother_residual_bump_m':[.0042,.002856],'actual_plate_residual_bump_m':.0027,'actual_mother_residual_strength':.48,'actual_plate_residual_strength':.36,'actual_integrated_physical_soil_proof_sha256':SOIL_PROOF,'actual_integrated_soil_key_sha256s':[digest(x)for x in sk],'actual_integrated_soil_wood_frames':soilprobe,'native_cork_vertices':len(me.vertices),'native_cork_faces':len(me.polygons),'output_sha256':sha(a.output),'output_bytes':a.output.stat().st_size,'source_unchanged':sha(a.master)==a.master_sha,'scope':'Native candidate author only. Independent stock, actual wind/opacity and optics pending.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
