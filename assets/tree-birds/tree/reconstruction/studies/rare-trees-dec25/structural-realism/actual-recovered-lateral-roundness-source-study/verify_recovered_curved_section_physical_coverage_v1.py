"""Exact archived geometry ground/contact test. Both real terrain fan choices
and old Bezier pressure chronology. No native body source recovered, so
unavailable old 143 vertices, old root/trunk, branch and organ contacts
are deliberately excluded/held. Tests full half dates, existing body and
rounded body, and all newly recovered Jac lateral pairs' entire continuous
interval envelopes. Never licenses actual native author alone.
"""
from recovered_exact_lateral_curved_sections_v1 import *
import itertools,sys

LATERAL="actual-welded-lateral-root-emergence-source-study"
PINS={
  "jac":("derive_actual_welded_lateral_root_source_plan_v4.py","27619461511ee53cdf2a17ca670250a5a16f426ab1eab1007abf0da09f49e384","welded_existing_root_lateral_geometry_kernel_v3.py","ea09088df895d1665d72552962733abc8f7e86294ff374ef280af2bea130662e","b7f990f6f12a238de26e41ed4e2d59b9a95fa7883f81292a1084762fa604c352"),
  "silk":("derive_actual_welded_lateral_root_source_plan_v6_silk_transport.py","77f1f1d544798df042fe96de0dcf2e3ea49944fee447eefa4a08fb72fad85f91","welded_existing_root_lateral_geometry_kernel_v5.py","99856707b97fe5b1b48a7e57062129434a5c7bf0639ebfd7bc458916b4364f39","20448fd302cd2aa0de44dceb1103298c34cbc2f42b66f2b8ee54135adeb516aa")}
OPAQUE="1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798"
SAT_PIN="17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8"
def module(p,hash=None):
    if hash:assert digest(p)==hash
    d={"__name__":"archived_exact_source_module"}
    exec(compile(p.read_bytes(),p.name,"exec"),d)
    return d

def soil(base,sp,vertices):
    plan,pin,kk,kpin,gpin=PINS[sp]
    p=base/LATERAL/"exact-original-ground-payload-attempt1"/f"{sp}.json"
    assert digest(p)==gpin
    gp=json.loads(p.read_bytes())
    P=module(base/LATERAL/plan,pin)
    K=module(base/LATERAL/kk,kpin)
    U=module(base/"jacaranda-v33-opaque-continued-bed-study/opaque_continued_bed_kernel.py",OPAQUE)
    S=P["Soil"](gp,U,K)
    # Exact restriction for every intersectible point/edge/cap, on complete
    # archived source-key rectangle and therefore every interpolated point.
    # No terrain simplification or resampling.
    lo=vertices[:,:,:2].min((0,1));hi=vertices[:,:,:2].max((0,1))
    output=[]
    for a,b,c,den,z,dz in S.rows:
        xy=np.stack([a,a+b,a+c],axis=1)
        keep=np.all((xy.min(1)<=hi+1.e-8)&(xy.max(1)>=lo-1.e-8),axis=1)
        assert keep.any()
        output.append(tuple(q[keep] for q in (a,b,c,den,z,dz)))
    S.rows=output
    return S,gpin,[len(row[0]) for row in output]

def edge_clearance(S,u,v,f):
    """Exact piecewise affine skin-ground clip across both real ground fans.
    Check the entire projected material edge, not just its endpoints."""
    w=S.weights[int(round((f-1)*2))];answer=[]
    for a,b,c,den,z,dz in S.rows:
        pts=np.stack([u[:2],v[:2]]);q=pts[:,None,:]-a[None]
        x=(q[:,:,0]*c[:,1]-q[:,:,1]*c[:,0])/den
        y=(b[:,0]*q[:,:,1]-b[:,1]*q[:,:,0])/den
        A=np.stack([x,y,1.-x-y],axis=-1);h0=A[0];sl=A[1]-h0;eps=1.e-10
        bad=np.any((abs(sl)<1.e-14)&(h0<-eps),axis=1)
        t=(-eps-h0)/np.where(abs(sl)<1.e-14,1.,sl)
        lo=np.maximum(0.,np.where(sl>1.e-14,t,-np.inf).max(1))
        hi=np.minimum(1.,np.where(sl<-1.e-14,t,np.inf).min(1))
        ke=(lo<=hi)&~bad;assert np.any(ke)
        l=lo[ke];h=hi[ke];zz=z[ke]+w*dz[ke]
        z0=zz[:,0]+x[0,ke]*(zz[:,1]-zz[:,0])+y[0,ke]*(zz[:,2]-zz[:,0])
        z1=zz[:,0]+x[1,ke]*(zz[:,1]-zz[:,0])+y[1,ke]*(zz[:,2]-zz[:,0])
        d0=u[2]-z0;d1=(v[2]-u[2])-(z1-z0)
        cover=0.
        for j in np.argsort(l):
            assert l[j]<=cover+2.e-7
            cover=max(cover,float(h[j]))
        assert cover>=1.-2.e-7
        answer.append(float(max((d0+l*d1).max(),(d0+h*d1).max())))
    return max(answer)

