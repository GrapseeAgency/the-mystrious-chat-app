"""Exact entire removed and introduced skin proof for both Silk topology gates.
Previously body-only grade was certified; this independently includes actual
old socket boundary and every introduced collar triangle at first switch, and
old/new body faces changed by 8→16 rounding at second switch. Both terrain
face fans under exact original pressure calendar. No native or optic claim.
"""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as original
from verify_actual_recovered_jac_lateral_socket_and_old_wood_focal_v1 import fan
from derive_actual_jac_hidden_initial_socket_switch_v1 import exact_max_grade
from recovered_exact_lateral_curved_sections_v1 import read_source,candidate,topology,hasharray,body_8,body_16
from verify_recovered_curved_section_physical_coverage_v1 import soil
def main(base):
    e=original.binding(base,'silk');folder=base/'structural-realism/actual-recovered-lateral-roundness-source-study'
    ax=3;case='separate_crest_and_cap_source';doc,x=read_source(folder.parent,'silk',ax,case)
    d,raw=e['original'][ax];host=e['lo'][ax].reshape(-1,143,3)
    assert hasharray(host)==doc['exact_old_original_root_vertices_float32_archive_sha256']
    b=np.concatenate((host,x),1);n=np.concatenate((host,candidate(x)),1)
    assert hasharray(b)==doc['exact_new_native_full_absolute_key_vertex_payload_sha256']
    assert np.array_equal(b,n[:,:199])
    S,_,_=soil(folder.parent,'silk',n.astype('f8'));faces=doc['actual_native_exact_root_helper_face_lists']
    socket=tuple(doc['actual_original_shared_socket_quad_boundary_ids'])
    first=[np.concatenate((fan([socket],j),t[(t>=143).any(1)]))for j,t in ((j,fan(faces,j))for j in (0,1))]
    second_old=[fan(body_8(),j)for j in (0,1)];second_new=[fan(body_16(),j)for j in (0,1)]
    rows=[]
    for f,kind in ((220,'actual_initial_welded_socket_activation'),(245,'actual_rounded_body_resolution_change')):
        old=e['sample'](d,b,f);new=e['sample'](d,n,f)
        if f==220:grade=max(exact_max_grade(S,old[t],f)for t in first)
        else:grade=max(max(exact_max_grade(S,old[t],f)for t in second_old),max(exact_max_grade(S,new[t],f)for t in second_new))
        rows.append(dict(frame=f,source_switch=kind,actual_full_removed_and_introduced_skin_upper_grade_m=grade,strict_whole_changed_surface_hidden_pass=grade<-.0003))
    result=dict(scope='Actual complete Silk original removed socket + new collar/body first activation; old and new full rounded skin second activation, exact pressure terrain fans with polygon clipping. Native switch implementation and optics unrun.',species='silk',exact_original_host_archive_sha256=hasharray(host),exact_original_stock_archive_sha256=hasharray(b),actual_rounded_candidate_archive_sha256=hasharray(n),actual_both_full_changed_skin_hidden_switches_pass=all(r['strict_whole_changed_surface_hidden_pass']for r in rows),actual_switch_rows=rows)
    print(json.dumps(result,indent=2))
    if not result['actual_both_full_changed_skin_hidden_switches_pass']:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve())
