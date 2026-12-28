"""Actual Ginkgo young leader scale correction after initial optics.
The earlier .180 source already had all ten existing leader nodes born;
at .236 their established internodes were stretched ~1.49x. Restore
earlier physical internode spacing through monotonic centerline shift,
preserve every root/protected basal ring, original branch shaft lengths/
radii, real source collar and translated branch subtree host identities.
No new anatomy or native claim."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from derive_ginkgo_dec28_actual_young236_rounded_root_shoulder import sha,need,BASE
KEY='6f3e254e19b357d1648191dead91f62d3cb005dee89bd0fe71dc22cea05fbc0b'
REF='ba8d204dfa4c0568c6aed6da46c52354062383c931b00d44bfd651ee8ab25de4'
ROOTKEY='b9c06678c79266de182119521f91cfb738feb783ce64b1cdae55eeb590d2e9d0'
ORIG='4a0e81e01f3f1d07ce92de9946fa4903121340ea625f646786f7ede04659ce96'
GROW='c9dcd23a7769af7895b0e47ab238d87f69cf2757378f36cc0470f697791dc82d'
def center(V,row):
 n=len(row);p=[(V[int(row[i])].astype(float)+V[int(row[i+n//2])].astype(float))*.5 for i in range(n//2) if row[i]>=0 and row[i+n//2]>=0];need(len(p)>=2,'actual retained opposed material ring pairs');return np.mean(p,axis=0)
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','key','reference','root-key','out','out-key'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();D=Path(__file__).resolve().parent;mf=a.cache/'Reconstructed-Cambial-Source-Cache.json'
 need(not a.out.exists()and not a.out_key.exists()and sha(mf)==BASE and sha(a.key)==KEY and sha(a.reference)==REF and sha(a.root_key)==ROOTKEY and sha(D/'Ginkgo-Dec28-Actual-Young236-Wider-Primary-Targeted-Four-Fan-Rest-Source-Candidate.json')==GROW,'actual previous wider all28 qualified source')
 j=json.loads(mf.read_bytes())
 def read(n,t=None):
  p=a.cache/n;need(sha(p)==j['members'][n]['sha256'],'actual exact source');return np.fromfile(p,dtype=t) if t else json.loads(p.read_bytes())
 V=np.fromfile(a.key,'<f4').reshape(-1,3);W=V.copy();R=np.fromfile(a.reference,'<f4').reshape(-1,3);root=np.fromfile(a.root_key,'<f4').reshape(-1,3);orig=read('Wood-Age-0p236.f32le','<f4').reshape(-1,3);need(sha(a.cache/'Wood-Age-0p236.f32le')==ORIG,'actual original root source')
 rootprot=np.any(root!=orig,axis=1);need(rootprot.sum()==966,'actual previous rounded basal changes protected')
 m=read('Source-Geometry-Metadata.json');d=read('Dense-Vertex-Map.i32le','<i4');o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');L,repro=read('Original-Organ-Rows.json');F=np.repeat(np.arange(len(o)-1,dtype=np.int32),np.diff(o));axes=m['axes']
 def rings(i):
  q=axes[i];k=m['offset'][i];return d[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides'])
 def collars(i):
  q=axes[i];return [d[k:k+q['sides']]for k in m['collar_offsets'][i]]
 main=rings(0);mainrows=[q for q in L if q['branch']==0 and q['spur']==-1];need(len(mainrows)==10 and all(r['age']<.18 for r in mainrows),'true already established earlier leader nodes')
 hs=[r['host']for r in mainrows];oldg=np.diff(V[hs,2].astype(float));refg=np.diff(R[hs,2].astype(float));ratio=float(np.median(refg/oldg));need(.6<ratio<.8,'actual old node overextension from exact earlier source')
 c=np.asarray([center(V,x)for x in main]);allmain=set(map(int,main[main>=0]));last=max(i for i,r in enumerate(main)if np.any(rootprot[r[r>=0]]));need(last==4,'actual preserved prior basal flare ring extent')
 cutoff=float(c[last,2]);width=float(np.median(refg));x=np.maximum(c[:,2]-cutoff,0);t=np.minimum(x/width,1.);integral=width*(t**3-.5*t**4)+np.maximum(x-width,0.);zshift=-(1.-ratio)*integral
 need(np.array_equal(zshift[:last+1],np.zeros(last+1)) and np.all(np.diff(c[:,2]+zshift)>0),'actual monotonic trunk material centerline')
 for k,rr in enumerate(main):
  ii=rr[rr>=0];W[ii,2]=(V[ii,2].astype(float)+zshift[k]).astype(np.float32);need(np.max(np.abs((W[ii,2]-W[ii,2].mean())-(V[ii,2]-V[ii,2].mean())))<2e-6,'actual source main cross section preserved')
 shifts={};direct=[];max_shaft_residual=0.
 for q in axes[1:]:
  i=q['id'];pa=q['parent']
  if q['order']==-1:continue
  r=rings(i);cs=collars(i)
  if pa==0:
   need(len(cs)==2 and all(np.all(x>=0)for x in cs),'actual two original direct branch collar lofts')
   c0,c1=cs;A=set(map(int,c0));B=set(map(int,c1));links={v:set()for v in A};between={v:set()for v in B};ff=np.unique(F[np.isin(f,np.r_[c0,c1])])
   for z in ff:
    r0=list(map(int,f[o[z]:o[z+1]]))
    for u,v in zip(r0,r0[1:]+r0[:1]):
     if u in A and v in allmain:links[u].add(v)
     if v in A and u in allmain:links[v].add(u)
     if u in B and v in A:between[u].add(v)
     if v in B and u in A:between[v].add(u)
   need(all(links.values()) and all(between.values()),'actual original parent collar material edge map')
   ids=sorted(set().union(*links.values()));shift=float(np.mean(W[ids,2].astype(float)-V[ids,2].astype(float)));shifts[i]=shift;actual={}
   for u in c0:
    ii=sorted(links[int(u)]);s0=float(np.mean(W[ii,2].astype(float)-V[ii,2].astype(float)));actual[int(u)]=s0;W[u,2]=V[u,2]+.84*s0+.16*shift
   for u in c1:
    s0=float(np.mean([actual[v]for v in between[int(u)]]));W[u,2]=V[u,2]+.36*s0+.64*shift
   direct.append({'axis':i,'actual_first_order_birth':q['start'],'actual_parent_aperture_material_ids':ids,'actual_subtree_rigid_z_shift_m':shift})
  else:
   need(pa in shifts,'actual ordered descendant of original main branch');shift=shifts[pa];shifts[i]=shift
   for rr in cs:
    ii=rr[rr>=0];W[ii,2]=(V[ii,2].astype(float)+shift).astype(np.float32)
  ii=r.ravel();ii=ii[ii>=0];W[ii,2]=(V[ii,2].astype(float)+shift).astype(np.float32);max_shaft_residual=max(max_shaft_residual,float(np.max(np.abs((W[ii,2].astype(float)-V[ii,2].astype(float))-shift))))
 need(np.array_equal(W[:,:2],V[:,:2]) and np.array_equal(W[rootprot],V[rootprot]) and max_shaft_residual<2e-6,'actual base/XY intact; all branch shafts rigidly translated')
 for q in axes[1:8]:
  ii=np.r_[rings(q['id']).ravel(),*collars(q['id'])];ii=ii[ii>=0];need(np.array_equal(W[ii],V[ii]),'all actual original root geometry unchanged')
 newg=np.diff(W[hs,2].astype(float));need(abs(float(np.median(newg))-float(np.median(refg)))<.001,'actual previously established leader note spacing restored')
 prior28=set(range(10))|{r['index']for r in L if r['branch']in (8,9,10,11) and r['age']<=.236};need(len(prior28)==28,'actual 28 living original Ginkgo fan seats')
 leaf=[{'actor':r['index'],'host':r['host'],'source_birth':r['age'],'source_phase':r['phase'],'source_scale':r['scale'],'actual_old_host_z_m':float(V[r['host'],2]),'actual_new_host_z_m':float(W[r['host'],2])}for r in L if r['index']in prior28]
 result={'schema':'anuxeve.ginkgo.dec28.actual_young236_established_leader_growth_scale_source_candidate','actual_previous_wider_source_key_sha256':KEY,'actual_previous_wider_all28_clearance_sha256':GROW,'actual_prior_exact_established_reference_sha256':REF,'actual_candidate_key_sha256':hashlib.sha256(np.ascontiguousarray(W,dtype='<f4').tobytes()).hexdigest(),'actual_leader_established_reference_ratio':ratio,'actual_original_leader_node_gaps_m':oldg.tolist(),'actual_established_reference_leader_node_gaps_m':refg.tolist(),'actual_candidate_leader_node_gaps_m':newg.tolist(),'actual_old_apex_m':float(V[:,2].max()),'actual_new_apex_m':float(W[:,2].max()),'actual_protected_root_and_basal_rows':int(rootprot.sum()),'actual_protected_basal_ring':last,'actual_original_source_root_and_xy_exact':True,'actual_unchanged_rigid_shaft_max_error_m':max_shaft_residual,'actual_direct_primary_collar_rows':direct,'actual_translated_branch_axes_count':len(shifts),'actual_source_changed_vertices':int(np.any(W!=V,axis=1).sum()),'actual_28_source_leaf_hosts':leaf,'scope':'Actual .236 source young leader internodes recover earlier true established source spacing while preserving physical root and rigid existing branch geometry. All original source IDs/clocks remain exact; local wood/leaf rest/native/continuous growth/optic still require separate actual qualification.'}
 with a.out_key.open('xb')as fp:fp.write(np.ascontiguousarray(W,dtype='<f4').tobytes())
 with a.out.open('x')as fp:json.dump(result,fp,indent=2,sort_keys=True);fp.write('\n')
 print(sha(a.out),result['actual_candidate_key_sha256'],result['actual_old_apex_m'],result['actual_new_apex_m'],len(shifts),flush=True)
if __name__=='__main__':main()
