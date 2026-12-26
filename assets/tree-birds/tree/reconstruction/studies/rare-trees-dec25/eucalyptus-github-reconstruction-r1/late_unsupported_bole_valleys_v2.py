"""New adult-specific basal bole taper on regenerated E5 + R4 root chart.
Original E9/E10 native or opaque source are not available and not claimed.
All genuine old 48 local paper attachments protected from body adjustment,
all actual original low juvenile branches demonstrably retired before new
shape onset; retained scar envelope stays inside source body. Pure source
geometry and age proof only, no native or artistic acceptance.
"""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
import positive_root_chart_from_replayed_e5 as C

def H(x):return hashlib.sha256(x).hexdigest()
def js(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def norm(p):return np.linalg.norm(p,axis=-1)
def at(b,u):
    q=np.asarray(b['points'],'f8');t=np.clip(u,0.,.999999999)*(len(q)-1);i=int(t);return q[i]*(1-t+i)+q[i+1]*(t-i)
def origins(A):
    out={}
    for b in A:out[b['id']]=np.zeros(3)if b['parent']<0 else out[b['parent']]+at(A[b['parent']],b['socket'])
    return out

def protect_lamina_hosts(B,old):
    # Actual E5 source shell has 336×64 continuous tube ring stations.
    # Conservative nearest real face envelope from the actual 48 sheets
    # and both native old full/curled targets, not guessed rectangular UV.
    fs=[]
    for f in B['faces']:
        if len(f)==4 and max(f)<20*64 and min(f)>=3*64:fs.append(f)
    fs=np.asarray(fs,dtype=np.int32);T=old[fs];tr=cKDTree(T.mean(1));mask=np.zeros((336,64),bool);rows=[]
    for r in B['ribbons']:
        p=np.concatenate([np.asarray(r['full']),np.asarray(r['curl'])],axis=0);p=p[p[:,2]<1.06]
        if len(p)==0:continue
        ds,ix=tr.query(p,k=4);assert np.isfinite(ds).all();a=fs[ix].reshape(-1);mask.flat[a]=True;rows.append(dict(actual_sheet_id=r['patch_id'],actual_near_lower_sheet_points=len(p),actual_unique_conservative_host_corners=len(set(a))))
    assert rows and mask[:17].any()
    return mask,rows

def body_faces(B):
    f=[]
    for q in B['faces']:
        if len(q)==4 and min(q)>=3*64 and min(q)<=17*64-1 and max(q)<18*64:
            a,b,c,d=q;f.extend(((a,b,c),(a,c,d),(a,b,d),(b,c,d)))
    return np.asarray(f,dtype=np.int32)
def normal(V,F):
    Q=V[F];n=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]);return n,np.linalg.norm(n,axis=1)

