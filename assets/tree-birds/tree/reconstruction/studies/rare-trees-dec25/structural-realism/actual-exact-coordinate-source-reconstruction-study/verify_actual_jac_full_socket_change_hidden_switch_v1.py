"""Actual four Jac lateral roots whole removed/introduced skin switch proof.
Uses exact original source host/crest sockets and actual measured root6 distal
bend. Strict complete skin clipping on both original terrain fans, no rounded
body forced early. Existing root terminal inherited contact is not waived and
requires separate physical source correction. Native unrun.
"""
from pathlib import Path
import json,sys,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as original
from verify_actual_recovered_jac_lateral_socket_and_old_wood_focal_v1 import fan
from derive_actual_jac_hidden_initial_socket_switch_v1 import exact_max_grade
from recovered_exact_lateral_curved_sections_v1 import read_source,candidate,hasharray,body_8,body_16
from calculate_recovered_root6_distal_bend_v3 import corrected_root6_source
from verify_recovered_curved_section_physical_coverage_v1 import soil
def main(base,ax):
    assert ax in(1,2,5,6);e=original.binding(base,'jac')
    folder=base/'structural-realism/actual-recovered-lateral-roundness-source-study';case='separate_crest_and_cap_source'
    doc,x=read_source(folder.parent,'jac',ax,case)
    d,raw=e['original'][ax];host=e['lo'][ax].reshape(-1,143,3)
    assert hasharray(host)==doc['exact_old_original_root_vertices_float32_archive_sha256']
    assert hasharray(np.concatenate((host,x),1))==doc['exact_new_native_full_absolute_key_vertex_payload_sha256']
    if ax==6:
        p=folder/'ACTUAL-JAC-ROOT6-DISTAL-BEND-SOURCE-v3.json'
        assert hashlib.sha256(p.read_bytes()).hexdigest()=='ebccaa1dd1c8db6e18932efbb6825c77c7cadb7f7dc7b54ee930a9efcf05a7ef'
        _,_,x,_=corrected_root6_source(folder.parent,case,json.loads(p.read_bytes())['common_actual_f245_terminal_ring_down_m'])
    b=np.concatenate((host,x),1);n=np.concatenate((host,candidate(x)),1)
    assert np.array_equal(b,n[:,:199])
    faces=doc['actual_native_exact_root_helper_face_lists'];socket=tuple(doc['actual_original_shared_socket_quad_boundary_ids'])
    first=[np.concatenate((fan([socket],j),t[(t>=143).any(1)]))for j,t in ((j,fan(faces,j))for j in (0,1))]
    second_old=[fan(body_8(),j)for j in(0,1)];second_new=[fan(body_16(),j)for j in(0,1)]
    unique=np.unique(np.concatenate(first+second_old+second_new).reshape(-1))
    S,_,_=soil(folder.parent,'jac',n[:,unique].astype('f8'))
    rows=[]
    for f,kind in ((220,'actual_initial_welded_socket_activation'),(245,'actual_rounded_body_resolution_change')):
        old=e['sample'](d,b,f);new=e['sample'](d,n,f)
        if f==220:grade=max(exact_max_grade(S,old[t],f)for t in first)
        else:grade=max(max(exact_max_grade(S,old[t],f)for t in second_old),max(exact_max_grade(S,new[t],f)for t in second_new))
        rows.append(dict(frame=f,source_switch=kind,actual_full_removed_and_introduced_skin_upper_grade_m=grade,strict_whole_changed_surface_hidden_pass=grade<-.0003))
    result=dict(scope='Actual complete original removed socket plus introduced collar/body first activation, old and new changed full body skin second activation. Exact physical clipping, unchanged original source dates, root6 measured distal correction. Native and old existing root terminal contact gate separate.',species='jac',axis=ax,actual_original_root_archived_host_sha256=hasharray(host),actual_exact_new_source_rounded_body_sha256=hasharray(n),actual_both_full_changed_skin_hidden_switches_pass=all(r['strict_whole_changed_surface_hidden_pass']for r in rows),actual_switch_rows=rows,actual_native_file_unrun=True)
    print(json.dumps(result,indent=2))
    if not result['actual_both_full_changed_skin_hidden_switches_pass']:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),int(sys.argv[2]))
