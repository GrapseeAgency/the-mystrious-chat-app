"""Focused exact recovered geometry screen, no Blender or full continuous proof.
Both quad diagonals in the actual locally touched wood neighborhoods, plus
source analytic terrain grade for all seven existing root tubes. No native grade assumption."""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'paired-native-source-reconstruction-basal-roots-v1'))
from audit_exact_local_root_lifecycle import broad_pairs,segtri
from audit_reconstructed_basal_roots import ground
from derive_ginkgo_dec28_actual_young236_primary_subordinate_taper import sha,need
BASE='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a'
MOTHER='b9c06678c79266de182119521f91cfb738feb783ce64b1cdae55eeb590d2e9d0'
CAND='69282be666e1978d0d4c32a3fba516b07be902ec6f7f266aebcd468df970dde3'
def pairs(V,S,R,F):
 t=V[S].astype(float);p=broad_pairs(t,S,R,F)
 if not len(p):return set()
 a,b=p.T;A=t[a];B=t[b];cross=np.zeros(len(p),bool)
 for k in range(3):cross|=segtri(A[:,k],A[:,(k+1)%3],B)|segtri(B[:,k],B[:,(k+1)%3],A)
 return {tuple(sorted((int(x),int(y)))) for x,y in zip(F[a[cross]],F[b[cross]])}
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','mother','candidate','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();mf=a.cache/'Reconstructed-Cambial-Source-Cache.json'
 need(sha(Path(__file__).resolve().parent/'Ginkgo-Dec28-Actual-Young236-Primary-Subordinate-Taper-Source-Candidate.json')=='bca20ac3b003837eaf2fd92fe6ed6a86acbd72fa34a405cfe493a9968d3864cd' and not a.out.exists() and sha(mf)==BASE and sha(a.mother)==MOTHER and sha(a.candidate)==CAND,'exact actual source and candidate')
 mf=json.loads(mf.read_bytes())
 def read(n,dtype=None):
  q=a.cache/n;need(sha(q)==mf['members'][n]['sha256'],'exact cache member '+n)
  return np.fromfile(q,dtype=dtype) if dtype else json.loads(q.read_bytes())
 m=read('Source-Geometry-Metadata.json');d=read('Dense-Vertex-Map.i32le','<i4');off=read('Face-Offsets.i32le','<i4');flat=read('Face-Indices.i32le','<i4')
 F=np.repeat(np.arange(len(off)-1,dtype=np.int32),np.diff(off));V=np.fromfile(a.mother,dtype='<f4').reshape(-1,3);W=np.fromfile(a.candidate,dtype='<f4').reshape(-1,3)
 delta=np.flatnonzero(np.any(V!=W,axis=1));rows=[]
 def ring(i):
  q=m['axes'][i];s=m['offset'][i];return d[s:s+q['rings']*q['sides']].reshape(q['rings'],q['sides'])
 for i in (8,9,10,11):
  q=m['axes'][i];ri=ring(i);ids=np.intersect1d(delta,np.r_[ri.ravel(),*[d[x:x+q['sides']] for x in m['collar_offsets'][i]]]);af=np.unique(F[np.isin(flat,ids)]);local=af
  for _ in range(2):
   verts=np.unique(np.concatenate([flat[off[f]:off[f+1]] for f in local]));local=np.unique(F[np.isin(flat,verts)])
  rr=[]
  for diag in (0,1):
   S=[];R=[];P=[]
   for f in local:
    v=flat[off[f]:off[f+1]]
    if diag and len(v)==4:v=np.roll(v,-1)
    for k in range(1,len(v)-1):S.append(v[[0,k,k+1]]);R.append(2 if f in af else 1);P.append(f)
   S=np.array(S);R=np.array(R);P=np.array(P);old=pairs(V,S,R,P);new=pairs(W,S,R,P)
   rr.append({'diagonal':diag,'old_strict_source_face_pairs':len(old),'new_strict_source_face_pairs':len(new),'new_pair_ids':sorted(new-old),'removed_pair_count':len(old-new)})
  rows.append({'axis':i,'actual_local_faces':len(local),'actual_touched_faces':len(af),'rows':rr})
 roots=[]
 for i in range(1,8):
  ri=ring(i);need(np.all(ri>=0) and np.array_equal(V[ri],W[ri]),'original physical root tubes exact')
  vv=V[ri].astype(float);h=vv[:,:,2]-ground(vv);dia=2*np.linalg.norm(vv-vv.mean(1)[:,None,:],axis=2).max(1);vis=(h.max(1)>.005)&(dia>.001);floating=vis&(h.min(1)>.003)
  roots.append({'axis':i,'crest_mm':round(float(h.max())*1000,4),'visible_contacts':int(vis.sum()),'floating_visible':int(floating.sum()),'distal_tip_crest_mm':round(float(h[-1].max()*1000),4),'base_width_mm':round(float(dia[0]*1000),4)})
 j={'schema':'anuxeve.ginkgo.dec28.actual_young236_primary_subordinate_taper_source_contact_grade_screen','mother_sha256':MOTHER,'candidate_sha256':CAND,'base_cache_sha256':BASE,'actual_changed_source_vertices':len(delta),'local_both_diagonal_wood':rows,'actual_seven_root_tubes_unchanged':roots,'held_new_crossings':sum(len(r['new_pair_ids']) for q in rows for r in q['rows']),'scope':'Source static .236 only; two exact local topology adjacency rings, actual touched faces; source analytic grade (not native evaluated floor), no nonlocal wind/organ or optical claim.'}
 a.out.write_text(json.dumps(j,sort_keys=True,indent=2)+'\n')
 print(sha(a.out),flush=True)
if __name__=='__main__':main()
