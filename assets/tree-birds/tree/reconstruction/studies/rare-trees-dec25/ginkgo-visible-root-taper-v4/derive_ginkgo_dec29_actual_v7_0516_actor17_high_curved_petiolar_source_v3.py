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
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--actor',type=int,choices=(17,),required=True);p.add_argument('--prior',action='append',default=[]);a=p.parse_args();need(not a.out.exists(),'fresh bounded actual actor correction');W=a.workspace;target=a.actor
 src=load(D/'Ginkgo-Dec29-Actual-V7-0516-Living-Native-Source.json','feed3e5c5bd545c805d5d13fc93086f709f14018057ee443ea7b0188d5087a78');bank=load(D/'Ginkgo-Dec29-Actual-V7-0516-Living-Native-Donor-Bank-Source.json','e97aafde61f701de0242c66e63318070bdb867ec3fbe0a871ff895417d2fc79e')
 rec=load(D/'Ginkgo-Dec29-Actual-V7-0516-Living-Current-Source-Contacts-G0-D0.json','b65b4b2c0a2141824f6314513ba78bebfe2f920e5606a716e56cef6af6b9f84b');rec1=load(D/'Ginkgo-Dec29-Actual-V7-0516-Living-Current-Source-Contacts-G0-D1.json','7e5739e515d0191c431dbdf383b7e188ab0715ddfeea9d00de47a89f69e29b7c');need(rec['wood_held']==rec1['wood_held'] and target in rec['wood_held'],'actual same true wood-held original actor')

 r=W/'ginkgo-dec29-actual-v7-0516-living-native-source';b=W/'ginkgo-dec29-actual-v7-0460-native-fan-donor-bank'
 V=read(r,src,'WoodVertices.f32le','<f4').reshape(-1,3);o=read(r,src,'WoodOffsets.i32le','<i4');f=read(r,src,'WoodFaceIndices.i32le','<i4')
 lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);active=np.sum(hi-lo>1e-9,axis=1)>=2
 g=W/'ginkgo-dec28-v3-cache-cold';j=load(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a');m=load(g/'Source-Geometry-Metadata.json',j['members']['Source-Geometry-Metadata.json']['sha256']);DD=read(g,j,'Dense-Vertex-Map.i32le','<i4')
 data={};actors={};donors={}
 for q in bank['actual_donor_rows']:
  k=q['source_donor_key'];b0=W/q['source_payload_root'];v=read(b0/k,q,'Vertices.f64le','<f8').reshape(-1,3);oo=read(b0/k,q,'Offsets.i32le','<i4');ff=read(b0/k,q,'Faces.i32le','<i4');rm=read(b0/k,q,'Roles.i32le','<i4');faces=[ff[oo[j]:oo[j+1]]for j in range(len(rm))];donors[k]=(v,faces,rm,{d:triangulate(faces,range(len(rm)),d)for d in (0,1)})
 for q in bank['actual_current_actor_rows']:
  i=q['source_id'];v,faces,rm,tri=donors[q['actual_source_donor_key']];h=q['actual_source_host'];w=q['actual_source_weight'];M=np.asarray(q['actual_source_rest_matrix']);P=v*w@M.T+V[h];need(dig(P)==q['actual_source_world_sha256'],'exact current actor '+str(i));data[i]=[q,h,w,M,v,faces,rm,tri,P]
 # Previously accepted exact distinct correction rows are restored before any
 # new candidate search, preserving previous source and newly moved actors.
 prev=[]
 for s in a.prior:
  pp,hh=s.split('=',1);p0=Path(pp);z=load(p0,hh);need(z['actual_source_bank_sha256']==sha(D/'Ginkgo-Dec29-Actual-V7-0516-Living-Native-Donor-Bank-Source.json'),'same exact prior bank');prev.append(hh)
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
 def check(h,M,v1):
  q,_,w,_,v,faces,rm,tri,P0=data[target];P=v1*w@M.T+V[h];results=[]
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
 # New V7 growth stage current wood/blade contact is independently
 # held; old .516 small bends did not clear. Use distinct 45/60degree
 # physical same-root bends; don't reuse stale prior wood face indices.
 retrySHA='ff831ac920919463bc73022cfaad52512c7d38dc2a1b7a4a7d869c5c34247d35';z0=load(D/'Ginkgo-Dec29-Actual-V7-0516-Actor17-High-Curved-Petiolar-V2-Source.json',retrySHA);need(z0['actual_held'],'actual current high bend source hold');extraPeer=[];excluded=set()
 for zz in z0['actual_candidate_attempts']:
  r=zz['actual_results'][0];wh+=r['actual_wood_held'];extraPeer+=list(r['actual_peer_held'].items());excluded.add((zz['source_host'],zz['actual_slope'],zz['actual_twist'],zz['actual_curve_file']))
 need(any(q[1]==18637 for q in wh),'actual new source own branch ring8-9 blade contact witness included')
 curves=load(D/'Ginkgo-Dec29-Actual-Short-Fan-V2-High-Petiolar-Curve-Donors-Source.json','4b94e6f97baf2ffda56f2f37406a21d6dae581a1149181b83bba1e304341b63c');need(not curves['actual_held_rows'],'actual independently physically qualified higher-angle donor bank')
 Cbank=[]
 for cq in curves['actual_donor_rows']:
  if cq['actual_original_source_vertex_sha256']!=dig(v,'<f8'):continue
  cp=W/'ginkgo-dec29-actual-short-fan-v2-high-petiolar-curve-donors'/cq['actual_curved_source_file'];need(sha(cp)==cq['actual_curved_vertex_sha256'],'actual current physically bent donor');v1=np.fromfile(cp,'<f8').reshape(-1,3);need(len(v1)==len(v),'actual same source topology');Cbank.append((cq,v1))
 need(len(Cbank)==8,'actual eight higher-angle source alternatives')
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
  # New physical petiole bends keep exact original root ring, true
  # material radius and section length, blade/veins rigid. Test small
  # radial rest corrections and newly curved terminal displacement.
  for slope in (0.,-.35,.35,-.65,.65):
   d0=unit(rad+slope*axis);B0=rotate_between(M[:,1],d0)@M
   for ang in (0.,-25.,25.,-55.,55.):
    B=Rotation.from_rotvec(d0*math.radians(ang)).as_matrix()@B0
    for cq,v1 in Cbank:
     if (hh,slope,ang,cq['actual_curved_source_file'])in excluded:continue
     P=v1*w@B.T+V[hh];H=P[fl[pair[:,0]]];cl=H.min(1);ch=H.max(1);scoreW=int(np.sum(np.all((cl<=wood_h+1e-9)&(ch>=wood_l-1e-9),axis=1)));scoreP=0
     for fi,l,u in peerWitness:
      H=P[fl[fi]];scoreP+=int(np.sum(np.all((H.min(1)<=u+1e-9)&(H.max(1)>=l-1e-9),axis=1)))
     bl=P.min(0);bu=P.max(0);overlap=np.prod(np.maximum(0.,np.minimum(bu,allhi)-np.maximum(bl,alllo)),axis=1);overlap[allids.index(target)]=0.;ov=float(overlap.sum())
     motion=float(np.linalg.norm(P.mean(0)-P0.mean(0)));options.append(((scoreW,scoreP,ov,motion),hh,B,slope,ang,cq,v1))
 options.sort(key=lambda x:x[0]);need(options,'actual available curved material source candidates');attempts=[];accepted=[]
 for score,hh,B,slope,ang,cq,v1 in options[:4]:
  C=check(hh,B,v1);attempts.append({'source_host':hh,'actual_slope':slope,'actual_twist':ang,'actual_curve_file':cq['actual_curved_source_file'],'actual_curve_donor_sha256':cq['actual_curved_vertex_sha256'],'actual_witness_rank':list(score),'actual_results':C})
  if not any(z['actual_wood_held']or z['actual_peer_held']for z in C):
   P=v1*w@B.T+V[hh];accepted.append({'source_id':target,'actual_old_host':h,'actual_new_host':hh,'actual_new_rest':B.tolist(),'actual_donor_source_sha256':dig(v,'<f8'),'actual_new_curved_donor_sha256':dig(v1,'<f8'),'actual_new_curved_donor_file':cq['actual_curved_source_file'],'actual_curve_axis':cq['actual_axis'],'actual_curve_tip_bend_degrees':cq['actual_tip_bend_degrees'],'actual_unchanged_weight':w,'actual_original_birth':q['actual_source_original_birth'],'actual_original_phase':q['actual_source_original_phase'],'actual_new_source_world_sha256':dig(P),'actual_new_source_world_bounds_m':[P.min(0).tolist(),P.max(0).tolist()],'actual_same_original_ring':int(k),'actual_material_slope':slope,'actual_material_twist':ang});break
 out={'schema':'anuxeve.ginkgo.actual.0516.v7.high_curved_petiolar_source_correction','actual_source_bank_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0516-Living-Native-Donor-Bank-Source.json'),'actual_prior_correction_sha256s':prev,'actual_target_id':target,'actual_prior_failed_source_sha256':retrySHA,'actual_source_branch':branch,'actual_original_current_host':h,'actual_ranked_candidate_count':len(options),'actual_original_known_wood_face_pairs':len(wh),'actual_actual_known_peer_faces':sum(len(x[0])for x in peerWitness),'actual_candidate_attempts':attempts,'actual_accepted_source_rows':accepted,'actual_held':not accepted,'scope':'Exact actual full current V7 later 1628 original source actors. New distinct actual current refined contact witness ranking of physical curved petiole donor root ring, section length/radius and rigid blade/veins preserve actual dimensions and original clocks. Distinct candidate search includes all prior actual new current contacts and excludes previously evaluated poses, notably actual own branch ring8-9 clash. Four full current peers/wood strict checks both diagonals, prior original holds preserved; no native or artistic acceptance.'}
 a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),target,not out['actual_held'],flush=True)
if __name__=='__main__':main()
