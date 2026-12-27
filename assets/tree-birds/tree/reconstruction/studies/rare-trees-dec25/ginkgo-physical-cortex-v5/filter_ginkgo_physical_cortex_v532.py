"""Exact fail-closed filter: retain only prior source plates which never
crossed actual local wood or one another over the 39 source meshes.
Recompute every filtered actual source key and face/index set, preserve negative.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
from ginkgo_physical_cortex_v51_prebirth import CACHE,ROOT_AUDIT,sha,digest,need,geometry,root_setup,root_transform
PLAN='0c54a0afe9dd8b23ee2b50594d08babcdbfeb65c776540bb308c56f922454a45'
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'ginkgo-visible-root-taper-v4'))
from ginkgo_v46_rounded_root_shoulder_source import correct,domains
from ginkgo_root_taper_v41_monotone import setup
V46='e8dd21f1cff029a1ed1023a7219b99bf352f85e5d00151819597f5986c625416'
FAILED='42c6e8a424b93d45644b6d941483eb0c10441b9c2dd46361609eaa109b52a87f'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','plan','negative','root-audit','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.plan)==PLAN and sha(a.negative)==FAILED,'exact original source and negative receipt')
 doc=json.loads(a.plan.read_text());bad=json.loads(a.negative.read_text());need(bad['actual_source_plan_sha256']==PLAN and len(bad['failures'])==368,'exact failed strict source screen')
 removed={r['plate']for r in bad['failures']}|{r['other_plate']for r in bad['failures']if 'other_plate'in r};need(len(removed)==20,'exact physically held plate IDs')
 kept=[r for i,r in enumerate(doc['source_plates'])if i not in removed];f=[];v=0
 for i,r in enumerate(doc['source_plates']):
  if i in removed:continue
  for x in doc['actual_faces'][i*20:(i+1)*20]:f.append([int(k-i*21+v)for k in x])
  v+=21
 need(len(kept)==244 and len(f)==4880 and v==5124,'exact retained court source subset')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'exact original native source cache');j=json.loads(cm.read_text());nv=j['expected_source_counts'][0];need(sha(a.root_audit)==V46,'exact V46 rounded root source');rproof=json.loads(a.root_audit.read_text());roots,_,_,used,*_=setup(a.cache);tr,trids,_=domains(a.cache,roots,used);hosts=np.unique(np.concatenate([np.asarray(x['host_vertices'])for x in kept]));rows=[]
 for t in j['keyages']:
  n='Wood-Age-'+format(t,'.3f').replace('.','p')+'.f32le';need(sha(a.cache/n)==j['members'][n]['sha256'],'exact native source shape key');V=np.memmap(a.cache/n,dtype='<f4',mode='r',shape=(nv,3));V=root_transform(V,t,roots);V=correct(V,t,roots,tr,trids);need(digest(V)==rproof['source_key_rows'][len(rows)]['source_v46_full_sha256'],'exact transformed V46 source keys')
  q=np.concatenate([geometry(V[np.asarray(r['host_vertices'])].astype(float),r['normalized_uv'],r['mature_height_m'],t,r['local_birth_age'])for r in kept],0)
  rows.append({'age':t,'source_host_vertices_sha256':digest(V[hosts]),'physical_plate_positions_sha256':digest(q)})
 doc['schema']='anuxeve.ginkgo.actual-source-trunk-root-cortex-plan-v532';doc['source_plates']=kept;doc['mesh_vertex_count']=v;doc['actual_faces']=f;doc['host_vertices_sorted']=hosts.tolist();doc['source_key_positions']=rows;doc['exact_parent_plan_sha256']=PLAN;doc['negative_source_receipt_sha256']=FAILED;doc['removed_held_source_plate_ids']=sorted(removed);doc['scope']='Filtered 244 actual original Ginkgo trunk/root cortex plates only; no new geometry invented. Exact source key host and plate positions recomputed. Fresh 39-state strict screen required.'
 a.out.write_text(json.dumps(doc,sort_keys=True,separators=(',',':'))+'\n');print(sha(a.out),len(kept),len(f),v,flush=True)
if __name__=='__main__':main()
