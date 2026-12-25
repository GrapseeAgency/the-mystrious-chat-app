"""E6 existing native master: composable exact independent proof only.
Five separate unchanged 75s guarded stock scopes; no author/save/render.
Each accepted scope binds exact same local immutable master and receipt chain.
"""
import sys,json,hashlib,math
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
sys.path.insert(0,str(BASE/'e6-saved-source-reopen-v1'));sys.path.insert(0,str(BASE/'eucalyptus-e6-structural-v1'))
from e6_author_cached_legacy import *
import e6_transform_authority as R
MASTER_SHA='98c7c5ba537bc327183b8c3a075ce9b50cf2c94168c73083fe80e94f58d9fe3d'
AUTHOR_SHA='9c2734d0fb9e8033f9c05df8ead9996ed364f37f8cb92f558ddb3c55a4ab8e38'
SOURCE_PROOF='f6cd203ba261dd073dc0462cbaf0e4e0f9cae3132eb2ffe984eb52b4b8de33e5'
RESTORE_DIAG='0555d63f089db91c363fd4bddb71323384c4ea68c24cba5d5d5eecfa1c39dc80'
MODES=('baseline','static','phase-a','phase-b','restore')
FRAMES=(43,85,241,261,423,506,593,672,696)
MASTER=BASE/'rainbow-eucalyptus/native-author-guarded-e6-cache-legacy-v1/Rainbow-Eucalyptus-Native-E6.blend'
AUTHOR=MASTER.parent/'author-proof.json'
OLD=BASE/'rainbow-eucalyptus/native-reopen-clean-e5/reopen-clean.json'
CACHE=BASE/'rainbow-eucalyptus/e5-pure-expectations/source-expectations.json'
LOCAL=BASE/'rainbow-eucalyptus/e6-native-expectations'
EXPECTED=BASE/'eucalyptus-e6-structural-v1/e6-pure-expected.json'
DRIVER=BASE/'rainbow-eucalyptus/native-driver-diagnostic-e5-for-e6/driver-proof.json'
RESTORE=BASE/'rainbow-eucalyptus/native-e6-restore-ledger-diagnostic-v1/restore-ledger-proof.json'
PERSIST=BASE/'rainbow-eucalyptus/native-e6-transform-source-proof-v1/persistent-transform-proof.json'
GENOME=BASE/'rainbow-eucalyptus/revision-e5/checks/wood-genome-final.json'
ROOT=BASE/'rainbow-eucalyptus/native-e6-reopen-composable-v1'
def inputs(bpy):
    assert Path(bpy.data.filepath)==MASTER and E.disk(MASTER)==MASTER_SHA and E.disk(AUTHOR)==AUTHOR_SHA
    assert E.disk(MASTER.parent/'reopen.log')=='87572eafffd3f697a0204bd1eddd581cf397077bc89ef72739a3bbd36d9ffdbf'
    assert E.disk(OLD)==E.E5_READBACK and E.disk(CACHE)==E.E5_CACHE and E.disk(EXPECTED)=='e71dc2d276a36a4ddebf4b046f4e148520d2cebd1d4ba07de84ec9edc0bd6b57'
    assert E.disk(DRIVER)==Compat.DIAG and E.disk(RESTORE)==RESTORE_DIAG and E.disk(PERSIST)==SOURCE_PROOF and E.disk(GENOME)=='bbadb64bd5dcd12f289a2624b7f1fee22ec36cee4524b970d56779abe18beecb'
    z=json.loads(bpy.data.texts[TEXT].as_string());az=json.loads(AUTHOR.read_bytes());assert all(az[k]==v for k,v in z.items())and az['native_sha256']==MASTER_SHA and az['native_bytes']==MASTER.stat().st_size
    assert z['source_E5_clean_sha256']==E.E5_CLEAN and z['source_E5_cache_sha256']==E.E5_CACHE
    S=bpy.context.scene;assert S.frame_current==43 and S.camera.name=='Profile · same root in the whole portrait'and len(S.objects)==6416 and len([o for o in S.objects if 'native_axis_id'in o])==1336
    C=bpy.data.objects['Clock · plant age apart from local weather'];t=bpy.data.objects['Wood continuous bole · shared annual rings'];p=[bpy.data.objects[f'Actual loose bark ribbon E {i:03d}']for i in range(48)]
    assert t['single_closed_trunk']and t['integrated_root_plate']and all(o['actual_longitudinal_peel']for o in p)
    A=json.loads(GENOME.read_bytes())['genome_axes'];assert len(A)==1336
    Compat.bind(bpy,DRIVER)
    return S,C,t,p,A,z,az
