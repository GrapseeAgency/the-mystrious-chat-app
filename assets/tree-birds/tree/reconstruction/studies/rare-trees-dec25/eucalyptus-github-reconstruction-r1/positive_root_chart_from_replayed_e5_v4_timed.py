"""New root chart on actually regenerated E5 source, no historical E8/E9 native recovery.
Replace folded XY on inner 21 root-plate rows with a monotone strip between
exact original shared bole/outer root rings; source terrain and actual seven+
one root axes, 48 bark sheets and every trunk/branch donor remain exact.
"""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import spsolve

def H(x):return hashlib.sha256(x).hexdigest()
def js(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def smooth(x):x=np.clip(x,0.,1.);return x*x*(3.-2.*x)

def actual_grade(data):
    V=np.array(data['ground'][0],dtype=np.float64);n=math.isqrt(len(V));assert n*n==len(V)
    Z=V[:,2].reshape(n,n);X=V[:n,0];Y=V[::n,1]
    assert np.array_equal(X,Y)
    def grade(XY):
        XY=np.array(XY,dtype='f8');x,y=XY[...,0],XY[...,1];i=np.clip(np.searchsorted(X,x,'right')-1,0,n-2);j=np.clip(np.searchsorted(Y,y,'right')-1,0,n-2);u=(x-X[i])/(X[i+1]-X[i]);v=(y-Y[j])/(Y[j+1]-Y[j]);a,b,c,d=Z[j,i],Z[j,i+1],Z[j+1,i+1],Z[j+1,i]
        h0=np.where(u>=v,a*(1-u)+b*(u-v)+c*v,a*(1-v)+c*u+d*(v-u));h1=np.where(u+v<=1,a*(1-u-v)+b*u+d*v,c*(u+v-1)+b*(1-v)+d*(1-u));return np.minimum(h0,h1),np.maximum(h0,h1)
    return grade

def root_field(src,XY):
    # Use actual root-axis centers in source world positions from actual root
    # tube rows, not arbitrary decorative angular ridges.
    xy=np.asarray(XY,dtype='f8');shape=xy.shape[:-1];p=xy.reshape(-1,2);max_g=np.zeros(len(p));owner=np.full(len(p),-1);axis=np.zeros(len(p))
    for key in range(26,34):
        x=src['branches'][str(key)];R=np.asarray(x['world'],'f8').reshape(x['rings'],x['sides'],3);c=R.mean(axis=1);rad=np.max(np.linalg.norm(R-c[:,None,:],axis=2),axis=1)
        for j,(a,b) in enumerate(zip(c[:-1],c[1:])):
            d=b[:2]-a[:2];t=np.clip((p-a[:2])@d/max(1e-12,d@d),0,1);dist=np.linalg.norm(p-a[:2]-t[:,None]*d,axis=1);r=rad[j]*(1-t)+rad[j+1]*t;w=.010+r*1.27;g=np.exp(-(dist/w)**2);new=g>max_g;max_g=np.maximum(max_g,g);owner=np.where(new,key,owner);axis=np.where(new,r,axis)
    return max_g.reshape(shape),owner.reshape(shape),axis.reshape(shape)

def triangulate(B,ids):
    folds=[f for f in B['faces']if len(f)==4 and any(i in ids for i in f)]
    return np.array([t for a,b,c,d in folds for t in ((a,b,c),(a,c,d),(a,b,d),(b,c,d))],dtype=np.int32)

def geometry(V,F,grade):
    Q=V[F];N=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]);a=np.linalg.norm(N,axis=1);samples=np.concatenate([Q,Q.mean(1)[:,None,:],.5*(Q+np.roll(Q,-1,axis=1))],axis=1);z=samples[:,:,2]-grade(samples[:,:,:2])[1];visible=np.max(z,axis=1)>.004
    double_area=np.sum(np.abs(N[:,2])*.5*np.mean(z>.006,axis=1))*.5
    return dict(actual_negative_or_zero_top_projection=int((N[:,2]<=0).sum()),actual_visible_negative_or_zero_top_projection=int(np.sum((N[:,2]<=0)&visible)),actual_min_projected_cross_m2=float(N[:,2].min()),actual_min_triangle_cross_m2=float(a.min()),actual_visible_projected_area_m2=float(double_area),actual_max_root_ridge_above_grade_m=float(z.max()),actual_all_triangle_witness_count=int(z.size))

def positive_chart(B,p,grade,gain,crest):
    V=p.copy();L=np.asarray([B['report']['actual_integrated_root_plate']['shared_original_bole_vertex_indices']]+B['root_new_loops']);a=V[L[0]];b=V[L[-1]];h0=a[:,2]-grade(a[:,:2])[0];h1=b[:,2]-grade(b[:,:2])[0]
    for j in range(1,len(L)-1):
        u=j/(len(L)-1);q=L[j];xy=a[:,:2]*(1-u)+b[:,:2]*u;root,owner,r=GAIN(xy)
        # Root-aligned ridge width and height are physical, actual real
        # source radius bounded. Unsupported valleys descend steeply.
        inner=h0*(1-u)**(1.28+gain*(1-root)**1.5);outer=h1*u**1.28
        raised=crest*root**2*np.minimum(.055,r)*np.sin(math.pi*u)*(1-u)**1.4
        z=grade(xy)[0]+inner+outer+raised;V[q,:2]=xy;V[q,2]=z
    return V