def footprint(S,v,f):
    w=S.weights[int(round((f-1)*2))]
    lo=v[:,:2].min(0);hi=v[:,:2].max(0);ans=[]
    for a,b,c,den,z,dz in S.rows:
        xy=np.stack([a,a+b,a+c],axis=1)
        keep=np.all((xy.min(1)<=hi+1.e-9)&(xy.max(1)>=lo-1.e-9),axis=1)
        assert keep.any()
        ans.append(float((z[keep]+w*dz[keep]).min()))
    return float(v[:,2].max()-min(ans))

def prepare_pairs(faces,fan):
    q=tri(faces,fan);assert np.min(q)>=0
    a,b=np.triu_indices(len(q),1)
    keep=~np.any(q[a,:,None]==q[b,None,:],axis=(1,2))
    return q,a[keep],b[keep]

def intersection(v,setup,sat):
    q,a,b=setup;A=v[q]
    l=A.min(1);h=A.max(1);eps=sat["TOL"]
    keep=np.all((l[a]<=h[b]+eps)&(l[b]<=h[a]+eps),axis=1)
    ia=a[keep];ib=b[keep]
    if not len(ia):return 0,0
    aa=A[ia];bb=A[ib]
    valid=(np.linalg.norm(np.cross(aa[:,1]-aa[:,0],aa[:,2]-aa[:,0]),axis=1)>1.e-18)&(np.linalg.norm(np.cross(bb[:,1]-bb[:,0],bb[:,2]-bb[:,0]),axis=1)>1.e-18)
    return int(sat["sat"](aa[valid],bb[valid]).sum()),int(valid.sum())

def continuous_separation(a,b):
    """Linear native shape-key interpolation implies all source body points
    are contained in the convex endpoint AABB of every complete interval.
    A strictly positive per-interval separating coordinate is a proof over
    the continuous interval, not a sampled contact estimate."""
    amin=np.minimum(a[:-1],a[1:]).min(1);amax=np.maximum(a[:-1],a[1:]).max(1)
    bmin=np.minimum(b[:-1],b[1:]).min(1);bmax=np.maximum(b[:-1],b[1:]).max(1)
    return np.maximum(bmin-amax,amin-bmax).max(1)

