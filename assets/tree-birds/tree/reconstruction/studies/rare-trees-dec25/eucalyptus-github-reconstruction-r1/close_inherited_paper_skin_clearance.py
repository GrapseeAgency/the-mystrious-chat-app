"""Close inherited E5 sheet/substrate sampling incursions on actual combined
mature body and root triangles, while retaining all sheet clocks, paired
thickness, attached shape, relative curl and original historical source.
Small actual host-normal correction, strict all 5 source curl fractions.
No native Hook, airflow or optical claim.
"""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import physical_peel_on_replayed_e5 as P
from verify_combined_mature_roll_root_source import tree

def H(x):return hashlib.sha256(x).hexdigest()
def js(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
M=41*11

def triangles(r):
    z=[]
    for a,b,c,d in r['faces']:z.extend(((a,b,c),(a,c,d),(a,b,d),(b,c,d)))
    return np.asarray(z,dtype=np.int32)
def samples(V,F):
    z=V[F];q=np.concatenate((V,z.mean(1),.5*(z[:,0]+z[:,1]),.5*(z[:,1]+z[:,2]),.5*(z[:,2]+z[:,0])),axis=0)
    i=np.concatenate((np.repeat(np.arange(len(V),dtype=np.int32)[:,None],3,axis=1),F,F[:,[0,1,0]],F[:,[1,2,1]],F[:,[2,0,2]]),axis=0)%M;return q,i

def signed_normal(p,T,N,tree):
    _,ix=tree.query(p,k=24);a=T[ix,0];b=T[ix,1];c=T[ix,2];n=N[ix];q=p[:,None,:]-a;h=np.sum(q*n,axis=-1);g=q-h[:,:,None]*n;u=b-a;v=c-a;uu=np.sum(u*u,axis=-1);uv=np.sum(u*v,axis=-1);vv=np.sum(v*v,axis=-1);gu=np.sum(g*u,axis=-1);gv=np.sum(g*v,axis=-1);de=uu*vv-uv*uv;x=(vv*gu-uv*gv)/np.maximum(1e-18,de);y=(uu*gv-uv*gu)/np.maximum(1e-18,de);ok=(x>=-1e-8)&(y>=-1e-8)&(x+y<=1+1e-8)&(de>1e-18)
    dist=np.where(ok,np.abs(h),np.inf);j=np.argmin(dist,axis=1);best=dist[np.arange(len(p)),j];valid=np.isfinite(best);near=ok&(np.abs(h)<=best[:,None]+.0035)&(np.abs(h)<.018);value=np.where(near,h,np.inf);k=np.argmin(value,axis=1);hh=value[np.arange(len(p)),k];active=valid&np.isfinite(hh);return hh,n[np.arange(len(p)),k],active

def screen(F0,F1,F,T,N,tree,delta):
    best=np.zeros(M);dirs=np.zeros((M,3));rows=[];fails=0
    for f in (0.,.25,.50,.75,1.):
        V=F0+(F1-F0)*f+np.concatenate((delta,delta));q,ids=samples(V,F);h,n,v=signed_normal(q,T,N,tree);bad=v&(h<-.00020);needed=np.maximum(0.,.00010-h[bad]);fails+=int(bad.sum());rows.append(dict(curl_fraction=f,actual_projected_witness_count=int(v.sum()),actual_all_sample_count=len(q),actual_clearance_violation_count=int(bad.sum()),actual_min_conservative_source_clearance_m=float(h[v].min())))
        for rs,step,nn in zip(ids[bad],needed,n[bad]):
            for i in set(rs):
                if step>best[i]:best[i]=step;dirs[i]=nn
    return best,dirs,rows,fails

def main(cache,adult,peel,out):
    assert not out.exists();raw=(cache/'source-expectations.json').read_bytes();c=json.loads((cache/'replay-proof.json').read_bytes());assert H(raw)==c['actual_cache_sha256'];B=json.loads(raw)['blueprint'];a=json.loads((adult/'source-proof.json').read_bytes());Rb=(adult/'new-adult-bole-root-target.f32').read_bytes();p=json.loads((peel/'source-proof.json').read_bytes());Pb=(peel/'new-curl-pose.f32').read_bytes();assert H(Rb)==a['actual_new_taper_sha256']and H(Pb)==p['actual_new_pose_sha256'];V=np.frombuffer(Rb,'<f4').reshape(-1,3).astype('f8');T,N,tr=tree(B,V);C=np.frombuffer(Pb,'<f4').reshape(48,2*M,3).astype('f8');rows=[];held=[];correction=[]
    for i,(r,roll)in enumerate(zip(B['ribbons'],C)):
        full=np.asarray(r['full'],'f8');F=triangles(r);d=np.zeros((M,3));_,_,old,bad0=screen(full,roll,F,T,N,tr,d);bestbd=bad0
        for iteration in range(4):
            push,normal,current,bad=screen(full,roll,F,T,N,tr,d)
            if bad==0:break
            new=d+normal*np.minimum(push[:,None]*1.12,.0019);magn=np.linalg.norm(new,axis=1);new*=np.minimum(1.,.0045/np.maximum(magn,1e-12))[:,None];d=new
        _,_,after,bad1=screen(full,roll,F,T,N,tr,d);diff=np.max(np.linalg.norm(d,axis=1));record=dict(original_source_sheet_id=r['patch_id'],source_old_key_violation_count=bad0,source_new_key_violation_count=bad1,actual_max_equal_paired_skin_offset_m=float(diff),actual_affected_paired_vertices=int(np.count_nonzero(np.linalg.norm(d,axis=1)>1e-10)),actual_old=old,actual_new=after)
        rows.append(record);correction.append(d.astype('<f4'))
        # Geometry proof actual hard constraints (not ratio improvement).
        if bad1 or diff>.004500001 or any(y['actual_projected_witness_count']<x['actual_projected_witness_count']*.98 for x,y in zip(old,after)):held.append(record)
    out.mkdir(mode=0o700);proof=dict(scope='Actual combined mature body/root nearest local triangle conservative clearance envelope, five source curl poses. Paired skin correction keeps exact thickness and curl deltas. No native optical or animated Hook acceptance.',source_cache_sha256=H(raw),actual_late_source_receipt_sha256=H((adult/'source-proof.json').read_bytes()),actual_roll_source_receipt_sha256=H((peel/'source-proof.json').read_bytes()),actual_48_source_sheet_rows=rows,actual_held_sheet_count=len(held),actual_original_violation_count=sum(x['source_old_key_violation_count']for x in rows),actual_new_violation_count=sum(x['source_new_key_violation_count']for x in rows),actual_candidate_ready=not held)
    if not held:
        blob=np.stack(correction).astype('<f4').tobytes();(out/'paired-host-normal-correction.f32').write_bytes(blob);proof.update(actual_paired_correction_bytes=len(blob),actual_paired_correction_sha256=H(blob))
    (out/('source-proof.json'if not held else'held-proof.json')).write_bytes(js(proof));print(json.dumps({k:v for k,v in proof.items()if k!='actual_48_source_sheet_rows'},indent=2),flush=True)
if __name__=='__main__':
    arg=argparse.ArgumentParser();arg.add_argument('cache',type=Path);arg.add_argument('adult',type=Path);arg.add_argument('peel',type=Path);arg.add_argument('out',type=Path);q=arg.parse_args();main(q.cache,q.adult,q.peel,q.out)
