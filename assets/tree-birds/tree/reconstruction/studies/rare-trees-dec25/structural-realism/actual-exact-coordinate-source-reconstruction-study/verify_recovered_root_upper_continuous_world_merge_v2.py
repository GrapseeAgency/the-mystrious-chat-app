"""Continuous exact-source root/upper interaction certificate.

Reuses pinned published merge assembler and reconstructed original owner
curves; uses tight quadratic vertex trajectories rather than loose products
of interval AABBs. A triangle at any intermediate time lies in the convex
hull of its three world vertices, each quadratic due to independently linear
relative pose, positive owner scale, and translation. Both face fans included.
No archive, native geometry, or optical claim when inputs are missing.
"""
from pathlib import Path
import hashlib,json,sys
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as original
V1_PIN="d869eb9beb4044fc7486c439700a582b2257f7e1d8cfce081a47983791975508"
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def bound(x0,x1,g0,g1,l0,l1):
    """Outward-rounded AABB over exact quadratic vertex paths on [0,1]."""
    assert x0.shape==x1.shape and x0.ndim==2 and x0.shape[1]==3
    assert min(g0,g1)>=0
    assert all(np.isfinite(z).all() for z in (x0,x1,l0,l1,g0,g1))
    p0=np.asarray(x0,dtype='f8');p1=np.asarray(x1,dtype='f8')
    l0=np.asarray(l0,dtype='f8');l1=np.asarray(l1,dtype='f8')
    dx=p1-p0;dg=g1-g0;dl=l1-l0
    A=dx*dg;B=dx*g0+p0*dg+dl;C=p0*g0+l0
    e0=C;e1=p1*g1+l1
    with np.errstate(divide='ignore',invalid='ignore'):
        q=np.divide(-B,2*A,out=np.zeros_like(B),where=A!=0)
    active=(A!=0)&(q>0)&(q<1)
    t=np.where(active,q,0)
    mid=(A*t+B)*t+C
    low=np.minimum(np.minimum(e0,e1),mid)
    high=np.maximum(np.maximum(e0,e1),mid)
    # Conservative float64 roundoff for coefficients, stationary-point
    # division/evaluation and endpoint interpolation. Inflate by a deliberately
    # excessive 128 eps on absolute terms; never use padding to waive contact.
    scale=np.abs(p0*g0)+np.abs(p1*g1)+np.abs(dx*g0)+np.abs(p0*dg)+np.abs(A)+np.abs(l0)+np.abs(l1)+np.abs(dl)+1.
    tolerance=128*np.finfo('f8').eps*scale
    return np.nextafter((low-tolerance).min(0),-np.inf),np.nextafter((high+tolerance).max(0),np.inf)
def selftest():
    rng=np.random.default_rng(1842387);n=0;minimum=1e30;tightest=1e30
    for _ in range(256):
        x0=rng.uniform(-9,9,(37,3));x1=rng.uniform(-9,9,(37,3))
        g0,g1=rng.uniform(0,2,2);l0=rng.uniform(-2,2,3);l1=rng.uniform(-2,2,3)
        lo,hi=bound(x0,x1,g0,g1,l0,l1)
        legacy=original.world_bounds((x0.min(0),x0.max(0)),(x1.min(0),x1.max(0)),(g0,l0),(g1,l1))
        assert np.all(lo>=legacy[0]-1e-10) and np.all(hi<=legacy[1]+1e-10)
        for t in np.linspace(0,1,129):
            p=((1-t)*x0+t*x1)*((1-t)*g0+t*g1)+(1-t)*l0+t*l1
            assert np.all(p>=lo) and np.all(p<=hi)
            minimum=min(minimum,float(np.min(np.minimum(p-lo,hi-p))));n+=p.size
        tightest=min(tightest,float(np.min((legacy[1]-legacy[0])-(hi-lo))))
    # Known true interior extremum; endpoints both zero, midpoint is 1/4.
    a=np.array([[0.,0.,0.]]);b=np.array([[1.,1.,1.]])
    lo,hi=bound(a,b,1.,0.,np.zeros(3),np.zeros(3))
    assert np.all(lo<=0) and np.all(hi>=.25) and np.all(hi<.250000000001)
    return dict(scope="Independent mathematical envelope self-test only, not tree source geometry.",
        deterministic_scalar_samples=n,random_cases=256,minimum_sample_margin=minimum,
        smallest_width_reduction_vs_interval_product=tightest,interior_extremum_verified=True,pass_=True)
