"""D8 actual local native f43 matched optical source. No save, no reframe:
same real previous D7 camera/raster/lighting. Every direct true needle's actual
wood edge seat, juvenile form and actual buried root independently observed.
"""
import sys,json,hashlib,math,collections
from pathlib import Path
from mathutils import Vector,Matrix
import numpy as np
sys.dont_write_bytecode=True
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
REF='a9c6c3880a0e144f57a0c37cf73ba7f6bd274148c46703b60bf083f1ba6cba50'
def direct(bpy,F,authority):
    S=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();assert S.frame_current==43
    c=bpy.data.objects['Clock · plant age apart from local weather'].evaluated_get(dg);age=float(c['Years']);day=float(c['Day'])
    assert abs(age-2.8)<1e-5 and abs(day-100.)<1e-5 and authority['verified'] and authority['actual_744_original_direct_sites']==744 and authority['actual_1635_new_true_direct_sites']==1635 and authority['actual_original_3110_axes']==3110 and authority['actual_old_linked_sprays']==5488 and authority['constant_day_growth_f43_f239']and authority['constant_mature_age_season_f241_f593']
    old=next(q for q in authority['actual_growth_and_season_observations']if q['frame']==43)
    rig={int(o['native_axis_id']):o for o in S.objects if 'native_axis_id'in o};assert len(rig)==3110
    wood=bpy.data.objects['Wood continuous bole · shared annual rings'];support={int(o['replacement_support_id']):o for o in S.objects if 'replacement_support_id'in o}
    orig={int(o['d6_actual_juvenile_surface_owner']):o for o in S.objects if 'd6_actual_juvenile_surface_owner'in o};extra={int(o['d8_supplement_owner']):o for o in S.objects if 'd8_supplement_owner'in o}
    assert len(orig)==30 and sum(len(o.data.vertices)for o in orig.values())==744 and sum(len(o.data.vertices)for o in extra.values())==1635
    pr=bpy.data.objects['D8 exact individual needle prototype'];prior=bpy.data.objects['D6 locally realized genuine needle prototype'];origp=bpy.data.objects['Needle · solitary four angled waxed body']
    assert pr.hide_render and prior.hide_render and len(pr.data.vertices)==len(prior.data.vertices)==len(origp.data.vertices)==24
    assert [tuple(v.co)for v in pr.data.vertices]==[tuple(v.co)for v in prior.data.vertices]==[tuple(v.co)for v in origp.data.vertices]and[tuple(f.vertices)for f in pr.data.polygons]==[tuple(f.vertices)for f in prior.data.polygons]==[tuple(f.vertices)for f in origp.data.polygons]
    e0=wood.evaluated_get(dg);m0=e0.to_mesh();points=[];active=[0,0];maxgap=0.;longest=0.
    try:
        for group,carriers in enumerate((orig,extra)):
            for i,o in carriers.items():
                assert o.parent==rig[i] and len(o.modifiers)==1 and len(o.animation_data.drivers)==2 and all(q.driver.is_valid and q.driver.is_simple_expression for q in o.animation_data.drivers)
                m=o.data;e=o.evaluated_get(dg);v=e.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
                try:
                    born=m.attributes['organ_birth'].data;ret=m.attributes['organ_retire'].data;ids={j for j,(a,b)in enumerate(zip(born,ret))if float(a.value)<age<float(b.value)}
                    assert len(v.vertices)==24*len(ids)
                    if not ids:continue
                    a=v.attributes['d6_needle_station_id'];b=v.attributes['d6_prototype_vertex_index'];assert a.domain==b.domain=='POINT'
                    groups=collections.defaultdict(dict)
                    for p,j,k in zip(v.vertices,a.data,b.data):assert k.value not in groups[j.value];groups[j.value][k.value]=e.matrix_world@p.co
                    assert set(groups)==ids;active[group]+=len(ids)
                    leader=int(m.attributes['d6_surface_kind'].data[0].value)==0
                    po=e0 if leader else support[i].evaluated_get(dg);pm=m0 if leader else po.to_mesh()
                    try:
                        for j,p in groups.items():
                            assert set(p)==set(range(24))
                            i0=m.attributes['d6_wood_edge_first'].data[j].value;i1=m.attributes['d6_wood_edge_second'].data[j].value;t=float(m.attributes['d6_wood_edge_fraction'].data[j].value)
                            seat=po.matrix_world@pm.vertices[i0].co.lerp(pm.vertices[i1].co,t);base=sum((p[k]for k in range(4)),Vector((0,0,0)))/4
                            gap=(seat-base).length;maxgap=max(maxgap,gap);assert gap<3e-5
                            tip=sum((p[k]for k in range(20,24)),Vector((0,0,0)))/4;ln=(tip-base).length;assert ln<.035;longest=max(longest,ln)
                            if ln>.006:points.extend(p.values())
                    finally:
                        if not leader:po.to_mesh_clear()
                finally:e.to_mesh_clear()
    finally:e0.to_mesh_clear()
    assert active==[old['actual_old_direct_needles'],old['actual_new_direct_needles']]==[166,367] and len(points)==old['actual_visible_needle_points']==12792 and maxgap<3e-5
    bounds=[[min(p[k]for p in points)for k in range(3)],[max(p[k]for p in points)for k in range(3)]]
    assert max(abs(a-b)for A,B in zip(bounds,old['actual_visible_needle_bounds_m'])for a,b in zip(A,B))<3e-5 and abs(longest-old['actual_largest_needle_world_length_m'])<3e-5
    linked=[o for o in S.objects if 'shared_distal_site_owner'in o and not o.evaluated_get(dg).hide_render];assert len(linked)==old['actual_existing_linked_sprays']==2
    buds=[o for o in S.objects if 'd6_early_vegetative_bud_axis'in o and not o.evaluated_get(dg).hide_render];bid=sorted(int(o['d6_early_vegetative_bud_axis'])for o in buds);assert bid==old['actual_visible_vegetative_terminal_buds']==[2]
    linkedpts=[p for o in linked for p in F.worldpts(o,dg)];budpts=[p for o in buds for p in F.worldpts(o,dg)];assert linkedpts and budpts
    return points,linkedpts,budpts,dict(age_years=age,local_day=day,actual_old_direct_visible_needle_count=active[0],actual_new_direct_visible_needle_count=active[1],actual_direct_visible_needle_count=sum(active),actual_visible_direct_needle_vertices=len(points),actual_direct_needle_bounds_m=bounds,actual_max_seat_error_m=maxgap,actual_longest_needle_m=longest,actual_existing_linked_sprays=len(linked),actual_visible_linked_geometry_vertices=len(linkedpts),actual_terminal_vegetative_bud_axes=bid,actual_visible_bud_geometry_vertices=len(budpts),actual_original_needle_prototype_unchanged=True)