def chain(mode,prev):
    index=MODES.index(mode);assert (prev=='-')==(index==0)
    h='-';result={}
    for m in MODES[:index]:
        p=ROOT/m/'proof.json';assert p.is_file()and not p.is_symlink()
        q=json.loads(p.read_bytes());assert q['complete']and q['mode']==m and q['native_sha256']==MASTER_SHA and q['native_bytes']==MASTER.stat().st_size and q['source_author_sha256']==AUTHOR_SHA and q['previous_receipt_sha256']==h
        h=E.disk(p);result[m]=q
    assert h==prev
    return result
def rows_digest(snapshot):
    rows={}
    for name in sorted(snapshot['rows']):
        a=snapshot['rows'][name];x=snapshot['transforms'][name];w=snapshot['world'][name]
        rows[name]=[H(js({k:v for k,v in a.items()if k!='matrix'})),H(js(x)),H(js(w)),H(js(a['matrix'])),R.finite(a['matrix'])]
    assert len(rows)==6416 and set(rows)==set(snapshot['transforms'])==set(snapshot['world'])
    return rows
def baseline(bpy,S,C,t,p,A,z,az):
    print('E6 immutable baseline full object/mesh/source and world snapshot',flush=True)
    q=R.snapshot(bpy,t,{o.name for o in p},A);assert q['raw']==z['actual_same_original_all_other_native_data']
    assert q['raw']['frame_current']==43 and q['phase']['actual_all_6416_evaluated_world_and_basis_finite']
    rows=rows_digest(q)
    print('E6 baseline all 6416 actual native rows complete',flush=True)
    return dict(initial_full_author_ledger=q['raw'],source_excluding_only_derived_matrix_local_sha256=q['source_excluding_only_derived_matrix_local_sha256'],source_persistent_transform_RNA_and_basis_sha256=q['source_persistent_transform_RNA_and_basis_sha256'],same_age_frame43_world_basis_proof=q['phase'],row_digest_fields=['all_source_fields_except_only_derived_matrix_local','persistent_RNA_transform_and_basis','complete_actual_evaluated_world_basis_live_parent_condition','canonical_derived_matrix_local','derived_matrix_local_finite'],actual_6416_initial_row_digests=rows)
def static(bpy,S,C,t,p,A,z,az):
    print('E6 original exact geometry/cache/material and driver catalog',flush=True)
    oldproof=json.loads(OLD.read_bytes());expected=json.loads(EXPECTED.read_bytes())
    s,clock,trunk,peels,Q,grade,root,curl,roles,aa,bb,proof=context(bpy,oldproof,CACHE,LOCAL,expected)
    assert s==S and clock==C and trunk==t and peels==p
    assert Compat.catalog(bpy,True)==z['actual_original_and_new_complete_driver_native_proof']
    assert f32(vec(t.data.shape_keys.key_blocks[2].data))==f32(root) and f32([tuple(v.vector)for v in t.data.attributes['bark_rest_position'].data])==f32(root)
    assert H(f32(vec(t.data.shape_keys.key_blocks[2].data)))==z['actual_new_root_shape_sha256']
    assert [imagehash(bpy.data.images[n])for n in M.IMG_NAMES]==z['actual_new_packed_phase_image_sha256']
    assert [imagehash(bpy.data.images[n])for n in ('E5 living cork · first local exposed phase and torn margins','E5 neighbouring exposure phase · natural weather and overlap')]==E.E5_PHASE
    for n in (z['old_living_material_retained'],z['old_rind_material_retained'],z['old_ground_material_retained']):assert bpy.data.materials[n].use_fake_user
    assert material_users(S,z['new_living_material'])==z['actual_living_bark_material_users']
    for n,h in z['new_grade_field_hashes_by_mesh'].items():
        m=bpy.data.meshes[n];g=m.attributes['E6 actual rest height above local soil'];a=np.empty(len(g.data),dtype='f4');g.data.foreach_get('value',a);assert H(a.astype('<f4').tobytes())==h
    living=t.data.materials[0];tree=living.node_tree;assert len([n for n in tree.nodes if n.type=='TEX_IMAGE'])==2 and sum(n.type=='MATH'and n.operation=='ARCTAN2'for n in tree.nodes)==2
    assert len([n for n in tree.nodes if n.type=='TEX_NOISE'])>=4 and any(n.type=='TEX_VORONOI'for n in tree.nodes) and any(n.type=='BUMP'for n in tree.nodes)
    assert all(q.driver.is_simple_expression and q.driver.is_valid for q in tree.animation_data.drivers)
    for i,o in enumerate(peels):
        k=o.data.shape_keys.key_blocks[2];assert f32(vec(k.data))==f32(curl[i])and H(f32(vec(k.data)))==z['actual_new_48_curl_sha256'][i]
        assert [q.name for q in o.data.materials]==z['new_layer_materials'] and [q.material_index for q in o.data.polygons]==roles[i]
        assert all(q.driver.is_valid and q.driver.is_simple_expression for m in o.data.materials for q in m.node_tree.animation_data.drivers)
    ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots'];assert ground.data.materials[0].name==z['new_ground_material']
    print('E6 complete strict static original driver/geometry/material/image ledger verified',flush=True)
    return dict(actual_all_original_and_new_driver_catalog_exact=z['actual_original_and_new_complete_driver_native_proof'],actual_all_old_and_new_root_peel_shapes_and_materials_exact=True,actual_new_root_shape_sha256=z['actual_new_root_shape_sha256'],actual_exact_48_curl_sha256=z['actual_new_48_curl_sha256'],actual_packed_phase_image_sha256=z['actual_new_packed_phase_image_sha256'],actual_old_E5_phase_image_sha256=E.E5_PHASE,actual_every_grade_field_by_mesh_exact=True,actual_retained_materials_exact=True,actual_material_users_and_layer_indices_exact=True,actual_ground_material_exact=True)