def main(cache,chart,out):
    assert not out.exists();raw=(cache/'source-expectations.json').read_bytes();p=json.loads((cache/'replay-proof.json').read_bytes());assert H(raw)==p['actual_cache_sha256'];src=json.loads(raw);B=src['blueprint'];rp=json.loads((chart/'source-proof.json').read_bytes());rb=(chart/'new-root-full.f32').read_bytes();assert H(rb)==rp['actual_new_root_pose_sha256'];old=np.frombuffer(rb,'<f4').reshape(-1,3).astype('f8');orig=np.asarray(B['root_full'],'f8');assert old.shape==orig.shape==(22913,3)
    A=src['source_ledger']['genome_axes'];O=origins(A);low=[];scars=[]
    for k,q in src['branches'].items():
        b=A[int(k)]
        if b['role']=='root':continue
        if np.min(np.asarray(q['world'])[:2*q['sides'],2])> .90:continue
        low.append(dict(id=b['id'],parent=b['parent'],original_retire_age=b['retirement']))
        if A[b['parent']]['role']=='leader':
            # Original preserved E5 source `tubular(sn)` radius envelope.
            # Bound full radius + small 16% end extension conservatively.
            z=np.stack([O[b['id']]+at(b,u)for u in np.linspace(0,.125,21)])
            scars.append((b['id'],z,b['r0']*.70*1.093+.0072))
    assert low and max(x['original_retire_age']for x in low)<12.
    protect,hostrows=protect_lamina_hosts(B,old);protect[:3]=True;protect[17:]=True
    v=old[:336*64].reshape(336,64,3);c=np.asarray([r['p']for r in B['rings']]);rad=np.linalg.norm(v[:,:,:2]-c[:,None,:2],axis=2);R=np.asarray([r['r']for r in B['rings']]);nom=R[:,None]*rad[20,:][None,:]/R[20]
    s=protect[:20];d=distance_transform_edt(~np.tile(s,(1,3)),sampling=(.034,.042))[:,64:128];fade=C.smooth(d/.086);fade[s]=0
    grade=C.actual_grade(src['terrain']);C.GAIN=lambda q:C.root_field(src,q);support,owners,rr=C.root_field(src,v[:17,:,:2]);body=body_faces(B);N0,A0=normal(old,body);L=np.asarray([B['report']['actual_integrated_root_plate']['shared_original_bole_vertex_indices']]+B['root_new_loops']);ids=set(L[1:-1].reshape(-1));root_tri=C.triangulate(B,ids);baseline=C.geometry(old,root_tri,grade)
    protected_ids=np.flatnonzero(protect.reshape(-1));oldpaper=old[protected_ids].copy();actual_source_bole=old[:17*64].copy();variants=[];winner=None
    for strength,chartval,chartcrest in ((s,v,c0)for s in (.95,.80,.65,.50)for v in (4.5,5.5,6.5,7.5)for c0 in (.32,.42,.55)):
        target=rad[:17].copy();extra=np.maximum(rad[:17]-nom[:17],0.);loss=extra*(1-support**1.5)*fade[:17]*(1-C.smooth((np.asarray([r['s']for r in B['rings'][:17]])[:,None]-.32)/.53))*strength
        target-=loss
        for j in range(16,2,-1):
            next0=rad[j+1]if j==16 else target[j+1];target[j]=np.where(protect[j],rad[j],np.minimum(rad[j],np.maximum(target[j],next0+.0004)))
        target[:3]=rad[:3];assert np.array_equal(target[protect[:17]],rad[:17][protect[:17]])
        V=old.copy()
        for j in range(3,17):
            ii=j*64+np.arange(64);q=~protect[j];V[ii[q],:2]=c[j,:2]+(v[j,q,:2]-c[j,:2])*target[j,q,None]/rad[j,q,None]
        # New root chart follows the true contracted shared source ring,
        # and retains the original actual buried outer source ring.
        V=C.positive_chart(B,V,grade,chartval,chartcrest).astype('<f4').astype('f8')
        assert np.array_equal(V[protected_ids],oldpaper) and np.array_equal(V[L[-1]],old[L[-1]])
        N,n=normal(V,body);dot=np.sum(N*N0,axis=1)/(n*A0);m=C.geometry(V,root_tri,grade);removed=rad[:17]-target;mask=(~protect[:17])&(np.arange(17)[:,None]>=3);valley=mask&(support<.30);ridge=mask&(support>.65)
        # Exact actual old scar envelope: conservative ring minimum radius
        # over all nearby source stations, not just one nearest vertex.
        bounds=[];safe=True
        for id0,P,rr0 in scars:
            k=np.argmin(np.linalg.norm(P[:,None,:]-c[None,:,:],axis=2),axis=1);nn=np.asarray(sorted(set(max(3,min(335,int(i)+d))for i in k for d in (-1,0,1))))
            base=np.linalg.norm(P[:,:2]-c[k,:2],axis=1).max()+rr0;actual=float(np.min(np.r_[target[nn[nn<17],:].reshape(-1),rad[nn[nn>=17],:].reshape(-1)]))
            gap=actual-base;safe=safe and gap>0;bounds.append(dict(axis=id0,conservative_old_scar_radial_bound_m=float(base),new_min_conservative_bole_radius_m=actual,conservative_scar_enclosure_margin_m=gap))
        vv=dict(strength=strength,root_chart_valley_strength=chartval,root_chart_crest_gain=chartcrest,root=m,actual_body_min_normal_dot=float(dot.min()),actual_bole_valley_mean_removed_m=float(removed[valley].mean())if valley.any()else 0.,actual_root_supported_ridge_mean_removed_m=float(removed[ridge].mean())if ridge.any()else 0.,actual_max_radial_reduction_m=float(removed.max()),actual_scar_envelopes=bounds,actual_scar_enclosure=bool(safe),actual_protected_skin_count=int(protect[:17].sum()))
        ok=safe and dot.min()>.4 and m['actual_negative_or_zero_top_projection']==0 and m['actual_visible_projected_area_m2']<baseline['actual_visible_projected_area_m2']*.97 and vv['actual_max_radial_reduction_m']>.06 and vv['actual_bole_valley_mean_removed_m']>.009
        variants.append(vv)
        if ok and (winner is None or vv['actual_max_radial_reduction_m']>winner[0]['actual_max_radial_reduction_m']):winner=(vv,V)
    out.mkdir(mode=0o700)
    if winner is None:
        proof=dict(scope='Late basal source candidate held; no new shape published',source_root_chart_sha256=H((chart/'source-proof.json').read_bytes()),actual_protected_old_peel_host_rows=hostrows,actual_low_original_branch_retire_rows=low,baseline=baseline,variants=variants);(out/'held-proof.json').write_bytes(js(proof));print(json.dumps(proof,indent=2),flush=True);return
    m,V=winner;delta=V-old;age=[];ok=True;F=np.asarray(B['full'],'f8');T=np.asarray(B['thin'],'f8')
    for a in sorted(set([.85,2.8,6.2,11.499,12.,13.2,17.5,19.5,27.5]+list(np.linspace(.85,27.5,161)))):
        g=np.clip(a/27.5,0,1)*(.6+.4*np.clip(a/27.5,0,1));rg=C.smooth((a-.8)/3.6);late=C.smooth((a-1.65)/1.15);oldpose=T+(F-T)*g+(orig-F)*g*rg+(old-orig)*g*rg*late;w=C.smooth((a-12.)/5.5);new=oldpose+delta*g*w
        if a<=12.:assert np.array_equal(oldpose,new)
        n0,l0=normal(oldpose,body);n,l=normal(new,body);d0=float(np.min(np.sum(n0*n,axis=1)/np.maximum(1e-18,l*l0)));m0=C.geometry(oldpose,root_tri,grade);m1=C.geometry(new,root_tri,grade);valid=d0>.4 and m1['actual_visible_negative_or_zero_top_projection']<=m0['actual_visible_negative_or_zero_top_projection'];ok=ok and valid;age.append(dict(age_years=float(a),actual_new_bole_taper_gain=float(w),actual_min_normal_dot=d0,old_visible_fold_count=m0['actual_visible_negative_or_zero_top_projection'],new_visible_fold_count=m1['actual_visible_negative_or_zero_top_projection'],actual_source_age_valid=bool(valid)))
    proof=dict(scope='Late source basal taper separate from original E5/R4; no native or artistic acceptance.',source_root_chart_sha256=H((chart/'source-proof.json').read_bytes()),actual_source_cache_sha256=H(raw),actual_protected_old_peel_host_rows=hostrows,actual_low_original_branch_retire_rows=low,baseline=baseline,new=m,source_age_witnesses=age,actual_candidate_ready=bool(ok))
    if ok:
        data=V.astype('<f4').tobytes();(out/'new-adult-bole-root-target.f32').write_bytes(data);proof.update(actual_new_taper_bytes=len(data),actual_new_taper_sha256=H(data),actual_late_clock='smooth((age-12)/5.5) × original radial gain; all juvenile roots/branches exact before 12y')
    (out/('source-proof.json'if ok else'held-proof.json')).write_bytes(js(proof));print(json.dumps({k:v for k,v in proof.items()if k!='source_age_witnesses'},indent=2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('cache',type=Path);p.add_argument('chart',type=Path);p.add_argument('out',type=Path);q=p.parse_args();main(q.cache,q.chart,q.out)
