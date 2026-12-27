"""Independent adult root-chart anatomical refinement using real source root
tube cross-sections. Curved individual roots, no fabricated angular fins.
Preserve all bole rings, all original outer buried root ring and every paper
host vertex. Only true interior root-chart height changes, no camera bias.
Source pose and normal/clearance proof only."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from positive_root_chart_from_replayed_e5 import actual_grade,geometry,triangulate,smooth
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def upper_root_envelope(src,XY,grade):
    xy=np.asarray(XY,'f8');shape=xy.shape[:-1];p=xy.reshape(-1,2);best=np.zeros(len(p));top=np.full(len(p),-np.inf);ids=np.full(len(p),-1)
    for i in range(26,34):
        x=src['branches'][str(i)];R=np.asarray(x['world'],'f8').reshape(x['rings'],x['sides'],3);c=R.mean(1);w=np.max(np.linalg.norm(R[:,:,:2]-c[:,None,:2],axis=2),axis=1);h=R[:,:,2].max(1)-c[:,2]
        for j,(a,b)in enumerate(zip(c[:-1],c[1:])):
            d=b[:2]-a[:2];t=np.clip((p-a[:2])@d/max(1e-12,d@d),0,1);dist=np.linalg.norm(p-a[:2]-t[:,None]*d,axis=1)
            width=w[j]*(1-t)+w[j+1]*t;height=h[j]*(1-t)+h[j+1]*t;cz=a[2]*(1-t)+b[2]*t
            # Continuous C1 transverse crown of anatomical root shoulder,
            # slight wider contact envelope within actual radius.
            r=dist/np.maximum(.006,width*1.2);gain=np.exp(-r*r*2.);z=cz+height*np.sqrt(np.maximum(0.,1.-np.minimum(r,1.)**2));good=gain>best
            best=np.maximum(best,gain);top=np.where(good,z,top);ids=np.where(good,i,ids)
    grade0=grade(p)[0];return best.reshape(shape),np.maximum(0.,top-grade0).reshape(shape),ids.reshape(shape)
def normal(v,F):
    p=v[F];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);return n/np.maximum(np.linalg.norm(n,axis=1),1e-18)[:,None]
def main(cache,chart,adult,out):
    assert not out.exists();raw=(cache/'source-expectations.json').read_bytes();q=json.loads((cache/'replay-proof.json').read_bytes());assert H(raw)==q['actual_cache_sha256'];src=json.loads(raw);B=src['blueprint'];p=json.loads((adult/'source-proof.json').read_bytes());r=(adult/'new-adult-bole-root-target.f32').read_bytes();assert H(r)==p['actual_new_taper_sha256'] and p['actual_candidate_ready'];old=np.frombuffer(r,'<f4').reshape(-1,3).astype('f8')
    cp=json.loads((chart/'source-proof.json').read_bytes());cb=(chart/'new-root-full.f32').read_bytes();assert H(cb)==cp['actual_new_root_pose_sha256'];Chart=np.frombuffer(cb,'<f4').reshape(-1,3).astype('f8')
    L=np.asarray([B['report']['actual_integrated_root_plate']['shared_original_bole_vertex_indices']]+B['root_new_loops']);eligible=L[1:-1].ravel();keep=np.setdiff1d(np.arange(len(old)),eligible);F=triangulate(B,set(eligible));grade=actual_grade(src['terrain']);base=geometry(old,F,grade);N=normal(old,F)
    P=old[L];zgrade=grade(P[:,:,:2])[0];crest=P[:,:,2]-zgrade;support,tube,owner=upper_root_envelope(src,P[:,:,:2],grade)
    # Tube-height envelope governs true root crest. Keep a measured graded
    # transition from actual bole height even where individual root tube
    # begins lower; fade to literal buried outer ring. No straight fins.
    u=np.linspace(0,1,len(L))[:,None];mask=smooth(u/.18)*smooth((1-u)/.19);donor=np.maximum(tube,crest[0][None,:]*(1-u)**4.7);target=donor*support**.8+np.maximum(0.,crest[0][None,:])*(1-u)**7.2*(1-support**.8)
    # Preserve soil-covered underside and distal root terminal. Correct only
    # unsupported high crests; no fresh floating root protrusions.
    target=np.minimum(np.maximum(target,0),np.maximum(crest,0));target=np.where(crest<0,crest,target)
    # Actual source roots 29/30 are partially hidden by adjacent ridges: their
    # real chart owner max supports are only .524/.620, never .84. Define
    # each physical owner's core relative to its independently measured
    # strongest real owner support, not an arbitrary common threshold.
    relative=np.zeros_like(support);axis_peaks={}
    for i in range(26,34):
        own=(owner==i);inner=own[1:-1];assert inner.any();peak=float(support[1:-1][inner].max());assert peak>.45;axis_peaks[i]=peak;relative[own]=np.minimum(1.,support[own]/peak)
    root_support=relative[1:-1]>.84;flank=(relative[1:-1]>.25)&(relative[1:-1]<=.84);valley=relative[1:-1]<.25
    core_factor=1.-smooth((relative-.52)/.40)
    assert root_support.any() and flank.any() and valley.any()
    winners=[];variants=[]
    for gain in (1.,.88,.76,.64,.52):
        v=old.copy();delta=(target-crest)*mask*gain*core_factor
        # Relax one surface-grid step with periodic angular wrap to avoid
        # creased sawtooth margins. Shared and outer rows untouched.
        sm=delta.copy();sm[1:-1]=(delta[1:-1]*.60+(delta[:-2]+delta[2:])*0.10+(np.roll(delta[1:-1],1,axis=1)+np.roll(delta[1:-1],-1,axis=1))*.10)
        sm=np.minimum(0,sm)*core_factor;v[eligible,2]+=sm[1:-1].ravel();v=v.astype('<f4').astype('f8');assert np.array_equal(v[keep],old[keep]) and np.array_equal(v[:,:2],old[:,:2])
        n=normal(v,F);metric=geometry(v,F,grade);dot=float(np.min(np.sum(n*N,axis=1)));loss=-sm[1:-1];root_loss=float(loss[root_support].mean())if root_support.any()else 0.;valley_loss=float(loss[valley].mean())if valley.any()else 0.;flank_loss=float(loss[flank].mean());max_core=float(loss[root_support].max());new_crest=v[L[1:-1],2]-grade(v[L[1:-1],:2])[0];core_rows=[]
        for i in range(26,34):
            select=root_support&(owner[1:-1]==i);assert select.any();core_rows.append(dict(actual_owner=i,actual_measured_owner_peak_support=axis_peaks[i],actual_old_max_core_height_m=float(crest[1:-1][select].max()),actual_new_max_core_height_m=float(new_crest[select].max()),actual_mean_core_height_loss_m=float(loss[select].mean())))
        qq=dict(actual_strength=gain,actual_root_metric=metric,actual_min_normal_dot=dot,actual_mean_root_supported_lowering_m=root_loss,actual_mean_unsupported_lowering_m=valley_loss,actual_mean_flank_lowering_m=flank_loss,actual_max_true_core_lowering_m=max_core,actual_each_individual_core_height_rows=core_rows,actual_max_lowering_m=float(loss.max()))
        ok=metric['actual_negative_or_zero_top_projection']==0 and dot>.75 and metric['actual_visible_projected_area_m2']<base['actual_visible_projected_area_m2']*.98 and metric['actual_max_root_ridge_above_grade_m']>=.10 and flank_loss>root_loss*2 and max_core<.012 and all(x['actual_new_max_core_height_m']>=x['actual_old_max_core_height_m']-.012 for x in core_rows)
        variants.append(qq)
        if ok:winners.append((metric['actual_visible_projected_area_m2'],v,qq))
    out.mkdir(mode=0o700)
    if not winners:
        (out/'held-proof.json').write_bytes(J(dict(scope='No candidate passed strict root shape and support screen; preserve old.',actual_candidate_ready=False,actual_prior=base,actual_variants=variants)));return
    _,v,chosen=min(winners,key=lambda t:t[0]);delta=v-old
    ages=[];Thin=np.asarray(B['thin'],'f8');Full=np.asarray(B['full'],'f8');Orig=np.asarray(B['root_full'],'f8')
    for a in sorted(set([12.,13.2,17.5,20.,22.,24.75,27.5]+list(np.linspace(12.,27.5,127)))):
        g=a/27.5*(.6+.4*a/27.5);rg=smooth((a-.8)/3.6);late=smooth((a-1.65)/1.15);adult_gain=smooth((a-12.)/5.5);prior=Thin+(Full-Thin)*g+(Orig-Full)*g*rg+(Chart-Orig)*g*rg*late+(old-Chart)*g*adult_gain;new=prior+delta*g*smooth((a-12)/6.);m0=geometry(prior,F,grade);m1=geometry(new,F,grade);dot=float(np.min(np.sum(normal(prior,F)*normal(new,F),axis=1)));valid=m1['actual_visible_negative_or_zero_top_projection']<=m0['actual_visible_negative_or_zero_top_projection'] and dot>.75;ages.append(dict(actual_age_years=a,actual_new_fold_count=m1['actual_visible_negative_or_zero_top_projection'],actual_old_fold_count=m0['actual_visible_negative_or_zero_top_projection'],actual_min_normal_dot=dot,actual_valid=bool(valid)))
    ok=all(x['actual_valid']for x in ages);data=v.astype('<f4').tobytes();fact=dict(scope='True actual individual mature source root upper tube envelope lowers broad root flanks while preserving real measured core crests. Source only; no native/art acceptance.',actual_prior_adult_source_sha256=H(r),actual_prior_root_chart_sha256=H(cb),actual_candidate_ready=ok,actual_original_root_axis_ids=sorted(set(int(i)for i in np.unique(owner)if i>=0)),actual_only_eligible_inner_root_chart_vertices=len(eligible),actual_exact_unmodified_other_wood_vertices=len(keep),actual_source_prior=base,actual_chosen=chosen,actual_age_rows=ages,actual_source_new_root_target_sha256=H(data),actual_source_new_root_target_bytes=len(data))
    if ok:(out/'new-root-tube-crest-target.f32').write_bytes(data)
    (out/('source-proof.json'if ok else'held-proof.json')).write_bytes(J(fact));print(json.dumps({k:v for k,v in fact.items()if k!='actual_age_rows'},sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('cache','chart','adult','out')];q=a.parse_args();main(q.cache,q.chart,q.adult,q.out)
