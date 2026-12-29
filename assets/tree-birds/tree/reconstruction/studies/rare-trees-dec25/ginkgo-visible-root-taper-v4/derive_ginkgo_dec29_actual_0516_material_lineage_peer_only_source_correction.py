"""Actual .516 fifteen prior source lineage bodies, current original later
wood and all1628 true candidate peers checked. No inherited .460 pass."""
import argparse,hashlib,json,sys,math
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'paired-cambial-branch-emergence-v1'))
from screen_ginkgo_dec29_actual_v7_0460_layered_crown_contacts import sha,need,load,read,narrow
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import rotate_between,unit
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--actor',type=int,choices=(16,29,30,32,33,37,43),required=True);p.add_argument('--prior',action='append',default=[]);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh actual later age physical source correction')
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
 prev=[];priorWorld={}
 for s0 in a.prior:
  pp,hh=s0.split('=',1);z=load(Path(pp),hh);need(z['actual_material_transport_sha256']==sha(D/'Ginkgo-Dec29-Actual-0516-Material-Lineage-Transport-Source.json'),'exact prior later current source receipt');prev.append(hh)
  for q in z['actual_accepted_source_rows']:
   i=q['source_id'];k=idx[i];need(H[k]==q['actual_prior_0516_host']and w[k]==q['actual_unchanged_current_weight'],'actual same original material actor and source scale');v=donors[donorID[k]][0];need(dig(v,'<f8')==q['actual_donor_source_sha256'],'actual original donor material exact');H[k]=q['actual_new_0516_host'];M[k]=np.asarray(q['actual_new_0516_rest']);Q=v*w[k]@M[k].T+V[H[k]];need(dig(Q)==q['actual_new_world_sha256'],'actual earlier current corrected source world exact');B[k]=np.asarray([Q.min(0),Q.max(0)],'<f4');priorWorld[i]=q['actual_new_world_sha256']

 for k,i in enumerate(ids):
  v,ff,rm,tri,hull=donors[donorID[k]];P=hull*w[k]@M[k].T+V[H[k]];b0=np.asarray([P.min(0),P.max(0)],'<f4');need(np.array_equal(b0,B[k].astype('<f4')),'actual all later actor world source exact bounds '+str(i));Xlo.append(P.min(0));Xhi.append(P.max(0))
  if int(i)in fix or int(i)in other or int(i)in priorWorld:
   Q=v*w[k]@M[k].T+V[H[k]];need(dig(Q)==(priorWorld[int(i)]if int(i)in priorWorld else fix[int(i)]['actual_new_world_sha256'] if int(i)in fix else other[int(i)]['current_world_sha256']),'actual exact transported/reseated actor world')
 loA=np.asarray(Xlo);hiA=np.asarray(Xhi);target=a.actor;k=idx[target];actors={};attempts=[];accepted=[]
 def actor(k,d):
  if (k,d) not in actors:
   v,ff,rm,tri,hull=donors[donorID[k]];P=v*w[k]@M[k].T+V[H[k]];_,F,T=valid(P,*tri[d]);actors[k,d]=(T,F,rm[F])
  return actors[k,d]
 I=0 if target==16 else(1 if target in (29,30,32,33)else 2);hh=['7554bc5729d466de6e291d6f5902b06010cbd802610c013198ff514ce91e394b','e6d5c7db46912ff26afe0bf87c615c26ca44e339b8a9fcc217527489241cdf92','9682cf3ac91b5ce6d6c6ac42b1d8a0566f5b0939b32a314afbc8aca519f0dd6a'][I];oldrec=load(D/f'Ginkgo-Dec29-Actual-0516-Material-Lineage-Contacts-G{I}.json',hh);held0=next(q for q in oldrec['actual_physical_contact_rows']if q['source_id']==target and q['diag']==0);need(not held0['actual_wood_held']and held0['actual_peer_held'],'actual later stage peer-only source contact')
 source=fix[target];m=load(g/'Source-Geometry-Metadata.json',j['members']['Source-Geometry-Metadata.json']['sha256']);DD=read(g,j,'Dense-Vertex-Map.i32le','<i4');q=m['axes'][source['actual_source_branch']];R=DD[m['offset'][q['id']]:m['offset'][q['id']]+q['rings']*q['sides']].reshape(q['rings'],q['sides']);h0=int(H[k]);ki=int(np.argwhere(R==h0)[0,0]);need(ki==source['actual_source_ring'],'same actual true grew material ring')
 def center(kk):r=R[kk];need(np.sum(r>=0)>=3,'actual current live material ring');return V[r[r>=0]].astype(float).mean(0)
 axis=unit(center(min(ki+1,len(R)-1))-center(max(0,ki-1)));c=center(ki);v,ff,rm,tri,hull=donors[donorID[k]];ff0=np.asarray(ff,np.int32);need(ff0.shape[1]==3,'canonical physical donor source')
 peerWitness=[]
 for i,rr in held0['actual_peer_held'].items():
  ii=idx[int(i)];vp,Fp,*_=donors[donorID[ii]];P=vp*w[ii]@M[ii].T+V[H[ii]];pair=np.asarray(rr,np.int32);U=[P[np.asarray(Fp[z],np.int32)]for z in pair[:,1]];peerWitness.append((pair[:,0],np.array([Q.min(0)for Q in U]),np.array([Q.max(0)for Q in U])))
 oldM=M[k];original=V[h0];occupied=set(H[np.arange(len(H))!=k])
 options=[]
 for h in R[ki]:
  h=int(h)
  if h<0 or h!=h0 and h in occupied:continue
  radial=V[h].astype(float)-c;radial=unit(radial-np.dot(radial,axis)*axis)
  for slope in (0.,-.32,.32,-.65,.65):
   direction=unit(radial+slope*axis);A=rotate_between(oldM[:,1],direction)@oldM
   for ang in (0.,-25.,25.,-55.,55.):
    C=Rotation.from_rotvec(direction*math.radians(ang)).as_matrix()@A;P=v*w[k]@C.T+V[h];scoreP=0
    for fi,l,u in peerWitness:
     Q=P[ff0[fi]];scoreP+=int(np.sum(np.all((Q.min(1)<=u+1e-9)&(Q.max(1)>=l-1e-9),axis=1)))
    ll=P.min(0);uu=P.max(0);over=np.prod(np.maximum(0.,np.minimum(uu,hiA)-np.maximum(ll,loA)),axis=1);over[k]=0.;options.append(((scoreP,float(over.sum()),0 if h==h0 else 1,float(np.linalg.norm(P.mean(0)-(v*w[k]@oldM.T+original).mean(0)))),h,C,slope,ang))
 options.sort(key=lambda q:q[0]);need(options,'actual candidate existing own ring source material poses')
 def check(h,C):
  P=v*w[k]@C.T+V[h];out=[]
  for d in (0,1):
   _,F,T=valid(P,*tri[d]);l=T.min((0,1));u=T.max((0,1));cand=np.flatnonzero(active&np.all((lo<=u+1e-9)&(hi>=l-1e-9),axis=1));need(len(cand)<40000,'actual unchanged local source cap');fmap={int(z):f[o[z]:o[z+1]]for z in cand};_,Fw,Tw=valid(V,*triangulate(list(fmap.values()),list(fmap),d));H0,e,n=narrow(T,Tw,F,Fw,rm[F],V[h].astype(float),h,fmap)if len(Tw)else(set(),0,0);peer={};N=0
   for ii in np.flatnonzero(np.all((loA<=u+1e-9)&(hiA>=l-1e-9),axis=1)):
    if ii==k:continue
    U,F0,_=actor(ii,d);hh,_,nn=narrow(T,U,F,F0);N+=nn
    if hh:peer[str(ids[ii])]=sorted(hh)
   out.append({'diag':d,'actual_wood_held':sorted(H0),'actual_true_host_contacts':e,'actual_wood_pairs':n,'actual_peer_pairs':N,'actual_peer_held':peer})
  return out
 for score,h,C,slope,ang in options[:4]:
  checks=check(h,C);attempts.append({'actual_candidate_host':h,'actual_slope':slope,'actual_twist':ang,'actual_rank':list(score),'actual_current_checks':checks})
  if not any(q['actual_wood_held']or q['actual_peer_held']for q in checks):
   P=v*w[k]@C.T+V[h];accepted.append({'source_id':target,'actual_prior_0516_host':h0,'actual_new_0516_host':h,'actual_new_0516_rest':C.tolist(),'actual_true_source_ring':ki,'actual_unchanged_current_weight':float(w[k]),'actual_donor_source_sha256':dig(v,'<f8'),'actual_new_world_sha256':dig(P),'actual_new_world_bounds_m':[P.min(0).tolist(),P.max(0).tolist()]});break
 out={'schema':'anuxeve.ginkgo.actual.0516.material.lineage.peer_only_contact_correction','actual_material_transport_sha256':sha(D/'Ginkgo-Dec29-Actual-0516-Material-Lineage-Transport-Source.json'),'actual_target_id':target,'actual_all_current_later_source_actors':len(ids),'actual_prior_strict_peer_pair_count':sum(len(x[0])for x in peerWitness),'actual_prior_correction_sha256s':prev,'actual_ranked_candidates':len(options),'actual_attempt_rows':attempts,'actual_accepted_source_rows':accepted,'actual_held':not accepted,'scope':'Actual later .516 source actor actual material ring and rigid own-root pose corrected without new growth, donor distortion or timing change. Both strict diagonals all1628 current peers and local original .516 wood. Prior .460 source unchanged; no full age-stage or optical acceptance.'}
 a.out.open('x').write(json.dumps(out,indent=2,sort_keys=True)+'\n');print(sha(a.out),target,not out['actual_held'],flush=True)
if __name__=='__main__':main()
