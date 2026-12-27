"""Actual independent full reopened V27 branch candidate. Rebuild actual
source target geometry, mathematically restore exact parent shape key
hashes outside source changed branch coordinates; verify parent material
charts, repaired evaluated shader age and original roots.
"""
import argparse,json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from apply_sweetgum_v27_combined_branch_emergence_native import source,geom,sha,digest,need,PROOF,PLAN,REPAIR
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','author','parent-stock','baseline-static','cache','proof','plan','repair-proof','out'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','parent-stock-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==a.master_sha and sha(a.author)==a.author_sha and sha(a.parent_stock)==a.parent_stock_sha and sha(a.baseline_static)=='db0bc2b52dd5ef64b04aeba7a34c4f7db55489a1d45c2fceb5537a138f4090b1' and sha(a.proof)==PROOF and sha(a.plan)==PLAN and sha(a.repair_proof)==REPAIR and not a.out.exists(),'exact actual candidate source and independent stock')
 ar=json.loads(a.author.read_text());st=json.loads(a.parent_stock.read_text());need(ar['schema']=='anuxeve.sweetgum.v27.combined-branch-emergence-native-author'and st['schema']=='anuxeve.sweetgum.v2.evaluated-material-age-bark-independent-full-stock'and ar['source_parent_sha256']==st['actual_master_sha256']and ar['source_parent_full_stock_sha256']==a.parent_stock_sha and ar['output_sha256']==a.master_sha and ar['source_unchanged']and st['source_unchanged']and st['all_actual_evaluated_material_age_vertices_match_scene'],'actual exact independent parent material stock')
 ages,ids,rows=source(a.cache,json.loads(a.proof.read_text()),json.loads(a.plan.read_text()),json.loads(a.repair_proof.read_text()));mask=np.ones(290461,bool);mask[ids]=False
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;w=s.objects['Original seed topology | anatomical rings and rooted flares'];m=w.data;need(len(m.vertices)==290461 and len(m.polygons)==308409 and len(m.shape_keys.key_blocks)==20,'actual native original source topology')
 base=json.loads(a.baseline_static.read_text())['actual_static_source_stock'];off=np.empty(len(m.polygons),np.int32);cnt=np.empty_like(off);m.polygons.foreach_get('loop_start',off);m.polygons.foreach_get('loop_total',cnt);off=np.r_[off,off[-1]+cnt[-1]].astype(np.int32);flat=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',flat);roles=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('material_index',roles)
 for v,n in ((off,'actual_native_face_offsets_sha256'),(flat,'actual_native_face_indices_sha256'),(roles,'actual_native_face_roles_sha256')):need(digest(v)==base[n],'actual original native face connectivity and material roles exact')
 keys=[]
 for i,(k,(old,new))in enumerate(zip(m.shape_keys.key_blocks,rows)):
  v=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',v);v=v.reshape(-1,3);need(digest(v)==ar['actual_new_native_shape_key_sha256s'][i]and np.array_equal(v[ids],new),'actual independent exact physical source modified branch keys');keys.append(digest(v));v[ids]=old;need(digest(v)==st['actual_native_shape_key_sha256s'][i],'actual independent all other native root and woody geometry unchanged')
 chart={}
 for n,h in st['actual_native_physical_charts'].items():
  at=m.attributes[n];v=np.empty(len(at.data)*(3 if at.data_type=='FLOAT_VECTOR'else 1),np.float32);at.data.foreach_get('vector'if at.data_type=='FLOAT_VECTOR'else'value',v);need(digest(v)==h,'actual original living wood material chart exact');chart[n]=h
 for i in (0,1):
  nt=m.materials[i].node_tree;im=[n.image for n in nt.nodes if n.bl_idname=='ShaderNodeTexImage'];need(len(im)==3 and all(q==im[0]for q in im)and im[0].packed_file,'actual original V2 packed bark retained');v=np.empty(len(im[0].pixels),np.float32);im[0].pixels.foreach_get(v);need(digest(np.rint(np.clip(v,0,1)*255).astype(np.uint8))==st['actual_native_material_roles'][i]['actual_atlas_rgba_sha256'],'actual same parent repaired Sweetgum bark atlas')
 frames=[]
 for r,p0,q0 in zip(st['actual_native_evaluated_geometry_and_age_frames'],ar['actual_parent_eval_frames_before'],ar['actual_candidate_eval_frames_after']):
  q=geom(w,s,r['frame'],mask);need(q==q0 and q['actual_unchanged_nonbranch_sha256']==p0['actual_unchanged_nonbranch_sha256']and q['actual_shader_age_sha256']==r['actual_shader_age_attribute_sha256'],'actual reopened unchanged all original evaluated nonbranch geometry and shader age');frames.append(q)
 need(sha(a.master)==a.master_sha,'actual native files unchanged')
 a.out.write_text(json.dumps({'schema':'anuxeve.sweetgum.v27.combined-branch-emergence-independent-full-native-stock','actual_master_sha256':a.master_sha,'actual_author_sha256':a.author_sha,'actual_parent_full_stock_sha256':a.parent_stock_sha,'actual_source_branch_proof_sha256':PROOF,'actual_source_branch_plan_sha256':PLAN,'actual_native_shape_key_sha256s':keys,'actual_native_physical_charts':chart,'actual_native_evaluated_frames':frames,'actual_original_root_nonbranch_geometry_exact':True,'actual_original_face_topology_and_roles_exact':True,'actual_original_bark_atlas_age_field_exact':True,'source_unchanged':True,'scope':'Actual independently reopened physical branch collar geometry source and original restored other root/material source. Optical/local continuous nonlocal branch proof separate.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
