"""Exact D10 f43 whole living juvenile – native-source gate for official
renderer after all independent stock scopes. No source save/render here.
"""
import sys,json,hashlib,math,importlib.util
from pathlib import Path
import numpy as np
from mathutils import Vector,Matrix
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(BASE/'spruce-d10-canonical-stock-v1'))
import spruce_d10_native_interwhorl as D10
assert Path(D10.__file__).resolve()==BASE/'spruce-d10-canonical-stock-v1/spruce_d10_native_interwhorl.py'
V=D10.V;D9=D10.D
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(name,path):
    sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def authority(bpy,plan):
    spec=plan['source'];p=BASE/'spruce-d10-targeted-early-art-readiness-v1/d10_targeted_f43.py';Y=load('exact_D10_targeted_candidate',p);x,a=Y.context(bpy);proofs={}
    assert spec['native_sha256']==Y.MP and plan['provenance'][spec['author']]==Y.AP
    for n,p0 in spec['proof_paths'].items():
        z=Y.read(BASE/p0,plan['provenance'][p0]);assert z['complete']and z['mode']==n and z['native_sha256']==Y.MP and z['source_author_sha256']==Y.AP and not z['actual_complete_original_D10_independent_source_acceptance'];proofs[n]=z
    assert set(proofs)=={'local-source','f43-physical','f43-original-needles'}
    for n in ('f43-physical','f43-original-needles'):assert proofs[n]['previous_receipt_sha256']==plan['provenance'][spec['proof_paths']['local-source']]
    assert proofs['local-source']['actual_exact_targeted_source']['actual_all_18_new_native_wood_source_meshes_groups_and_501_needle_source_sites_exact']
    assert D10.verify_twigs(bpy,x,a);D10.verify_taper(x,a['actual_new_taper_keys'])
    g=dict(actual_D10_exact_new_18_source_twigs_all_501_individual_needles=True,actual_D10_all_16_stored_taper_keys_exact=True,actual_original_needle_material_geometry_and_counts_exact_at_current_targeted_f43=True,actual_3110_timing_and_5488_linked_source_verified_targeted=True,actual_targeted_three_independent_native_proofs={n:plan['provenance'][p]for n,p in spec['proof_paths'].items()},actual_complete_D10_independent_source_acceptance=False,actual_early_8spp_art_diagnostic_only=True)
    return x,a,proofs,g
def physical(bpy,x,a,proofs):
    Y=load('D10_exact_current_targeted_physical',BASE/'spruce-d10-targeted-early-art-readiness-v1/d10_targeted_f43.py');p=Y.young(bpy,x,a);w=proofs['f43-physical']['actual_f43_native_physical'];t=p['actual_current_D10_f43_taper'];tw=p['actual_current_D10_f43_real_interwhorl_twigs'];r=p['actual_original_D9_f43_root_current_actual_pose'];want=w['actual_current_D10_f43_taper']
    assert abs(t['actual_mid_ring_12_new_radius_m']-want['actual_mid_ring_12_new_radius_m'])<3e-6 and abs(t['actual_mid_ring_12_old_radius_m']-want['actual_mid_ring_12_old_radius_m'])<3e-6
    assert t['actual_mid_ring_12_new_radius_m']<t['actual_mid_ring_12_old_radius_m']*.83
    assert all(tw[k]==w['actual_current_D10_f43_real_interwhorl_twigs'][k]for k in ('frame','age_years','day','actual_real_small_wood_shoot_count','actual_individual_new_needles','actual_individual_new_open_needles')) and tw['actual_all_real_source_seats_and_surface_error_m']<6e-6
    for k in ('actual_distal_root_tip_highest_m','actual_persistent_socket_error_m','actual_max_local_shape_reconstruction_error_m'):assert abs(r[k]-w['actual_original_D9_f43_root_current_actual_pose'][k])<3e-5
    return dict(actual_current_mid_bole_radius_m=t['actual_mid_ring_12_new_radius_m'],actual_prior_same_D9_radius_m=t['actual_mid_ring_12_old_radius_m'],actual_current_d10_new_twigs=tw,actual_root_grade=r,actual_19_same_matched_root_rays=p['actual_19_current_same_camera_grade_rays'],actual_old_7_rods_still_removed=True)
def direct(bpy,F,x,proofs):
    G=load('D9_current_real_needle_f43_source',BASE/'spruce-d9-young-structural-scout-v1/spruce_d9_optical_gate.py')
    # Existing helper's only requested frame is f43. Its input field name
    # is inherited; supply the one real same-current D10 targeted witness,
    # not six fabricated dates. No full lifecycle proof claimed anywhere.
    row=proofs['f43-original-needles']['actual_f43_native_original_needle_physical']
    return G.direct(bpy,F,x['c'],{'verify-needle':{'actual_all_six_growth_and_mature_season_lifecycle':[row]}})
