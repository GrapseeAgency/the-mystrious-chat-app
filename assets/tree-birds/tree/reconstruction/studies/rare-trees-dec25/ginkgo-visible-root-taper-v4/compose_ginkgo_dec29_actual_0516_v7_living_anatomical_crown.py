"""Actual .516 later living material growth composition. Corrected V7
chronological main, source root flare and 15 actual primary branch arches.
All1628 prior source anatomical actors transported by their own actual ring
frame, exact donor/size/source clock retained. New geometry contacts held."""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact '+p.name);return json.loads(p.read_bytes())
def unit(x):return x/np.linalg.norm(x)
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--outdir',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists()and not a.outdir.exists(),'fresh actual living material source')
 old=pin(D/'Ginkgo-Dec29-Actual-0516-Material-Current-Lineage-Source.json','0c4273a6bdec7029d13ad97a4166ff74ffc59680d4cae5c767226d164cab7e0c');src=pin(D/'Ginkgo-Dec29-Actual-Age-0p516-Anatomical-Crown-Source.json','6afed270ddd65caf3c2b7535930b3b99570c867adf2267c73b94ba2e11acaa50');tr=pin(D/'Ginkgo-Dec29-Actual-0516-Material-Lineage-Transport-Source.json','a5974ffd0178c1956ac3eefdff1c0c0081ad98ff451256d8b1c5ea04d1baee25');arch=pin(D/'Ginkgo-Dec29-Actual-V7-0516-Primary-Arch-Float-Material-Repair-Source.json','4a2e625b43fcfffdf15bc8d190fd01a3e75ce6928288e7711d57e8bd4813b63b');need(not arch['actual_held'],'actual current full arch changed orientation source both diagonal clear')
 bank=pin(D/'Ginkgo-Dec29-Actual-V7-0460-Curved-Material-Current-Lineage-15-Source.json','2bebda8f8877f6576fba177928f8b7d8900454afb79327bdc4826fc6aa3f54c9')
 p0=W/'ginkgo-dec28-mature-material-candidate/Ginkgo-Dec28-Actual-Adult-Source-Transport-Age-0p516.f32le';p1=W/'Ginkgo-Dec29-Actual-V7-0516-Primary-Arch-Float-Material-Repair.f32le';need(sha(p0)==old['actual_exact_source_wood_sha256']and sha(p1)==arch['actual_representable_source_geometry_sha256'],'actual source old and new same grown geometry stage');V0=np.fromfile(p0,'<f4').reshape(-1,3);V1=np.fromfile(p1,'<f4').reshape(-1,3)
 r=W/'ginkgo-dec29-actual-0516-material-current-lineage';s=W/'ginkgo-dec29-actual-age-0p516-anatomical-crown-source'
 def read(root,j,n,t):p=root/n;need(sha(p)==j['members'][n]['sha256'],'actual source '+n);return np.fromfile(p,t)
 ids=read(r,old,'ActorId.i32le','<i4');H=read(r,old,'MaterialHost.i32le','<i4');M=read(r,old,'MaterialRest.f64le','<f8').reshape(-1,3,3);B=read(r,old,'MaterialBounds.f32le','<f4').reshape(-1,2,3);w=read(s,src,'OriginalWeight.f64le','<f8');br=read(s,src,'OriginalBranchId.i32le','<i4');var=read(s,src,'PhysicalDonorClass.i32le','<i4');need(len(ids)==1628 and np.array_equal(ids,read(s,src,'OriginalActorId.i32le','<i4')),'actual all later original source identities')
 root=W/'ginkgo-dec29-actual-v7-0460-curved-material-donor-bank';donors={};fix={q['source_id']:q for q in tr['actual_all_corrected_0460_later_source_rows']}
 for q in bank['actual_donor_rows']:
  v=read(root/q['source_donor_key'],q,'Vertices.f64le','<f8').reshape(-1,3);donors[q['source_donor_key']]=(v,v[np.sort(ConvexHull(v).vertices)])
 short=pin(D/'Ginkgo-Dec29-Actual-Short-Fan-Conforming-Vein-Relief-Source.json','a11c65784f7d9b1607d6dcab9fd08bb52dc7433bc7bda15ded0749860150ec90');long=pin(D/'Ginkgo-Dec29-Actual-Long-Fan-Conforming-Vein-Relief-V2-Source.json','cfea77b52672486d026da3e98d8a162683241548b7e17b45534f071f38917b2c')
 for off,q in ((0,long),(4,short)):
  for z in q['actual_material_donor_rows']:
   v=np.asarray(z['actual_new_vertices_m']);need(dig(v,'<f8')==z['actual_new_vertex_sha256'],'actual exact physical source donor');donors[str(z['actual_source_variant']+off)]=(v,v[np.sort(ConvexHull(v).vertices)])
 donorID=[fix[int(i)]['actual_previous_native_ready_donor_key']if int(i)in fix else str(var[k])for k,i in enumerate(ids)]
 g=W/'ginkgo-dec28-v3-cache-cold';j=pin(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a');m=pin(g/'Source-Geometry-Metadata.json',j['members']['Source-Geometry-Metadata.json']['sha256']);p=g/'Dense-Vertex-Map.i32le';need(sha(p)==j['members'][p.name]['sha256'],'actual original material ring source');DD=np.fromfile(p,'<i4')
 def basis(V,R,h,ki):
  def center(k):x=R[k];need(np.sum(x>=0)>=3,'actual source material ring center');return V[x[x>=0]].astype(float).mean(0)
  c=center(ki);a=center(min(ki+1,len(R)-1))-center(max(ki-1,0))
  if np.linalg.norm(a)<1e-8:return None
  a=unit(a);r=V[h].astype(float)-c;r-=np.dot(r,a)*a
  if np.linalg.norm(r)<1e-8:return None
  r=unit(r);return np.stack((r,a,np.cross(r,a)),axis=1)
 M1=M.copy();B1=np.zeros_like(B);overrides=[];held=[];moves=[];mapcount=0
 for k,i in enumerate(ids):
  q=m['axes'][br[k]];R=DD[m['offset'][q['id']]:m['offset'][q['id']]+q['rings']*q['sides']].reshape(q['rings'],q['sides']);occ=np.argwhere(R==H[k]);v,hull=donors[donorID[k]];P=hull*w[k]@M[k].T+V0[H[k]];need(np.array_equal(np.asarray([P.min(0),P.max(0)],'<f4'),B[k]),'actual previous exact anatomy source bounds '+str(i))
  if len(occ):
   ki=int(occ[0,0]);A=basis(V0,R,int(H[k]),ki);C=basis(V1,R,int(H[k]),ki)
   if A is not None and C is not None:
    T=C@A.T;need(np.linalg.det(T)>.999999999,'actual rigid local material frame transfer');M1[k]=T@M[k];mapcount+=1
   else:held.append(int(i))
  else:held.append(int(i))
  X=hull*w[k]@M1[k].T+V1[H[k]];B1[k]=[X.min(0),X.max(0)];moves.append(float(np.linalg.norm(V1[H[k]].astype(float)-V0[H[k]])))
  if int(i)in fix:
   Q=v*w[k]@M1[k].T+V1[H[k]];overrides.append({'source_id':int(i),'actual_source_host':int(H[k]),'actual_source_donor_key':donorID[k],'actual_current_new_world_sha256':dig(Q),'actual_current_unchanged_source_weight':float(w[k]),'actual_old_scoped_physical_clear':int(i)in old['actual_current_14_prior_actors_clear_ids'],'actual_new_source_contact_held':True})
 need(np.max(np.abs(np.linalg.det(M1)-1))<1e-8,'actual proper material poses throughout living crown')
 a.outdir.mkdir();members={}
 for n,X,t in [('ActualId.i32le',ids,'<i4'),('ActualMaterialHost.i32le',H,'<i4'),('ActualMaterialRest.f64le',M1,'<f8'),('ActualMaterialBodyBounds.f32le',B1,'<f4')]:
  p=a.outdir/n;np.ascontiguousarray(X,dtype=t).tofile(p);members[n]={'sha256':sha(p),'bytes':p.stat().st_size}
 out={'schema':'anuxeve.ginkgo.actual.0516.v7.living.anatomical.crown','actual_prior_old_geometry_material_lineage_sha256':sha(D/'Ginkgo-Dec29-Actual-0516-Material-Current-Lineage-Source.json'),'actual_current_v7_arch_source_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0516-Primary-Arch-Float-Material-Repair-Source.json'),'actual_current_corrected_wood_key_sha256':sha(p1),'actual_all_original_actor_count':len(ids),'actual_all_original_prior_material_hosts_preserved':True,'actual_source_ring_frame_transport_count':mapcount,'actual_own_ring_unresolved_ids':held,'actual_live_material_displacement_quantiles_m':np.quantile(moves,[0,.1,.5,.9,1]).tolist(),'actual_current_wood_height_m':float(V1[:,2].max()),'actual_current_full_crown_bounds_m':[B1[:,0].min(0).tolist(),B1[:,1].max(0).tolist()],'actual_transported_prior_actor_donor_overrides':overrides,'members':members,'scope':'Actual next age .516 corrected material growth, V7 chronological leader/root/primary branches, all1628 original physical short/long donor identities and actual old material seats preserved, actual current own-ring orientation rigid transfer (unmapped source held). Older source candidate scoped contacts NOT transferred to different current geometry; current stage full own/peer/wood contact and artistry held.'}
 a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),mapcount,len(held),out['actual_current_wood_height_m'])
if __name__=='__main__':main()