def primary_one(base,sp,ax,case):
    doc,v=read_source(base,sp,ax,case)
    r=candidate(v)
    D=doc["actual_old_original_native_source_key_dates"]
    switch=doc["actual_tiny_root_source_fully_buried_switch_frame"]
    H=np.arange(switch,840.00001,.5)
    V=interp(D,v,H);R=interp(D,r,H)
    assert np.array_equal(R[:,:56],V)
    S,gpin,num_tri=soil(base,sp,R)
    sat=module(base/"native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py",SAT_PIN)
    body=[prepare_pairs(body_16(),j) for j in (0,1)]
    oldbody=[prepare_pairs(body_8(),j) for j in (0,1)]
    faces=topology(doc)
    whole_birth=footprint(S,R[0],switch)
    min_area=math.inf;worst_tip=-math.inf;worst_edge=-math.inf;max_crest=-math.inf
    old_hit=0;new_hit=0;old_narrow=0;new_narrow=0;first=None;exposed_dates=0;fail=[]
    assert len(H)==1241
    for ii,(f,x,y) in enumerate(zip(H,V,R)):
        # Existing source 8-side paths remain in new body exactly. For each
        # span use the axial old-material skin-edge index with best full
        # terrain clearance; no merely point-only proof.
        lo,hi=S.at(y,f)
        delta_hi=y[:,2]-lo;delta_lo=y[:,2]-hi
        crest=float(delta_lo.max());max_crest=max(crest,max_crest)
        if crest>.001:
            exposed_dates+=1
            if first is None:first=float(f)
        tail=np.r_[np.arange(48,56),np.arange(96,104)]
        tip=footprint(S,y[tail],f);worst_tip=max(worst_tip,tip)
        if tip>-.004:fail.append({"frame":float(f),"gate":"entire rounded terminal cap not buried under exact terrain","grade_m":tip})
        for j in range(6):
            score=np.maximum(delta_hi[j*8:(j+1)*8],delta_hi[(j+1)*8:(j+2)*8])
            result=None
            for k in np.argsort(score):
                if score[k]>2.e-7:break
                clear=edge_clearance(S,y[j*8+k],y[(j+1)*8+k],f)
                if clear<=2.e-7:
                    result=clear
                    break
            if result is None:fail.append({"frame":float(f),"gate":"no fully buried continuous old longitudinal material edge","segment":j})
            else:worst_edge=max(worst_edge,result)
        for fan,(set0,set1) in enumerate(zip(oldbody,body)):
            q=set1[0];tt=y[q]
            area=float(np.linalg.norm(np.cross(tt[:,1]-tt[:,0],tt[:,2]-tt[:,0]),axis=1).min())
            min_area=min(min_area,area)
            if area<=1.e-16:fail.append({"frame":float(f),"gate":"new body triangle degenerate","fan":fan,"double_area_m2":area})
            h0,n0=intersection(x,set0,sat);h1,n1=intersection(y,set1,sat)
            old_hit+=h0;new_hit+=h1;old_narrow+=n0;new_narrow+=n1
            if h0 or h1:fail.append({"frame":float(f),"gate":"nonadjacent body self-contact under exact existing SAT tolerance","fan":fan,"old_contact_count":h0,"rounded_contact_count":h1})
        if len(fail)>12:break
    if whole_birth>-.0003:fail.append({"frame":switch,"gate":"all archived NEW body vertices above burial bound","grade_m":whole_birth})
    return dict(species=sp,owner_axis=ax,source_case=case,source_input_sha256=SOURCE_PINS[sp,ax,case],
      candidate_new_only_float32_sha256=hasharray(r),source_terrain_sha256=gpin,
      exact_source_ground_fans_candidate_rectangle_triangle_counts=num_tri,
      source_half_date_range=[float(H[0]),float(H[-1])],source_half_dates_processed=ii+1,source_half_dates_requested=len(H),
      source_actual_old_56_vertices_and_clock_retained=True,exact_source_body_closed_candidate_topology=len(faces),
      earliest_full_new_body_grade_upper_m=whole_birth,existing_four_socket_vertices_not_reconstructed=True,
      worst_new_body_entire_terminal_cap_grade_upper_m=worst_tip,
      worst_preserved_unbroken_longitudinal_edge_grade_clearance_m=worst_edge,
      actual_max_rounded_body_crest_above_grade_m=max_crest,first_actual_exposed_date=first,exposed_dates=exposed_dates,
      source_new_body_min_triangle_double_area_m2=min_area,old_body_narrow_comparisons=old_narrow,new_body_narrow_comparisons=new_narrow,
      old_body_SAT_contacts=old_hit,new_body_SAT_contacts=new_hit,
      physical_body_and_terrain_gate_pass=ii+1==len(H) and not fail,failures=fail,
      old_whole_tree_and_collar_seat_unverified=True,native_author_held=True)

def pairs(base):
    rows=[]
    for case in CASES:
        data={}
        for ax in (1,2,5,6):
            doc,v=read_source(base,"jac",ax,case);r=candidate(v);D=np.asarray(doc["actual_old_original_native_source_key_dates"])
            data[ax]=(D[D>=220],r[D>=220])
        for a,b in itertools.combinations(data,2):
            da,va=data[a];db,vb=data[b];assert np.array_equal(da,db)
            s=continuous_separation(va.astype("f8"),vb.astype("f8"))
            rows.append(dict(jac_owner_pair=[a,b],case=case,interval_count=len(s),smallest_strict_axis_separation_m=float(s.min()),all_new_body_intervals_continuously_separated=bool(s.min()>2.e-7)))
    return rows

if __name__=="__main__":
    base=Path(sys.argv[1]).resolve()
    if sys.argv[2]=="pairs":
        print(json.dumps({"scope":"New body only. Entire source-key intervals via separating convex endpoint AABB; original parent/collar wood excluded.","pairs":pairs(base)},indent=2))
    else:
        _,sp,ax,case=sys.argv[1:]
        result=primary_one(base,sp,int(ax),case)
        print(json.dumps(result,indent=2))
        if not result["physical_body_and_terrain_gate_pass"]:raise SystemExit(3)
