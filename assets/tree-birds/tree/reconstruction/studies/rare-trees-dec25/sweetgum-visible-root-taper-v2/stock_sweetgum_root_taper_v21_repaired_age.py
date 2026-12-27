"""Independent full cold native stock of repaired evaluated-material-age
Sweetgum V2. Actual source root geometry, topology, original chart, new
packed atlas, actual shader-age graph and every evaluated age value.
No waiver of failed prior shader driver predicate; direct stronger test.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
BASE='db0bc2b52dd5ef64b04aeba7a34c4f7db55489a1d45c2fceb5537a138f4090b1'
ROOT='d5620b39e9edb18a38e6f8a5e02ae9a69ff00ac8d9a576a139ceff90c89fb7b8'
ATTR='anuxeve_actual_evaluated_wood_growth_age'
ATLAS='5a4bc67cb99898c2d8d957ba0a7ed257c023b8214d2e306410242b82766254bf'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','author','baseline-static','out'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==a.master_sha and sha(a.author)==a.author_sha and sha(a.baseline_static)==BASE and not a.out.exists(),'exact new candidate and source baseline')
 ar=json.loads(a.author.read_text());st=json.loads(a.baseline_static.read_text())['actual_static_source_stock'];need(ar['schema']=='anuxeve.sweetgum.visible-root-taper-v21-after-repaired-age-bark-native-author'and ar['original_native_master_sha256']==ROOT and ar['output_sha256']==a.master_sha and ar['source_unchanged'],'exact actual repaired native candidate lineage')
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;w=s.objects['Original seed topology | anatomical rings and rooted flares'];m=w.data
 need(len(m.vertices)==290461 and len(m.polygons)==308409 and len(m.shape_keys.key_blocks)==20 and len(m.materials)==3 and len(w.modifiers)==1,'exact original shape topology and material roles')
 keys=[]
 for k,h in zip(m.shape_keys.key_blocks,[r['sha256']for r in ar['actual_native_shape_keys']]):
  v=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',v);need(digest(v)==h,'actual unchanged V41 native shape key');keys.append(h)
 off=np.empty(len(m.polygons),np.int32);cnt=np.empty_like(off);m.polygons.foreach_get('loop_start',off);m.polygons.foreach_get('loop_total',cnt);offset=np.r_[off,off[-1]+cnt[-1]].astype(np.int32)
 flat=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',flat);roles=np.empty_like(off);m.polygons.foreach_get('material_index',roles)
 for v,n in ((offset,'actual_native_face_offsets_sha256'),(flat,'actual_native_face_indices_sha256'),(roles,'actual_native_face_roles_sha256')):need(digest(v)==st[n],'actual exact original native indexed geometry/roles')
 def attrs(me,expected):
  out={}
  for k,h in expected.items():
   at=me.attributes[k];prop='vector'if at.data_type=='FLOAT_VECTOR'else'value';v=np.empty(len(at.data)*(3 if prop=='vector'else 1),np.float32);at.data.foreach_get(prop,v);need(digest(v)==h,'actual retained physical chart '+k);out[k]=digest(v)
  return out
 names={'Flow.f32le':'cambial_bark_axis_flow','Birth.f32le':'cambial_bark_birth_age','Radial.f32le':'living_bark_radial_metres','Axial.f32le':'living_bark_axial_metres'};chart=attrs(m,{names[n]:v['new_sha256']for n,v in ar['actual_native_chart_source']['actual_charts'].items()})
 t=w.modifiers[0].node_group;stores=[n for n in t.nodes if n.bl_idname=='GeometryNodeStoreNamedAttribute'];need(len(stores)==1,'exact one pass-through evaluated material age store')
 store=stores[0];need(store.label=='Actual evaluated per-vertex living wood growth age'and store.data_type=='FLOAT'and store.domain=='POINT'and store.inputs['Name'].default_value==ATTR,'exact named actual geometry age field')
 val=next(x for x in store.inputs if x.name=='Value'and x.type=='VALUE'and x.enabled and not getattr(x,'is_unavailable',False));need(len(val.links)==1 and val.links[0].from_node.bl_idname=='NodeGroupInput'and val.links[0].from_socket.name=='Growth age','exact actual GN age source field')
 need(len(store.inputs['Geometry'].links)==1 and store.inputs['Geometry'].links[0].from_node.bl_idname=='GeometryNodeSetPosition'and len(store.outputs['Geometry'].links)==1 and store.outputs['Geometry'].links[0].to_node.bl_idname=='NodeGroupOutput','actual pass-through store preserves old wood position path')
 mats=[]
 for role in (0,1):
  mat=m.materials[role];nt=mat.node_tree
  def label(n):
   q=[x for x in nt.nodes if x.label==n];need(len(q)==1,'exact actual material graph '+n);return q[0]
  a0=label('Actual evaluated native material age field');sub=label('Individual actual living wood age');age=label('Slow natural bark maturation');base=label('Natural age-dependent quiet wood colour');strength=label('Real age-dependent physical relief')
  retired=label('Retired NULL Scene shader driver (native defect diagnosed)');path=retired.outputs[0].path_from_id('default_value')
  need(len(retired.outputs[0].links)==0 and (nt.animation_data is None or not any(f.data_path==path for f in nt.animation_data.drivers)),'actual saved invalid old shader driver removed')
  need(a0.bl_idname=='ShaderNodeAttribute'and a0.attribute_type=='GEOMETRY'and a0.attribute_name==ATTR and sub.inputs[0].links[0].from_node==a0 and sub.inputs[0].links[0].from_socket.name=='Fac'and age.inputs['Value'].links[0].from_node==sub and base.inputs[0].links[0].from_node==age and strength.inputs[0].links[0].from_node==age,'actual material age field drives both pigment and physical relief tissue gate')
  tex=[n for n in nt.nodes if n.bl_idname=='ShaderNodeTexImage'];need(len(tex)==3 and all(n.image==tex[0].image for n in tex),'actual same packed physical chart images')
  im=tex[0].image;need(im.packed_file and tuple(im.size)==(640,1152)and im.colorspace_settings.name=='Non-Color','actual packed native physical bark')
  v=np.empty(640*1152*4,np.float32);im.pixels.foreach_get(v);h=digest(np.rint(np.clip(v,0,1)*255).astype(np.uint8));need(h==ATLAS,'actual exact new authored physical atlas')
  bump=label('Physical longitudinal fissure and ridge height');need(abs(float(bump.inputs['Distance'].default_value)- .016*(1. if role==0 else .68))<1e-6,'actual physical relief strength')
  mats.append({'role':role,'actual_attribute_to_age_tissue_gate':ATTR,'actual_dead_driver_removed':True,'actual_atlas_rgba_sha256':h,'bump_m':float(bump.inputs['Distance'].default_value)})
 frames=[]
 note=json.loads(bpy.data.texts['00 | Botanical provenance and authored lifecycle map'].as_string());
 for f in (1,82,506,615):
  s.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();e=w.evaluated_get(d);me=e.to_mesh()
  try:
   v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);h=digest(v);need(len(me.vertices)==290461,'actual evaluated root geometry topology')
   rootmetrics=[];xyz=v.reshape(-1,3).astype(float)
   def grade(q):
    x,y=q[:,0],q[:,1];return .008*np.cos(.71*x+.48*y)-.008+.026*np.sin(.14*x)*np.sin(.12*y)-.016*(1-np.exp(-.22*(x*x+y*y)))
   if f in (506,615):
    for r in note['native_root_seats']:
     distal=xyz[np.asarray(r['distal'],np.int32)];shoulder=xyz[np.asarray(r['visible_shoulder'],np.int32)];tip=float(np.max(distal[:,2]-grade(distal)));crest=float(np.max(shoulder[:,2]-grade(shoulder)));need(tip<-.035 and crest>.02,'actual native embedded tapered roots');rootmetrics.append({'axis':r['axis'],'actual_distal_tip_max_above_grade_m':tip,'actual_visible_crest_m':crest})
   need(attrs(me,chart)==chart,'actual retained evaluated native physical charts')
   at=me.attributes[ATTR];values=np.empty(len(at.data),np.float32);at.data.foreach_get('value',values);age=float(s['Growth age']);need(len(values)==290461 and np.isfinite(values).all()and float(np.max(np.abs(values-age)))<.00002,'all actual evaluated native shader age values match scene')
   frames.append({'frame':f,'actual_scene_age':age,'actual_evaluated_root_geometry_sha256':h,'actual_shader_age_attribute_min':float(values.min()),'actual_shader_age_attribute_max':float(values.max()),'actual_shader_age_attribute_sha256':digest(values),'actual_tapered_roots':rootmetrics})
  finally:e.to_mesh_clear()
 need([r['frame']for r in frames]==[1,82,506,615]and sha(a.master)==a.master_sha,'exact independent full actual root/material/age stock')
 a.out.write_text(json.dumps({'schema':'anuxeve.sweetgum.v21.root-taper-evaluated-age-independent-full-stock','actual_master_sha256':a.master_sha,'actual_author_sha256':a.author_sha,'actual_original_v1_parent_sha256':ROOT,'actual_repaired_material_parent_sha256':ar['source_parent_sha256'],'actual_native_shape_key_sha256s':keys,'actual_original_face_topology_and_roles_exact':True,'actual_native_physical_charts':chart,'actual_native_material_roles':mats,'actual_native_evaluated_geometry_and_age_frames':frames,'all_actual_evaluated_material_age_vertices_match_scene':True,'actual_failed_old_null_driver_replaced_with_verified_shader_field':True,'source_unchanged':True,'scope':'Independent full actual native stored root geometry + shader age field, physical chart, texture, wiring and evaluated age source. Actual same-ray optics and artistic acceptance separate.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
