"""Independent actual native full soil stock of V451 physical fine soil
topography grown with exact evaluated biological age, parent mother and
material contact field retained. No render/save.
"""
import argparse,json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from apply_sweetgum_v221_rounded_root_variable_soil_native import generate,expected,PROOF,AUDIT,AGE,ORIGINAL
from root_taper_source import digest,sha,need
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','author','parent-stock','cache','audit','proof','out'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','parent-stock-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==a.master_sha and sha(a.author)==a.author_sha and sha(a.parent_stock)==a.parent_stock_sha and sha(a.audit)==AUDIT and sha(a.proof)==PROOF and not a.out.exists(),'exact actual candidate and independent source')
 ar=json.loads(a.author.read_text());ps=json.loads(a.parent_stock.read_text());need(ar['schema']=='anuxeve.sweetgum.v221.actual-physical-root-soil-microterrain-native-author'and ar['output_sha256']==a.master_sha and ar['source_parent_sha256']==ps['actual_master_sha256']and ar['source_parent_full_stock_sha256']==a.parent_stock_sha and ar['source_unchanged']and ps['schema']=='anuxeve.sweetgum.v22.rounded-root-evaluated-age-independent-full-stock'and ps['all_actual_evaluated_material_age_vertices_match_scene']and ps['actual_original_face_topology_and_roles_exact'],'actual source full parent stock')
 ages,keys,faces=generate(a.cache,json.loads(a.audit.read_text()),json.loads(a.proof.read_text()))
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;o=s.objects['Continuous textured near soil through far meadow'];m=o.data;need(len(m.vertices)==73441 and len(m.polygons)==72900 and len(m.materials)==1 and len(m.shape_keys.key_blocks)==20 and len(o.modifiers)==1 and np.array_equal(np.asarray(o.matrix_world,float),np.eye(4)),'actual new physical refined terrain and original material/GN age field')
 hashes=[]
 for q,V in zip(m.shape_keys.key_blocks,keys):
  v=np.empty(len(q.data)*3,np.float32);q.data.foreach_get('co',v);need(np.array_equal(v,V.reshape(-1)),'actual exact all original derived physical grade keys');hashes.append(digest(v))
 l=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',l);need(np.array_equal(l,faces.reshape(-1)),'actual exact all new ground quad connectivity')
 old=bpy.data.meshes.get('Continuous textured near soil through far meadow')
 if old is None:
  old=next((x for x in bpy.data.meshes if len(x.vertices)==13456 and len(x.polygons)==13225),None)
 need(old is not None and old.use_fake_user,'actual original untouched original terrain datablock retained')
 v=np.empty(len(old.vertices)*3,np.float32);old.vertices.foreach_get('co',v);need(digest(v)==ORIGINAL,'actual original original physical grade unchanged')
 need(old.materials[0]==m.materials[0],'actual original native soil material remains same datablock; no color replacement')
 t=o.modifiers[0].node_group;store=[n for n in t.nodes if n.bl_idname=='GeometryNodeStoreNamedAttribute'];need(len(store)==1 and store[0].inputs['Name'].default_value==AGE,'actual new pass-through evaluated physical soil growth age field')
 W=s.objects['Original seed topology | anatomical rings and rooted flares'];checks=[]
 for k,h in zip(W.data.shape_keys.key_blocks,ps['actual_native_shape_key_sha256s']):
  v=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',v);need(digest(v)==h,'actual original rounded mother shape keys exact')
 for n,h in ps['actual_native_physical_charts'].items():
  at=W.data.attributes[n];v=np.empty(len(at.data)*(3 if at.data_type=='FLOAT_VECTOR'else 1),np.float32);at.data.foreach_get('vector'if at.data_type=='FLOAT_VECTOR'else'value',v);need(digest(v)==h,'actual original rounded mother chart exact')
 for role in ps['actual_native_material_roles']:
  m0=W.data.materials[role['role']];nt=m0.node_tree;age0=next(n for n in nt.nodes if n.label=='Actual evaluated native material age field');need(age0.attribute_name==role['actual_attribute_to_age_tissue_gate'],'actual original repaired material shader age retained');tex=[n for n in nt.nodes if n.bl_idname=='ShaderNodeTexImage'];im=tex[0].image;v=np.empty(640*1152*4,np.float32);im.pixels.foreach_get(v);need(digest(np.rint(np.clip(v,0,1)*255).astype(np.uint8))==role['actual_atlas_rgba_sha256'],'actual original mother atlas retained')
 for r in ps['actual_native_evaluated_geometry_and_age_frames']:
  f=r['frame'];s.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(d);w=W.evaluated_get(d);me=e.to_mesh();wm=w.to_mesh()
  try:
   v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);g=np.empty(len(me.vertices),np.float32);me.attributes[AGE].data.foreach_get('value',g);age=float(s['Growth age']);delta=float(np.max(np.abs(v.reshape(-1,3)-expected(age,ages,keys))));need(delta<.000035 and np.max(np.abs(g-age))<.00002,'actual evaluated exact authored growth terrain and material age')
   z=np.empty(len(wm.vertices)*3,np.float32);wm.vertices.foreach_get('co',z);need(digest(z)==r['actual_evaluated_root_geometry_sha256'],'actual exact original mother root/wood unchanged');at=wm.attributes['anuxeve_actual_evaluated_wood_growth_age'];wv=np.empty(len(at.data),np.float32);at.data.foreach_get('value',wv);need(digest(wv)==r['actual_shader_age_attribute_sha256'] and np.max(np.abs(wv-age))<.00002,'all actual original mother evaluated material age values exact')
   checks.append({'frame':f,'actual_growth_age':age,'actual_new_soil_geometry_sha256':digest(v),'actual_source_grade_max_error_m':delta,'actual_native_ground_age_sha256':digest(g),'actual_original_mother_geometry_sha256':digest(z)})
  finally:e.to_mesh_clear();w.to_mesh_clear()
 need(sha(a.master)==a.master_sha,'actual native candidate unchanged')
 a.out.write_text(json.dumps({'schema':'anuxeve.sweetgum.v221.actual-physical-root-soil-microterrain-independent-full-stock','actual_master_sha256':a.master_sha,'actual_author_sha256':a.author_sha,'actual_parent_full_stock_sha256':a.parent_stock_sha,'actual_new_source_grade_proof_sha256':PROOF,'actual_all_new_physical_soil_keys_sha256s':hashes,'actual_original_physical_soil_retained':True,'actual_original_soil_material_same_datablock':True,'actual_native_evaluated_soil_wood_age_frames':checks,'actual_original_mother_geometry_preserved':True,'actual_evaluated_soil_age_field_matches_scene':True,'source_unchanged':True,'scope':'Independent actual refined soil grade stock. Full continuous donor vs new terrain, final optical and art acceptance not included.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