def load_authority(bpy,base,prior,juvenile,author,proofdir):
    source=base/'spruce-d8-juvenile-anatomy-v1';sys.path.insert(0,str(source))
    import spruce_d8_verify_text_fixed as V
    proof,blob,rows,a,records=V.bind(bpy,proofdir,author)
    assert prior['verified'] and prior['actual_old_D7_base_nonjuvenile_fields_exact']and prior['persistent_timed_axes']==3110 and prior['linked_distal_shoot_objects']==5488 and prior['sha256']==a['native_sha256'] and juvenile['native_sha256']==a['native_sha256']
    assert juvenile['actual_744_original_direct_sites']==744 and juvenile['actual_1635_new_true_direct_sites']==1635 and juvenile['actual_old_linked_sprays']==5488
    cache=json.loads((base/'colorado-blue-spruce/native-reopen-clean-d5-1-cached-v1/source-expectations.json').read_bytes());P=V.build('spruce')
    # The source stock geometry cache has blueprint/branches but not the
    # separate original camera ancestry table. Bind the already reviewed
    # D5.1/D7 optical source by exact bytes, then every native rig source
    # identity and true original birth/seat against the current D8 blueprint.
    ap=base/'d51-structural-scout-v1/d51-expected-geometry.json';assert sha(ap)=='1f50b1db1604204a359ab865ac429d2de5bcb8c4e41657851e1d2c8a3717076d'
    ancestry=json.loads(ap.read_bytes())['source_rig_ancestry'];assert len(ancestry)==len(P.axes)==3110 and set(ancestry)==set(map(str,range(3110))) and 'blueprint'in cache and 'branches'in cache
    rig={int(o['native_axis_id']):o for o in bpy.context.scene.objects if 'native_axis_id'in o};assert set(rig)==set(range(3110))
    for b in P.axes:
        q=ancestry[str(b.id)];o=rig[b.id];assert q==[b.parent,b.birth,b.extension,b.socket]
        assert int(o['native_parent_id'])==b.parent and float(o['birth_year'])==b.birth and float(o['own_growth_years'])==b.extension and float(o['socket_fraction'])==b.socket and o.parent==(rig[b.parent]if b.parent>=0 else None)
    assert hashlib.sha256(json.dumps(ancestry,sort_keys=True,separators=(',',':')).encode()).hexdigest()=='606ddeafc43001660bcf9cb698da763d2edccd5502662330e4d26a1319c389a0'
    cache['source_rig_ancestry']=ancestry
    q=dict(actual_exact_D8_all_stored_shape_key_records_checked=len(records),actual_all_original_D7_nonjuvenile_base_fields_exact=True,actual_3110_original_axes=3110,actual_old_5488_linked_sprays=5488,actual_old_744_genuine_single_needle_sites=744,actual_new_1635_genuine_single_needle_sites=1635,actual_same_original_and_corrected_material_graphs=True,actual_original_camera_timing_parent_sha256=a['actual_preserved_timing_parent_camera_sha256'],actual_source_pure_sha256=a['source_pure_sha256'],actual_exact_all_3110_source_and_native_parent_birth_extension_socket_sha256='606ddeafc43001660bcf9cb698da763d2edccd5502662330e4d26a1319c389a0')
    return V,proof,a,records,cache,P,q
