"""Sweetgum V1 material repair + distinct age-specific visible bark.
Preserve full prior stock hold; replace actual NULL saved shader driver
with an actual evaluated per-vertex growth age field. Same root positions,
same topology/shape keys/original material role assignment. Native author
only; independent full stock and actual optics gate remain.
"""
import sys
sys.dont_write_bytecode=True
import argparse,json,hashlib
from pathlib import Path
import numpy as np
MASTER='d5620b39e9edb18a38e6f8a5e02ae9a69ff00ac8d9a576a139ceff90c89fb7b8'
ROOT_AUTHOR='5824ebd7a9b159461315838c6d832ed2422782c9577a9d1958a0db13f84bf13f'
ROOT_AUTHOR_GUARD='d8e3b6e219b503ac9fc18a33e13dd5ff09440f50fc2b89528fc6b8e5dc2ac219'
RAW_DIAG='15018ccd44e663f1f5c16186033c65b4ae0bb2097b98eecbe331057391e90b08'
ATLAS_PROOF='48b43140507533dee81e4f5fcaf97df8a76b2edd873b8815d8782fe5961a30f5'
ATLAS_RAW='5a4bc67cb99898c2d8d957ba0a7ed257c023b8214d2e306410242b82766254bf'
CHART={'cambial_bark_axis_flow':'a756f1384eff42d509b0b5217fda9493e009ef2453a41ff8738216dcbd54b3bf','cambial_bark_birth_age':'9d866028775891b1a591f3ef24ff05b69713b6eda1452a332d6d3811a129cc42','living_bark_radial_metres':'3f8b6797465d620a2228e2360c535e3610a92f45c58ccd78c8ccd5b870a0d189','living_bark_axial_metres':'e73cd068f2dcfccc041270966080def9c958353747273fc6e23dbf89ea7d9e3f'}
ATTR='anuxeve_actual_evaluated_wood_growth_age'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def srgb(c):
 def f(x):x=x/255.;return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
 return (*map(f,c),1.)
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','root-author','root-author-guard','baseline-static','raw-diagnostic','native-diagnostic','native-diagnostic-guard','atlas-proof','atlas-raw','output','receipt'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('native-diagnostic-sha','native-diagnostic-guard-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==MASTER and sha(a.root_author)==ROOT_AUTHOR and sha(a.root_author_guard)==ROOT_AUTHOR_GUARD and sha(a.baseline_static)=='db0bc2b52dd5ef64b04aeba7a34c4f7db55489a1d45c2fceb5537a138f4090b1' and sha(a.raw_diagnostic)==RAW_DIAG and sha(a.atlas_proof)==ATLAS_PROOF and sha(a.atlas_raw)==ATLAS_RAW and not a.output.exists()and not a.receipt.exists(),'exact candidate, real material diagnosis, authored atlas, fresh output')
 ar=json.loads(a.root_author.read_text());ag=json.loads(a.root_author_guard.read_text());rd=json.loads(a.raw_diagnostic.read_text());baseline=json.loads(a.baseline_static.read_text());need(ar['native_master_sha256']==MASTER and ag['outputs']['American-Sweetgum-Rooted-Reconstruction-v1.blend']['sha256']==MASTER and ag['result']=='success' and baseline['master_sha256']==MASTER and baseline['source_unchanged'] and rd['all_saved_material_shader_age_targets_null']and rd['all_wood_modifier_driver_targets_exact_original_scene'],'exact inherited actual raw NULL driver defect and original source stock')
 need(sha(a.native_diagnostic)==a.native_diagnostic_sha and sha(a.native_diagnostic_guard)==a.native_diagnostic_guard_sha,'actual bounded native diagnostic pins')
 nd=json.loads(a.native_diagnostic.read_text());ng=json.loads(a.native_diagnostic_guard.read_text());need(nd['candidate']=='v1'and nd['native_master_sha256']==MASTER and nd['source_unchanged']and ng['actual_native_diagnostic_sha256']==a.native_diagnostic_sha and ng['actual_master_sha256']==MASTER,'exact real native V41 driver observation')
 rgba=np.fromfile(a.atlas_raw,dtype=np.uint8).reshape(1152,640,4);ap=json.loads(a.atlas_proof.read_text());need(digest(rgba)==ap['rgba_sha256']==ATLAS_RAW,'exact raw new authored physical atlas')
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);scene=bpy.context.scene;wood=scene.objects['Original seed topology | anatomical rings and rooted flares'];need(len(wood.data.vertices)==290461 and len(wood.data.shape_keys.key_blocks)==20 and len(wood.modifiers)==1,'original actual rooted source geometry')
 for key,r in zip(wood.data.shape_keys.key_blocks,baseline['actual_static_source_stock']['actual_20_native_shape_keys']):
  q=np.empty(len(key.data)*3,np.float32);key.data.foreach_get('co',q);need(digest(q)==r['sha256'],'exact original actual V41 root shape keys unchanged')
 def getattrs(mesh,attrs):
  out={}
  for n in attrs:
   a=mesh.attributes[n];v=np.empty(len(a.data)*(3 if a.data_type=='FLOAT_VECTOR'else 1),np.float32);a.data.foreach_get('vector'if a.data_type=='FLOAT_VECTOR'else'value',v);out[n]=digest(v)
  return out
 need(getattrs(wood.data,CHART)==CHART,'exact actual prior V41 physical charts')
 def probe(new):
  records=[]
  for f in (1,82,506,615):
   scene.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();e=wood.evaluated_get(d);m=e.to_mesh()
   try:
    v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);need(len(m.vertices)==290461 and getattrs(m,CHART)==CHART,'actual evaluated retained V1 physical chart and mesh')
    r={'frame':f,'actual_scene_age':float(scene['Growth age']),'actual_evaluated_wood_coordinates_sha256':digest(v)}
    if new:
     x=m.attributes[ATTR];values=np.empty(len(x.data),np.float32);x.data.foreach_get('value',values);need(len(values)==290461 and np.isfinite(values).all()and np.max(np.abs(values-r['actual_scene_age']))<.00002,'all actual 290461 evaluated per-vertex material ages equal scene growth age')
     r.update({'actual_per_vertex_age_min':float(values.min()),'actual_per_vertex_age_max':float(values.max()),'actual_per_vertex_age_sha256':digest(values),'actual_material_age_attribute':ATTR})
    records.append(r)
   finally:e.to_mesh_clear()
  return records
 pre=probe(False)
 # Explicitly use same already evaluated native wood modifier Growth age
 # input. Never add shape/position changes, and verify every evaluated vertex.
 mod=wood.modifiers[0];t=mod.node_group;need(t.name.startswith('Root-fixed wood flex')and not any(n.bl_idname=='GeometryNodeStoreNamedAttribute'for n in t.nodes),'exact existing root-fixed source wood geometry GN')
 g0=next(n for n in t.nodes if n.bl_idname=='NodeGroupInput');gz=next(n for n in t.nodes if n.bl_idname=='NodeGroupOutput');ln=gz.inputs['Geometry'].links[0];origpos=ln.from_socket;t.links.remove(ln)
 store=t.nodes.new('GeometryNodeStoreNamedAttribute');store.label='Actual evaluated per-vertex living wood growth age';store.data_type='FLOAT';store.domain='POINT';store.inputs['Name'].default_value=ATTR;t.links.new(origpos,store.inputs['Geometry']);val=next(x for x in store.inputs if x.name=='Value' and x.type=='VALUE' and x.enabled and not getattr(x,'is_unavailable',False));t.links.new(g0.outputs['Growth age'],val);t.links.new(store.outputs['Geometry'],gz.inputs['Geometry'])
 post=probe(True);need(all(a['frame']==b['frame']and a['actual_evaluated_wood_coordinates_sha256']==b['actual_evaluated_wood_coordinates_sha256']for a,b in zip(pre,post)),'actual physical geometry unchanged by evaluated material field')
 old=bpy.data.images['Living longitudinal bark | sweetgum'];old.use_fake_user=True
 name='Visible real stratified cortex | Sweetgum V2 evaluated age';im=bpy.data.images.new(name,width=640,height=1152,alpha=True,float_buffer=False);im.colorspace_settings.name='Non-Color';im.alpha_mode='STRAIGHT';im.pixels.foreach_set(rgba.astype(np.float32).reshape(-1)/255.);im.update();im.pack();need(im.packed_file is not None,'actual new packed physical atlas')
 roles=[]
 for role in (0,1):
  mat=wood.data.materials[role];nt=mat.node_tree
  def label(x):
   q=[n for n in nt.nodes if n.label==x];need(len(q)==1,'exact old editable material node '+x);return q[0]
  age=label('Actual original woody tissue age');sub=label('Individual actual living wood age');need(len(age.outputs[0].links)==1 and age.outputs[0].links[0].to_node==sub,'exact original defective age shader link')
  path=age.outputs[0].path_from_id('default_value');oldlink=age.outputs[0].links[0];nt.links.remove(oldlink);age.outputs[0].driver_remove('default_value')
  need(nt.animation_data is None or not any(f.data_path==path for f in nt.animation_data.drivers),'actual dead driver removed')
  age.label='Retired NULL Scene shader driver (native defect diagnosed)'
  a0=nt.nodes.new('ShaderNodeAttribute');a0.attribute_name=ATTR;a0.attribute_type='GEOMETRY';a0.label='Actual evaluated native material age field';nt.links.new(a0.outputs['Fac'],sub.inputs[0])
  tex=[n for n in nt.nodes if n.bl_idname=='ShaderNodeTexImage'];need(len(tex)==3 and all(n.image==old for n in tex),'exact old curvilinear bark atlas nodes')
  for n in tex:n.image=im
  tint=label('Real subtle longitudinal weathered cortex');base=label('Natural age-dependent quiet wood colour');bump=label('Physical longitudinal fissure and ridge height');strength=label('Real age-dependent physical relief')
  c=tint.inputs[0].links[0].from_socket;nt.links.remove(tint.inputs[0].links[0]);q=nt.nodes.new('ShaderNodeMapRange');q.label='Broad physical 4mm-visible pigment contrast';q.clamp=True;q.interpolation_type='SMOOTHERSTEP';nt.links.new(c,q.inputs['Value']);q.inputs['From Min'].default_value=.17;q.inputs['From Max'].default_value=.79;nt.links.new(q.outputs['Result'],tint.inputs[0])
  tint.inputs[1].default_value=srgb((65,54,43));tint.inputs[2].default_value=srgb((160,148,129))
  H=bump.inputs['Height'].links[0].from_socket;cavity=nt.nodes.new('ShaderNodeMapRange');cavity.label='Low physical sweetgum cork fissure cavity pigment';cavity.clamp=True;cavity.interpolation_type='SMOOTHERSTEP';cavity.inputs['From Min'].default_value=.18;cavity.inputs['From Max'].default_value=.43;cavity.inputs['To Min'].default_value=.66;cavity.inputs['To Max'].default_value=0.;nt.links.new(H,cavity.inputs['Value'])
  mix=nt.nodes.new('ShaderNodeMixRGB');mix.label='Weathered mature sweetgum relief pigment';mix.blend_type='MIX';nt.links.new(cavity.outputs['Result'],mix.inputs[0]);nt.links.new(tint.outputs[0],mix.inputs[1]);mix.inputs[2].default_value=srgb((65,54,43));oldlink=base.inputs[2].links[0];need(oldlink.from_node==tint,'original age gate intact');nt.links.remove(oldlink);nt.links.new(mix.outputs[0],base.inputs[2]);base.inputs[1].default_value=srgb((139,129,113));bump.inputs['Distance'].default_value=.016*(1. if role==0 else .68);strength.inputs[1].default_value=.92;mat.diffuse_color=srgb((112,101,88))
  roles.append({'role':role,'actual_attribute_to_maturity_subtract':ATTR,'actual_retired_saved_null_driver_removed':True,'new_material_atlas_rgba_sha256':ATLAS_RAW,'new_bump_m':float(bump.inputs['Distance'].default_value)})
 need(probe(True)==post,'actual unchanged physical geometry and evaluated per-vertex age field after graph edit')
 scene.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(a.output),compress=True)
 a.receipt.write_text(json.dumps({'schema':'anuxeve.sweetgum.v2.evaluated-material-age-bark-native-author','source_parent_sha256':MASTER,'source_root_author_sha256':ROOT_AUTHOR,'source_root_author_guard_sha256':ROOT_AUTHOR_GUARD,'actual_raw_null_driver_diagnostic_sha256':RAW_DIAG,'actual_native_driver_diagnostic_sha256':a.native_diagnostic_sha,'actual_native_driver_diagnostic_guard_sha256':a.native_diagnostic_guard_sha,'new_atlas_source_proof_sha256':ATLAS_PROOF,'new_physical_atlas_rgba_sha256':ATLAS_RAW,'actual_old_root_shape_key_sha256s':[r['sha256']for r in baseline['actual_static_source_stock']['actual_20_native_shape_keys']],'actual_physical_charts_sha256s':CHART,'actual_pre_repair_eval_geometry':pre,'actual_post_repair_eval_geometry_and_age':post,'actual_roles':roles,'output_sha256':sha(a.output),'output_bytes':a.output.stat().st_size,'source_unchanged':sha(a.master)==MASTER,'scope':'Native material author: actual per-vertex material age field and all evaluated original root geometry positions verified. Full independent reopened geometry/material/age stock and same-ray optics still required.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
