"""Independent native cold nursery biological birth/height/scale stock.
Exact original parent full material source lineage, actual nursery
counts and actual instance scales at seven real dates; closed original
non-nursery/wood/shader age unchanged. No optical/render.
"""
import argparse,json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from apply_actual_pair_nursery_birth_unfolding_native import PROOFS,SCHEMAS,VISITS,AGE,sha,digest,need,attr,snapshot
def main():
 import bpy
 p=argparse.ArgumentParser();p.add_argument('--species',choices=tuple(PROOFS),required=True)
 for n in ('master','author','parent-stock','proof','out'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','parent-stock-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==a.master_sha and sha(a.author)==a.author_sha and sha(a.parent_stock)==a.parent_stock_sha and sha(a.proof)==PROOFS[a.species]and not a.out.exists(),'exact actual native source candidate/receipts')
 ar=json.loads(a.author.read_text());st=json.loads(a.parent_stock.read_text());proof=json.loads(a.proof.read_text());need(ar['schema']==f'anuxeve.{a.species}.actual-nursery-birth-unfolding-v11-native-author'and st['schema']==SCHEMAS[a.species][1]and ar['source_parent_sha256']==st['actual_master_sha256']and ar['source_parent_full_stock_sha256']==a.parent_stock_sha and ar['output_sha256']==a.master_sha and ar['source_unchanged']and st['source_unchanged']and st['all_actual_evaluated_material_age_vertices_match_scene']and proof['actual_original_release_scale_preserved_all'],'actual original parent/full source')
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;wood=s.objects['Original seed topology | anatomical rings and rooted flares'];o=wood.data
 need(len(o.shape_keys.key_blocks)==len(st['actual_native_shape_key_sha256s'])==20,'all original wood shape keys present')
 keys=[]
 for k,h in zip(o.shape_keys.key_blocks,st['actual_native_shape_key_sha256s']):
  v=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',v);need(digest(v)==h,'actual original all parent wood shape keys retained');keys.append(h)
 charts={}
 for n,h in st['actual_native_physical_charts'].items():
  at=o.attributes[n];v=np.empty(len(at.data)*(3 if at.data_type=='FLOAT_VECTOR'else 1),np.float32);at.data.foreach_get('vector'if at.data_type=='FLOAT_VECTOR'else'value',v);need(digest(v)==h,'actual original native parent material chart exact');charts[n]=h
 rows={r['stable_id']:r for r in proof['rows']};actors=[]
 for actor in ar['actual_native_nursery_actors']:
  ob=s.objects[actor['name']];ids=attr(ob,'stable_organ_id',np.int32);host=attr(ob,'original_host',np.int32);birth=attr(ob,'born_age',np.float32);need(ids.tolist()==actor['actual_stable_organ_ids']and host.tolist()==actor['actual_original_hosts']and digest(birth)==actor['actual_original_birth_age_sha256'],'actual original native nursery actor stable source rows')
  t=ob.modifiers[0].node_group;inst=[n for n in t.nodes if n.bl_idname=='GeometryNodeInstanceOnPoints'];need(len(inst)==1 and len(inst[0].inputs['Scale'].links)==1 and len(inst[0].inputs['Selection'].links)==1,'actual corrected scale/selection field wired')
  if a.species=='ginkgo':
   v=attr(ob,'anuxeve_actual_nursery_outward_yaw_delta',np.float32);need(np.array_equal(v,np.asarray([rows[int(x)]['actual_outward_yaw_delta_rad']for x in ids],np.float32)),'actual original source outward yaw field exact')
  actors.append(actor)
 frames=[snapshot(s,wood,f,proof,False)for f in VISITS]
 for x,y,z in zip(ar['actual_original_native_before_frames'],ar['actual_corrected_native_after_frames'],frames):
  need(y==z and x['actual_other_native_instance_counts']==z['actual_other_native_instance_counts']and x['actual_wood_geometry_sha256']==z['actual_wood_geometry_sha256']and x['actual_wood_shader_age_sha256']==z['actual_wood_shader_age_sha256'],'actual independent native original other cohort/wood unchanged')
 need(frames[0]['actual_nursery_count']==0 and frames[3]['actual_nursery_count']==5 and frames[4]['actual_nursery_count']==10 and frames[5]['actual_nursery_count']==10 and sha(a.master)==a.master_sha,'actual seed birth and gradual biological first nursery leaves')
 a.out.write_text(json.dumps({'schema':f'anuxeve.{a.species}.actual-nursery-birth-unfolding-v11-independent-full-native-stock','actual_master_sha256':a.master_sha,'actual_author_sha256':a.author_sha,'actual_parent_full_stock_sha256':a.parent_stock_sha,'actual_source_nursery_proof_sha256':PROOFS[a.species],'actual_native_original_wood_keys_sha256s':keys,'actual_original_parent_material_charts':charts,'actual_original_actor_rows':actors,'actual_native_corrected_nursery_frames':frames,'actual_all_other_native_instance_wood_age_unchanged':True,'source_unchanged':True,'scope':'Actual independently reopened nursery birth/leaf expansion scales/count and original all other source geometry retained. Existing native material parent full stock unchanged. Native optic and later falling GN pending.'},indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
