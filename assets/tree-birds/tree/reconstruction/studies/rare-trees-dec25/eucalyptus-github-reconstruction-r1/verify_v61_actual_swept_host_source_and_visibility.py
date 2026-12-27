"""Independent actual V61 source physical shell anchors, closed layer,
true host triangle split safety and exact all-365-day temporal exclusion
against every existing or earlier new physical sheet geometric envelope."""
import argparse,json,hashlib,collections
from pathlib import Path
import numpy as np
from derive_v50_real_adherent_weathered_cortex_laminae import load,gain
from derive_v57_host_bound_weathered_cortex_shells import centers
def H(r):return hashlib.sha256(r).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def tr(F):return np.asarray([x for a,b,c,d in F for x in ((a,b,c),(a,c,d),(a,b,d),(b,c,d))],'i4')
def old_env(T,A,C,F):
    v=(T+(A-T)*gain(22.),T+(C-T)*gain(22.),A,C);lo=np.min(np.stack([x[F].min(1)for x in v]),axis=0);hi=np.max(np.stack([x[F].max(1)for x in v]),axis=0);return lo,hi
def intervals(phase,start,end):
    r=[]
    for k in(-1,0,1,2):
        l=max(0.,start-phase*365+k*365);h=min(365.,end-phase*365+k*365)
        if h>l:r.append((l,h))
    return sorted(r)
def ordinary(r):
    out=[]
    for a,b in r:
        if b<=365:out.append((a,b))
        else:out.extend(((a,365.),(0.,b-365.)))
    return out
def overlap(a,b,c,d):
    if np.any(b.max(0)<c.min(0))or np.any(d.max(0)<a.min(0)):return False,0
    n=0
    for k in range(0,len(a),48):
        h=np.all(a[k:k+48,None]<=d[None],axis=2)&np.all(b[k:k+48,None]>=c[None],axis=2);n+=h.size
        if h.any():return True,n
    return False,n
