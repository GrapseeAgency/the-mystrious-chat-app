"""Actual later Ginkgo source contact repair, same source leaf/donor/clock.
Select free material sites on actual same biological shoot ring and true
outward petiole rest. Existing intersecting physical face witnesses guide
bounded ranking; only whole current peer/wood narrow both diagonals accepts."""
import argparse,hashlib,json,sys,math
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'paired-cambial-branch-emergence-v1'))
from screen_ginkgo_dec29_actual_v7_0460_layered_crown_contacts import sha,need,load,read,narrow
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import rotate_between,unit
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--actor',type=int,choices=(16,30,32,33,37,40,53),required=True);p.add_argument('--prior',action='append',default=[]);a=p.parse_args();need(not a.out.exists(),'fresh bounded actual actor correction');W=a.workspace;target=a.actor
 src=load(D/'Ginkgo-Dec29-Actual-V7-0460-Layered-Native-Source.json','5b4045f05d2d751da4797bd67cb73db66680ea48f8f20f2168b97e2af5b4add2');bank=load(D/'Ginkgo-Dec29-Actual-V7-0460-Native-Fan-Donor-Bank-Source.json','deee991f6057308ffc443c291cf34e973e9e0e0e1a18d74d0a2f2792551635c2')
 rec=load(D/'Ginkgo-Dec29-Actual-V7-0460-Layered-Crown-Contacts-P0-D0.json','7fff9f569b9c122e1ad3c2af077667a72c9fbeef595418ddb410dd65161877e6');rec1=load(D/'Ginkgo-Dec29-Actual-V7-0460-Layered-Crown-Contacts-P0-D1.json','073b132591db0cdbce57158fb4ff2703759bc90fcc7efd482fa1bafa35702d5a');need(rec['wood_held']==rec1['wood_held'] and target in rec['wood_held'],'actual same true wood-held original actor')
 crown=load(D/'Ginkgo-Dec29-Actual-V7-0460-Layered-Material-Crown-Source.json','2180d2a57c0b89d119ab0d1e8524ae56f1c402c8d85377cf52e2f8b7976645e3');old={q['source_id']:q for q in crown['actual_current_source_rows']}
 r=W/'ginkgo-dec29-actual-v7-0460-layered-native-source';b=W/'ginkgo-dec29-actual-v7-0460-native-fan-donor-bank'
 V=read(r,src,'WoodVertices.f32le','<f4').reshape(-1,3);o=read(r,src,'WoodOffsets.i32le','<i4');f=read(r,src,'WoodFaceIndices.i32le','<i4')
 lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);active=np.sum(hi-lo>1e-9,axis=1)>=2
 g=W/'ginkgo-dec28-v3-cache-cold';j=load(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a');m=load(g/'Source-Geometry-Metadata.json',j['members']['Source-Geometry-Metadata.json']['sha256']);DD=read(g,j,'Dense-Vertex-Map.i32le','<i4')
 data={};actors={};donors={}
 for q in bank['actual_donor_rows']:
  k=q['source_donor_key'];v=read(b/k,q,'Vertices.f64le','<f8').reshape(-1,3);oo=read(b/k,q,'Offsets.i32le','<i4');ff=read(b/k,q,'Faces.i32le','<i4');rm=read(b/k,q,'Roles.i32le','<i4');faces=[ff[oo[j]:oo[j+1]]for j in range(len(rm))];donors[k]=(v,faces,rm,{d:triangulate(faces,range(len(rm)),d)for d in (0,1)})
 for q in bank['actual_current_actor_rows']:
  i=q['source_id'];v,faces,rm,tri=donors[q['actual_source_donor_key']];h=q['actual_source_host'];w=q['actual_source_weight'];M=np.asarray(q['actual_source_rest_matrix']);P=v*w@M.T+V[h];need(dig(P)==q['actual_source_world_sha256'],'exact current actor '+str(i));data[i]=[q,h,w,M,v,faces,rm,tri,P]
 # Previously accepted exact distinct correction rows are restored before any
 # new candidate search, preserving previous source and newly moved actors.
 prev=[]
 for s in a.prior:
  pp,hh=s.split('=',1);p0=Path(pp);z=load(p0,hh);need(z['actual_source_bank_sha256']==sha(D/'Ginkgo-Dec29-Actual-V7-0460-Native-Fan-Donor-Bank-Source.json'),'same exact prior bank');prev.append(hh)
  for q in z['actual_accepted_source_rows']:
   i=q['source_id'];v=data[i][4];h=q['actual_new_host'];w=data[i][2];M=np.asarray(q['actual_new_rest']);P=v*w@M.T+V[h];need(dig(P)==q['actual_new_source_world_sha256'],'exact prior corrected world');data[i][1]=h;data[i][3]=M;data[i][8]=P
 # Exact world source bounds from every one of 747 actors; lazy exact
 # triangles only when a candidate overlaps. This is the same conservative
 # 1nm AABB cull, not a changed strict physical predicate.
 bounds={i:(q[8].min(0),q[8].max(0))for i,q in data.items()};allids=list(data);alllo=np.asarray([bounds[i][0]for i in allids]);allhi=np.asarray([bounds[i][1]for i in allids])
 def actor(i,d):
  if (i,d) not in actors:
   _,h,w,M,v,faces,rm,tri,P=data[i];_,F,T=valid(P,*tri[d]);actors[i,d]=(T,F)
  return actors[i,d]
 def check(h,M):
  q,_,w,_,v,faces,rm,tri,P0=data[target];P=v*w@M.T+V[h];results=[]
  for d in (0,1):
   _,F,T=valid(P,*tri[d]);l=T.min((0,1));u=T.max((0,1));I=np.flatnonzero(active&np.all((lo<=u+1e-9)&(hi>=l-1e-9),axis=1));need(len(I)<40000,'unchanged local wood cap');Fmap={int(k):f[o[k]:o[k+1]]for k in I};ss,Fw=triangulate(list(Fmap.values()),list(Fmap),d);_,Fw,Tw=valid(V,ss,Fw);H,e,n=narrow(T,Tw,F,Fw,rm[F],V[h].astype(float),h,Fmap)if len(Tw)else(set(),0,0);peers={};N=0
   for ii in np.flatnonzero(np.all((alllo<=u+1e-9)&(allhi>=l-1e-9),axis=1)):
    i=allids[ii]
    if i==target:continue
    TT,FF=actor(i,d)
    H0,_,n0=narrow(T,TT,F,FF);N+=n0
    if H0:peers[str(i)]=sorted(H0)
   results.append({'diag':d,'actual_wood_held':sorted(H),'actual_intentional_host_contact':e,'actual_wood_pairs':n,'actual_peer_pairs':N,'actual_peer_held':peers})
  return results
 q,h,w,M,v,faces,rm,tri,P0=data[target];branch=q['actual_source_original_branch'];ax=m['axes'][branch];R=DD[m['offset'][branch]:m['offset'][branch]+ax['rings']*ax['sides']].reshape(ax['rings'],ax['sides']);k,idx0=np.argwhere(R==h)[0]
 def center(row):need(np.sum(row>=0)>=3,'actual material ring');return V[row[row>=0]].astype(float).mean(0)
 axis=unit(center(R[min(k+1,len(R)-1)])-center(R[max(k-1,0)]));c=center(R[k]);occupied={row[1]for i,row in data.items()if i!=target}
 wh=next(x['held']for x in rec['actual_wood']if x['source_id']==target)
 # A distinct, informative failed candidate introduced a known peer or
 # wood pair. Ranking now includes those real face witnesses too.
 retry=D/f'Ginkgo-Dec29-Actual-V7-0460-Radial-Material-Contact-{target}-Source.json';retrySHA=None;extraPeer=[]
 if retry.exists():
  retrySHA='445b51059baf231d41116d586c59f5c08774c4c27e5a9bd75659eff9845f1f44' if target==16 else None
  need(retrySHA is not None,'exact only existing prior source repair hold');z0=load(retry,retrySHA);need(z0['actual_held'],'exact prior failed repair')
  for q0 in z0['actual_candidate_attempts']:
   z=q0['actual_results'][0];wh+=z['actual_wood_held'];extraPeer+=list(z['actual_peer_held'].items())
 wh=sorted({tuple(t)for t in wh});pair=np.asarray(wh,np.int32);oldF=np.asarray([f[o[z]:o[z+1]]for z in pair[:,1]],dtype=object);wood_l=np.array([V[np.asarray(z,np.int32)].min(0)for z in oldF]);wood_h=np.array([V[np.asarray(z,np.int32)].max(0)for z in oldF]);fl=np.asarray(faces,np.int32);need(fl.shape[1]==3,'actual contact source canonical explicit leaf triangles')
 peerWitness=[]
 for z in rec['actual_peers']:
  if not z['held']or target not in (z['a'],z['b']):continue
  i=z['b']if z['a']==target else z['a'];P=data[i][8];zx=np.asarray(z['held'],np.int32);fi=zx[:,0]if z['a']==target else zx[:,1];fj=zx[:,1]if z['a']==target else zx[:,0]
  # Original actual peer may have quadrilateral donor. Exact face bound
  # rank uses whole face and is only a conservative shortlist criterion.
  E=[P[data[i][5][l]]for l in fj];peerWitness.append((fi,np.array([x.min(0)for x in E]),np.array([x.max(0)for x in E])))
 for i,z in extraPeer:
  i=int(i);P=data[i][8];zz=np.asarray(z,np.int32);E=[P[data[i][5][l]]for l in zz[:,1]];peerWitness.append((zz[:,0],np.asarray([u.min(0)for u in E]),np.asarray([u.max(0)for u in E])))

 options=[]
 for hh in R[k]:
  hh=int(hh)
  if hh<0 or hh!=h and hh in occupied:continue
  rad=V[hh].astype(float)-c;rad=unit(rad-np.dot(rad,axis)*axis)
  for slope in (0.,-.32,.32,-.65,.65):
   d0=unit(rad+slope*axis);B0=rotate_between(M[:,1],d0)@M
   for ang in (0.,-25.,25.,-55.,55.):
    B=Rotation.from_rotvec(d0*math.radians(ang)).as_matrix()@B0;P=v*w@B.T+V[hh]
    H=P[fl[pair[:,0]]];cl=H.min(1);ch=H.max(1);scoreW=int(np.sum(np.all((cl<=wood_h+1e-9)&(ch>=wood_l-1e-9),axis=1)));scoreP=0
    for fi,l,u in peerWitness:
     H=P[fl[fi]];scoreP+=int(np.sum(np.all((H.min(1)<=u+1e-9)&(H.max(1)>=l-1e-9),axis=1)))
    bl=P.min(0);bu=P.max(0);ov=0.
    overlap=np.prod(np.maximum(0.,np.minimum(bu,allhi)-np.maximum(bl,alllo)),axis=1);overlap[allids.index(target)]=0.;ov=float(overlap.sum())
    # Prefer geometric clearance of already verified intersecting faces,
    # then fewer area-envelope peers, then least actual material motion.
    motion=float(np.linalg.norm(P.mean(0)-P0.mean(0)));options.append(((scoreW,scoreP,ov,motion),hh,B,slope,ang))
 options.sort(key=lambda x:x[0]);need(options,'actual available material rings');attempts=[];accepted=[]
 for score,hh,B,slope,ang in options[:6]:
  C=check(hh,B);attempts.append({'source_host':hh,'actual_slope':slope,'actual_twist':ang,'actual_witness_rank':list(score),'actual_results':C})
  if not any(z['actual_wood_held']or z['actual_peer_held']for z in C):
   P=v*w@B.T+V[hh];accepted.append({'source_id':target,'actual_old_host':h,'actual_new_host':hh,'actual_new_rest':B.tolist(),'actual_donor_source_sha256':dig(v,'<f8'),'actual_unchanged_weight':w,'actual_original_birth':q['actual_source_original_birth'],'actual_original_phase':q['actual_source_original_phase'],'actual_new_source_world_sha256':dig(P),'actual_new_source_world_bounds_m':[P.min(0).tolist(),P.max(0).tolist()],'actual_same_original_ring':int(k),'actual_material_slope':slope,'actual_material_twist':ang});break
 out={'schema':'anuxeve.ginkgo.actual.0460.contact_radial_source_correction','actual_source_bank_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0460-Native-Fan-Donor-Bank-Source.json'),'actual_prior_correction_sha256s':prev,'actual_target_id':target,'actual_prior_failed_source_sha256':retrySHA,'actual_source_branch':branch,'actual_original_current_host':h,'actual_ranked_candidate_count':len(options),'actual_original_known_wood_face_pairs':len(wh),'actual_actual_known_peer_faces':sum(len(x[0])for x in peerWitness),'actual_candidate_attempts':attempts,'actual_accepted_source_rows':accepted,'actual_held':not accepted,'scope':'Actual full later 747 material source prior world replay. Only same actual source ring material seat and rigid outward rest may change; full donor dimensions/clock/original IDs unchanged. Rank actual intersecting face witnesses, then only six full wood+all current peer narrow checks both diagonals. Original unresolved evidence retained, no native/lifecycle acceptance.'}
 a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),target,not out['actual_held'],flush=True)
if __name__=='__main__':main()
