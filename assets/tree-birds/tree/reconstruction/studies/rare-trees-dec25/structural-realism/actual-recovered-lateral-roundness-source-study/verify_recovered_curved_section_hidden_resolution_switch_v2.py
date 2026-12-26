"""Distinct correction of V1 pathological microscopic terminal fan contacts.
Retain the exact existing 8-sided body until actual source f245, then enable
the 16-sided body exactly while BOTH body surfaces remain below true native
terrain. The original source's first f220 root emergence is unchanged; all
existing vertex coordinates and age/season schedules are unchanged.
Do not change the strict 2e-7m collision tolerance or drop any half dates.
All actual old parent/collar/other-organ tests remain held without their
missing original geometry. No native launch nor final visual claim.
"""
from verify_recovered_curved_section_physical_coverage_v1 import *
import sys

REFINE=245
def exact_interpolate(d,v,h):
    # Preserve constant adjacent native keys bit exactly, avoiding floating
    # roundoff repeated recomputation. Nonconstant intervals use exact V1 rule.
    d=np.asarray(d);h=np.asarray(h,dtype="f8")
    i=np.clip(np.searchsorted(d,h,side="right")-1,0,len(d)-2)
    result=interp(d,v,h)
    eq=(v[i]==v[i+1]).all((1,2))
    result[eq]=v[i[eq]]
    return result

def verify_one(base,sp,ax,case):
    doc,v=read_source(base,sp,ax,case);r=candidate(v)
    D=np.asarray(doc["actual_old_original_native_source_key_dates"])
    W=int(doc["actual_tiny_root_source_fully_buried_switch_frame"]);assert W==220
    assert REFINE in D
    H=np.arange(W,840.00001,.5);assert len(H)==1241 and H[-1]==840
    V=exact_interpolate(D,v,H);R=exact_interpolate(D,r,H)
    assert np.array_equal(R[:,:56],V)
    S,gpin,num_tri=soil(base,sp,R)
    sat=module(base/"native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py",SAT_PIN)
    assert sat["TOL"]==2.e-7
    body=[prepare_pairs(body_16(),j) for j in (0,1)]
    oldbody=[prepare_pairs(body_8(),j) for j in (0,1)]
    switch_i=int((REFINE-W)*2)
    b0,b1=(footprint(S,x,REFINE) for x in [V[switch_i],R[switch_i]])
    birth=footprint(S,V[0],W)
    fail=[]
    if max(b0,b1)>-.0003:fail.append({"gate":"Both original and rounded new bodies not fully buried at topology resolution switch","old_grade_m":b0,"rounded_grade_m":b1})
    if birth>-.0003:fail.append({"gate":"Existing new body birth not fully buried","grade_m":birth})
    min_area=math.inf;worst_tip=-math.inf;worst_edge=-math.inf;max_crest=-math.inf
    max_added_exposure=-math.inf;newNarrow=0;hits=0;first=None;exposed=0
    physical_geometry_cache={};count_old=0;count_new=0
    for ii,(f,stock,rounded) in enumerate(zip(H,V,R)):
        if f<REFINE:
            x=stock;setups=oldbody;tail=np.arange(48,56);count_old+=1
        else:
            x=rounded;setups=body;tail=np.r_[np.arange(48,56),np.arange(96,104)];count_new+=1
        lo,hi=S.at(x,f);delta_hi=x[:,2]-lo;delta_lo=x[:,2]-hi
        crest=float(delta_lo.max());max_crest=max(crest,max_crest)
        if f>=REFINE:
            max_added_exposure=max(max_added_exposure,float(delta_lo[56:].max()))
        if crest>.001:
            exposed+=1
            if first is None:first=float(f)
        tip=footprint(S,x[tail],f);worst_tip=max(worst_tip,tip)
        if tip>-.004:fail.append({"frame":float(f),"gate":"whole active distal cap not buried","grade_m":tip})
        for j in range(6):
            a=j*8;b=(j+1)*8;score=np.maximum(delta_hi[a:a+8],delta_hi[b:b+8])
            clear=None
            for k in np.argsort(score):
                if score[k]>2.e-7:break
                err=edge_clearance(S,x[a+k],x[b+k],f)
                if err<=2.e-7:
                    clear=err;break
            if clear is None:fail.append({"frame":float(f),"gate":"no continuous active buried entire material skin edge","segment":j})
            else:worst_edge=max(worst_edge,clear)
        k0=hasharray(x)
        g=physical_geometry_cache.get(k0)
        if g is None:
            g=[]
            for fan,q in enumerate(setups):
                t=x[q[0]];area=float(np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1).min())
                hit,n=intersection(x,q,sat)
                g.append((fan,area,hit,n))
            physical_geometry_cache[k0]=g
        for fan,area,hit,n in g:
            hits+=hit;newNarrow+=n;min_area=min(min_area,area)
            if area<=1.e-16:fail.append({"frame":float(f),"gate":"active body degenerate face","fan":fan,"double_area_m2":area})
            if hit:fail.append({"frame":float(f),"gate":"active body non-adjacent triangle SAT contacts","fan":fan,"hits":hit})
        if len(fail)>12:break
    return dict(species=sp,owner_axis=ax,source_case=case,source_file_sha256=SOURCE_PINS[sp,ax,case],
        old_candidate_body_sha256=hasharray(v),rounded_body_sha256=hasharray(r),exact_terrain_sha256=gpin,
        verified_native_shape_source_clock_dates=D.tolist(),initial_lateral_topology_switch_frame=W,
        second_curved_body_resolution_switch_frame=REFINE,
        initial_body_all_vertices_hidden_grade_upper_m=birth,
        old_body_at_refinement_hidden_grade_upper_m=b0,rounded_body_at_refinement_hidden_grade_upper_m=b1,
        original_source_all_56_positions_exact=True,original_143_parent_vertices_not_reconstructed=True,
        original_root_and_collar_topology_retained=True,
        actual_candidate_rectangle_ground_fan_triangle_counts=num_tri,actual_half_date_count_requested=len(H),
        actual_half_date_count_processed=ii+1,actual_active_old_8_sided_half_dates=count_old,
        actual_active_rounded_half_dates=count_new,actual_distinct_exact_geometry_cache_entries=len(physical_geometry_cache),
        all_source_half_dates_no_gap=ii+1==len(H),strict_existing_SAT_tolerance_m=2.e-7,
        active_body_SAT_narrow_comparisons=newNarrow,active_body_SAT_contacts=hits,
        active_body_min_triangle_double_area_m2=min_area,active_body_worst_entire_distal_cap_grade_upper_m=worst_tip,
        active_body_worst_full_longitudinal_skin_edge_grade_upper_m=worst_edge,
        active_body_max_confirmed_visible_crest_m=max_crest,max_added_midpoint_exposure_m=max_added_exposure,
        active_body_first_confirmed_exposure_half_date=first,active_body_exposed_half_dates=exposed,
        complete_active_body_exact_ground_and_self_source_gate_pass=ii+1==len(H) and not fail,
        failures=fail,old_full_root_trunk_wood_organs_and_optics_held=True,native_author_held=True)

if __name__=="__main__":
    b=Path(sys.argv[1]).resolve()
    sp,ax,case=sys.argv[2:]
    result=verify_one(b,sp,int(ax),case)
    print(json.dumps(result,indent=2))
    if not result["complete_active_body_exact_ground_and_self_source_gate_pass"]:raise SystemExit(3)