def physical(bpy,V,a,records,expected,P,rootproof,prior):
    S=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();assert S.frame_current==43
    _,C,rig,roots=V.rootset(bpy,rootproof,True);r=V.root_pose_one(bpy,rootproof,roots,rig,C,dg)
    old=next(q for q in prior['structural_realism']['D8_actual_root_grade']['actual_age_grade_observations']if q['frame']==43)
    assert r['age_years']==old['age_years'] and r['local_day']==old['local_day'] and r['actual_root_burial_shape_value']==1. and r['actual_exposed_root_radius_m']<.035 and r['actual_root_tip_highest_above_grade_m']<-.08
    for k in ('actual_exposed_root_radius_m','actual_root_radius_above_3mm_m','actual_root_tip_highest_above_grade_m','actual_root_shoulder_maximum_height_m','actual_camera_selection_with_old_grade_margin_radius_m'):assert abs(r[k]-old[k])<1e-5
    by={int(o['replacement_support_id']):o for o in S.objects if 'replacement_support_id'in o};assert len(by)==281
    age=float(C.evaluated_get(dg)['Years']);q=V.pose_anatomy(bpy,P,expected['blueprint'],by,rig,dg,age,records,a)
    oldq=next(x['D8_actual_corrected_cambial_pose']for x in prior['structural_realism']['native_time_observations']if x['frame']==43)
    for k in ('actual_new_bole_base_radius_m','actual_new_live_tip_radius_m'):assert abs(q[k]-oldq[k])<3e-5
    assert .003<q['actual_new_bole_base_radius_m']<.008 and .0004<q['actual_new_live_tip_radius_m']<.002
    assert len(q['actual_active_juvenile_support_radii'])==len(oldq['actual_active_juvenile_support_radii'])==10
    for x,y in zip(q['actual_active_juvenile_support_radii'],oldq['actual_active_juvenile_support_radii']):assert x[0]==y[0] and max(abs(a-b)for a,b in zip(x[1:],y[1:]))<3e-5
    return dict(actual_root_grade=r,actual_native_cambial_pose=q)
