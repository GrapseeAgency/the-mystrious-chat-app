"""Scoped exact V7 V3 primary shaft and direct collar pullback contacts:
actual entire main and original axis8 shaft and direct child collar/head.
No whole descendant, leaf or continuous contact qualification.
"""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;P=D.parent/'paired-cambial-branch-emergence-v1';sys.path.insert(0,str(P))
from screen_sweetgum_dec28_actual_age0236_taper_and_root_grade import pairs
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual source '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh source local branch contacts')
 g=W/'ginkgo-dec28-v3-cache-cold';j=pin(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a');pr=pin(D/'Ginkgo-Dec29-Actual-V7-Primary-Branch-Growth-Balance-V3-Source.json','6a4f2ca023ea604d9e0561025880e81022c61dda42c5d3e28e8f7e4b1608362b');need(not pr['actual_held_stage_ages'],'actual prior local V3 relative geometry pass')
 def read(n,t=None):q=g/n;need(sha(q)==j['members'][n]['sha256'],'actual topology');return np.fromfile(q,t)if t else json.loads(q.read_bytes())
 m=read('Source-Geometry-Metadata.json');d=read('Dense-Vertex-Map.i32le','<i4');o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');fi=np.repeat(np.arange(len(o)-1,dtype=np.int32),np.diff(o));local=np.zeros(d.max()+1,bool);ax=m['axes'];child_count=0
 for q in ax:
  i=q['id']
  if i in (0,8):N=q['rings']
  elif q['parent']==8:N=min(3,q['rings']);child_count+=1
  else:continue
  idx=d[m['offset'][i]:m['offset'][i]+N*q['sides']];local[idx[idx>=0]]=True
  for c in m['collar_offsets'][i]:ix=d[c:c+q['sides']];local[ix[ix>=0]]=True
 lf=np.unique(fi[local[f]]);lf=np.asarray([i for i in lf if np.all(local[f[o[i]:o[i+1]]])],np.int32);need(len(lf)<40000,'existing source local face cap')
 rows=[]
 for q in pr['actual_stage_rows']:
  if q['actual_age']!=.404:continue
  age=q['actual_age'];n=f'{age:.3f}'.replace('.','p');p0=W/'ginkgo-dec29-actual-leader-material-internode-development-v7-3d'/f'Ginkgo-Dec28-Actual-Leader-Internode-Development-Age-{n}.f32le';p1=W/'ginkgo-dec29-actual-v7-primary-branch-growth-balance-v3'/f'Ginkgo-Dec29-Actual-V7-Primary-Branch-Balance-Age-{n}.f32le';need(sha(p0)==q['actual_v7_source_geometry_sha256']and sha(p1)==q['actual_new_candidate_geometry_sha256'],'actual candidate current source')
  V=np.fromfile(p0,'<f4').reshape(-1,3);B=np.fromfile(p1,'<f4').reshape(-1,3);changed=np.any(V!=B,axis=1);af=set(np.unique(fi[changed[f]]))&set(lf);checks=[]
  for diag in (0,1):
   tris=[];roles=[];ids=[]
   for k in lf:
    row=f[o[k]:o[k+1]]
    if diag and len(row)==4:row=np.roll(row,-1)
    for z in range(1,len(row)-1):tris.append((row[0],row[z],row[z+1]));roles.append(2 if k in af else 1);ids.append(k)
   T=np.asarray(tris);R=np.asarray(roles);F=np.asarray(ids);old=pairs(V,T,R,F);new=pairs(B,T,R,F);checks.append({'diag':diag,'actual_local_triangle_count':len(T),'actual_prior_pairs':len(old),'actual_new_pairs':len(new),'actual_added_strict_face_pairs':sorted(new-old),'actual_removed_strict_face_pairs':sorted(old-new)})
  rows.append({'actual_age':age,'actual_v7_source_sha256':sha(p0),'actual_branch_balance_candidate_sha256':sha(p1),'actual_local_source_face_count':len(lf),'actual_local_changed_source_face_count':len(af),'actual_local_contact_checks':checks})
 result={'schema':'anuxeve.ginkgo.dec29.actual_v7_primary_branch_balance_v3_axis8_collar_contacts','actual_source_direct_child_count_in_local_scope':child_count,'actual_source_local_primary_and_main_face_count':len(lf),'actual_stage_rows':rows,'actual_held_stages':[q['actual_age']for q in rows if any(x['actual_added_strict_face_pairs']for x in q['actual_local_contact_checks'])],'scope':'Actual V7 V3 .404 source axis8 and main shafts plus axis8 direct child collar and first three rings, compare only local changed source faces with actual source local domain. No whole descendant/leaf/continuous contact or native acceptance.'};a.out.open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out),result['actual_held_stages'],flush=True)
if __name__=='__main__':main()
