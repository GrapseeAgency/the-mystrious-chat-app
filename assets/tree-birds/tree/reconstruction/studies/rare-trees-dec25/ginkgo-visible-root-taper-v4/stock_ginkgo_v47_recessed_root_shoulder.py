"""Actual independent full stock of Ginkgo V43 softened material-only
candidate. Exact repaired V42 parent root/age field/geometry and source
chart retained, artist atlas and physically calmer relief verified.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
PARENT='c5210795f11ca216344755d96bfd94eae059799272d0363eaf3448f27d0c935c'
PSTOCK='5c5c524f4242a3d6a2dd2c69b17d557f3a8ee4b04edd6dc0399660862fbc0b67'
BASE_STATIC='5d8403f8a303bab91758508d0c6c4fcc4146136f736669aa9fea0a0ec79f3a5b'
ATLAS='4c966dd58cc81ae8d4ab38b5e251a15d6b6fbb3c351b20e3ba8d94b2a37036f1'
ROOT='2dd6f05ac4e61fd26e6ffd3fcc4d89e7913cc16d88c358c42f94ab7e82df073f'
CHART='9c01abf390c1b4a6f2a7d4223dba879673bde8a72c0755e240652050f35fbd73'
AGE='anuxeve_actual_evaluated_wood_growth_age'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','author','parent-stock','baseline-static','root-proof','chart-proof','out'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==a.master_sha and sha(a.author)==a.author_sha and sha(a.parent_stock)==PSTOCK and sha(a.baseline_static)==BASE_STATIC and sha(a.root_proof)==ROOT and sha(a.chart_proof)==CHART and not a.out.exists(),'exact actual repaired parent and candidate')
 ar=json.loads(a.author.read_bytes());st=json.loads(a.parent_stock.read_bytes());base=json.loads(a.baseline_static.read_bytes())['actual_static_source_stock'];need(ar['schema']=='anuxeve.ginkgo.v47.recessed-root-shoulder-native-author'and ar['source_parent_sha256']==st['actual_master_sha256']==PARENT and ar['output_sha256']==a.master_sha and ar['source_unchanged']and st['all_actual_evaluated_material_age_vertices_match_scene'],'actual full-stocked repaired parent lineage')
 rp=json.loads(a.root_proof.read_text());cp=json.loads(a.chart_proof.read_text());need(not rp['held_new_root_crossings_or_floating'] and ar['source_actual_v47_root_proof_sha256']==ROOT and ar['source_actual_v47_physical_chart_proof_sha256']==CHART and ar['source_parent_full_stock_sha256']==PSTOCK,'exact actual new source proof')
 newkeys=[r['source_v47_full_sha256'] for r in rp['source_key_rows']];need(ar['actual_new_native_shape_key_sha256s']==newkeys,'actual author keys vs independent source')
 names={'Flow.f32le':'cambial_bark_axis_flow','Birth.f32le':'cambial_bark_birth_age','Radial.f32le':'living_bark_radial_metres','Axial.f32le':'living_bark_axial_metres'};newcharts={names[n]:r['new_v47_sha256'] for n,r in cp['actual_charts'].items()};need(ar['actual_new_native_physical_charts']==newcharts,'actual author physical charts vs independent source')
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;w=s.objects['Original seed topology | anatomical rings and rooted flares'];m=w.data;need(len(m.vertices)==529990 and len(m.polygons)==572844 and len(m.materials)==4 and len(m.shape_keys.key_blocks)==20 and len(w.modifiers)==1,'actual original V42 root geometry topology')
 keys=[]
 for k,h in zip(m.shape_keys.key_blocks,newkeys):
  v=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',v);need(digest(v)==h,'actual exact original V42 shape keys');keys.append(h)
 off=np.empty(len(m.polygons),np.int32);cnt=np.empty_like(off);m.polygons.foreach_get('loop_start',off);m.polygons.foreach_get('loop_total',cnt);offset=np.r_[off,off[-1]+cnt[-1]].astype(np.int32);flat=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',flat);roles=np.empty_like(off);m.polygons.foreach_get('material_index',roles)
 for v,n in ((offset,'actual_native_face_offsets_sha256'),(flat,'actual_native_face_indices_sha256'),(roles,'actual_native_face_roles_sha256')):need(digest(v)==base[n],'actual original topology/roles unchanged')
 def attrs(me):
  out={}
  for k,h in newcharts.items():
   at=me.attributes[k];v=np.empty(len(at.data)*(3 if at.data_type=='FLOAT_VECTOR'else 1),np.float32);at.data.foreach_get('vector'if at.data_type=='FLOAT_VECTOR'else'value',v);need(digest(v)==h,'actual original physical chart '+k);out[k]=h
  return out
 chart=attrs(m)
 roles=[]
 for i in (0,1):
  nt=m.materials[i].node_tree
  def label(n):q=[x for x in nt.nodes if x.label==n];need(len(q)==1,'exact artist material graph '+n);return q[0]
  age=label('Actual evaluated native material age field');sub=label('Individual actual living wood age');mature=label('Slow natural bark maturation');basec=label('Natural age-dependent quiet wood colour');strength=label('Real age-dependent physical relief');bump=label('Physical longitudinal fissure and ridge height');retired=label('Retired NULL Scene shader driver (native defect diagnosed)')
  need(age.attribute_name==AGE and sub.inputs[0].links[0].from_node==age and mature.inputs['Value'].links[0].from_node==sub and basec.inputs[0].links[0].from_node==mature and strength.inputs[0].links[0].from_node==mature and not retired.outputs[0].links,'actual repaired material age tissue gate remains')
  need(abs(float(bump.inputs['Distance'].default_value)-.0075*(1. if i==0 else .68))<1e-6 and abs(float(strength.inputs[1].default_value)-.72)<1e-6,'actual calmer physical relief')
  tex=[n for n in nt.nodes if n.bl_idname=='ShaderNodeTexImage'];im=tex[0].image;need(len(tex)==3 and all(n.image==im for n in tex)and im.packed_file and tuple(im.size)==(640,1152),'actual packed new artist texture')
  v=np.empty(640*1152*4,np.float32);im.pixels.foreach_get(v);need(digest(np.rint(np.clip(v,0,1)*255).astype(np.uint8))==ATLAS,'actual new weathered physical atlas')
  roles.append({'role':i,'actual_bump_m':float(bump.inputs['Distance'].default_value),'actual_strength_max':float(strength.inputs[1].default_value),'actual_atlas_sha256':ATLAS,'actual_shader_age_field':AGE})
 frames=[]
 for r in ar['actual_native_evaluated_geometry_and_age_frames']:
  f=r['frame'];s.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();e=w.evaluated_get(d);me=e.to_mesh()
  try:
   v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);g=np.empty(len(me.vertices),np.float32);me.attributes[AGE].data.foreach_get('value',g);need(digest(v)==r['actual_evaluated_root_geometry_sha256']and digest(g)==r['actual_shader_age_attribute_sha256']and np.max(np.abs(g-float(s['Growth age'])))<.00002 and attrs(me)==chart,'actual evaluated root/age/chart exact new V47 source at '+str(f))
   frames.append(r)
  finally:e.to_mesh_clear()
 need(sha(a.master)==a.master_sha,'unchanged actual native source')
 a.out.write_text(json.dumps({'schema':'anuxeve.ginkgo.v47.recessed-root-shoulder-independent-full-stock','actual_master_sha256':a.master_sha,'actual_author_sha256':a.author_sha,'actual_parent_v46_stock_sha256':PSTOCK,'actual_source_root_proof_sha256':ROOT,'actual_source_chart_proof_sha256':CHART,'actual_native_shape_key_sha256s':keys,'actual_native_physical_charts':chart,'actual_native_material_roles':roles,'actual_native_evaluated_geometry_and_age_frames':frames,'actual_original_face_topology_and_roles_exact':True,'all_actual_evaluated_material_age_vertices_match_scene':True,'actual_failed_old_null_driver_replaced_with_verified_shader_field':True,'source_unchanged':True,'scope':'Actual full independent source/root/material/age stock of exact recessed-root shape candidate, inherited previous artist material still visually rejected. Optical and artist acceptance separate.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
