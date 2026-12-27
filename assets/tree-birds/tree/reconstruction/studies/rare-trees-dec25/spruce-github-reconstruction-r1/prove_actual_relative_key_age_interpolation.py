"""Dense half-date linear relative-key proof from actual regenerated Spruce
D6 root candidate. Native shape keys will use exact local delta rows and
adjacent triangular time weights. Source only; no native/device claim.
"""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
import juvenile_anchored_root_pose as R

def H(b):return hashlib.sha256(b).hexdigest()
def js(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(cache,root,out):
    assert not out.exists();raw=(cache/'source-expectations.json').read_bytes();q=json.loads((cache/'replay-proof.json').read_bytes());assert H(raw)==q['local_cache_sha256'];d=json.loads(raw);p=json.loads((root/'source-proof.json').read_bytes());blob=(root/'root-delta-pose-cache.f32').read_bytes();assert p['actual_candidate_ready']and p['source_cache_sha256']==H(raw) and H(blob)==p['actual_candidate_local_sha256'];times=p['actual_key_age_years'];A=d['source_ledger']['genome_axes'];g=R.actual_grade(d['terrain']);off=0;held=[];rows=[];N=len(times)
    for i in range(32,39):
        Q=d['branches'][str(i)];n=len(Q['thin']);s=12*N*n;V=np.frombuffer(blob[off:off+s],'<f4').reshape(N,n,3).astype('f8');off+=s;assert np.max(np.abs(V[:,:Q['sides']]))==0.;T=np.array(Q['thin'],'f8');F=np.array(Q['full'],'f8');face=R.faces(Q);root0=dict(A[i],origin=R.interp_axis(A[0],A[i]['socket']).tolist());rr=[]
        for j in range(N-1):
            for fraction in (.25,.5,.75):
                age=times[j]*(1-fraction)+times[j+1]*fraction;model=V[j]*(1-fraction)+V[j+1]*fraction;rg=float(np.clip(age/34.2,0,1));rg*=.6+.4*rg;old=T+(F-T)*rg;parent=max(.000035,float(R.smooth((age-A[0]['birth'])/A[0]['extension'])));scale=parent*max(.000035,float(R.smooth((age-root0['birth'])/root0['extension'])));o=np.asarray(root0['origin'],'f8')*parent;P=(old+model)*scale+o;O=old*scale+o
                x=R.evaluate(O,face,g,o);y=R.evaluate(P,face,g,o);tip=P[-Q['sides']:];old_tip=O[-Q['sides']:];hi=float(np.max(tip[:,2]-g(tip[:,:2])[0]));hi0=float(np.max(old_tip[:,2]-g(old_tip[:,:2])[0]));valid=y['above_far']<=x['above_far'] and hi<=hi0+.0001 and y['cross_min']>=x['cross_min']*.03
                if not valid:held.append(dict(root=i,age=age,old=x,new=y,old_tip=hi0,new_tip=hi))
                rr.append(dict(age_years=age,old_far=x['above_far'],new_far=y['above_far'],old_tip=hi0,new_tip=hi,valid=bool(valid)))
        rows.append(dict(source_root_id=i,actual_source_vertices=n,actual_half_interval_samples=len(rr),actual_max_added_far_exposed=max(x['new_far']-x['old_far']for x in rr),actual_max_new_tip_delta_m=max(x['new_tip']-x['old_tip']for x in rr),actual_mature_source_zero_delta=bool(np.all(V[-1]==0))))
    assert off==len(blob);out.mkdir(mode=0o700);r=dict(scope='Actual dense quarter/half-time interpolated source relative-key proof, no historical native or independent native/art acceptance.',source_cache_sha256=H(raw),actual_root_candidate_receipt_sha256=H((root/'source-proof.json').read_bytes()),actual_source_delta_cache_sha256=H(blob),actual_source_interpolated_sample_count=sum(x['actual_half_interval_samples']for x in rows),actual_all_root_rows=rows,actual_held_samples=len(held),actual_held_rows=held[:32],actual_candidate_ready=not held);(out/('source-proof.json'if not held else'held-proof.json')).write_bytes(js(r));print(json.dumps(r,indent=2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('cache',type=Path);p.add_argument('root',type=Path);p.add_argument('out',type=Path);u=p.parse_args();main(u.cache,u.root,u.out)
