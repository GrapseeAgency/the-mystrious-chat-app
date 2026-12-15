"""Compare native saved scenes and inherited physical readbacks, not catalogue claims."""
import sys,hashlib,json
from pathlib import Path as P
a=P(sys.argv[1]);b=P('.')
def h(path):
    with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(path):return json.loads(path.read_text())
assert h(a/'SHA256SUMS')=='dab75fdb6fe662e2bd894b4c9042a04761f88fea43e1991c9db548def75c7210'
before=read(a/'verified.json');after=read(b/'verified.json')
u=h(a/'Wisteria-Fuyume.blend');v=h(b/'Wisteria-Sprig.blend')
assert u=='7ce6864f5b43df63ab98b27af185ed943d72055659dfb7540cc933a0cf67aed8'==before['sha256']
assert v==after['sha256']==read(b/'repack-check.json')['master_sha256']
assert after['source_blob']=='d0cbc49eb426dee9e340335565a6058455c0ff9c'
report={'source_SHA256':u,'current_SHA256':v,'first_527':h(b/'primary-growth.csv')}
assert report['first_527']==h(a/'primary-growth.csv')
ids=[read(b/(tag+'-identity.json'))for tag in ('fuyume','sprig')]
assert [obj['master_sha256']for obj in ids]==[u,v]
for kind in ('identity','seats'):
    assert h(a/('fuyume-'+kind+'.json'))==h(b/('fuyume-'+kind+'.json'))
for k in ('hashes','counts'):
    d1=ids[0][k];d2=ids[1][k]
    print('Readback',k, sorted(q for q in d1 if d1[q]!=d2.get(q)),flush=True)
    assert d1==d2,k
report['native_signatures']=ids[1]['hashes']
for k in ('active_mesh_objects','arm_births','v10_objects','adult_leaflet_range','plant_objects','primary_roots','native_frame_range'):assert before[k]==after[k],k
assert set(before['frames'])==set(after['frames'])
changes=[];m=[];old_hits=[];new_hits=[]
for f,r in before['frames'].items():
    q=after['frames'][f]
    for k in ('counts','training_laterals_before_cut','crown_arms','compound_leaves','primary_diameter_mm_at_84mm'):assert r[k]==q[k],(f,k)
    dx=[round((new-old)*size,4)for new,old,size in zip(q['insets']['21'],r['insets']['21'],(752,1483,752,1483))]
    m.extend(map(abs,dx))
    diffs=sorted(set(q['text_box_vertex_hits'])^set(r['text_box_vertex_hits']))
    if r['text_box_vertex_hits']:old_hits.append(int(f))
    if q['text_box_vertex_hits']:new_hits.append(int(f))
    if max(map(abs,dx))or diffs:changes.append({'frame':int(f),'profile_insets_px_LTRB_change':dx,'changed_mask_vertices_by_object':diffs})
report.update(compared=len(after['frames']),old_control_vertex_overlays=old_hits,current_control_vertex_overlays=new_hits,
              maximum_abs_inset_change_px=max(m),differences=changes,arm_births=after['arm_births'])
assert max(m)<4. and 726 not in new_hits
print('Profile, primary matched',report['compared'],max(m),len(new_hits),flush=True)
reports={}
for prior,current,which in [
 ('fuyume-runners','sprig-runners','shoots leaves intersections'),
 ('fuyume-pinna','sprig-pinna','objects distinct_meshes mesh_keys leaflets leaf_and_shape_identity shape_calendars shaft_rings blade_starts key_quad_cells opposing_key_quads unfolding_quad_cells opposing_unfolding_quads'),
 ('fuyume-stations','sprig-stations','terminal_rings_checked surfaces'),
 ('air-check','air-check','linked_florets distinct_original_sprays attachment_last_frame airborne_frames'),
 ('blade-checks','blade-checks','unique_meshes unique_blades total_leaflets_across_all_leaf_objects stalk_socket_checks_all_keys'),
 ('attachment-check','attachment-check','pedicels inherited_pairs opening_travel_frames_both_springs'),
 ('wood-check','wood-check','ridges total_seating_checks'),
 ('cutting-checks','cutting-checks','contact_leaves counts_frame_attached_cast_litter checked_pose_range')]:
    x=read(a/(prior+'.json'));y=read(b/(current+'.json'))
    assert x.get('master',x.get('master_sha256'))==u
    assert y.get('master',y.get('master_sha256'))==v
    for k in which.split():assert x[k]==y[k],(prior,current,k)
    reports[current]=which.split()
report['additional_matching_measures']=reports
old,new=[read(b/(tag+'-seats.json'))for tag in ('fuyume','sprig')]
assert [obj['master_sha256']for obj in (old,new)]==[u,v]
for k in ('nursery','runners'):
    assert old[k]['sampled_visible_by_frame']==new[k]['sampled_visible_by_frame']
    assert old[k]['nodes_sampled']==new[k]['nodes_sampled']
    projection=[t['visible_bundle_face_samples_against_own_surface'] for t in new[k]['optics']]
    report[k]={'checked_poses':new[k]['visible_poses'],'old_unconfirmed':old[k]['unconfirmed'],'new_unconfirmed':new[k]['unconfirmed'],
        'macro_samples_with_visible_trace_against_own_surface':sum(1 for n in projection if n>0),'macro_sample_poses':len(projection)}
    assert max(projection)>0,(k,projection)
    print(k,report[k],flush=True)
report['scope']='Matching frames of the same 1,092-frame Japanese wisteria. The native signature domain is documented in sprig-identity.json; bud surface and scale geometry, study optics, growth-dependent down on leaflets and light response intentionally differ. The display comparison uses control-vertex bounds rounded by both audits and is not a full-resolution collision test.'
(b/'lineage.json').write_text(json.dumps(report,indent=2))
