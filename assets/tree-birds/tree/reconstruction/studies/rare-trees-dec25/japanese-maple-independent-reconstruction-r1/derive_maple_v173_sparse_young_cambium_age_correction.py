"""Actual V173 early-root additive sparse shape source on original V141
325 immutable source keys. Only vertices physically produced during affected
early ages eligible. Biological correction zero at2.6y; exact old interpolant compensated until its next literal key, adult old source preserved.
Source interpolation all sampled intended early movie poses, no native claim."""
import argparse,hashlib,json,concurrent.futures,multiprocessing
from pathlib import Path
import numpy as np
from maple_source_age_pose_and_organ_clock_v14 import pose as old
from maple_source_age_pose_and_organ_clock_v172 import pose as new,inverse_smooth
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def init(D):
    global _D;_D=D
def one(a):
    N,_,_=new(_D,a);return N.astype('f4')
def main(cache,schedule,agecache,screen,continuity,out):
    assert not out.exists();r=(cache/'source-geometry-plan.json').read_bytes();D=json.loads(r);P=json.loads((agecache/'source-proof.json').read_bytes());raw=(agecache/'native-age-key-poses.f32').read_bytes();assert H(r)==P['actual_source_geometry_sha256'] and H(raw)==P['actual_key_data_sha256'] and P['actual_candidate_ready']
    s=json.loads(screen.read_bytes());c=json.loads(continuity.read_bytes());assert s['actual_candidate_ready'] and c['actual_candidate_ready'];faces=json.loads((schedule/'temporal-face-schedule.json').read_bytes());assert H((schedule/'temporal-face-schedule.json').read_bytes())==P['actual_source_temporal_face_schedule_sha256'];n=len(D['wood_vertices']);K=np.frombuffer(raw,'<f4').reshape(-1,n,3);A=np.array([x['age']for x in P['actual_native_key_age_rows']]);B=K[0];vb=np.full(n,np.inf)
    for f in faces:
        for j in f['face']:vb[j]=min(vb[j],f['start'])
    end=float(A[np.searchsorted(A,4.7)]);assert end==4.7;eligible=np.flatnonzero(vb<end);assert len(eligible)<10000
    movie=[x for x in P['actual_every_integer_movie_frame_age']if x<=end];strict={x['age']for x in s['actual_source_rows']}|{end,.55}
    strict|={x['actual_first_ring_reach_age']+d for x in c['actual_affected_source_collar_rows']for d in(-1e-6,0,1e-6)}
    strict|={x['birth']+d for x in D['axis_records'] if x['birth']<=end for d in(-1e-6,0,1e-6)}
    strict|={float(x['birth']+x['extension']*inverse_smooth(np.asarray(x['source_station_fraction'][1])))+d for x in D['axis_records']if x['birth']<end for d in(-1e-6,0,1e-6)}
    strict|={x['end']+d for x in faces if x.get('kind')=='temporary_actual_produced_growth_cap' and x.get('owner')==0 and x['end']<end for d in(-1e-6,0,1e-6)}
    ages=sorted(set(movie)|{x for x in A if x<=end}|{x for x in strict if .55<=x<=end});assert ages[0]==.55 and ages[-1]==end
    basis=B.astype('f8');old_native=[];expected=[];deltas=[];vis=[]
    with concurrent.futures.ProcessPoolExecutor(max_workers=2,mp_context=multiprocessing.get_context('fork'),initializer=init,initargs=(D,))as pool:
        for i,N in enumerate(pool.map(one,ages,chunksize=2)):
            age=ages[i];j=min(len(A)-2,max(0,int(np.searchsorted(A,age,'right')-1)));u=(age-A[j])/(A[j+1]-A[j]);prior=K[j].astype('f8')*(1-u)+K[j+1].astype('f8')*u
            # Actual V141 interpolation at newly sampled root onset was 16.395mm
            # from actual visible source. Correct the exact baseline, not
            # merely V173-V14 raw source difference. Literal V141 keys retained.
            d=N[eligible].astype('f8')-prior[eligible]
            if age==end:d[:]=0.
            target=(basis[eligible]+d).astype('<f4');delta=target.astype('f8')-basis[eligible];old_native.append(prior[eligible]);expected.append(N[eligible].astype('f8'));deltas.append(delta);vis.append(np.flatnonzero(vb[eligible]<age))
            if i%25==0:print('actual early source pose',i,'of',len(ages),flush=True)
    old_native=np.asarray(old_native);expected=np.asarray(expected);deltas=np.asarray(deltas);assert np.max(np.abs(deltas[-1]))==0
    mandatory={i for i,a in enumerate(ages)if a in strict or i in(0,len(ages)-1)};keys=set(mandatory)
    def error(i,j,k):
        if i==j:delta=deltas[i]
        else:
            u=(ages[k]-ages[i])/(ages[j]-ages[i]);delta=deltas[i]*(1-u)+deltas[j]*u
        active=vis[k]
        if not len(active):return 0.
        return float(np.max(np.linalg.norm(old_native[k,active]+delta[active]-expected[k,active],axis=1)))
    fixed=sorted(keys);todo=list(zip(fixed[:-1],fixed[1:]));limit=.00056
    for i in range(len(ages)):assert error(i,i,i)<=limit+1e-6,(ages[i],error(i,i,i))
    while todo:
        a,b=todo.pop()
        if b-a<2:continue
        v,k=max((error(a,b,j),j)for j in range(a+1,b))
        if v>limit:keys.add(k);todo.extend(((a,k),(k,b)))
    chosen=sorted(keys);rows=[];ma=0.
    for i,j in zip(chosen[:-1],chosen[1:]):
        for k in range(i,j):
            e=error(i,j,k);rows.append(dict(age=ages[k],actual_visible_source_total_combined_error_m=e));ma=max(ma,e)
    assert ma<=limit+1e-6
    # Sparse absolute key values on affected known old Basis. Unchanged
    # original other source vertices retained byte-for-byte in native key.
    targets=(basis[eligible][None,:,:]+deltas[chosen]).astype('<f4');blob=targets.tobytes();idx=J(eligible.tolist());out.mkdir(mode=0o700);(out/'actual_sparse_original_indices.json').write_bytes(idx);(out/'early-basal-crown-sparse-targets.f32').write_bytes(blob)
    q=dict(scope='Actual V173 early basal root source correction + exact V141 old native candidate age-key source interpolation. Only physically produced source vertices before4.7y eligible; biological correction ends on exact original literal V141 key4.7. No native/art claim.',actual_parent_original_geometry_sha256=H(r),actual_parent_v141_age_key_data_sha256=H(raw),actual_parent_v16_early_age_proof_sha256=H(screen.read_bytes()),actual_parent_v16_collar_continuity_sha256=H(continuity.read_bytes()),actual_all_source_age_targets=len(ages),actual_sparse_eligible_vertex_count=len(eligible),actual_sparse_original_source_indices_sha256=H(idx),actual_new_sparse_key_count=len(chosen),actual_key_age_rows=[dict(age=ages[i],actual_sparse_key_sha256=H(targets[j].tobytes()))for j,i in enumerate(chosen)],actual_new_sparse_target_sha256=H(blob),actual_new_sparse_target_bytes=len(blob),actual_worst_combined_sampled_geometry_error_m=ma,actual_source_combined_error_rows=rows,actual_biological_source_correction_exact_zero_after_4p7=True,actual_sparse_interpolant_correction_exact_zero_from_age=end,actual_root_onset_original_v141_interpolation_compensated=True,actual_candidate_ready=True);(out/'source-proof.json').write_bytes(J(q));print(json.dumps({k:v for k,v in q.items()if k not in ('actual_key_age_rows','actual_source_combined_error_rows')},sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('cache','schedule','agecache','screen','continuity','out')];q=a.parse_args();main(q.cache,q.schedule,q.agecache,q.screen,q.continuity,q.out)