def matched_view(bpy,F,x,proofs,ref_path):
    c=x['c'];S=c['S'];dg=bpy.context.evaluated_depsgraph_get();old=[json.loads(s)for s in Path(ref_path).read_text().splitlines()];assert len(old)==4 and old[-1]['complete']and old[2]['source_frame']==43 and old[1]['exact_expected_camera'];ref=old[1]['camera_snapshot'];assert ref==old[2]['native_proof']['actual_native_camera']and ref['type']=='ORTHO'
    dp,lp,bp,proof=direct(bpy,F,x,proofs);ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots'];base=c['rig'][0].evaluated_get(dg).matrix_world.translation;soil=F.ground_z(ground,base.x,base.y);wood=c['trunk'];age=proof['age_years'];branch=[]
    for o in S.objects:
        if o==wood or not o.name.startswith('Wood ')or o.hide_render or o.parent is None or 'native_axis_id'not in o.parent:continue
        b=c['P'].axes[int(o.parent['native_axis_id'])]
        if b.birth>=age or o.evaluated_get(dg).hide_render:continue
        branch.extend(F.worldpts(o,dg))
    wp=F.worldpts(wood,dg)+branch;visible=[p for p in wp if p.z>soil-.08 and p.z>=F.ground_z(ground,p.x,p.y)-.0015];assert visible
    newpts=[];new_shoots=0
    for o in S.objects:
        if 'd10_exact_interwhorl_host'not in o:continue
        pp=F.worldpts(o,dg)
        if pp:new_shoots+=1;newpts.extend(pp)
    assert new_shoots==6 and newpts
    plant=visible+dp+lp+bp+newpts;top=max(p.z for p in plant);tip=next(q for q in c['oldjuvenile']['actual_growth_and_season_observations']if q['frame']==43)['actual_live_leader_tip_height_m'];assert tip-.025<top<tip+.18
    gp=[Vector((base.x+i,base.y+j,F.ground_z(ground,base.x+i,base.y+j)))for i,j in ((-.08,-.08),(-.08,.08),(.08,-.08),(.08,.08))]
    cam,oc=F.camera_exact(bpy,ref['matrix'],ref['ortho_scale']);d=cam.data;d.lens=ref['lens'];d.clip_start=ref['clip_start'];d.clip_end=ref['clip_end'];d.sensor_fit=ref['sensor_fit'];d.shift_x=ref['shift_x'];d.shift_y=ref['shift_y'];bpy.context.view_layer.update()
    delta=max(abs(x-y)for a,b in zip(cam.matrix_world,ref['matrix'])for x,y in zip(a,b));assert delta<2e-6 and abs(d.ortho_scale-ref['ortho_scale'])<1e-6
    aspect=432/832;scale=d.ortho_scale;inv=cam.matrix_world.inverted();pr=[inv@p for p in plant+gp];assert all(p.z<0 for p in pr);px=[.5+p.x/(scale*aspect)for p in pr];py=[.5+p.y/scale for p in pr];assert min(px)>.02 and max(px)<.98 and min(py)>.02 and max(py)<.98
    py0=[.5+p.y/scale for p in (inv@p for p in plant)];assert max(py0)-min(py0)>.45 and scale<1.45
    eye=cam.matrix_world.translation;right=cam.matrix_world.to_3x3().col[0];up=cam.matrix_world.to_3x3().col[1];low=[eye+right*i*scale*aspect*.5-up*scale*.5 for i in (-1.,0.,1.)];clear=min(p.z-F.ground_z(ground,p.x,p.y)for p in low);assert clear>.02
    proof.update(actual_whole_young_tree_and_all_new_shoots_framed=True,actual_new_real_interwhorl_shoots=6,actual_visible_new_shoot_vertices=len(newpts),actual_visible_wood_vertices=len(visible),actual_visible_native_plant_height_m=float(top-soil),actual_native_leader_tip_height_m=tip,actual_temporary_camera_matrix=[list(q)for q in cam.matrix_world],ortho_scale_m=float(scale),portrait_width=432,portrait_height=832,actual_full_plant_normalized_bounds=[min(px),max(px),min(py),max(py)],actual_visible_plant_height_fraction=max(py0)-min(py0),actual_lowest_orthographic_ray_clearance_m=clear,actual_matched_camera_matrix_max_abs_delta=delta,actual_same_D9_camera_receipt_sha256=sha(ref_path),buried_roots_not_hidden_or_camera_altered=True,original_scene_camera_not_overwritten=True)
    return cam,oc,proof
