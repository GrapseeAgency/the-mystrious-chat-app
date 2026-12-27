"""Independent efficient exact delayed-switch source decision.
The earlier v1 computes full changed-skin clipping for every contact-free
date; this version proves the exact contact-free suffix first and then tests
the earliest eligible alternate switch dates in order. Same strict contact,
old socket and both terrain fan clipping predicates. No unnecessary all-date
clipping after a valid candidate is established. One species/root per call.
"""
from pathlib import Path
import hashlib,json,sys
import numpy as np
import derive_actual_jac_hidden_initial_socket_switch_v1 as prior
from verify_actual_recovered_jac_lateral_socket_and_old_wood_focal_v1 import broad_sat,fan,SCHEDULE_PINS,SAT_PIN
from recovered_exact_lateral_curved_sections_v1 import read_source,hasharray
from calculate_recovered_root6_distal_bend_v3 import corrected_root6_source
from verify_recovered_curved_section_physical_coverage_v1 import soil
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(base,ax):
    assert ax in (1,2,5,6) and sha(prior.__file__)=='836d4f5ac9ee11e9309fae7f88b26f7e60b518f96c78a1ec6cded64836e9cead'
    e=prior.original.binding(base,'jac');folder=base/'structural-realism/actual-recovered-lateral-roundness-source-study'
    p=folder.parent/'native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py';assert sha(p)==SAT_PIN
    K={};exec(compile(p.read_bytes(),str(p),'exec'),K)
    held=Path(__file__).with_name('actual-jac-active-lateral-focal-whole-wood-v1')/f'root-{ax}.json'
    assert json.loads(held.read_bytes())['held_contact_landmarks']
    schedule=folder/('physical-switch-v3-root6-source'if ax==6 else'physical-switch-v2-source')/f'jac-root{ax}-separate_crest_and_cap_source.json'
    assert sha(schedule)==SCHEDULE_PINS[ax]
    doc,x=read_source(folder.parent,'jac',ax,'separate_crest_and_cap_source')
    d,raw=e['original'][ax];host=e['lo'][ax].reshape(-1,143,3)
    assert hasharray(host)==doc['exact_old_original_root_vertices_float32_archive_sha256']
    assert hasharray(np.concatenate((host,x),axis=1))==doc['exact_new_native_full_absolute_key_vertex_payload_sha256']
    if ax==6:
        p=folder/'ACTUAL-JAC-ROOT6-DISTAL-BEND-SOURCE-v3.json';assert sha(p)=='ebccaa1dd1c8db6e18932efbb6825c77c7cadb7f7dc7b54ee930a9efcf05a7ef'
        _,_,x,_=corrected_root6_source(folder.parent,'separate_crest_and_cap_source',json.loads(p.read_bytes())['common_actual_f245_terminal_ring_down_m'])
    stock=np.concatenate((host,x),axis=1)
    faces=doc['actual_native_exact_root_helper_face_lists'];fs=[fan(faces,m)for m in(0,1)]
    socket=tuple(doc['actual_original_shared_socket_quad_boundary_ids'])
    cs=[np.concatenate((fan([socket],m),t[(t>=143).any(1)]))for m,t in enumerate(fs)]
    unique=np.unique(np.concatenate(cs).reshape(-1));S,_,_=soil(folder.parent,'jac',stock[:,unique].astype('f8'))
    dates=np.arange(220,245.0001,.5);rows=[]
    for f in dates:
        v=e['sample'](d,stock,f);contacts=checks=0
        for t in fs:
            c,h=broad_sat(v,t,v,t,K,True);contacts+=len(h);checks+=c
        rows.append(dict(frame=float(f),actual_complete_welded_host_and_body_self_contact_count=contacts,actual_narrow_checks=checks))
    suffix=next((j for j in range(len(rows))if not any(q['actual_complete_welded_host_and_body_self_contact_count']for q in rows[j:])),None)
    attempts=[];chosen=None
    if suffix is not None:
        for r in rows[suffix:]:
            f=r['frame']
            if f>=245:break
            v=e['sample'](d,stock,f);grade=max(prior.exact_max_grade(S,v[t],f)for t in cs)
            passed=grade<-.0003
            attempts.append(dict(frame=f,exact_entire_changed_skin_and_removed_socket_upper_grade_m=grade,contact_free_suffix_proven=True,strict_hidden_switch_pass=passed))
            if passed:chosen=f;break
    # Full untouched original root host remains in source prior to selected
    # activation, no artificial pre-cut hole or hidden new root.
    oldface=[K['indices'](13,11,m)for m in (0,1)];before=[]
    if chosen is not None:
        for r in rows:
            f=r['frame']
            if f>=chosen:break
            v=e['sample'](d,host,f);hits=checks=0
            for t in oldface:
                c,h=broad_sat(v,t,v,t,K,True);hits+=len(h);checks+=c
            before.append(dict(frame=f,actual_original_uncut_host_self_contacts=hits,actual_narrow_checks=checks))
    result=dict(scope="Actual Jac delayed first lateral socket source switch decision. Every original tiny welded host/body strict halfdate contact check f220–245 retained. Earliest suffix-free candidate uses exact full changed-skin and removed socket clipping below both real soil fans; original uncut host until selected date independently checked. No new geometry or native acceptance.",
        species="jac",axis=ax,actual_original_held_focal_sha256=sha(held),actual_original_body_schedule_sha256=sha(schedule),
        actual_first_contact_free_suffix_date=None if suffix is None else rows[suffix]['frame'],actual_candidate_delayed_initial_switch=chosen,
        actual_hidden_switch_candidate_pass=chosen is not None and all(q['actual_original_uncut_host_self_contacts']==0 for q in before),
        source_contact_halfdate_rows=rows,source_hidden_switch_clipping_attempts=attempts,actual_retained_uncut_host_pre_switch_checks=before)
    print(json.dumps(result,separators=(',',':')))
    if not result['actual_hidden_switch_candidate_pass']:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),int(sys.argv[2]))
