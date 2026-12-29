"""Actual .460 -> .516 source material correction lineage. Transport exact
15 prior accepted actual source organs into later live cambial ring frame,
with full original physical donor and source phenology. No assumed later-age
collision proof. Preserve every actual later original actor."""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'paired-cambial-branch-emergence-v1'))
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import unit,rotate_between
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--outdir',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists()and not a.outdir.exists(),'fresh later lineage transport')
 prior=pin(D/'Ginkgo-Dec29-Actual-V7-0460-Curved-Material-Current-Lineage-15-Source.json','2bebda8f8877f6576fba177928f8b7d8900454afb79327bdc4826fc6aa3f54c9');old=pin(D/'Ginkgo-Dec29-Actual-V7-0460-Layered-Native-Source.json','5b4045f05d2d751da4797bd67cb73db66680ea48f8f20f2168b97e2af5b4add2');later=pin(D/'Ginkgo-Dec29-Actual-Age-0p516-Anatomical-Crown-Source.json','6afed270ddd65caf3c2b7535930b3b99570c867adf2267c73b94ba2e11acaa50')
 g=W/'ginkgo-dec28-v3-cache-cold';j=pin(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a');m=pin(g/'Source-Geometry-Metadata.json',j['members']['Source-Geometry-Metadata.json']['sha256']);dp=g/'Dense-Vertex-Map.i32le';need(sha(dp)==j['members'][dp.name]['sha256'],'actual source own material ring map');DD=np.fromfile(dp,'<i4')
 a0=W/'ginkgo-dec29-actual-v7-0460-layered-native-source/WoodVertices.f32le';a1=W/'ginkgo-dec28-mature-material-candidate/Ginkgo-Dec28-Actual-Adult-Source-Transport-Age-0p516.f32le';need(sha(a0)==old['members'][a0.name]['sha256']and sha(a1)==later['actual_source_wood_sha256'],'actual same biological later source geometry');V0=np.fromfile(a0,'<f4').reshape(-1,3);V1=np.fromfile(a1,'<f4').reshape(-1,3)
 r=W/'ginkgo-dec29-actual-age-0p516-anatomical-crown-source'
 def read(n,t):p=r/n;need(sha(p)==later['members'][n]['sha256'],'actual whole later actor source');return np.fromfile(p,t)
 ids=read('OriginalActorId.i32le','<i4');branch=read('OriginalBranchId.i32le','<i4');oldH=read('OriginalHost.i32le','<i4');H=read('CandidateHost.i32le','<i4');rest=read('CandidateRest.f64le','<f8').reshape(-1,3,3);w=read('OriginalWeight.f64le','<f8');B=read('CandidateBodyBounds.f32le','<f4').reshape(-1,2,3);birth=read('OriginalBirth.f64le','<f8');phase=read('OriginalPhase.f64le','<f8');classid=read('PhysicalDonorClass.i32le','<i4');ind={int(i):k for k,i in enumerate(ids)}
 target={q['source_id']:q for q in prior['actual_current_actor_rows']if q['source_id'] in prior['actual_changed_actor_ids']};need(len(target)==15 and set(target)<=set(ids),'actual all15 source correction identities survive later stage')
 donors={};bank=W/'ginkgo-dec29-actual-v7-0460-curved-material-donor-bank'
 for q in prior['actual_donor_rows']:
  p=bank/q['source_donor_key']/'Vertices.f64le';need(sha(p)==q['members'][p.name]['sha256'],'actual exact physical donor');donors[q['source_donor_key']]=np.fromfile(p,'<f8').reshape(-1,3)
 short=pin(D/'Ginkgo-Dec29-Actual-Short-Fan-Conforming-Vein-Relief-Source.json','a11c65784f7d9b1607d6dcab9fd08bb52dc7433bc7bda15ded0749860150ec90');long=pin(D/'Ginkgo-Dec29-Actual-Long-Fan-Conforming-Vein-Relief-V2-Source.json','cfea77b52672486d026da3e98d8a162683241548b7e17b45534f071f38917b2c');materials={q['actual_source_variant']+offset:np.asarray(q['actual_new_vertices_m'],float)for offset,z in ((0,long),(4,short))for q in z['actual_material_donor_rows']}
 def ring(b):q=m['axes'][b];k=m['offset'][b];return DD[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides'])
 def basis(V,R,h):
  ki,ii=np.argwhere(R==h)[0]
  def center(j):v=R[j];need(np.sum(v>=0)>=3,'actual source ring active vertices');return V[v[v>=0]].astype(float).mean(0)
  C=center(ki);axis=unit(center(min(ki+1,len(R)-1))-center(max(0,ki-1)));r=V[h].astype(float)-C;r=unit(r-np.dot(r,axis)*axis);return int(ki),np.stack((r,axis,np.cross(r,axis)),axis=1)
 fixed=set(target);repairH=H.copy();M=rest.copy();body=B.copy();rows=[];peers=[];holds=[]
 for i,q in target.items():
  k=ind[i];h=q['actual_source_host'];b=q['actual_source_original_branch'];need(b==branch[k]and birth[k]==q['actual_source_original_birth'] and phase[k]==q['actual_source_original_phase'],'actual source identity, host branch and complete original growth clock')
  R=ring(b);k0,B0=basis(V0,R,h);k1,B1=basis(V1,R,h);need(k0==k1,'actual same source material ring through growing age')
  rest0=np.asarray(q['actual_source_rest_matrix']);T=B1@B0.T;M[k]=T@rest0;repairH[k]=h;v=donors[q['actual_source_donor_key']];P=v*w[k]@M[k].T+V1[h];body[k]=[P.min(0),P.max(0)]
  need(np.linalg.det(T)>0.999999999 and np.linalg.norm(M[k].T@M[k]-np.eye(3))<1e-9,'actual rigid source material frame transfer, no blade scaling except real original age weight')
  rows.append({'source_id':i,'actual_old_0460_source_host':h,'actual_new_0516_source_host':h,'actual_source_ring':k0,'actual_source_branch':int(b),'actual_previous_native_ready_donor_key':q['actual_source_donor_key'],'actual_donor_sha256':dig(v,'<f8'),'actual_previous_0460_weight':q['actual_source_weight'],'actual_current_0516_weight':float(w[k]),'actual_birth':float(birth[k]),'actual_phase':float(phase[k]),'actual_source_transport_rotation':T.tolist(),'actual_new_world_sha256':dig(P),'actual_new_world_bounds_m':[P.min(0).tolist(),P.max(0).tolist()],'actual_new_rest':M[k].tolist()})
 # Resolve collisions of candidate material seat IDs only; geometry
 # contacts not claimed. Keep all prior accepted actual source seats,
 # relocate competing unqualified candidate source actor on exact own ring.
 for i,q in target.items():
  k=ind[i];h=int(repairH[k]);others=np.flatnonzero(repairH==h)
  for z in others:
   if z==k:continue
   if int(ids[z]) in fixed:
    holds.append({'source_id':int(ids[z]),'source_target':i,'reason':'two previous actual corrected source actor seats coincide at later age'});continue
   R=ring(int(branch[z]));occ=np.argwhere(R==h)
   if not len(occ):holds.append({'source_id':int(ids[z]),'source_target':i,'reason':'other actor source branch does not own shared material vertex'});continue
   ki=int(occ[0,0]);occupied=set(repairH);free=[int(v)for v in R[ki]if v>=0 and int(v)not in occupied]
   if not free:holds.append({'source_id':int(ids[z]),'source_target':i,'reason':'actual own ring capacity unavailable; actor retained'});continue
   new=min(free,key=lambda q:float(np.linalg.norm(V1[q]-V1[h])));_,basis0=basis(V1,R,h);_,basis1=basis(V1,R,new);MM=basis1@basis0.T@M[z];repairH[z]=new;M[z]=MM;v=materials[classid[z]];P=v*w[z]@MM.T+V1[new];body[z]=[P.min(0),P.max(0)];peers.append({'source_id':int(ids[z]),'source_target':i,'old_host':h,'new_host':new,'source_ring':ki,'current_world_sha256':dig(P),'actual_new_rest':MM.tolist()})
 need(len(rows)==15 and len(np.unique(ids))==len(ids)==1628 and np.max(np.abs(np.linalg.det(M)-1))<1e-8,'actual all later original source actors preserved; source material rotations valid')
 a.outdir.mkdir();members={}
 for n,X,t in [('ActualMaterialHost.i32le',repairH,'<i4'),('ActualMaterialRest.f64le',M,'<f8'),('ActualMaterialBounds.f32le',body,'<f4'),('OriginalId.i32le',ids,'<i4')]:
  p=a.outdir/n;np.ascontiguousarray(X,dtype=t).tofile(p);members[n]={'sha256':sha(p),'bytes':p.stat().st_size}
 out={'schema':'anuxeve.ginkgo.actual.0516.material.lineage.transport','actual_prior_scoped_0460_lineage_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0460-Curved-Material-Current-Lineage-15-Source.json'),'actual_original_later_anatomical_source_sha256':sha(D/'Ginkgo-Dec29-Actual-Age-0p516-Anatomical-Crown-Source.json'),'actual_previous_0460_packed_wood_sha256':sha(a0),'actual_later_0516_wood_sha256':sha(a1),'actual_original_later_actor_count':len(ids),'actual_all_corrected_0460_later_source_rows':rows,'actual_other_material_seat_conflict_relocation_rows':peers,'actual_unresolved_seat_capacity_rows':holds,'members':members,'scope':'Actual same 15 prior physical source organs transported to actual .516 original grown material ring frame, exact source age weight and unchanged donor anatomy including actor37 curved petiole, all1628 source actor identities preserved. Current age physical host/peer/wood clearance explicitly held, prior accepted .460 source immutable. Other later candidate seat collisions preserved if no legal free own source sector.'}
 a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(rows),len(peers),len(holds),flush=True)
if __name__=='__main__':main()
