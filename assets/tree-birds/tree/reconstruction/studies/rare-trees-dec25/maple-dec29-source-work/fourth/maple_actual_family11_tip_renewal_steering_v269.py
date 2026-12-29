"""Biological correction of actual fine renewal tip3132 on primary family11:
V267 best exact coherent family displacement still left actual tip against
primary13. Preserve welded root, basal collar, actual ring shape and segment
lengths. Real late shoot curving away from obstacle. Full changed family vs
all other wood, both fan SAT; old retained holds never relabeled."""
import argparse,hashlib,json,sys,math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from maple_actual_family11_collision_steering_v267 import H,raw,bins,hits,tri
def unit(v):return v/np.linalg.norm(v)
def rot(axis,a):
 x,y,z=unit(axis);K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*(K@K)
def main(payload,old,arch,prior,contact,b247,out):
 p=(payload/'maple-coherent-mature-payload-v260-proof.json').read_bytes();assert H(p)=='2a2e8f9acdd39327196e4007f3d924dd267d58e77a87cad8fcc307016052deaa';P=json.loads(p)
 def ar(k,t):b=(payload/k).read_bytes();assert H(b)==P['source_files'][k]['sha256'];return np.frombuffer(b,t)
 b=old.read_bytes();assert H(b)=='a94aff463dd6deccfc6bc7d934d48d59915ba62aa227e189606fbea0ec3e5ca8';V=np.frombuffer(b,'<f8').reshape(-1,3);b=(arch/'maple-v2644-wood.f64').read_bytes();assert H(b)=='d98b9a09d9045cb4f144adad3f48b9f29359a479a800295bd7da1266f23613a1';W=np.frombuffer(b,'<f8').reshape(-1,3);a=(arch/'maple-v2644-architecture-source-parameters.json').read_bytes();assert H(a)=='70632494578fd2b0a499de6d900bff84997c35828575592191ccfd08459819f6';P0=json.loads(a);fam={int(k):v[0]for k,v in P0['actual_original_owner_family_mapping'].items()};owner=ar('wood-owner.i32','<i4');L=ar('wood-loops.i32','<i4');S=ar('wood-polygon-start.i32','<i4');M=ar('wood-polygon-total.i32','<i4');F=[tuple(L[j:j+n].tolist())for j,n in zip(S,M)];mask=np.isin(owner,[k for k,v in fam.items()if v==11]);ids=np.flatnonzero(mask);origin,u,side,length,co0,width=P0['actual_fields']['11'];origin,u,side=map(np.asarray,(origin,u,side));x=(V[ids]-origin)@u;t=np.clip(x/width,0.,1.);h=np.where(x>width,x-width/2,width*(t**3-.5*t**4));h[owner[ids]!=11]=x[owner[ids]!=11]-width/2
 def apply(co):
  spread,drop,sway,lift=co;q=(spread*u+np.array([0.,0.,lift-drop])+sway*side)/(length-width/2);X=W.copy();X[ids]=V[ids]+h[:,None]*q;return X
 assert np.array_equal(apply(co0),W);bb=prior.read_bytes();assert H(bb)=='8166e066d2be79156d2bdafd7462d95893c0b5e579bd0cc5c1f0a1ea51faeb32';Q=json.loads(bb);candidate=Q['actual_attempts'][1];co=candidate['coefficients'];assert candidate['rows'][0]['external_hits']==16 and co==[.08,.23,0.,.05];X=apply(co)
 s=b247.read_bytes();assert H(s)=='fcbc9eb63c38c6043a7feb801c15817f00ec55d4bae58ba65819423e6080f644';r=next(q for q in json.loads(s)['actual_fine_branchlets']if q['id']==3132);ii=np.asarray(r['actual_global_vertex_ids'][4:],'i4');assert np.all(owner[ii]==3132);P1=X[ii].reshape(-1,8,3);C=P1.mean(1);assert len(C)==13;segments=np.diff(C,axis=0);tangent=unit(segments[-1]);host=X[owner==13];near=cKDTree(host);d,k=near.query(C[-1],k=8);away=unit(C[-1]-host[k].mean(0));away=unit(away-tangent*(away@tangent));direction_options=[away,unit(away+np.array([0,0,.35])),unit(away-np.array([0,0,.35]))];famdata=[];localdata=[]
 for fan in (0,1):
  I,fi=tri(F,fan);m=mask[I].any(1);A=I[m];B=I[~m];q=json.loads((contact/f'fan{fan}-exact-contact-checkpoint.json').read_bytes());prior_internal={tuple(sorted(tuple(t)for t in z['literal_vertices']))for z in q['actual_both'] if all(mask[t].any()for t in z['literal_vertices'])};famdata.append((A,B,X[B],bins(X[B]),prior_internal));j=np.isin(I,ii).any(1);A=I[j];B=I[~j];localdata.append((A,B,X[B],bins(X[B])))
 def steer(direction,angle,start):
  axis=unit(np.cross(tangent,direction));new=P1.copy();c=C[start].copy();RR=[np.eye(3)]*len(C)
  for j in range(start+1,len(C)):
   s=(j-start)/(len(C)-1-start);s0=(j-start-.5)/(len(C)-1-start);v=s*s*(3-2*s);v0=s0*s0*(3-2*s0);R=rot(axis,math.radians(angle*v));R0=rot(axis,math.radians(angle*v0));c=c+R0@segments[j-1];new[j]=c+(P1[j]-C[j])@R.T;RR[j]=R
  Z=X.copy();Z[ii]=new.reshape(-1,3);assert np.array_equal(Z[ii[:8*(start+1)]],X[ii[:8*(start+1)]])
  err=float(np.max(np.abs(np.linalg.norm(np.diff(new.mean(1),axis=0),axis=1)-np.linalg.norm(segments,axis=1))));assert err<1e-12
  return Z,RR,err
 out.mkdir(exist_ok=False);attempt=[];result=None
 for angle in (25,40,55,70):
  for di,direction in enumerate(direction_options):
   Z,RR,err=steer(direction,angle,7);a=[]
   for fan,(A,B,T,BB)in enumerate(localdata):
    p=Z[A];r0,n=hits(p,A,T,B,BB);s,m=hits(p,A,p,A,bins(p),True);a.append(dict(fan=fan,external=len(r0),self_=len(s),narrow=n+m))
    if r0 or s:break
   row=dict(actual_angle_deg=angle,actual_away_direction=di,actual_arc_error_m=err,local_contact=a);attempt.append(row);(out/'local-checkpoint.jsonl').open('ab').write(raw(row));print('actual branch3132 late renewal',angle,di,a,flush=True)
   if len(a)!=2 or any(i['external']or i['self_']for i in a):continue
   f=[]
   for fan,(A,B,T,BB,prior_internal)in enumerate(famdata):
    p=Z[A];r0,n=hits(p,A,T,B,BB);s,m=hits(p,A,p,A,bins(p),True);new=[(i,j)for i,j in s if tuple(sorted((tuple(A[i]),tuple(A[j]))))not in prior_internal];U=V[A];v0=np.cross(U[:,1]-U[:,0],U[:,2]-U[:,0]);v1=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);dot=np.sum(v0*v1,1)/(np.linalg.norm(v0,axis=1)*np.linalg.norm(v1,axis=1));f.append(dict(fan=fan,external=len(r0),new_internal=len(new),prior_internal=len(s)-len(new),narrow=n+m,both_min_orientation_dot=float(dot.min()),actual_external_rows=[[A[i].tolist(),B[j].tolist()]for i,j in r0],actual_introduced_internal_rows=[[A[i].tolist(),A[j].tolist()]for i,j in new]))
   row['whole_family_contact']=f;(out/'whole-candidate-checkpoint.jsonl').open('ab').write(raw(row));print('actual whole-family',angle,di,[(z['external'],z['new_internal'])for z in f],flush=True)
   if all(not z['external'] and not z['new_internal'] and z['both_min_orientation_dot']>0 for z in f):result=Z;rotations=[r.tolist()for r in RR];break
  if result is not None:break
 q=dict(scope='Actual late curved source shoot3132 correction, all original root and basal7 rings exact, arc length preserved; actual local and full family11 bilateral contacts. Prior global holds preserved; leaf bodies/native not yet qualified.',actual_prior_V267_proof_sha256=H(bb),actual_best_original_family11_coefficients=co,actual_new_wood_sha256=H(result.astype('<f8').tobytes())if result is not None else None,actual_no_new_wood_contact_candidate=result is not None,actual_steered_living_branchlet=3132,actual_steered_branchlet_original_length_m=r['actual_source_shoot_length_m'],actual_steered_root_ring_count=8,actual_original_all_other_source_preserved=True,actual_retained_old_global_hold=True,actual_attempts=attempt)
 if result is not None:
  (out/'maple-v269-wood.f64').write_bytes(result.astype('<f8').tobytes());q['actual_steered_ring_rotations']=rotations
 (out/'maple-v269-actual-renewal-tip-steering-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k not in ('actual_attempts','actual_steered_ring_rotations')},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('payload','old','arch','prior','contact','b247','out')];a=p.parse_args();main(a.payload,a.old,a.arch,a.prior,a.contact,a.b247,a.out)
