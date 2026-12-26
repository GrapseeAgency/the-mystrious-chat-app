"""Pure exact disjoint combination of Maple V23 source root closure and V14
real persistent early crown growth. Starting source is the same actual V11
wood in V12; no topology rebuild or alteration of annual organs. Verify
changed vertex/triangle support disjoint, all prior 366-frame root/branch
and existing leaf station gates compose independently. No native launch.
"""
import sys,json,hashlib
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
V11='e80fac8c82ca68e5a26c05452dd0ce3ab4ff1e6881b419b1c66c23a8264deb54';W11='e85a6ff1911ed4d5c66164ad7ade0a96aa5691ad839552f4aa002604fa771a52';F11='d6a3e3854d6a006f19416c80fe032614d2ee314240bcef5611af570b5c4005f2'
P14='95a847ca4147d02236ff52b4589e1ab18bc4d41f3599638df8d60fffee98baee';I14='86349989cfff52270ef514f75ee941d3d9e80a18cf09040b4b81102e0c000f29';W14='48a75f1dede0f14c543626d7d57b4a805125217b8a46aca25a96e2de048f4879';L14='1dc951f09e21f32e31b7144fc645c4b60279be2be1f8670d2ca3adcd37438fb0'
P23='8535f25739501d54c67120f4a1c93dcd3573ade493d10e025e312713f9c09935';W23='ab4ff17c8dc3db0d7fc3373b9efb92b53e759eba2d2c3b725f7172a3f4b8b1d4';C23='a7872eabcdcdc2e1399e0c84b4d6c4e996395aa20770685aeac9f447334585a8';G23='44cf64845136028b38bedb69583f36a5cd494445fe6d917638d56ed2ea2ca9f8'
def H(x):return hashlib.sha256(x).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(out):
    assert not out.exists()
    b=BASE/'japanese-maple/v11-native-expectations';g=BASE/'japanese-maple/persistent-growth-transport-study-v1';r=BASE/'japanese-maple/v13-curved-root-rib-v23-expectations'
    for p,h in [(b/'wood-poses.f32',W11),(b/'wood-faces.json',F11),(g/'source-proof.json',P14),(g/'intermediate-source-proof.json',I14),(g/'wood-poses.f32',W14),(g/'original-leaf-poses.f32',L14),(r/'source-proof.json',P23),(r/'root-curved-poses.f32',W23),(r/'root-rest-bark-chart.f32',C23),(r/'root-rest-grade.f32',G23)]:assert disk(p)==h
    a=json.loads((g/'source-proof.json').read_bytes());i=json.loads((g/'intermediate-source-proof.json').read_bytes());rst=json.loads((r/'source-proof.json').read_bytes())
    assert a['actual_source_correction_ready_for_native_review']and i['actual_actual_source_intermediate_geometry_candidate_ready_for_review'] and i['actual_new_inverted_nontrivial_faces_all_frames']==i['actual_new_collapsed_nontrivial_faces_all_frames']==i['actual_candidate_arc_contractions_over0p5mm']==0 and i['actual_opening_same_host_leaf_contact_witnesses']==76640
    assert rst['actual_source_curved_root_candidate_ready_for_native_review'];q=rst['actual_full_native_original_linear_growth_clock_source_checks'];assert q['actual_new_nonpositive_projected_top_triangles']==q['actual_nontrivial_new_collapse_count']==q['actual_all_sampled_root_points_below_closed_original_floor']==q['actual_all_sampled_root_points_outside_fixed_underground_outer_fan']==0
    read=lambda p:np.fromfile(p,'<f4').reshape(15,53505,3)
    original=read(b/'wood-poses.f32');upper=read(g/'wood-poses.f32');root=read(r/'root-curved-poses.f32')
    u=np.any(upper!=original,axis=(0,2));v=np.any(root!=original,axis=(0,2));assert not np.any(u&v) and not np.any(v[:51512]) and np.any(v[51512:]);assert np.array_equal(upper[-1],original[-1])
    faces=json.loads((b/'wood-faces.json').read_bytes());F=np.asarray([tuple((f[0],f[j],f[j+1]))for f in faces for j in range(1,len(f)-1)],'i4');uf=np.any(u[F],axis=1);rf=np.any(v[F],axis=1);assert not np.any(uf&rf)
    merge=original.copy();merge[:,u]=upper[:,u];merge[:,v]=root[:,v];assert np.array_equal(merge[:,~(u|v)],original[:,~(u|v)])and np.array_equal(merge[:,u],upper[:,u])and np.array_equal(merge[:,v],root[:,v])and np.array_equal(merge[-1],root[-1])
    assert np.array_equal(merge[:,F[uf]],upper[:,F[uf]]) and np.array_equal(merge[:,F[rf]],root[:,F[rf]]) and np.array_equal(merge[:,F[~(uf|rf)]],original[:,F[~(uf|rf)]])
    raw=merge.tobytes();r0=dict(scope='Strict pure disjoint additive merge from same actual V11 wood retained in V12. Source root and early crown/leaf biological correction each exact, no intersecting changed source faces. No actual native/visual acceptance.',source_actual_V11_native_sha256=V11,source_V14_exact_source_sha256=P14,source_V14_exact_366_frame_proof_sha256=I14,source_V23_exact_root_366_frame_proof_sha256=P23,actual_whole_same_53505_vertex_49971_face_wood_lineage=True,actual_exact_upper_changed_wood_vertices=int(u.sum()),actual_exact_root_changed_generated_wood_vertices=int(v.sum()),actual_disjoint_upper_root_changed_vertices=True,actual_exact_upper_changed_triangle_count=int(uf.sum()),actual_exact_root_changed_triangle_count=int(rf.sum()),actual_zero_shared_changed_triangle_count=int(np.sum(uf&rf)),actual_all_old_unaffected_source_faces_15_shapes_byte_exact=True,actual_all_independent_root_and_crown_source_faces_equal_each_verified_candidate_exactly=True,actual_all_existing_V14_76640_early_leaf_source_contacts_unchanged_by_root_only_merge=True,actual_all_V23_1007400_source_root_positive_triangle_witnesses_unchanged_by_crown_merge=True,actual_native_prior_V12_adult_source_and_full_flight_acceptance_required=True,actual_mature_root_candidate_exact_all_upper_mature_original_source_preserved=True,actual_exact_trunk_candidate_fields_from_V23=dict(bark_metric_chart_sha256=C23,rest_height_above_grade_sha256=G23),actual_exact_old_first_life_leaf_source_from_V14_sha256=L14,actual_native_or_visual_acceptance=False,local_combined_exact_wood_cache=dict(name='root-and-persistent-growth-combined-wood-poses.f32',bytes=len(raw),sha256=H(raw)))
    out.mkdir(mode=0o700)
    with(out/r0['local_combined_exact_wood_cache']['name']).open('xb')as f:f.write(raw)
    p=out/'source-proof.json'
    with p.open('x')as f:json.dump(r0,f,sort_keys=True,indent=2);f.write('\n')
    print(disk(p),p.stat().st_size,json.dumps(r0,sort_keys=True))
if __name__=='__main__':assert len(sys.argv)==2;main(Path(sys.argv[1]))
