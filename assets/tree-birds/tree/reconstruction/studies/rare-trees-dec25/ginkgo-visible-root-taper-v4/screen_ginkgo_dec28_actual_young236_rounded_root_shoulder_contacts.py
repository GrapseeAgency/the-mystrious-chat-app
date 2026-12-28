"""Focused actual basal cambial flare contact comparison, each quad diagonal.
No full tree, leaf, continuous age, native or optic claim."""
import argparse,json
from pathlib import Path
import numpy as np
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'paired-cambial-branch-emergence-v1'))
from screen_sweetgum_dec28_actual_age0236_taper_and_root_grade import pairs
from derive_ginkgo_dec28_actual_young236_rounded_root_shoulder import sha,need,BASE
KEY='4a0e81e01f3f1d07ce92de9946fa4903121340ea625f646786f7ede04659ce96'
CAND='b9c06678c79266de182119521f91cfb738feb783ce64b1cdae55eeb590d2e9d0'
PROOF='ee3069a3fa070f136980c5de9ce1e952a9ea5ce605ddf080b02ecfcfb78c3370'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','old','new','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(not a.out.exists() and sha(mf)==BASE and sha(a.old)==KEY and sha(a.new)==CAND and sha(Path(__file__).resolve().parent/'Ginkgo-Dec28-Actual-Young236-Rounded-Root-Shoulder-Source-Candidate.json')==PROOF,'exact actual source candidate');j=json.loads(mf.read_bytes())
 def read(n,dt=None):
  p=a.cache/n;need(sha(p)==j['members'][n]['sha256'],'exact cache member');return np.fromfile(p,dtype=dt) if dt else json.loads(p.read_bytes())
 m=read('Source-Geometry-Metadata.json');d=read('Dense-Vertex-Map.i32le','<i4');o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4')
 V=np.fromfile(a.old,dtype='<f4').reshape(-1,3);W=np.fromfile(a.new,dtype='<f4').reshape(-1,3);nv=len(V)
 root=np.zeros(nv,bool);local=np.zeros(nv,bool)
 for q in m['axes'][:8]:
  i=q['id'];r=q['rings'] if i else 13;idx=d[m['offset'][i]:m['offset'][i]+r*q['sides']];local[idx[idx>=0]]=True
  if i:
   root[idx[idx>=0]]=True
   for c in m['collar_offsets'][i]:
    z=d[c:c+q['sides']];root[z[z>=0]]=True;local[z[z>=0]]=True
 delta=np.any(V!=W,axis=1);need(np.all(local[delta]),"actual basal flare source changes only in real local stem/root wood");fi=np.repeat(np.arange(len(o)-1,dtype=np.int32),np.diff(o));af=np.unique(fi[delta[f]]);lf=np.unique(fi[local[f]])
 lf=np.asarray([i for i in lf if np.all(local[f[o[i]:o[i+1]]])],np.int32);need(set(af)<=set(lf),'complete actual touched root local source')
 rows=[]
 for diag in (0,1):
  tri=[];role=[];ids=[]
  for i in lf:
   v=f[o[i]:o[i+1]]
   if diag and len(v)==4:v=np.roll(v,-1)
   for k in range(1,len(v)-1):tri.append(v[[0,k,k+1]]);role.append(2 if i in af else 1);ids.append(i)
  T=np.asarray(tri);R=np.asarray(role);F=np.asarray(ids);old=pairs(V,T,R,F);new=pairs(W,T,R,F)
  rows.append({'diag':diag,'actual_local_triangles':len(T),'old_strict_face_pairs':len(old),'new_strict_face_pairs':len(new),'new_face_pair_ids':sorted(new-old),'removed_face_pair_ids':sorted(old-new)})
 proof={'schema':'anuxeve.ginkgo.dec28.actual_young236_rounded_root_shoulder_local_source_clearance','old_sha256':KEY,'candidate_sha256':CAND,'actual_touched_basal_vertices':int(delta.sum()),'actual_touched_basal_faces':len(af),'rows':rows,'held_new_crossings':sum(len(r['new_face_pair_ids']) for r in rows),'scope':'Actual static local root/basal wood, both source quad diagonals, strict transverse only. No source crown or foliage clearance, native or continuous claim.'}
 with a.out.open('x')as f:json.dump(proof,f,indent=2,sort_keys=True);f.write('\n')
 print(sha(a.out),proof['held_new_crossings'],flush=True)
if __name__=='__main__':main()
