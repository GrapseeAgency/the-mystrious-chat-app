"""Independent native reopen only of the actual existing E6 authored master.
All old exact checks retained. Full original raw ledger must match open; after
the same nine native poses, compare all persisted/source transforms, source
fields, exact active/world/basis and explicitly documented dormant derived
matrix_local as separate runtime state. No source author or save.
"""
import sys,json,hashlib,math
from pathlib import Path
sys.dont_write_bytecode=True;HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
base=HERE.parent;sys.path.insert(0,str(base/'eucalyptus-e6-structural-v1'))
from e6_author_cached_legacy import *
import e6_transform_authority as R
def verify(bpy,oldproof,cache,localcache,expected,out,diagnostic,pure,genome):
    from mathutils import Vector
    S,clock,t,peels,Q,grade,root,curl,roles,A,B,proof=context(bpy,oldproof,cache,localcache,expected);z=json.loads(bpy.data.texts[TEXT].as_string())
    assert z['source_E5_clean_sha256']==E.E5_CLEAN and z['source_E5_cache_sha256']==E.E5_CACHE
    A=genome['genome_axes'];assert len(A)==1336
    first=R.snapshot(bpy,t,{o.name for o in peels},A)
    assert first['raw']==z['actual_same_original_all_other_native_data']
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
    # Actual retained old phase visibility and root extension at same ages/days.
    observations=[];old={q['frame']:q for q in oldproof['bark_ribbon_visibility']['native_time_observations']}
    for f in (43,85,241,261,423,506,593,672,696):
        S.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();C=clock.evaluated_get(dg);age=float(C['Years']);day=float(C['Day']);visible=[]
        for i,o in enumerate(peels):
            d=(day+float(o['strip_clock_offset']))%365;ev=o.evaluated_get(dg);assert bool(ev.hide_render)==bool(ev.hide_viewport)==(age<7.8 or d<299)
            if not ev.hide_render:visible.append(i)
        if f in old:assert age==old[f]['age'] and day==old[f]['day'] and len(visible)==old[f]['visible_ribbons']
        e=t.evaluated_get(dg);m=e.to_mesh();G=ground.evaluated_get(dg);a=-1.;b=-1.
        try:
            for j in Q['blueprint']['root_outer_ring']:
                p=e.matrix_world@m.vertices[j].co;hit,z0,_,_=G.ray_cast(Vector((p.x,p.y,4.)),Vector((0,0,-1)),distance=9.);assert hit;a=max(a,p.z-z0.z)
            assert a<.006
            if age>=27.49:
                for j in sum(Q['blueprint']['root_new_loops'][:-1],[]):
                    p=e.matrix_world@m.vertices[j].co;hit,z0,_,_=G.ray_cast(Vector((p.x,p.y,4.)),Vector((0,0,-1)),distance=9.);assert hit;b=max(b,p.z-z0.z)
                assert b>.05
        finally:e.to_mesh_clear()
        actual_world,_=R.evaluated(bpy,A,dg)
        observations.append(dict(frame=f,age_years=age,local_day=day,actual_visible_peel_ids=visible,actual_root_tip_highest_above_grade_m=a,actual_mature_root_crest_m=b,exact_dormant_legacy_state=Compat.phase(bpy,dg),actual_world_transform_authority=actual_world))
    S.frame_set(43)
    last=R.snapshot(bpy,t,{o.name for o in peels},A)
    actual_restore=R.restore(first,last,z['actual_same_original_all_other_native_data'],diagnostic,pure)
    assert actual_restore['actual_all_original_driver_geometry_camera_and_source_fields_exact'] and actual_restore['actual_no_active_derived_matrix_local_abnormality'] and actual_restore['actual_all_6416_evaluated_world_basis_before_after_exact']
    # Material camera/clock probe has not saved the scene.
    q=dict(z,independent_reopen=True,actual_root_peel_lifecycle_observations=observations,actual_runtime_transform_restore_authority=actual_restore,native_sha256=E.disk(bpy.data.filepath),native_bytes=Path(bpy.data.filepath).stat().st_size)
    assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    with out.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
if __name__=='__main__':
    import bpy
    assert len(sys.argv[sys.argv.index('--')+1:])==2
    base,out=map(Path,sys.argv[sys.argv.index('--')+1:]);assert not out.exists()
    master=base/'rainbow-eucalyptus/native-author-guarded-e6-cache-legacy-v1/Rainbow-Eucalyptus-Native-E6.blend'
    author=master.parent/'author-proof.json';failed=master.parent/'reopen.log'
    old=base/'rainbow-eucalyptus/native-reopen-clean-e5/reopen-clean.json';cache=base/'rainbow-eucalyptus/e5-pure-expectations/source-expectations.json';localcache=base/'rainbow-eucalyptus/e6-native-expectations';expected=base/'eucalyptus-e6-structural-v1/e6-pure-expected.json'
    diag=base/'rainbow-eucalyptus/native-driver-diagnostic-e5-for-e6/driver-proof.json'
    restoreproof=base/'rainbow-eucalyptus/native-e6-restore-ledger-diagnostic-v1/restore-ledger-proof.json'
    sourceproof=base/'rainbow-eucalyptus/native-e6-transform-source-proof-v1/persistent-transform-proof.json'
    genome=base/'rainbow-eucalyptus/revision-e5/checks/wood-genome-final.json'
    assert Path(bpy.data.filepath)==master and E.disk(master)=='98c7c5ba537bc327183b8c3a075ce9b50cf2c94168c73083fe80e94f58d9fe3d'
    assert E.disk(author)=='9c2734d0fb9e8033f9c05df8ead9996ed364f37f8cb92f558ddb3c55a4ab8e38'and E.disk(failed)=='87572eafffd3f697a0204bd1eddd581cf397077bc89ef72739a3bbd36d9ffdbf'
    assert E.disk(old)==E.E5_READBACK and E.disk(cache)==E.E5_CACHE and E.disk(expected)=='e71dc2d276a36a4ddebf4b046f4e148520d2cebd1d4ba07de84ec9edc0bd6b57'
    assert E.disk(diag)==Compat.DIAG and E.disk(restoreproof)=='0555d63f089db91c363fd4bddb71323384c4ea68c24cba5d5d5eecfa1c39dc80'and E.disk(sourceproof)=='f6cd203ba261dd073dc0462cbaf0e4e0f9cae3132eb2ffe984eb52b4b8de33e5'
    assert E.disk(genome)=='bbadb64bd5dcd12f289a2624b7f1fee22ec36cee4524b970d56779abe18beecb'
    az=json.loads(author.read_bytes());embedded=json.loads(bpy.data.texts[TEXT].as_string());assert all(az[k]==v for k,v in embedded.items()) and az['native_sha256']==E.disk(master)
    Compat.bind(bpy,diag)
    verify(bpy,json.loads(old.read_bytes()),cache,localcache,json.loads(expected.read_bytes()),out,json.loads(restoreproof.read_bytes()),json.loads(sourceproof.read_bytes()),json.loads(genome.read_bytes()))
    assert E.disk(master)==az['native_sha256']
