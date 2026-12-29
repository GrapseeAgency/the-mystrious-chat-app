"""Actual .516 fifteen prior source lineage bodies, current original later
wood and all1628 true candidate peers checked. No inherited .460 pass."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'paired-cambial-branch-emergence-v1'))
from screen_ginkgo_dec29_actual_v7_0460_layered_crown_contacts import sha,need,load,read,narrow
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid
from scipy.spatial import ConvexHull
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--group',type=int,choices=range(3),required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh actual later age physical source receipt')
 transport=load(D/'Ginkgo-Dec29-Actual-0516-Material-Lineage-Transport-Source.json','a5974ffd0178c1956ac3eefdff1c0c0081ad98ff451256d8b1c5ea04d1baee25');later=load(D/'Ginkgo-Dec29-Actual-Age-0p516-Anatomical-Crown-Source.json','6afed270ddd65caf3c2b7535930b3b99570c867adf2267c73b94ba2e11acaa50');bank=load(D/'Ginkgo-Dec29-Actual-V7-0460-Curved-Material-Current-Lineage-15-Source.json','2bebda8f8877f6576fba177928f8b7d8900454afb79327bdc4826fc6aa3f54c9')
 R=W/'ginkgo-dec29-actual-0516-material-lineage-transport';C=W/'ginkgo-dec29-actual-age-0p516-anatomical-crown-source';ids=read(R,transport,'OriginalId.i32le','<i4');H=read(R,transport,'ActualMaterialHost.i32le','<i4');M=read(R,transport,'ActualMaterialRest.f64le','<f8').reshape(-1,3,3);B=read(R,transport,'ActualMaterialBounds.f32le','<f4').reshape(-1,2,3).astype(float);w=read(C,later,'OriginalWeight.f64le','<f8');classid=read(C,later,'PhysicalDonorClass.i32le','<i4');need(np.array_equal(ids,read(C,later,'OriginalActorId.i32le','<i4'))and len(ids)==1628,'actual all later source actors retained')
 vp=W/'ginkgo-dec28-mature-material-candidate/Ginkgo-Dec28-Actual-Adult-Source-Transport-Age-0p516.f32le';need(sha(vp)==transport['actual_later_0516_wood_sha256'],'actual source geometry');V=np.fromfile(vp,'<f4').reshape(-1,3);g=W/'ginkgo-dec28-v3-cache-cold';j=load(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a');o=read(g,j,'Face-Offsets.i32le','<i4');f=read(g,j,'Face-Indices.i32le','<i4');lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);active=np.sum(hi-lo>1e-9,axis=1)>=2
 short=load(D/'Ginkgo-Dec29-Actual-Short-Fan-Conforming-Vein-Relief-Source.json','a11c65784f7d9b1607d6dcab9fd08bb52dc7433bc7bda15ded0749860150ec90');long=load(D/'Ginkgo-Dec29-Actual-Long-Fan-Conforming-Vein-Relief-V2-Source.json','cfea77b52672486d026da3e98d8a162683241548b7e17b45534f071f38917b2c');donors={}
 def make(v,ff,rm):
  hull=v[np.sort(ConvexHull(v).vertices)];return(v,ff,np.asarray(rm,np.int32),{d:triangulate(ff,range(len(ff)),d)for d in (0,1)},hull)
 for off,q in ((0,long),(4,short)):
  for row in q['actual_material_donor_rows']:
   v=np.asarray(row['actual_new_vertices_m']);need(dig(v,'<f8')==row['actual_new_vertex_sha256'],'actual exact physical source donor');donors[str(row['actual_source_variant']+off)]=make(v,row['actual_new_triangles'],row['actual_new_roles'])
 root=W/'ginkgo-dec29-actual-v7-0460-curved-material-donor-bank';fix={q['source_id']:q for q in transport['actual_all_corrected_0460_later_source_rows']};need(len(fix)==15,'actual target source identities')
 other={q['source_id']:q for q in transport['actual_other_material_seat_conflict_relocation_rows']}
 for q in bank['actual_donor_rows']:
  k=q['source_donor_key'];v=read(root/k,q,'Vertices.f64le','<f8').reshape(-1,3);oo=read(root/k,q,'Offsets.i32le','<i4');ff=read(root/k,q,'Faces.i32le','<i4');rm=read(root/k,q,'Roles.i32le','<i4')
  if k in {q['actual_previous_native_ready_donor_key']for q in fix.values()}:donors[k]=make(v,[ff[oo[i]:oo[i+1]]for i in range(len(rm))],rm)
 donorID=[fix[int(i)]['actual_previous_native_ready_donor_key']if int(i)in fix else str(classid[k])for k,i in enumerate(ids)];idx={int(i):k for k,i in enumerate(ids)};Xlo=[];Xhi=[]
 for k,i in enumerate(ids):
  v,ff,rm,tri,hull=donors[donorID[k]];P=hull*w[k]@M[k].T+V[H[k]];b0=np.asarray([P.min(0),P.max(0)],'<f4');need(np.array_equal(b0,B[k].astype('<f4')),'actual all later actor world source exact bounds '+str(i));Xlo.append(P.min(0));Xhi.append(P.max(0))
  if int(i)in fix or int(i)in other:
   Q=v*w[k]@M[k].T+V[H[k]];need(dig(Q)==(fix[int(i)]['actual_new_world_sha256'] if int(i)in fix else other[int(i)]['current_world_sha256']),'actual exact transported/reseated actor world')
 loA=np.asarray(Xlo);hiA=np.asarray(Xhi);targets=sorted(fix)[a.group*5:(a.group+1)*5];actors={};checks=[]
 def actor(k,d):
  if (k,d) not in actors:
   v,ff,rm,tri,hull=donors[donorID[k]];P=v*w[k]@M[k].T+V[H[k]];_,F,T=valid(P,*tri[d]);actors[k,d]=(T,F,rm[F])
  return actors[k,d]
 for i in targets:
  k=idx[i]
  for d in (0,1):
   T,F,role=actor(k,d);l=loA[k];u=hiA[k];cand=np.flatnonzero(active&np.all((lo<=u+1e-9)&(hi>=l-1e-9),axis=1));need(len(cand)<40000,'actual prior local wood cap')
   fmap={int(z):f[o[z]:o[z+1]]for z in cand};_,Fw,Tw=valid(V,*triangulate(list(fmap.values()),list(fmap),d));hold,e,n=narrow(T,Tw,F,Fw,role,V[H[k]].astype(float),int(H[k]),fmap)if len(Tw)else(set(),0,0)
   peer={};N=0
   for ii in np.flatnonzero(np.all((loA<=u+1e-9)&(hiA>=l-1e-9),axis=1)):
    if ii==k:continue
    U,F0,_=actor(ii,d);hh,_,nn=narrow(T,U,F,F0);N+=nn
    if hh:peer[str(ids[ii])]=sorted(hh)
   checks.append({'source_id':i,'diag':d,'actual_wood_held':sorted(hold),'actual_true_host_contacts':e,'actual_wood_pairs':n,'actual_peer_pairs':N,'actual_peer_held':peer})
 out={'schema':'anuxeve.ginkgo.actual.0516.material.lineage.contacts.group','actual_material_transport_sha256':sha(D/'Ginkgo-Dec29-Actual-0516-Material-Lineage-Transport-Source.json'),'actual_target_ids':targets,'actual_all_current_later_source_actors':len(ids),'actual_physical_contact_rows':checks,'actual_held_ids':sorted({q['source_id']for q in checks if q['actual_wood_held']or q['actual_peer_held']}),'scope':'Exact actual current .516 candidate material source all1628 actor bodies, exact later wood, true-host local exemption only and strict all current peer contacts both diagonals. No .460 prior proof inherited, no native/artistic acceptance.'}
 a.out.open('x').write(json.dumps(out,indent=2,sort_keys=True)+'\n');print(sha(a.out),targets,out['actual_held_ids'],flush=True)
if __name__=='__main__':main()
