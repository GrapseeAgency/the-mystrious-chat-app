"""Prospective real adult-crown emergence between actual archived early and
mature wood stage samples, preserving exact source actor IDs and mature seats.
Not recovered historic animation, new morphology clocks, no native launch."""
from pathlib import Path
import json,sys
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd,unit,sample
from compose_dec28_jac_fresh_mature_static_canopy_seasonal_v3 import wire,hits_many
PINS={
'silk':('persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json','0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe','structural-realism/persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz','2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a','dec28-system-owner-curve-source-silk-v1/owner-curve-archive-reconstruction-candidate.npz','8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486','dec29-silk-fresh-adult-nonterminal-canopy-recovery-v1/fresh-silk-adult-nonterminal-canopy-recovery.npz','ad700a65fc7444913b0e5d035188068df70ca4a44bd9be68d4bbc6639e122e7d'),
'jac':('cerrado-jacaranda-study/v2-publish-source/cerrado-jacaranda-native-v2-dry-living-crown.author.json','539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3','structural-realism/actual-exact-coordinate-source-reconstruction-study/dec28-system-corrected-ring-source-jac-v1/corrected-coordinate-reconstruction-candidate.npz','1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849','dec28-system-owner-curve-source-jac-v1/owner-curve-archive-reconstruction-candidate.npz','92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b','dec28-jac-fresh-mature-static-canopy-seasonal-v3/fresh-jac-mature-static-canopy-seasonal-source.npz','5a66fdd6077f9d450cd1822ebb696dd606e4640fb386d7162f9f9ef002d96c5c')}
def norm(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
def frame(v,u):
 n,m=v.shape[:2];c=v.mean(1);x=float(u)*(n-1);j=min(n-2,int(x));q=x-j;mid=c[j]*(1-q)+c[j+1]*q;T=unit(c[j+1]-c[j]);e=(v[j,0]-c[j])*(1-q)+(v[j+1,0]-c[j+1])*q;U=unit(e-T*(e@T));V=unit(np.cross(T,U));return mid,np.column_stack((U,V,T)),j

def main(s,out):
 pin=PINS[s];a=need(R/pin[0],pin[1]);p=need(R/pin[2],pin[3]);o=need(D/pin[4],pin[5]);m=need(D/pin[6],pin[7]);A=json.loads(a.read_bytes());X=dict(np.load(p,allow_pickle=False));O=dict(np.load(o,allow_pickle=False));M=dict(np.load(m,allow_pickle=False));ids=M['source_actor_ids'];axes=M['source_actor_axis'];stations=M['source_actor_stations'];first=np.array([A['leaf_anchor_witnesses'][int(i)]['first']for i in ids]);birth=np.array([A['stable_axis_history'][int(i)]['born']for i in axes]);N=len(ids);assert np.all(first<=451)
 W=M['actual_wood_ring_world'];offset=M['actual_wood_ring_offsets'];sh=M['actual_wood_ring_shapes'];L=M['source_actor_world_locations'];B=M['source_actor_world_basis'];r=M['source_actor_parent_radius_and_petiole_base'];
 if s=='silk':W,L,B,r=W[0],L[0],B[0],r[0]
 mature=[W[offset[i]:offset[i+1]].reshape(*sh[i],3).astype('f8')for i in range(len(sh))];groups={};coeff=np.zeros((N,3,3));seat_ray=np.zeros((N,3));radial_late=np.zeros(N)
 for i,(ax,u) in enumerate(zip(axes,stations)):
  groups.setdefault(int(ax),[]).append(i);c,F,j=frame(mature[ax],u);coeff[i]=F.T@B[i];delta=L[i]-c;radial_late[i]=delta@F[:,2];delta-=F[:,2]*(delta@F[:,2]);seat_ray[i]=F.T@unit(delta)
 # Fresh prospective growth before separate mature seasonal timeline.
 # Full opening occurs at first+31, including late actors. Mature scaffold
 # held after old age451 until f482, then unchanged full mature source is
 # available as exact splice. Never compress late immature organs to full.
 dates=np.array([338.,362.,380.,401.,425.,451.,462.,472.,482.]);n=len(dates);alive=np.zeros((n,N),bool);opening=np.zeros((n,N),'f4');loc=np.zeros((n,N,3),'f4');basis=np.zeros((n,N,3,3),'f4');rr=np.zeros((n,N,3),'f4');holds=[];counts=[];old_wood=[]
 def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
 for k,f in enumerate(dates):
  if f>=451:
   wood=mature;loc[k]=L;basis[k]=B;rr[k]=r;alive[k]=first<=f;opening[k]=smooth((f-first)/31);old_wood.append(W.copy())
  else:
   wood=[]
   for i in range(len(sh)):
    q=sample(X[f'axis_{i:04d}_dates'],X[f'axis_{i:04d}_rings'],f)
    if i>=7:
     d=O[f'axis_{i:04d}_dates'];q=q*float(sample(d,O[f'axis_{i:04d}_uniform_scale'],f))+sample(d,O[f'axis_{i:04d}_location'],f)
    wood.append(q.astype('f4').astype('f8'))
   old_wood.append(np.concatenate([v.reshape(-1,3)for v in wood]).astype('f4'))
   for ax,ls in groups.items():
    ls=[i for i in ls if first[i]<=f and birth[i]<=f]
    if not ls:continue
    v=wood[ax];F0=wire(*sh[ax],0);F1=wire(*sh[ax],1);t0=v.reshape(-1,3)[F0];t1=v.reshape(-1,3)[F1];rows=[]
    for i in ls:
     try:c,F,j=frame(v,stations[i]);ray=unit(F@seat_ray[i]);b=F@coeff[i];assert np.isfinite(b).all()and np.max(abs(b.T@b-np.eye(3)))<1e-5
     except (AssertionError,ValueError):holds.append([f,int(ids[i]),'nonfinite old host section']);continue
     # Actual mature longitudinal offset scaled only by measured old host
     # material radius; both directions need true closed finite surface.
     cur=float(np.linalg.norm(v[j]-v[j].mean(0),axis=1).mean());old=float(np.linalg.norm(mature[ax][j]-mature[ax][j].mean(0),axis=1).mean());c+=F[:,2]*radial_late[i]*min(1,cur/old)
     rows.append((i,c,ray,b))
    if not rows:continue
    C=np.array([x[1]for x in rows]);Q=np.array([x[2]for x in rows]);E=[hits_many(t,C,Q)for t in(t0,t1)]+[hits_many(t,C,-Q)for t in(t0,t1)];valid=[]
    for j,(i,c,ray,b) in enumerate(rows):
     e=[q[j]for q in E]
     if not all(len(x)%2 for x in e)or min(e[0][0],e[1][0])<.00035:holds.append([f,int(ids[i]),'actual old host ray/radius']);continue
     R0=min(float(e[0][0]),float(e[1][0]));open0=float(smooth((f-first[i])/31));nom=float(r[i,1]/r[i,2]);pet=min(nom*max(.02,open0),.32*R0);seat=c+ray*(R0-.65*pet);valid.append((i,seat,ray,b,pet,R0,nom,open0))
    if not valid:continue
    C=np.array([x[1]for x in valid]);Q=np.array([x[2]for x in valid]);P=C+Q*(2*np.array([x[4]for x in valid]))[:,None];H=[hits_many(t,C,Q)for t in(t0,t1)];U=[hits_many(t,P,Q)for t in(t0,t1)]
    for j,(i,c,ray,b,pet,R0,nom,op) in enumerate(valid):
     if not all(len(x[j])%2 for x in H)or any(len(x[j])%2 for x in U):holds.append([f,int(ids[i]),'old host finite root probe']);continue
     alive[k,i]=True;opening[k,i]=op;loc[k,i]=c;basis[k,i]=b;rr[k,i]=[R0,pet,pet/nom]
  counts.append(dict(actual_source_age_frame=float(f),source_actor_old_birth_eligible=int(sum(first<=f)),actual_finite_material_seats=int(sum(alive[k])),actual_open_leaf_count=int(sum(alive[k]&(opening[k]>.001))),actual_relative_area_proxy=float(np.sum(opening[k]**2)),actual_fully_open_count=int(sum(opening[k]>=1))))
 # exact late source seam (all unchanged geometry); physical root probes
 # only for earlier selected dates, not continuous leaf/peer contact.
 assert np.array_equal(loc[-1],L)and np.array_equal(basis[-1],B)and np.array_equal(rr[-1],r)and np.array_equal(old_wood[-1],W)and np.all(opening[-1]==1)and np.all(alive[-1]);assert np.all(opening[~alive]==0)
 assert not out.exists();out.mkdir();arc=out/(s+'-whole-adult-transition-material-seats.npz');arr=dict(source_age_frames=dates,source_actor_ids=ids,source_actor_first_original=first,source_actor_parent_birth_original=birth,source_actor_axis=axes,source_actor_station=stations,source_actor_donor_variants=M['source_actor_donor_variants'],visible_finite_material_seat=alive,prospective_development_fraction=opening,actual_source_world_locations=loc,actual_source_world_basis=basis,actual_source_radius_and_adaptive_petiole=rr,actual_wood_ring_world=np.asarray(old_wood),actual_wood_ring_offsets=offset,actual_wood_ring_shapes=sh);np.savez_compressed(arc,**arr);rec=out/(s+'-whole-adult-transition-material-seats-receipt.json');rec.write_text(json.dumps(dict(scope='Fresh prospective actual adult crown emerging across original wood stage samples. Original age first and actor IDs retained, two fan real old support at each earlier sampled age; late end f482 is not original historical age but fresh completion hold on exact old f451 scaffold and source adult leaves. Adult seasonal phase distinct, no late forced full size. Original juvenile source retained separately. Fresh donor opening geometry, complete peer/wood, between-sample seat continuity, native and artist held. Jacaranda provisional J. cuspidifolia pre-affine source only.',source_hashes={str(x.relative_to(R)):sha(x)for x in(a,p,o,m)},actual_source_rows=counts,actual_old_early_material_holds=holds,actual_source_mature_full_seam_exact=True,actual_archive_sha256=sha(arc),actual_archive_bytes=arc.stat().st_size,actual_array_hashes={k:hd(v)for k,v in arr.items()}),indent=2)+'\n');print(s,sha(rec),sha(arc),counts,flush=True)
if __name__=='__main__':main(sys.argv[1],Path(sys.argv[2]))