def verify(base,sp):
    assert sha(original.__file__)==V1_PIN
    E=original.binding(base,sp)
    q=original.owner_path(base,sp);assert sha(q)==original.OWNER_PINS[sp]['owner_archive_sha']
    ids=E['ids'];raw=E['original'];lo=E['lo'];hi=E['hi'];tri=E['tri'];sample=E['sample']
    O={};all_dates={1,840}
    with np.load(q,allow_pickle=False)as data:
        assert len(data.files)==3*original.OWNER_PINS[sp]['owner_count']
        for i in ids:
            d,_=raw[i];assert np.all(np.diff(d)>0) and d[0]==1 and d[-1]<=840
            all_dates.update(d.tolist())
            if i<7:continue
            tag=f"axis_{i:04d}"
            d=data[tag+"_dates"];g=data[tag+"_uniform_scale"];l=data[tag+"_location"]
            assert np.all(np.diff(d)>0) and len(d)==len(g)==len(l) and d[0]>=1 and d[-1]<=840
            assert np.min(g)>=0 and np.isfinite(l).all() and np.isfinite(g).all()
            O[i]=(d,g,l);all_dates.update(d.tolist())
    dates=sorted(all_dates);assert dates[0]==1 and dates[-1]==840
    def owner_at(i,t):
        if i not in O:return 1.,np.zeros(3)
        d,g,l=O[i]
        return float(np.interp(t,d,g)),np.array([np.interp(t,d,l[:,k])for k in range(3)])
    def region(i,a,b,patch,fan):
        if i not in patch:return None
        d,x=raw[i];y=patch[i]
        x0=sample(d,x,a).reshape(-1,3);x1=sample(d,x,b).reshape(-1,3)
        y0=sample(d,y,a).reshape(-1,3);y1=sample(d,y,b).reshape(-1,3)
        changed=(x0!=y0).any(1)|(x1!=y1).any(1)
        face=tri[i][fan];v=np.unique(face[changed[face].any(1)].reshape(-1))
        if not len(v):return None
        g0,l0=owner_at(i,a);g1,l1=owner_at(i,b)
        return bound(np.concatenate((x0[v],y0[v])),np.concatenate((x1[v],y1[v])),g0,g1,l0,l1)
    details=[];shared_bad=[];nchecks=0
    for a,b in zip(dates,dates[1:]):
        # Disjoint changes at both interval ends do not suffice: a vertex
        # edited by one patch only at a and another only at b overlaps inside.
        for i in set(lo)&set(hi):
            d,x=raw[i]
            m=[];n=[]
            for t in (a,b):
                u=sample(d,x,t)
                m.append(np.any(sample(d,lo[i],t)!=u,axis=2))
                n.append(np.any(sample(d,hi[i],t)!=u,axis=2))
            overlap=(m[0]|m[1])&(n[0]|n[1])
            if np.any(overlap):shared_bad.append([a,b,i,int(overlap.sum())])
        lower=[];upper=[]
        for i in ids:
            for fan in (0,1):
                p=region(i,a,b,lo,fan);r=region(i,a,b,hi,fan)
                if p is not None:lower.append((i,fan,p))
                if r is not None:upper.append((i,fan,r))
        if not lower or not upper:continue
        minimum=1e30;min_z=1e30;held=[];worst=None
        for ia,fa,p in lower:
            for ib,fb,r in upper:
                g=float(np.max(np.maximum(p[0]-r[1],r[0]-p[1])))
                zg=float(r[0][2]-p[1][2])
                nchecks+=1
                if g<minimum:minimum=g;worst=[ia,fa,ib,fb]
                min_z=min(min_z,zg)
                if g<=.05:held.append([ia,fa,ib,fb,g])
        details.append(dict(source_interval=[a,b],actual_changed_world_region_pairs=len(lower)*len(upper),minimum_conservative_world_axis_separation_m=minimum,minimum_conservative_world_z_separation_m=min_z,worst_owner_fan_pair=worst,held_pairs=held))
    assert details
    passed=not shared_bad and not any(x['held_pairs']for x in details)
    result=dict(scope="Exact recovered original numerical source root-to-upper changed triangular region separation at all actual owner and shape intervals, both old and new trajectories, both face fans. No unrelated full-wood/organ collision or native optical claim.",
        species=sp,source_original_merge_v1_sha256=V1_PIN,original_ring_archive_sha256=original.RING_PINS[sp]["expected_ring_archive"],original_owner_archive_sha256=sha(q),
        all_source_intervals=len(dates)-1,coactive_intervals=len(details),actual_region_pairs=nchecks,interval_vertex_mask_overlap_failures=shared_bad,
        minimum_actual_conservative_world_axis_separation_m=min(x['minimum_conservative_world_axis_separation_m']for x in details),
        minimum_actual_conservative_world_z_separation_m=min(x['minimum_conservative_world_z_separation_m']for x in details),
        exact_source_merge_pass=passed,actual_native_scene_and_optical_acceptance_unclaimed=True,details=details)
    print(json.dumps(result,separators=(',',':')))
    if not passed:raise SystemExit(3)
if __name__=='__main__':
    if sys.argv[1:]==['--selftest']:
        assert sha(original.__file__)==V1_PIN
        print(json.dumps(selftest(),indent=2))
    else:verify(Path(sys.argv[1]).resolve(),sys.argv[2])