def phase(bpy,S,C,t,p,A,z,az,mode,before):
    from mathutils import Vector
    assert mode in ('phase-a','phase-b')
    Q=json.loads(CACHE.read_bytes());oldproof=json.loads(OLD.read_bytes());old={q['frame']:q for q in oldproof['bark_ribbon_visibility']['native_time_observations']}
    ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots'];obs=[]
    # Both independent scopes traverse the same chronological dates. The late
    # scope first replays the early frames without omitting any transition.
    # Early physical/world assertions are separately proven in phase-a, exactly
    # this same master. No chronological change/pose simulation saved.
    end=5 if mode=='phase-a'else 9;start=0 if mode=='phase-a'else 5
    for j,f in enumerate(FRAMES[:end]):
        S.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
        if j<start:continue
        clock=C.evaluated_get(dg);age=float(clock['Years']);day=float(clock['Day']);visible=[]
        print('E6 actual physical phase',f,flush=True)
        for i,o in enumerate(p):
            d=(day+float(o['strip_clock_offset']))%365;ev=o.evaluated_get(dg);assert bool(ev.hide_render)==bool(ev.hide_viewport)==(age<7.8 or d<299)
            if not ev.hide_render:visible.append(i)
        if f in old:assert age==old[f]['age'] and day==old[f]['day'] and len(visible)==old[f]['visible_ribbons']
        e=t.evaluated_get(dg);m=e.to_mesh();G=ground.evaluated_get(dg);a=-1.;b=-1.
        try:
            for k in Q['blueprint']['root_outer_ring']:
                pos=e.matrix_world@m.vertices[k].co;hit,z0,_,_=G.ray_cast(Vector((pos.x,pos.y,4.)),Vector((0,0,-1)),distance=9.);assert hit;a=max(a,pos.z-z0.z)
            assert a<.006
            if age>=27.49:
                for k in sum(Q['blueprint']['root_new_loops'][:-1],[]):
                    pos=e.matrix_world@m.vertices[k].co;hit,z0,_,_=G.ray_cast(Vector((pos.x,pos.y,4.)),Vector((0,0,-1)),distance=9.);assert hit;b=max(b,pos.z-z0.z)
                assert b>.05
        finally:e.to_mesh_clear()
        actual_world,_=R.evaluated(bpy,A,dg)
        obs.append(dict(frame=f,age_years=age,local_day=day,actual_visible_peel_ids=visible,actual_root_tip_highest_above_grade_m=a,actual_mature_root_crest_m=b,exact_dormant_legacy_state=Compat.phase(bpy,dg),actual_world_transform_authority=actual_world))
    assert [q['frame']for q in obs]==list(FRAMES[start:end])
    if mode=='phase-a':assert obs[0]['actual_world_transform_authority']==before['baseline']['same_age_frame43_world_basis_proof']
    return dict(chronological_frames_traversed=list(FRAMES[:end]),actual_root_peel_lifecycle_observations=obs)