def matched_view(bpy,F,expected,authority,reference):
    assert sha(reference)==REF
    rows=[json.loads(x)for x in Path(reference).read_text().splitlines()];assert len(rows)==4 and rows[1]['kind']=='render_camera_pre'and rows[1]['exact_expected_camera']and rows[-1]['complete']
    ref=rows[1]['camera_snapshot'];assert ref==rows[2]['native_proof']['actual_native_camera'] and rows[2]['source_frame']==43 and ref['type']=='ORTHO'
    S,dg=F.setframe(bpy,43);dp,lp,bp,proof=direct(bpy,F,authority)
    ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots'];rig={int(x['native_axis_id']):x for x in S.objects if 'native_axis_id'in x};base=rig[0].evaluated_get(dg).matrix_world.translation;soil=F.ground_z(ground,base.x,base.y)
    wood=bpy.data.objects['Wood continuous bole · shared annual rings'];age=proof['age_years'];branch=[]
    for o in S.objects:
        if o==wood or not o.name.startswith('Wood ')or o.hide_render or o.parent is None or 'native_axis_id'not in o.parent:continue
        i=int(o.parent['native_axis_id']);q=expected['source_rig_ancestry'][str(i)]
        if float(q[1])>=age or o.evaluated_get(dg).hide_render:continue
        branch.extend(F.worldpts(o,dg))
    wp=F.worldpts(wood,dg)+branch;visible=[p for p in wp if p.z>soil-.08 and p.z>=F.ground_z(ground,p.x,p.y)-.0015];assert visible
    old=next(q for q in authority['actual_growth_and_season_observations']if q['frame']==43);tip=old['actual_live_leader_tip_height_m']
    plant=visible+dp+lp+bp;top=max(p.z for p in plant);assert top>tip-.025 and top<tip+.18
    gp=[Vector((base.x+x,base.y+y,F.ground_z(ground,base.x+x,base.y+y)))for x,y in ((-.08,-.08),(-.08,.08),(.08,-.08),(.08,.08))]
    cam,oldcam=F.camera_exact(bpy,ref['matrix'],ref['ortho_scale']);d=cam.data;d.lens=ref['lens'];d.clip_start=ref['clip_start'];d.clip_end=ref['clip_end'];d.sensor_fit=ref['sensor_fit'];d.shift_x=ref['shift_x'];d.shift_y=ref['shift_y'];bpy.context.view_layer.update()
    delta=max(abs(x-y)for a,b in zip(cam.matrix_world,ref['matrix'])for x,y in zip(a,b));assert delta<2e-6 and abs(d.ortho_scale-ref['ortho_scale'])<1e-6
    aspect=432/832;scale=d.ortho_scale;inv=cam.matrix_world.inverted();pr=[inv@p for p in plant+gp];assert all(p.z<0 for p in pr)
    px=[.5+p.x/(scale*aspect)for p in pr];py=[.5+p.y/scale for p in pr];assert min(px)>.02 and max(px)<.98 and min(py)>.02 and max(py)<.98
    py0=[.5+p.y/scale for p in (inv@p for p in plant)];assert max(py0)-min(py0)>.45 and scale<1.45
    eye=cam.matrix_world.translation;right=cam.matrix_world.to_3x3().col[0];up=cam.matrix_world.to_3x3().col[1];low=[eye+right*x*scale*aspect*.5-up*scale*.5 for x in (-1.,0.,1.)];clear=min(p.z-F.ground_z(ground,p.x,p.y)for p in low);assert clear>.02
    proof.update(actual_whole_young_tree_framed=True,actual_visible_wood_vertices=len(visible),actual_visible_native_plant_height_m=float(top-soil),actual_native_leader_tip_height_m=tip,actual_temporary_camera_matrix=[list(q)for q in cam.matrix_world],ortho_scale_m=float(scale),portrait_width=432,portrait_height=832,actual_full_plant_normalized_bounds=[min(px),max(px),min(py),max(py)],actual_visible_plant_height_fraction=max(py0)-min(py0),actual_lowest_orthographic_ray_clearance_m=clear,buried_root_span_not_framing_target_but_geometry_unmodified=True,original_scene_camera_not_overwritten=True,actual_same_D7_camera_reference_sha256=REF,actual_matched_camera_matrix_max_abs_delta=delta)
    return cam,oldcam,proof
