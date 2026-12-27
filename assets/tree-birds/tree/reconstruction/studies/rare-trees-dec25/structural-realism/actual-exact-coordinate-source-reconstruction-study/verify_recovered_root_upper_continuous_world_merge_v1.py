"""Actual preserved root-foot/crest and V5 upper cambial source merge.

Requires exact original corrected coordinate archive and original supported
owner transform archive rebuilt byte-identical. Do not use an approximate
replacement or current unreconstructed native scene. Rebind original published
plan assembler, exact old/new per-key payloads and changed-region disjoint
indices. New independent continuous interval source proof carries actual
native owner positive scale and linear translation: interval-product AABBs
conservatively enclose all bilinear world vertex paths, not only samples.
Never claims full old-surface/organ contacts or actual optical acceptance.
"""
from pathlib import Path
import sys,hashlib,json
import numpy as np
from reconstruct_archived_owner_curves_from_exact_ring_archive_v1 import PINS as OWNER_PINS
from reconstruct_archived_prior_wood_key_coordinates_v1 import PINS as RING_PINS

MERGE_PIN="3395d9c4f561dec0f98a9952cc18ba9fdea0ae3dcef9ddc70332e7a330645628"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def binding(base,sp):
    p=base/"structural-realism/native-root-safe-trunk-cap-study/actual_root_and_upper_cambium_source_merge_witness.py"
    assert sha(p)==MERGE_PIN
    text=p.read_text();split="mind=1e9;checks=both_frames=0"
    assert text.count(split)==1
    # Source exact old merge assembler boundary before original integer-only
    # proof loop; all source file SHA, per-key SHA and disjoint masks preserved.
    prefix=text.split(split)[0]
    orig=sys.argv;sys.argv=[str(p),str(base),sp]
    E={"__name__":"exact_published_source_merge_assembler"}
    try:exec(compile(prefix,str(p),"exec"),E)
    finally:sys.argv=orig
    assert E['total']==RING_PINS[sp]['total_keys']
    return E
def owner_path(base,sp):
    return base/("structural-realism/jacaranda-v31-supported-emergence/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-transform-curves.npz"if sp=="jac"else"structural-realism/persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-transform-curves.npz")

def world_bounds(a,b,o0,o1):
    # Shape coordinate linearly within min/max over both endpoints, positive
    # scale linearly between actual native owner action knots, translation
    # linearly too. For all actual bilinear p*g+loc trajectories, enclose exact
    # interval multiplication range; no unstated linear-world assumption.
    l=np.minimum(a[0],b[0]);h=np.maximum(a[1],b[1]);g0,t0=o0;g1,t1=o1
    assert min(g0,g1)>=0
    values=np.stack([l*g0,h*g0,l*g1,h*g1])
    return values.min(0)+np.minimum(t0,t1),values.max(0)+np.maximum(t0,t1)
def has_bounds(a,b):
    return a is not None or b is not None
def join_bound(a,b):
    if a is None:return b
    if b is None:return a
    return np.minimum(a[0],b[0]),np.maximum(a[1],b[1])

