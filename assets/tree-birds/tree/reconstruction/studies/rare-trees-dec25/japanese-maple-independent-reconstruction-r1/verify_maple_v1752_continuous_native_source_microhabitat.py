"""Actual continuous raw native wood affine interpolation interval bounds
on every literal old325, old235 and new V1752 source key breakpoint,
plus exact source face visibility event dates. Real microhabitat burial
before first potential root sweep; all original physical donor meshes.
No native render/actual evaluated stock authority."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from derive_maple_v175_actual_seedling_microhabitat import actual_soil
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def lerp(A,K,a):
 j=min(len(A)-2,max(0,int(np.searchsorted(A,a,'right')-1)));u=np.clip((a-A[j])/(A[j+1]-A[j]),0,1);return K[j].astype('f8')*(1-u)+K[j+1].astype('f8')*u
def sparse(p):
 q=json.loads((p/'source-proof.json').read_bytes());b=(p/'early-basal-crown-sparse-targets.f32').read_bytes();i=(p/'actual_sparse_original_indices.json').read_bytes();assert q['actual_candidate_ready']and H(b)==q['actual_new_sparse_target_sha256']and H(i)==q['actual_sparse_original_source_indices_sha256'];ids=np.asarray(json.loads(i));A=np.array([x['age']for x in q['actual_key_age_rows']]);K=np.frombuffer(b,'<f4').reshape(-1,len(ids),3);return q,ids,A,K
def main(cache,face,agecache,old_sparse,new_sparse,habitat,out):
 assert not out.exists();D=json.loads((cache/'source-geometry-plan.json').read_bytes());F=json.loads((face/'temporal-face-schedule.json').read_bytes());P=json.loads((agecache/'source-proof.json').read_bytes());Kp=agecache/'native-age-key-poses.f32';assert hashlib.file_digest(Kp.open('rb'),'sha256').hexdigest()==P['actual_key_data_sha256'];K=np.memmap(Kp,'<f4','r').reshape(-1,len(D['wood_vertices']),3);A=np.array([x['age']for x in P['actual_native_key_age_rows']]);S0,i0,a0,k0=sparse(old_sparse);S1,i1,a1,k1=sparse(new_sparse)
 roots={x['id']for x in D['axis_records']if x['role']=='root'}|{0};f=[x for x in F if x['owner']in roots and x['start']<4.7 and x['end']>.55];base_ids=np.unique(np.concatenate([x['face']for x in f]));U=K[:,base_ids,:];basis=U[0].astype('f8');schedules=[(i0,a0,k0),(i1,a1,k1)];sdata=[]
 for ids,a,k in schedules:
  common,ia,ib=np.intersect1d(base_ids,ids,return_indices=True);assert len(common);sdata.append((ia,a,k[:,ib,:],basis[ia]))
 def state(t):
  v=lerp(A,U,t)
  for ii,a,k,b in sdata:v[ii]+=lerp(a,k,t)-b
  return v
 # All active raw mesh face events explicit: topology does not change
 # inside any exact interpolation interval. Linear GN/shape-key support
 # coordinates are enclosed by the convex hull of both exact endpoint arrays.
 cuts=sorted(set([.55,4.7]+[float(a)for a in np.r_[A,a0,a1]if .55<a<4.7]+[float(x[k])for x in f for k in ('start','end')if .55<x[k]<4.7]));tri=[];starts=[];ends=[]
 for x in f:
  z=np.searchsorted(base_ids,np.array(x['face']));assert np.array_equal(base_ids[z],x['face'])
  for j in range(1,len(z)-1):tri.append((z[0],z[j],z[j+1]));starts.append(x['start']);ends.append(x['end'])
 tri=np.asarray(tri,'i4');starts=np.asarray(starts);ends=np.asarray(ends)
 r=(habitat/'source-proof.json').read_bytes();q=json.loads(r);b=(habitat/'actual-seedling-microhabitat-source.json').read_bytes();assert q['actual_candidate_ready']and H(b)==q['actual_microhabitat_source_sha256'];rows=json.loads(b);min0=np.asarray([np.min(x['actual_vertices'],axis=0)for x in rows])-.0003;max0=np.asarray([np.max(x['actual_vertices'],axis=0)for x in rows])+.0003;first=np.full(len(rows),4.7);checks=0;min_margin=1.;prev=state(cuts[0])
 for j,(aa,bb)in enumerate(zip(cuts[:-1],cuts[1:])):
  cur=state(bb);mid=(aa+bb)*.5;active=(starts<mid)&(mid<=ends);t=tri[active];v0=prev[t];v1=cur[t];lo=np.minimum(v0.min(1),v1.min(1))-1e-6;hi=np.maximum(v0.max(1),v1.max(1))+1e-6;prev=cur
  # Root sweep near actual seedling neighborhood; other root geometry
  # cannot intersect any donor because its conservative AABB is disjoint.
  reg=(lo[:,0]<=max0[:,0].max())&(hi[:,0]>=min0[:,0].min())&(lo[:,1]<=max0[:,1].max())&(hi[:,1]>=min0[:,1].min())&(lo[:,2]<=max0[:,2].max())&(hi[:,2]>=min0[:,2].min());lo=lo[reg];hi=hi[reg];e=np.flatnonzero(first>aa+1e-10)
  for k in range(0,len(e),48):
   z=e[k:k+48];v=np.all(min0[z,None,:]<=hi[None,:,:],axis=2)&np.all(max0[z,None,:]>=lo[None,:,:],axis=2);checks+=v.size;hit=v.any(1);first[z[hit]]=aa
  if j%50==0:print('actual native affine source root interval',j,len(cuts)-1,flush=True)
 new=[];dropped=[];updated=0
 for q,a in zip(rows,first):
  if a<=1.12:dropped.append(q['id']);continue
  oldend=q['actual_burial_end_age'];end=min(oldend,float(a));start=min(q['actual_burial_start_age'],max(.95,end-.35));assert start<end<=a+1e-12;V=np.asarray(q['actual_vertices']);g=V[:,2]-q['actual_burial_depth_m']-actual_soil(V[:,:2]);assert g.max()<=-.0006+1e-12
  updated+=end<oldend-1e-12;q['actual_burial_start_age']=start;q['actual_burial_end_age']=end;q['actual_first_potential_source_wood_contact_age']=float(a);new.append(q)
 data=J(new);out.mkdir(mode=0o700);(out/'actual-seedling-microhabitat-source.json').write_bytes(data);fact=dict(scope='Continuous actual raw native affine temporal source wood bounds from all literal key breakpoints and source topology events; 1µm potential rounding guard. Exact source physical donor grain geometry unchanged, burial completed before any potential source wood visible swept contact. No native/optics acceptance.',actual_candidate_ready=len(new)>=750,actual_actor_count=len(new),actual_orig_microhabitat_source_sha256=H(b),actual_microhabitat_source_sha256=H(data),actual_microhabitat_source_bytes=len(data),actual_all_literal_native_source_age_interval_count=len(cuts)-1,actual_total_continuous_native_source_swept_bounding_checks=checks,actual_burial_clock_adjusted_actor_count=int(updated),actual_dropped_actor_ids=dropped,actual_new_root_sparse_source_sha256=S1['actual_new_sparse_target_sha256'],actual_all_visible_grain_burial_end_below_true_soil_at_least_m=.0006);(out/'source-proof.json').write_bytes(J(fact));print(fact,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('cache','face','agecache','old_sparse','new_sparse','habitat','out')];q=p.parse_args();main(q.cache,q.face,q.agecache,q.old_sparse,q.new_sparse,q.habitat,q.out)