def main(cache,chart,adult,flank,relief,peel,clear,add,second,broad,src,out):
    assert not out.exists();b,B,V,old,layouts,wood=load(cache,chart,adult,flank,relief,peel,clear,add,second,broad);p=json.loads((src/'source-proof.json').read_bytes());raw=(src/'new-host-bound-cortical-shell-source.json').read_bytes();assert H(raw)==p['actual_geometry_source_sha256'] and p['actual_candidate_ready'];rows=json.loads(raw);env={i:old_env(t,f,c,F)for t,f,c,F,i in old};clock={r['patch_id']:intervals(r['phase'],299.,365.)for r in B['ribbons']}
    for dir,nm,typ in ((add,'new-accepted-peel-source.json',0),(second,'new-accepted-secondary-flake-source.json',1),(broad,'new-accepted-broad-primary-lamina-source.json',2)):
        for r in json.loads((dir/nm).read_bytes()):
            a,z=(271.,364.99)if typ==0 else(r['actual_mature_paper_start_local_day'],r['actual_mature_paper_end_local_day']);clock[r['patch_id']]=intervals(r['phase'],a,z)
    assert len(clock)==len(env)==109;X=[wood(a,d)for a in (22.,27.5)for d in range(9)];result=[];pairtotal=0;minsep=365.;minhost=1.
    for r in rows:
        i=r['patch_id'];ids=np.asarray(r['actual_host_four_vertex_indices']);opp=np.asarray(r['actual_opposite_four_vertex_indices']);w=np.asarray(r['actual_host_bilinear_weights']);off=np.asarray(r['actual_exterior_offset_m']);lift=np.asarray(r['actual_real_lift_max_m']);n=len(ids)//2;assert len(ids)==238 and np.array_equal(ids[:n],ids[n:]) and np.array_equal(opp[:n],opp[n:]) and np.array_equal(w[:n],w[n:]);assert np.max(np.abs(w.sum(1)-1))<1e-12 and w.min()>=0 and np.array_equal((ids//64)*64+(ids%64+32)%64,opp)
        assert np.max(np.abs(off[n:]-off[:n]-.00036))<1e-12 and np.array_equal(lift[:n],lift[n:]) and lift.min()>=0 and lift.max()<=.022+1e-10
        # Independently recompute actual metric host-radius available paper arc and exact longitudinal lip profile. The raised free lip is the new physical source, not a weakened clearance guard.
        pp=np.einsum('ijk,ij->ik',X[-1][ids[:n]],w[:n]);oo=np.einsum('ijk,ij->ik',X[-1][opp[:n]],w[:n]);radius=float(np.median(np.linalg.norm(pp-oo,axis=1))*.5);z=r['source_layout'];amp=float(np.clip(.43*z['width']*radius,.006,.022));rough=np.repeat(.77+.23*np.sin(np.linspace(0,1,17)*13.+r['patch_id']*.81)**2,7);expected_lift=amp*np.asarray(r['actual_real_lip'])[:n]*rough;assert np.array_equal(lift[:n],expected_lift)
        F=tr(r['faces']);es=collections.Counter(tuple(sorted((a,b)))for f in r['faces']for a,b in zip(f,f[1:]+f[:1]));assert all(v==2 for v in es.values());P=[];gap=1.
        for v in X:
            t=w[:n,2]+w[:n,3];u=w[:n,1]+w[:n,3];pp,nn,req=centers(v,ids[:n],opp[:n],w[:n],np.c_[t,u]);P.append(pp);gap=min(gap,float(np.min(off[:n]-req)))
        assert gap>=.00045-1e-10;minhost=min(minhost,gap)
        P=np.stack(P);delta=off[n:]+lift[n:];lo=P.min(0)-delta[:,None];hi=P.max(0)+delta[:,None];lo=np.concatenate((lo,lo))[F].min(1);hi=np.concatenate((hi,hi))[F].max(1);bad=[];checks=0
        for j,(a,b)in env.items():
            v,k=overlap(lo,hi,a,b);checks+=k
            if v:bad.append(j)
        assert bad==r['actual_geometric_conflicting_source_actor_ids'];active=ordinary(r['actual_global_nonoverlap_visibility_intervals'])
        own=intervals(r['phase'],r['actual_local_cohort_start_fraction']*365,r['actual_local_cohort_end_fraction']*365);assert all(any(c<=a+1e-9 and b<=d+1e-9 for c,d in own)for a,b in active)
        for j in bad:
            assert np.array_equal(np.asarray(clock[j]),np.asarray(r['actual_conflicting_source_visibility_windows'][str(j)]))
            for a,b in active:
                for c,d in clock[j]:
                    for k in(-1,0,1):
                        gap0=max(c+365*k-b,a-(d+365*k));assert gap0>=2.-1e-8,(i,j,a,b,c,d,gap0);minsep=min(minsep,gap0)
        env[i]=(lo,hi);clock[i]=active;pairtotal+=checks;result.append(dict(id=i,actual_checked_host_source_age_day_endpoints=len(X),actual_min_host_outside_any_triangle_clearance_m=gap,actual_exact_swept_pair_checks=checks,actual_geometric_conflict_count=len(bad),actual_conflict_clocks_continuously_separated=True,actual_effective_visibility_days=sum(b-a for a,b in active)))
    q=dict(scope='Independent V61 literal source host anchor/closed layer and all prior swept source triangle envelopes. At all mathematical possible physical geometric envelope conflicts, actual old/new visibility windows analytically disjoint with at least 2d cyclic margin. No native/optic acceptance.',actual_v61_source_receipt_sha256=H((src/'source-proof.json').read_bytes()),actual_source_shell_count=len(rows),actual_all_swept_triangle_pair_checks=pairtotal,actual_all_geometric_conflict_clocks_count=sum(x['actual_geometric_conflict_count']for x in result),actual_min_cyclic_old_new_visibility_gap_days=minsep,actual_literal_host_outside_both_possible_quad_triangulations_min_m=minhost,actual_source_shell_rows=result,actual_candidate_ready=True)
    out.write_text(json.dumps(q,sort_keys=True,separators=(',',':'))+'\n');print(H(out.read_bytes()),json.dumps({k:v for k,v in q.items()if k!='actual_source_shell_rows'},sort_keys=True))
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('cache','chart','adult','flank','relief','peel','clear','add','second','broad','src','out')];q=a.parse_args();main(q.cache,q.chart,q.adult,q.flank,q.relief,q.peel,q.clear,q.add,q.second,q.broad,q.src,q.out)
