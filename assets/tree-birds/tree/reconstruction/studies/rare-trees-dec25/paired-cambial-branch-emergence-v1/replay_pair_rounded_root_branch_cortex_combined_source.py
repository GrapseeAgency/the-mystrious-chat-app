"""Actual independent exact source composition of rounded root and branch
collar improvements, physical outer cortex unchanged host rows. All changed
branch-incident wood triangles tested against actual cork at all visible
source key/midpoint ages (old unmodified local wood proof retained).
No native. Separate true branch physical chart rederive follows."""
import argparse,json,sys,time,hashlib
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(R/'paired-native-source-reconstruction-basal-roots-v1'))
from audit_exact_local_root_lifecycle import segtri
from actual_asymmetric_branch_collar_source import sha,digest,need
PINS={'ginkgo':{'root':'e8dd21f1cff029a1ed1023a7219b99bf352f85e5d00151819597f5986c625416','branch':'9893c872c1b82f7e00aa56f3765c6b106f5fc58562ff65f9bd384e15a93eb884','plan':'ba54c77815c3f005d873c3df059b90c8a007fd191a324b504c3fdd00e83c1b58','cortex':'41e4964b8d30f0438ec993fe329e85b854607976234d89339440f92d1d73c9d5','cortex_strict':'51d932ad4f59a62cb9ba15680d7c505d26525d48818e7397fade831e254438f3'},'sweetgum':{'root':'a016ebb876939f687cdbac58fb98b14452425b4349c871b685a383b090d2af7b','branch':'d6216fb7903840a3e7c6c532a3b62c3955530e5eb11124f1f4455aa1cbe0f6f5','plan':'4f63838bf1c2e75afae6c6dedbb808ec6e89a0ddc8a85da2a3540c95ef3d9aad','cortex':'6cfd7af4fedc6b394274c0ab4af1760eafdc6822fc2d1e2724e4e92b2dc8131e','cortex_strict':'5111182702a8a66687a4ab3a29e323b42d990c52af8e5e0660a306530d4c794d'}}
def tris(f,d):
 if len(f)==4 and d:return ((f[0],f[1],f[3]),(f[1],f[2],f[3]))
 return tuple((f[0],f[k],f[k+1])for k in range(1,len(f)-1))
def cross(A,B):
 a0=A.min(1);a1=A.max(1);b0=B.min(1);b1=B.max(1);i,j=np.nonzero(np.all((a0[:,None,:]<=b1[None,:,:]+1e-9)&(a1[:,None,:]>=b0[None,:,:]-1e-9),axis=2))
 if not len(i):return 0,0
 a=A[i];b=B[j];hit=np.zeros(len(i),bool)
 for k in range(3):hit|=segtri(a[:,k],a[:,(k+1)%3],b)|segtri(b[:,k],b[:,(k+1)%3],a)
 return len(i),int(hit.sum())
