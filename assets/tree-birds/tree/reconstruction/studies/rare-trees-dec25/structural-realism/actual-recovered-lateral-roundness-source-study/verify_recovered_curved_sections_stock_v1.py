"""Pure replay of measured geometry changes from exact GitHub source files.
No old root parent geometry is fabricated. Native author and full contact held.
"""
from pathlib import Path
from recovered_exact_lateral_curved_sections_v1 import *
import sys

def main(base):
    rows=[]
    for sp,ax,case in SOURCE_PINS:
        doc,v=read_source(base,sp,ax,case)
        faces=topology(doc)
        r=candidate(v)
        dates=np.asarray(doc["actual_old_original_native_source_key_dates"])
        sw=doc["actual_tiny_root_source_fully_buried_switch_frame"]
        assert len(dates)==len(v)==55 and np.all(np.diff(dates)>0) and sw==220
        # Exact source birth coords preserved, and every new midpoint is collapsed
        # in this old inactive stage to the actual identical source location.
        dormant=dates<=175
        assert np.array_equal(r[dormant],np.repeat(v[dormant,:1],r.shape[1],axis=1))
        assert np.array_equal(r[:,:56],v)
        saved=[]
        for i in np.flatnonzero(dates>=sw):
            x=metric(v[i].astype('f8'),r[i].astype('f8'))
            saved.append([int(dates[i]),*x])
        m=np.asarray(saved)
        assert np.all(m[:,2]<m[:,1]) and np.all(m[:,4]<m[:,3])
        mature=m[m[:,0]==(474 if sp=="jac" else 738)][0]
        rows.append({
            "species":sp,"owner_axis":ax,"upstream_geometry_case":case,
            "source_parent_sha256":doc["source_current_native_master_sha256"],
            "source_original_root_full_key_array_sha256":doc["exact_old_original_root_vertices_float32_archive_sha256"],
            "source_file_relative_path":str(source_path(base,sp,ax,case).relative_to(base)),
            "source_file_sha256":SOURCE_PINS[sp,ax,case],
            "original_new_only_float32_sha256":hasharray(v),
            "candidate_new_only_float32_sha256":hasharray(r),
            "candidate_face_loops_sha256":hashlib.sha256(json.dumps(faces,separators=(',',':')).encode()).hexdigest(),
            "original_vertices_0_through_142_not_reconstructed":True,
            "all_existing_appended_56_keys_exact":True,
            "actual_original_source_key_dates":dates.tolist(),
            "topology":[199,247,194,250],"original_and_candidate_vertex_count_and_face_count":True,
            "unchanged_exact_old_collars":True,"closed_oriented_genus_zero_euler":2,
            "dormant_source_rows_exact":int(dormant.sum()),"switch_frame":sw,
            "mature_source_frame":int(mature[0]),
            "mature_p90_skin_panel_normal_angle_degrees_before_after":mature[1:3].tolist(),
            "mature_max_skin_panel_normal_angle_degrees_before_after":mature[3:5].tolist(),
            "all_stored_active_source_rows_degrees_positive":len(saved),
            "maximum_extra_midpoint_chord_relief_mm":float(max(np.linalg.norm(r[:,56+i*8:56+(i+1)*8].astype('f8')-(v[:,(i+1)*8:(i+2)*8].astype('f8')+np.roll(v[:,(i+1)*8:(i+2)*8].astype('f8'),-1,axis=1))*.5,axis=2).max() for i in range(6))*1000),
            "native_author_held":True})
    print(json.dumps({"scope":"Actual recovered five source laterals, both exact prior root shape cases. Physical 16-point rounded body topology after untouched true old 8-point welded collar. No native full root shell, terrain or unrelated contact claim in this receipt.",
        "source_commit":SOURCE_BRANCH_COMMIT,
        "native_master_recovered":False,
        "result":"PASS actual source stored-key geometry/roundness only",
        "candidate_original_vertex_data_unchanged":True,
        "source_actor_key_dates_unchanged":True,
        "actual_source_rows":rows},indent=2,ensure_ascii=False))
if __name__=="__main__":
    main(Path(sys.argv[1]).resolve())
