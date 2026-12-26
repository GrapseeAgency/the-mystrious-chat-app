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
    spec=plan['source'];D10.bind_material_diagnostic('f3378429df37124cc13662e6a135c1c2ce9dc81671ea96b825db1e81a28aa541',spec['native_sha256'],plan['provenance'][spec['author']]);x=D10.source(bpy,True);a=json.loads((BASE/spec['author']).read_bytes());assert a['native_sha256']==spec['native_sha256'] and a['source_D9_sha256']==D10.P.D9 and a['source_D10_pure_sha256']==D10.PURE
    assert all(a[k]==v for k,v in json.loads(bpy.data.texts[D10.TEXT].as_string()).items());proofs={}
    for n,p in spec['proof_paths'].items():
        q=json.loads((BASE/p).read_bytes());assert q['native_sha256']==spec['native_sha256']and q['author_sha256']==plan['provenance'][spec['author']]and q['mode']==n and q['complete'];proofs[n]=q
    assert set(proofs)=={'verify-source','verify-young','verify-mature','verify-original-needle','verify-original-root'}and proofs['verify-source']['actual_all_old_D9_source_normalized_exact']
    assert all(p['actual_original_mature_geometry_exact']for p in proofs['verify-mature']['actual_native_mature_taper'])and all(p['actual_real_small_wood_shoot_count']==0 for p in proofs['verify-mature']['actual_native_mature_new_geometry_physically_absent'])
    assert D10.verify_twigs(bpy,x,a);D10.verify_taper(x,a['actual_new_taper_keys']);assert V.timing_ledger(bpy)==a['actual_exact_original_timing']
    g=dict(actual_D10_exact_new_18_source_twigs_all_501_individual_needles=True,actual_D10_all_16_stored_taper_keys_exact=True,actual_D9_original_3110_ancestry_2379_needle_sites_5488_adult_sprays_7_roots_source_exact=True,actual_all_5_independent_D10_native_proofs={n:plan['provenance'][p]for n,p in spec['proof_paths'].items()},actual_original_needle_material_and_geometry_remain_exact=True)
    return x,a,proofs,g

def physical(bpy,x,a,proofs):
    S=x['S'];assert S.frame_current==43;dg=bpy.context.evaluated_depsgraph_get();age=float(x['C'].evaluated_get(dg)['Years']);assert abs(age-2.8)<1e-5
    Q=next(y for y in proofs['verify-young']['actual_native_young_taper']if y['frame']==43);q,faces=D10.world_trunk(bpy,x);p=q.reshape(-1,32,3);r=np.mean(np.linalg.norm(p-p.mean(1)[:,None,:],axis=2),axis=1);assert abs(r[12]-Q['actual_mid_ring_12_new_radius_m'])<3e-6 and r[12]<Q['actual_mid_ring_12_old_radius_m']*.83
    tw=D10.prove_twigs(bpy,x,a,43);want=next(z for z in proofs['verify-young']['actual_native_young_interwhorl']if z['frame']==43);assert (tw['actual_real_small_wood_shoot_count'],tw['actual_individual_new_needles'],tw['actual_individual_new_open_needles'])==(6,139,139)
    assert all(tw[k]==want[k]for k in ('frame','age_years','day','actual_real_small_wood_shoot_count','actual_individual_new_needles','actual_individual_new_open_needles'))
    assert tw['actual_all_real_source_seats_and_surface_error_m']<6e-6
    q0=proofs['verify-original-root']['actual_original_D9_f43_root'];roots=D9.root_native_pose(bpy,x['c'],x['a'],x['prior']['actual_new_root_native_shape_records'],43,False)
    for k in ('actual_distal_root_tip_highest_m','actual_persistent_socket_error_m','actual_max_local_shape_reconstruction_error_m'):assert abs(roots[k]-q0[k])<3e-5
    old=q0['actual_new_continuous_triangle_samples'];assert old['actual_exposed_radius_by_height_m']['0.0']<.014 and old['actual_exposed_radius_by_height_m']['0.003']<.012 and q0['actual_old_visible_root_rod_rays_no_longer_hit_exposed_root']==7
    cam=x['a']['ray']['camera'];M=Matrix(cam['matrix']);di=-M.to_3x3().col[2];di.normalize();scale=cam['ortho_scale'];rr=[];n=0
    for y in q0['actual_original_matched_camera_rays']:
        i,j=y['pixel'];orig=M@Vector((((i+.5)/432-.5)*scale*432/832,(.5-(j+.5)/832)*scale,-cam['clip_start']));hit,p,norm,face,obj,_=S.ray_cast(dg,orig,di,distance=20.);assert hit;ob=getattr(obj,'original',obj);ref=y['new_actual_scene_hit'];assert ob.name==ref['object']and int(face)==ref['face_index']and (p-Vector(ref['world_m'])).length<3e-4
        if y['actual_old_distal_exposed_root_hit']:n+=1;assert ob.name not in x['a']['records']
        rr.append(dict(pixel=y['pixel'],actual_hit=ob.name,actual_face=int(face),world=list(p)))
    assert n==7 and roots['actual_distal_root_tip_highest_m']<-.08
    return dict(actual_current_mid_bole_radius_m=float(r[12]),actual_prior_same_D9_radius_m=Q['actual_mid_ring_12_old_radius_m'],actual_current_d10_new_twigs=tw,actual_root_grade=roots,actual_19_same_matched_root_rays=rr,actual_old_7_rods_still_removed=True)

def direct(bpy,F,x,proofs):
    # The 2379 original needles remain the same real template, counts and
    # support IDs; their evaluated source seats follow the thinner surface.
    G=load('D9_original_needle_current_native',BASE/'spruce-d9-young-structural-scout-v1/spruce_d9_optical_gate.py');return G.direct(bpy,F,x['c'],{'verify-needle':proofs['verify-original-needle']})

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
