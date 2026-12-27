"""Actual native source branch-emergence application of exact V27 local
source repair after full-stocked repaired V2 original rooted material.
No native launch here. Replaces only 1,540 host-free branch source vertices
per key; actual original V2 rooted source, V2 material and other geometry exact.
"""
import argparse,sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from actual_asymmetric_branch_collar_source import setup,sha,digest,need
from actual_sweetgum_branch_collar_intersection_repair_v24 import plans_for,PARAM
from replay_sweetgum_developmental_branch_v27_all28 import replay,PLAN,REPAIR
PROOF='d6216fb7903840a3e7c6c532a3b62c3955530e5eb11124f1f4455aa1cbe0f6f5'
AGE='anuxeve_actual_evaluated_wood_growth_age'
def source(cache,proof,plan,repairproof):
 ch,ages,keys,plans,_=setup(cache);need(ch==proof['actual_source_cache_sha256']and not proof['held_new_actual_crossing_increases'],'exact positive original source proof');trunk,rp=plans_for(cache,plans,len(keys[0]));sp=[x for x in plans if x[0]['id']not in PARAM];touched=[]
 for r,a,b,k,*_ in rp:touched.extend(np.r_[a,b,k.ravel()])
 for r,a,b,*_ in sp:touched.extend(np.r_[a,b])
 touched=np.unique(touched);need(len(touched)==1540,'actual exact original branch-only source targets')
 rows=[]
 for i,(age,V,native) in enumerate(zip(ages,keys,proof['actual_source_keys'])):
  B,W=replay(V,age,i,sp,trunk,rp,plan,repairproof);need(digest(V)==native['actual_original_source_sha256']and digest(W)==native['actual_replayed_v27_sha256'],'actual exact positive source shape keys');rows.append((V[touched].copy(),W[touched].copy()))
 return ages,touched,rows
def geom(o,scene,frame,mask):
 import bpy
 scene.frame_set(frame);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(d);m=e.to_mesh()
 try:
  v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);v=v.reshape(-1,3);g=np.empty(len(m.vertices),np.float32);m.attributes[AGE].data.foreach_get('value',g);need(len(g)==290461 and np.max(np.abs(g-float(scene['Growth age'])))<.00002,'actual repaired evaluated per-vertex shader age')
  return {'frame':frame,'actual_full_geom_sha256':digest(v),'actual_unchanged_nonbranch_sha256':digest(v[mask]),'actual_shader_age_sha256':digest(g),'actual_growth_age':float(scene['Growth age'])}
 finally:e.to_mesh_clear()
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','author','stock','cache','proof','plan','repair-proof','output','receipt'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','stock-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==a.master_sha and sha(a.author)==a.author_sha and sha(a.stock)==a.stock_sha and sha(a.proof)==PROOF and sha(a.plan)==PLAN and sha(a.repair_proof)==REPAIR and not a.output.exists()and not a.receipt.exists(),'exact actual independent native parent and source candidate')
 ar=json.loads(a.author.read_text());st=json.loads(a.stock.read_text());need(ar['schema']=='anuxeve.sweetgum.v2.evaluated-material-age-bark-native-author'and st['schema']=='anuxeve.sweetgum.v2.evaluated-material-age-bark-independent-full-stock'and ar['output_sha256']==st['actual_master_sha256']==a.master_sha and st['actual_author_sha256']==a.author_sha and st['source_unchanged']and st['all_actual_evaluated_material_age_vertices_match_scene']and st['actual_failed_old_null_driver_replaced_with_verified_shader_field'],'actual fully independently stocked V2 weathered material/root lineage')
 ages,ids,rows=source(a.cache,json.loads(a.proof.read_text()),json.loads(a.plan.read_text()),json.loads(a.repair_proof.read_text()));mask=np.ones(290461,bool);mask[ids]=False
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;w=s.objects['Original seed topology | anatomical rings and rooted flares'];m=w.data
 need(len(m.vertices)==290461 and len(m.polygons)==308409 and len(m.shape_keys.key_blocks)==20,'actual original root topology and shape keys')
 before=[]
 for r in st['actual_native_evaluated_geometry_and_age_frames']:
  q=geom(w,s,r['frame'],mask);need(q['actual_full_geom_sha256']==r['actual_evaluated_root_geometry_sha256']and q['actual_shader_age_sha256']==r['actual_shader_age_attribute_sha256'],'actual parent eval exact before branch source application');before.append(q)
 allkeys=[]
 for i,(k,(old,new))in enumerate(zip(m.shape_keys.key_blocks,rows)):
  v=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',v);v=v.reshape(-1,3);need(digest(v)==st['actual_native_shape_key_sha256s'][i]and np.array_equal(v[ids],old),'actual unchanged parent physical branch source and original full native key')
  oldhash=digest(v[mask]);v[ids]=new;need(digest(v[mask])==oldhash,'actual parent tapered roots and all nonbranch source exact');k.data.foreach_set('co',v.reshape(-1));allkeys.append(digest(v))
 m.update();after=[]
 for p0 in before:
  q=geom(w,s,p0['frame'],mask);need(q['actual_unchanged_nonbranch_sha256']==p0['actual_unchanged_nonbranch_sha256']and q['actual_shader_age_sha256']==p0['actual_shader_age_sha256'],'actual evaluated untouched roots and age exact after branch collar correction');after.append(q)
 s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(a.output),compress=True)
 a.receipt.write_text(json.dumps({'schema':'anuxeve.sweetgum.v27.combined-branch-emergence-native-author','source_parent_sha256':a.master_sha,'source_parent_author_sha256':a.author_sha,'source_parent_full_stock_sha256':a.stock_sha,'actual_source_branch_proof_sha256':PROOF,'actual_source_branch_plan_sha256':PLAN,'actual_changed_branch_source_vertices':len(ids),'actual_other_native_vertices_unchanged':int(mask.sum()),'actual_new_native_shape_key_sha256s':allkeys,'actual_parent_eval_frames_before':before,'actual_candidate_eval_frames_after':after,'output_sha256':sha(a.output),'output_bytes':a.output.stat().st_size,'source_unchanged':sha(a.master)==a.master_sha,'scope':'Actual new branch geometry candidate after original root/material age field full stock. Original root/soil/material charts and all organ hosts retained; independent native stock/optics pending.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