def restore(bpy,S,C,t,p,A,z,az,before):
    initial=before['baseline'];assert initial['initial_full_author_ledger']==z['actual_same_original_all_other_native_data']
    # New stock session, exact same immutable saved master and fresh f43.
    # Independently establish actual same starting evaluated world/basis before
    # walking all nine dates; baseline already exhaustively stored all source
    # object/mesh/property/action rows and per-row exact digests at that state.
    print('E6 exact independent f43 restart world/basis',flush=True)
    first,_=R.evaluated(bpy,A,bpy.context.evaluated_depsgraph_get())
    assert first==initial['same_age_frame43_world_basis_proof']
    for f in FRAMES:
        S.frame_set(f);bpy.context.evaluated_depsgraph_get();print('E6 original chronological restore traversal',f,flush=True)
    S.frame_set(43);bpy.context.evaluated_depsgraph_get()
    print('E6 final strict all source and actual world snapshot',flush=True)
    last=R.snapshot(bpy,t,{o.name for o in p},A);base=initial['initial_full_author_ledger']
    assert base['frame_current']==last['raw']['frame_current']==43
    assert {k:v for k,v in base.items()if k!='same_scene_object_and_action_ledger_sha256'}=={k:v for k,v in last['raw'].items()if k!='same_scene_object_and_action_ledger_sha256'}
    assert initial['source_excluding_only_derived_matrix_local_sha256']==last['source_excluding_only_derived_matrix_local_sha256'] and initial['source_persistent_transform_RNA_and_basis_sha256']==last['source_persistent_transform_RNA_and_basis_sha256'] and initial['same_age_frame43_world_basis_proof']==last['phase']
    rows=rows_digest(last);old=initial['actual_6416_initial_row_digests'];assert set(rows)==set(old) and len(rows)==6416
    diag=json.loads(RESTORE.read_bytes());pure=json.loads(PERSIST.read_bytes());known=set(diag['actual_changed_object_names'])
    assert len(known)==100 and diag['actual_changed_object_field_census']=={'matrix':100}and diag['actual_changed_mesh_digest_count']==diag['actual_changed_group_count']==0
    cases=[]
    for name in sorted(rows):
        a,b=old[name],rows[name];assert a[:3]==b[:3],(name,'actual persisted/source/world/parent state mismatch',a[:3],b[:3])
        fa,fb=a[4],b[4];different=a[3]!=b[3]
        if fa and fb and not different:continue
        assert name in known,(name,'uncatalogued derived local difference')
        w=last['world'][name];assert not w['actual_source_live'] and (w['actual_render_hidden']or w['actual_axis_unborn']or w['actual_axis_retired']),(name,'actual live derived local abnormal')
        cases.append(dict(object=name,actual_initial_matrix_local_finite=fa,actual_restored_matrix_local_finite=fb,canonical_derived_matrix_local_changed=different,actual_render_hidden=w['actual_render_hidden'],actual_axis_unborn=w['actual_axis_unborn'],actual_axis_retired=w['actual_axis_retired'],actual_parent_world_abs_determinant=w['parent_world_abs_determinant'],actual_parent_world_min_column_norm=w['parent_world_min_column_norm'],actual_same_exact_persistent_transform_and_evaluated_world=True))
    assert cases and set(x['object']for x in cases)<=known
    assert pure['actual_all_6416_saved_Object_persistent_transform_records_exact'] and pure['actual_all_saved_transform_floats_finite'] and pure['actual_saved_transform_differences']==0 and pure['matrix_local_is_not_persisted_SDna_Object_field']
    print('E6 exact final 6416 persisted/actual native world and dormant-only derived restore',flush=True)
    return dict(scope='Exact same native saved master; all original 6416 source-object, persistent-transform, complete actual world/basis and source-material/driver/action/mesh/group values verified through independent source-bound composable native sessions. All nine original chronological dates traversed and exact final frame43 compared per-row. Only demonstrated dormant derived matrix_local may be nonfinite/inconsistent; no active actual world transformation nonfinite.',source_actual_exact_saved_transform_ledger_sha256=pure['actual_saved_transform_identical_ledger_sha256'],actual_initial_strict_full_ledger=base,actual_restored_raw_full_ledger=last['raw'],actual_all_source_fields_except_only_nonpersisted_matrix_local_exact_sha256=last['source_excluding_only_derived_matrix_local_sha256'],actual_all_persistent_RNA_transforms_and_basis_exact_sha256=last['source_persistent_transform_RNA_and_basis_sha256'],actual_all_6416_evaluated_world_basis_before_after_exact=True,actual_same_age_frame43_world_basis_proof=last['phase'],actual_abnormal_derived_inactive_rows=cases,actual_derived_inactive_row_count=len(cases),actual_canonical_derived_matrix_local_changed_count=sum(x['canonical_derived_matrix_local_changed']for x in cases),actual_no_active_derived_matrix_local_abnormality=True,actual_all_original_driver_geometry_camera_and_source_fields_exact=True,actual_all_nine_dates_traversed=list(FRAMES))
if __name__=='__main__':
    import bpy
    mode,prev,out=sys.argv[sys.argv.index('--')+1:];out=Path(out);assert mode in MODES and out==ROOT/mode/'proof.json'and not out.exists()
    before=chain(mode,prev);a=inputs(bpy)
    if mode=='baseline':q=baseline(bpy,*a)
    elif mode=='static':q=static(bpy,*a)
    elif mode in ('phase-a','phase-b'):q=phase(bpy,*a,mode,before)
    else:q=restore(bpy,*a,before)
    assert E.disk(MASTER)==MASTER_SHA and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    q.update(complete=True,mode=mode,native_sha256=MASTER_SHA,native_bytes=MASTER.stat().st_size,source_author_sha256=AUTHOR_SHA,previous_receipt_sha256=prev)
    with out.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