def main():
 p=argparse.ArgumentParser();p.add_argument('--species',choices=tuple(PINS),required=True)
 for n in ('cache','root-proof','branch-proof','branch-plan','cortex-plan','cortex-strict','domain-proof','out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--branch-repair-proof',type=Path)
 a=p.parse_args();pin=PINS[a.species];need(not a.out.exists()and sha(a.root_proof)==pin['root']and sha(a.branch_proof)==pin['branch']and sha(a.branch_plan)==pin['plan']and sha(a.cortex_plan)==pin['cortex']and sha(a.cortex_strict)==pin['cortex_strict'],'exact actual previous positive source candidate plans and proofs')
 rootproof=json.loads(a.root_proof.read_text());branchproof=json.loads(a.branch_proof.read_text());plan=json.loads(a.branch_plan.read_text());cp=json.loads(a.cortex_plan.read_text());strict=json.loads(a.cortex_strict.read_text());dom=json.loads(a.domain_proof.read_text());need(dom['actual_exact_source_inputs']=={'root':pin['root'],'branch':pin['branch'],'cortex':pin['cortex']} and not dom['actual_root_branch_target_overlap'] and not dom['actual_branch_target_cortex_host_overlap'] and not dom['actual_branch_target_root_local_support_overlap'] and all(not x['local_source_vertices_changed_by_actual_rounded_root']for x in dom['actual_root_target_branch_local_support_overlaps']) and not strict['failures'],'actual unchanged prior root/branch strict source local predicates and disjoint cortex hosts')
 if a.species=='ginkgo':
  from apply_ginkgo_v24_combined_branch_emergence_native import source as bsource
  sys.path.insert(0,str(R/'ginkgo-visible-root-taper-v4'));from ginkgo_root_taper_v41_monotone import setup,transform;from ginkgo_v46_rounded_root_shoulder_source import domains,correct
  sys.path.insert(0,str(R/'ginkgo-physical-cortex-v5'));from ginkgo_physical_cortex_v51_prebirth import geometry
  ages,ids,br=bsource(a.cache,branchproof,plan);rootkey='source_v46_full_sha256'
 else:
  from apply_sweetgum_v27_combined_branch_emergence_native import source as bsource,REPAIR
  need(a.branch_repair_proof is not None and sha(a.branch_repair_proof)==REPAIR,'exact actual original lower branch repair proof')
  sys.path.insert(0,str(R/'sweetgum-visible-root-taper-v2'));from root_taper_source import setup,transform;from sweetgum_v22_rounded_root_shoulder_source import domains,correct
  sys.path.insert(0,str(R/'sweetgum-trunk-physical-cork-geometry-v3'));from trunk_cork_source import geometry
  ages,ids,br=bsource(a.cache,branchproof,plan,json.loads(a.branch_repair_proof.read_text()));rootkey='source_v22_full_sha256'
 roots,age2,keys,used,*_=setup(a.cache);need(ages==age2,'actual same source lifecycle key axis');tr,trids,rids=domains(a.cache,roots,used);nv=len(keys[0]);mask=np.ones(nv,bool);mask[ids]=False;hosts=np.asarray(cp['host_vertices_sorted'],np.int32);need(not np.intersect1d(ids,hosts).size,'actual exact cortex hosts unchanged by branches')
 off=np.fromfile(a.cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(a.cache/'Face-Indices.i32le',dtype='<i4');changed=np.zeros(nv,bool);changed[ids]=True;fids=np.flatnonzero(np.maximum.reduceat(changed[flat],off[:-1]));f=[flat[off[i]:off[i+1]].tolist()for i in fids];wt=[np.asarray([t for q in f for t in tris(q,d)],np.int32)for d in (0,1)];wid=np.unique(np.concatenate([x.ravel()for x in wt]));wtri=[np.searchsorted(wid,x)for x in wt]
 plates=cp['source_plates'];pfaces=cp['actual_faces'];parts=[]
 for i in range(len(plates)):
  fs=[[v-i*21 for v in q]for q in pfaces[i*20:(i+1)*20]];parts.append([np.asarray([t for q in fs for t in tris(q,d)],np.int32)for d in (0,1)])
 rows=[];samples=[];bad=[];prev=None
 def chk(age,W,Q):
  if age<=.30:samples.append({'age':age,'actual_cortex_alpha_zero':True,'actual_broad_changed_branch_cortex_triangle_pairs':0,'strict_crossings':0});return
  w=[W[x].astype(float)for x in wtri];lo=[v.min(1)for v in w];hi=[v.max(1)for v in w];p0=Q.min(1);p1=Q.max(1);total=0;hits=0
  for i,r in enumerate(plates):
   for d0 in (0,1):
    near=np.all((lo[d0]<=p1[i]+1e-9)&(hi[d0]>=p0[i]-1e-9),axis=1)
    if not near.any():continue
    for d1 in (0,1):
     c,h=cross(Q[i][parts[i][d1]].astype(float),w[d0][near]);total+=c;hits+=h
     if h:bad.append({'age':age,'plate':i,'source_original_face':r['original_source_face'],'branch_wood_diagonal':d0,'cork_diagonal':d1,'strict_crossings':h})
  samples.append({'age':age,'actual_broad_changed_branch_cortex_triangle_pairs':total,'strict_crossings':hits})
 for i,(age,V)in enumerate(zip(ages,keys)):
  root=correct(transform(V,age,roots),age,roots,tr,trids);need(digest(root)==rootproof['source_key_rows'][i][rootkey],'actual exact previous physical root key');old,new=br[i];need(np.array_equal(root[ids],old),'actual original branch local source target coordinates exact on rounded-root mother')
  W=root.copy();W[ids]=new;need(np.array_equal(W[mask],root[mask])and np.array_equal(W[hosts],root[hosts]),'actual original root/other crown/cortex hosts exact')
  Q=np.asarray([geometry(W[np.asarray(r['host_vertices'])].astype(float),r['normalized_uv'],r['mature_height_m'],age,r['local_birth_age'])for r in plates]);need(digest(Q.reshape(-1,3))==cp['source_key_positions'][i]['physical_plate_positions_sha256'],'actual all physical cortex source plate positions exact after branch application')
  chk(age,W[wid],Q)
  if prev:
   pa,pw,pq=prev;chk(.5*(pa+age),.5*(pw+W[wid]),.5*(pq+Q))
  prev=(age,W[wid],Q);rows.append({'age':age,'actual_exact_root_source_sha256':digest(root),'actual_combined_root_branch_source_sha256':digest(W),'actual_exact_physical_cortex_source_positions_sha256':digest(Q.reshape(-1,3)),'actual_modified_branch_rows_sha256':digest(W[ids])});print(age,len(bad),flush=True)
 j={'schema':'anuxeve.'+a.species+'.actual-rounded-root-branch-cortex-combined-source-replay','actual_source_pins':pin,'actual_domain_proof_sha256':sha(a.domain_proof),'actual_independent_prior_root_and_branch_local_support_exact':True,'actual_all_original_cortex_hosts_and_physical_keys_exact':True,'actual_branch_changed_source_faces':len(fids),'actual_branch_changed_face_source_vertices':len(wid),'actual_combined_source_keys':rows,'actual_39_source_samples':samples,'actual_strict_changed_branch_cortex_crossings':bad,'scope':'Exact combined mother source at all20 raw keys; root/branch local supports mutually disjoint verified by domain proof, all unchanged original outer cortex geometry and prior original unchanged wood collision predicates exact. Every actual branch-target-incident wood face vs actual cortex re-screened at all39 source key/midpoints, visible cortical age only; native and optics separate.'};a.out.write_text(json.dumps(j,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(bad),flush=True)
 if bad:sys.exit(3)
if __name__=='__main__':main()