def main(cache,out):
    assert not out.exists();raw=(cache/'source-expectations.json').read_bytes();p=json.loads((cache/'replay-proof.json').read_bytes());assert H(raw)==p['actual_cache_sha256'];src=json.loads(raw);B=src['blueprint'];global GAIN;GAIN=lambda x:root_field(src,x);grade=actual_grade(src['terrain']);L=np.asarray([B['report']['actual_integrated_root_plate']['shared_original_bole_vertex_indices']]+B['root_new_loops']);ids=set(L[1:-1].reshape(-1));F=triangulate(B,ids);assert len(F)==5632
    R=np.asarray(B['root_full'],'f8');Full=np.asarray(B['full'],'f8');Thin=np.asarray(B['thin'],'f8');baseline=geometry(R,F,grade);oldtip=R[L[-1]];oldhigher=oldtip[:,2]-grade(oldtip[:,:2])[0];assert oldhigher.max()<-.0349
    unaffected=np.array(sorted(set(range(len(R)))-ids),dtype=np.int32);assert len(unaffected)==len(R)-len(ids)
    winner=None;variants=[]
    for strength in (3.3,):
      for crest in (.42,):
        cand=positive_chart(B,R,grade,strength,crest);cand=cand.astype('<f4').astype('f8')
        # Exact preserved original coordinates as actual float32 native
        # source; prior E5 arrays generated in local float64.
        assert np.array_equal(cand[unaffected].astype('<f4'),R[unaffected].astype('<f4'))
        met=geometry(cand,F,grade);met.update(valley_strength=strength,physical_ridge_gain=crest)
        if met['actual_negative_or_zero_top_projection'] or met['actual_max_root_ridge_above_grade_m']<.09 or met['actual_visible_projected_area_m2']>=baseline['actual_visible_projected_area_m2']*.95:variants.append(met);continue
        ages=[];ok=True
        # Root age law copied exactly from unchanged E5 source. This proves
        # static source pose interpolation at 56 dates, not native Hook.
        # Before actual root birth the new correction is exactly dormant;
        # grade seating is a physical test only after root birth.
        for age in sorted(set([.01,.03,.15,.4,.73,.80,.85,1.,1.5,2.8,4.4,6.2,13.2,27.5]+list(np.linspace(.05,27.5,56))+list(np.linspace(.8,4.4,145))+list(np.linspace(4.4,27.5,94)))):
            g=np.clip(age/27.5,0.,1.)*(.60+.40*np.clip(age/27.5,0.,1.));rg=smooth((age-.8)/3.6);w=smooth((age-.03)/.73)
            prev=(Thin+(Full-Thin)*g+(R-Full)*g*rg)*w;late=smooth((age-1.65)/1.15);new=prev+(cand-R)*g*rg*late*w
            m=geometry(new,F,grade);old=geometry(prev,F,grade);highest=float(np.max(new[L[-1],2]-grade(new[L[-1],:2])[0]));delta=m['actual_visible_negative_or_zero_top_projection']-old['actual_visible_negative_or_zero_top_projection'];inactive=bool(age<=.8);unchanged=bool(np.array_equal(new,prev)) if inactive else None;ok=ok and (unchanged if inactive else (delta<=0 and highest<.006))
            ages.append(dict(age_years=age,old_visible_fold_count=old['actual_visible_negative_or_zero_top_projection'],new_visible_fold_count=m['actual_visible_negative_or_zero_top_projection'],new_total_fold_count=m['actual_negative_or_zero_top_projection'],outer_root_tip_max_above_grade_m=highest,actual_pre_root_birth=inactive,actual_pre_root_birth_pose_exact=unchanged,actual_new_chart_cambial_gain=float(late)))
        met['actual_sampled_no_added_visible_fold_and_buried_outer']=bool(ok);met['actual_failed_active_source_dates']=[a for a in ages if not a['actual_pre_root_birth'] and (a['new_visible_fold_count']>a['old_visible_fold_count']or a['outer_root_tip_max_above_grade_m']>=.006)];variants.append(met)
        if ok and (winner is None or met['actual_visible_projected_area_m2']<winner[0]['actual_visible_projected_area_m2']):winner=(met,cand,ages)
    out.mkdir(mode=0o700)
    if winner is None:
        proof=dict(scope='Pure candidate held; no geometry published',old=baseline,variants=variants,source_replay_sha256=H((cache/'replay-proof.json').read_bytes()));(out/'held-proof.json').write_bytes(js(proof));print(json.dumps(proof,indent=2),flush=True);return
    m,v,age=winner;bin0=v.astype('<f4').tobytes();(out/'new-root-full.f32').write_bytes(bin0);proof=dict(scope='Fresh pure source root chart; old root axis bodies and 48 paper sheet attachments unaffected, shared original bole ring and old outer ring byte-exact float32, actual candidate does not replace trunk/branch. No native or artistic acceptance.',source_replay_sha256=H((cache/'replay-proof.json').read_bytes()),source_cache_sha256=H(raw),actual_original_root_source_axis_ids=list(range(26,34)),actual_only_inner_chart_vertices_eligible=len(ids),actual_original_rest_vertices_float32_unchanged=len(unaffected),actual_candidate_ready=True,actual_new_independent_chart_age_clock='smooth((age-1.65)/1.15) times original root extension and source radial gain; original root clock and prior pose until 1.65 years unchanged',old=baseline,new=m,all_sampled_source_age_witnesses=age,actual_new_root_pose_bytes=len(bin0),actual_new_root_pose_sha256=H(bin0));(out/'source-proof.json').write_bytes(js(proof));print(json.dumps({k:x for k,x in proof.items()if k!='all_sampled_source_age_witnesses'},indent=2),flush=True)
if __name__=='__main__':
    arg=argparse.ArgumentParser();arg.add_argument('cache',type=Path);arg.add_argument('out',type=Path);q=arg.parse_args();main(q.cache,q.out)
