"""Distinct real root-6 distal growth correction after the strict early cap hold.

Exact old root6 source arrays remain immutable. Only terminal rings 5 and 6
of the newly introduced lateral at its actual stored f245 key are lowered
slightly. All 143 old root parent points, true old root face/collar, proximal
five new rings, root trajectory in XY, age clock and every other original key
are unchanged. Common physical correction is derived directly from the
actual original and crest candidate terrain bound; a smoothly interpolated
curved lower tip avoids a too-shallow young distal segment. This is not a
new whole native master or weakened conservative 4mm buried cap gate.
"""
from verify_recovered_curved_section_hidden_resolution_switch_v2 import *
# The physical safety gate stays 4mm. Add 0.25mm design margin plus only
# 0.05mm float32/source interpolation reserve after solving actual terrain.
TARGET=-.00425
def required_common_bend(base):
    needs=[];witness=[]
    H=np.arange(220,840.00001,.5)
    for case in CASES:
        doc,v=read_source(base,"jac",6,case);r=candidate(v);D=np.asarray(doc["actual_old_original_native_source_key_dates"])
        V=exact_interpolate(D,v,H);R=exact_interpolate(D,r,H);S,_,_=soil(base,"jac",R)
        worst=0.;maximum=-math.inf;bad=0
        for f,x,y in zip(H,V,R):
            cap=x[48:56] if f<REFINE else y[np.r_[48:56,96:104]]
            grade=footprint(S,cap,f);maximum=max(maximum,grade)
            w=max(0.,1.-abs(f-245.)/25.)
            if grade>TARGET:
                assert w>0.,("needs correction outside the real f220-270 source interval",f,grade)
                bad+=1;worst=max(worst,(grade-TARGET)/w)
        needs.append(worst)
        witness.append(dict(case=case,strict_actual_worst_uncorrected_full_cap_grade_m=maximum,actual_half_dates_below_new_design_margin=bad,exact_required_f245_tip_centerline_lowering_m=worst))
    # One common developmental correction across the two exact root6 source cases.
    delta=max(needs)+.00005
    assert .0001<delta<.0015
    return float(delta),witness

def corrected_root6_source(base,case,delta):
    doc,v=read_source(base,"jac",6,case)
    D=np.asarray(doc["actual_old_original_native_source_key_dates"])
    i=int(np.flatnonzero(D==245)[0])
    out=v.copy()
    # Smooth distal transition: terminal centerline down delta, preceding
    # ring down only 38%, ring 4 and rest unchanged. Whole cross-section
    # is translated (no disc tilt or narrowed limbs); original xy unchanged.
    out[i,40:48,2]-=np.float32(.38*delta)
    out[i,48:56,2]-=np.float32(delta)
    changed=np.any(v!=out,axis=2)
    assert changed.sum()==16 and changed[i,40:56].all()
    assert np.array_equal(v[:,:,:2],out[:,:,:2]) and np.array_equal(v[:,:40],out[:,:40])
    assert np.array_equal(np.delete(v,i,axis=0),np.delete(out,i,axis=0))
    return doc,v,out,i

if __name__=="__main__":
    b=Path(sys.argv[1]).resolve()
    delta,w=required_common_bend(b)
    rows=[]
    for case in CASES:
        doc,v,out,i=corrected_root6_source(b,case,delta)
        r=candidate(out)
        rows.append(dict(source_case=case,source_file_sha256=SOURCE_PINS["jac",6,case],old_appended_coordinates_sha256=hasharray(v),
              corrected_appended_coordinates_sha256=hasharray(out),rounded_corrected_appended_coordinates_sha256=hasharray(r),
              actual_changed_existing_root_new_only_stored_key_index=i,actual_changed_frame=245,
              original_40_proximal_new_vertices_all_dates_exact=True,all_original_xy_exact=True,all_other_source_keys_exact=True,
              actual_target_terminal_two_ring_vertex_z_m=out[i,40:56,2].astype('f8').tolist()))
    print(json.dumps(dict(scope="Distinct actual distal geometry candidate from original root6 stored coordinate keys, following unchanged exact soil gate. Whole half-date V3 independent source/body+terrain checks pending. No original source actors or native file mutated.",
      exact_prior_root6_v2_failure_sha256="67a088bbb07c2a7df8ebb354f5604f31cef1fb2614df63775261abed5e1119e1",
      common_actual_f245_terminal_ring_down_m=delta,preceding_ring_down_m=.38*delta,source_f245_requirements=w,source_rows=rows,
      actual_native_author_held=True),indent=2))
