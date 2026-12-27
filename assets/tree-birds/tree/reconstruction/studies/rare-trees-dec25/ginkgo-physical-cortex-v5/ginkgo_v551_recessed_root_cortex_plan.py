"""Recompute the actual V532 physical cortex on exact V47 recessed roots.
All original bole cortex is retained verbatim. For root plates, discard only
those entirely beneath the actual mature analytic grade before even adding
the true V471 contact terrain; exposed roots retain the original real plates.
The full plate-vs-wood/plate-vs-plate source audit remains mandatory."""
import argparse,json,sys
from pathlib import Path
import numpy as np
from ginkgo_physical_cortex_v51_prebirth import CACHE,sha,digest,need,geometry,root_transform,ground
R=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(R/'ginkgo-visible-root-taper-v4'))
from ginkgo_v46_rounded_root_shoulder_source import correct,domains
from ginkgo_v47_gradual_root_grade_recession_source import recess
from ginkgo_root_taper_v41_monotone import setup
V47='2dd6f05ac4e61fd26e6ffd3fcc4d89e7913cc16d88c358c42f94ab7e82df073f'
V532='41e4964b8d30f0438ec993fe329e85b854607976234d89339440f92d1d73c9d5'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','plan','root-audit','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.plan)==V532 and sha(a.root_audit)==V47,'exact old physical cortex and actual recessed root source proof')
 doc=json.loads(a.plan.read_text());rp=json.loads(a.root_audit.read_text());need(not rp['held_new_root_crossings_or_floating'],'actual new rounded root source passes');roots,ages,keys,used,*_=setup(a.cache);tr,trids,_=domains(a.cache,roots,used)
 adult=recess(correct(root_transform(keys[-1],ages[-1],roots),ages[-1],roots,tr,trids),ages[-1],roots);need(digest(adult)==rp['source_key_rows'][-1]['source_v47_full_sha256'],'exact actual V47 mature mother')
 old=doc['source_plates'];keep=[];f=[];removed=[];retained=[]
 for i,r in enumerate(old):
  host=adult[np.asarray(r['host_vertices'])].astype(float);q=geometry(host,r['normalized_uv'],r['mature_height_m'],ages[-1],r['local_birth_age']);g=q[:,2]-ground(q)
  if r['source_axis']!=0 and g.max()<-.003:
   removed.append({'prior_plate_id':i,'source_axis':r['source_axis'],'actual_mature_maximum_height_above_analytic_grade_m':float(g.max())});continue
  v=len(keep)*21;keep.append(r);f.extend([[int(k-i*21+v)for k in x]for x in doc['actual_faces'][i*20:(i+1)*20]]);retained.append({'prior_plate_id':i,'source_axis':r['source_axis'],'mature_min_grade':float(g.min()),'mature_max_grade':float(g.max())})
 need(sum(r['source_axis']==0 for r in old)==sum(r['source_axis']==0 for r in keep),'all original bole plates retained');hosts=np.unique(np.concatenate([np.asarray(x['host_vertices'])for x in keep]));rows=[]
 for i,(t,V) in enumerate(zip(ages,keys)):
  W=recess(correct(root_transform(V,t,roots),t,roots,tr,trids),t,roots);need(digest(W)==rp['source_key_rows'][i]['source_v47_full_sha256'],'exact actual V47 mother key')
  q=np.concatenate([geometry(W[np.asarray(r['host_vertices'])].astype(float),r['normalized_uv'],r['mature_height_m'],t,r['local_birth_age'])for r in keep],0);rows.append({'age':t,'source_host_vertices_sha256':digest(W[hosts]),'physical_plate_positions_sha256':digest(q)})
 doc['schema']='anuxeve.ginkgo.actual-source-trunk-recessed-root-cortex-plan-v551';doc['source_plates']=keep;doc['mesh_vertex_count']=len(keep)*21;doc['actual_faces']=f;doc['host_vertices_sorted']=hosts.tolist();doc['source_key_positions']=rows;doc['exact_parent_plan_sha256']=V532;doc['prospective_root_source_audit_sha256']=V47;doc['removed_mature_entirely_submerged_v532_plate_receipts']=removed;doc['retained_actual_v532_source_plate_grade_receipts']=retained;doc['scope']='True original V532 clipped physical cortex on actual recessed V47 roots; retain every original bole plate unchanged, filter only physical root plates entirely more than3mm below actual mature analytic grade, rederive all20 actual keyed plate positions. Fresh strict screen mandatory; actual V471 soil may occlude additional surfaces naturally.'
 a.out.write_text(json.dumps(doc,sort_keys=True,separators=(',',':'))+'\n');print(sha(a.out),len(keep),len(removed),flush=True)
if __name__=='__main__':main()
