"""Preserve exact negative held plate witnesses; regenerate all retained
physical Sweetgum V33 cortex positions against actual V22 mother wood."""
import argparse,json,sys
from pathlib import Path
import numpy as np
from trunk_cork_source import CACHE,sha,digest,need,geometry
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'sweetgum-visible-root-taper-v2'))
from sweetgum_v22_rounded_root_shoulder_source import correct,domains
from root_taper_source import setup,transform
PLAN='a54d15b66c01028c7030983c6c7c97fc616d4ad238bd58e7a45ae2674b63af36'
NEG='1bdd8fbcbe4b587578f16e644ee75872b9361c676d12728fc9b735de4fce4669'
ROOT='a016ebb876939f687cdbac58fb98b14452425b4349c871b685a383b090d2af7b'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','plan','negative','root-proof','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists() and sha(a.plan)==PLAN and sha(a.negative)==NEG and sha(a.root_proof)==ROOT,'exact original plan and negative held source')
 j=json.loads(a.plan.read_text());r=json.loads(a.negative.read_text());rp=json.loads(a.root_proof.read_text());need(r['actual_source_plan_sha256']==PLAN and len(r['failures'])==10,'exact failed source')
 bad={q['plate']for q in r['failures']}|{q['other_plate']for q in r['failures']if 'other_plate'in q};keep=[x for i,x in enumerate(j['source_plates'])if i not in bad];faces=[]
 for k,r0 in enumerate(keep):
  o=k*21
  for t in range(10):
   u=(t+1)%10;faces.extend([[o,o+1+t,o+1+u],[o+1+t,o+11+t,o+11+u,o+1+u]])
 roots,ages,keys,used,*_=setup(a.cache);tr,trids,_=domains(a.cache,roots,used);host=np.unique(np.concatenate([np.asarray(x['host_vertices']) for x in keep]));rows=[]
 for i,(age,V)in enumerate(zip(ages,keys)):
  W=correct(transform(V,age,roots),age,roots,tr,trids);need(digest(W)==rp['source_key_rows'][i]['source_v22_full_sha256'],'actual new rounded source exact')
  pos=np.concatenate([geometry(W[np.asarray(x['host_vertices'])].astype(float),x['normalized_uv'],x['mature_height_m'],age,x['local_birth_age'])for x in keep])
  rows.append({'age':age,'source_host_vertices_sha256':digest(W[host]),'physical_plate_positions_sha256':digest(pos)})
 j.update(schema='anuxeve.sweetgum.v331-filtered-actual-rounded-root-cork-ridge-physical-plan',source_plates=keep,actual_faces=faces,mesh_vertex_count=len(keep)*21,host_vertices_sorted=host.tolist(),source_key_positions=rows,exact_parent_plan_sha256=PLAN,negative_source_receipt_sha256=NEG,removed_held_source_plate_ids=sorted(bad),scope='Exact filtered actual real raised cortical fragments; all retained V33 geometry exact on V22; full repeat strict source screen separate.')
 a.out.write_text(json.dumps(j,sort_keys=True,separators=(',',':'))+'\n');print(sha(a.out),len(keep),sorted(bad))
if __name__=='__main__':main()