def verify(base,sp):
    E=binding(base,sp)
    q=owner_path(base,sp);assert sha(q)==OWNER_PINS[sp]['owner_archive_sha']
    ids=E['ids'];original=E['original'];lo=E['lo'];hi=E['hi'];tri=E['tri'];sample=E['sample']
    time_knots=set([1,840])
    O={}
    with np.load(q,allow_pickle=False)as t:
        for i in ids:
            time_knots.update(original[i][0].tolist())
            if i<7:continue
            tag=f"axis_{i:04d}"
            d=t[tag+"_dates"];g=t[tag+"_uniform_scale"];l=t[tag+"_location"]
            assert np.all(np.diff(d)>0)and len(g)==len(l)==len(d) and np.min(g)>=0 and np.isfinite(l).all()
            time_knots.update(d.tolist());O[i]=(d,g,l)
    time=sorted(time_knots)
    diag=[]
    def owner_at(i,f):
        if i not in O:return 1.,np.zeros(3)
        d,g,l=O[i]
        return float(np.interp(f,d,g)),np.array([np.interp(f,d,l[:,k])for k in range(3)])
    def interval_region(i,date0,date1,source_patch,fan):
        d,a=original[i]
        if i not in source_patch:return None
        b=source_patch[i];u0=sample(d,a,date0).reshape(-1,3);u1=sample(d,a,date1).reshape(-1,3)
        v0=sample(d,b,date0).reshape(-1,3);v1=sample(d,b,date1).reshape(-1,3)
        changed=np.any(u0!=v0,axis=1)|np.any(u1!=v1,axis=1)
        faces=tri[i][fan];pp=faces[np.any(changed[faces],axis=1)]
        if not len(pp):return None
        # At each shape knot interval any changed face (old and candidate)
        # lies in convex endpoint envelopes before exact world owner transform.
        # Include original/candidate whole face to preserve adjacent boundary.
        r0=np.concatenate([u0[pp].reshape(-1,3),v0[pp].reshape(-1,3)],axis=0)
        r1=np.concatenate([u1[pp].reshape(-1,3),v1[pp].reshape(-1,3)],axis=0)
        return world_bounds((r0.min(0),r0.max(0)),(r1.min(0),r1.max(0)),owner_at(i,date0),owner_at(i,date1))
    for a,b in zip(time,time[1:]):
        lower=[];upper=[]
        for i in ids:
            for fan in (0,1):
                x=interval_region(i,a,b,lo,fan);y=interval_region(i,a,b,hi,fan)
                if x is not None:lower.append((i,fan,x))
                if y is not None:upper.append((i,fan,y))
        if not lower or not upper:continue
        gmin=1.e9;zmin=1.e9;worst=None;hits=[]
        for ia,fa,l in lower:
            for ib,fb,u in upper:
                g=float(np.maximum(u[0]-l[1],l[0]-u[1]).max())
                zg=float(u[0][2]-l[1][2])
                if g<gmin:gmin=g;worst=[ia,fa,ib,fb]
                zmin=min(zmin,zg)
                if g<=.05:hits.append([ia,fa,ib,fb,g])
        diag.append(dict(source_interval=[a,b],actual_changed_world_region_pairs=len(lower)*len(upper),min_conservative_world_AABB_axis_separation_m=gmin,min_conservative_world_z_separation_m=zmin,worst_source_owner_fan_pair=worst,held_sub_5cm_pairs=hits))
    assert diag
    failures=[x for x in diag if x['held_sub_5cm_pairs']]
    out=dict(scope='Continuous true recovered numeric lower/root vs upper V5 changed-surface source merge over exact native shape/owner knots. Exact old and target face intervals and both possible native polygon triangulations. Conservative bilinear source world transforms, not optical or unrelated full contact coverage.',
      species=sp,exact_original_ring_archive_sha256=RING_PINS[sp]['expected_ring_archive'],exact_original_owner_transform_archive_sha256=sha(q),
      exact_old_source_assembler_sha256=MERGE_PIN,actual_interpolant_complete_union_interval_count=len(time)-1,actual_coactive_source_world_interval_count=len(diag),
      actual_coactive_changed_world_region_pair_checks=sum(x['actual_changed_world_region_pairs']for x in diag),
      actual_smallest_conservative_world_axis_separation_m=min(x['min_conservative_world_AABB_axis_separation_m']for x in diag),
      actual_smallest_conservative_world_z_separation_m=min(x['min_conservative_world_z_separation_m']for x in diag),
      actual_disjoint_source_changed_key_payload_proof=E['rows'],continuous_world_region_details=diag,
      exact_continuous_region_merge_pass=not failures,held_overlap_intervals=len(failures),individual_old_full_collision_and_native_optics_still_held=True)
    print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
    if failures:raise SystemExit(3)
if __name__=='__main__':
    verify(Path(sys.argv[1]).resolve(),sys.argv[2])
