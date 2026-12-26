"""Distinct actual D10 optimized source/art candidate targeted readiness.
Old exhaustive all-scene independent verification remains held; no claim
of complete acceptance. Same existing D10 file, original D9 source and
physical rooted young stem. Independent focus on actual 18 twig sources,
16 taper shapes, f43 real juvenile physical seats/old roots, and all
533 existing actual direct needles in same source. No native save/render."""
import sys,json,hashlib,collections,math
from pathlib import Path
import numpy as np
from mathutils import Vector,Matrix,Euler
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(BASE/'spruce-d10-canonical-stock-v1'))
import spruce_d10_native_interwhorl as D10
D=D10.D;V=D10.V;N=D10.N;P=D10.P
MP='8b97dff73a6b78b50e665d4fcdfadb4962fcb50185b4626c79b5d1b03e182a66';AP='6d8fb9cf6c72b47887fc2716335d375ec3c784c37371835b51dd6b6e92372b4e';DIAG='f3378429df37124cc13662e6a135c1c2ce9dc81671ea96b825db1e81a28aa541';F1='2b973fcf1e04a4fc376d608f431b11ae0edbb268e18c538c0ae8ce66d9f83586';F2='ad8a4ec27dc328f283d1fbb1600e34e8be11720bc7d392e75e86fae6c8c9559c'
ROOT=BASE/'colorado-blue-spruce/native-d10-targeted-early-art-readiness-v1'
def H(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):assert p.is_file()and not p.is_symlink()and H(p)==h;return json.loads(p.read_bytes())
def context(bpy):
    assert Path(bpy.data.filepath)==D10.MASTER and H(D10.MASTER)==MP
    a=read(D10.AUTH,AP);assert a['native_sha256']==MP and a['native_bytes']==D10.MASTER.stat().st_size and a['source_D9_sha256']==P.D9 and a['source_D10_pure_sha256']==D10.PURE
    assert a['actual_original_source_geometry_not_overwritten']and a['actual_new_individual_needle_count']==501
    assert all(a[k]==v for k,v in json.loads(bpy.data.texts[D10.TEXT].as_string()).items())
    p=BASE/'colorado-blue-spruce/native-reopen-d10-material-canonical-v1/verify-source';z=BASE/'colorado-blue-spruce/native-reopen-d10-source-composable-v1/scene-a'
    assert H(p/'native.log')==F1 and H(z/'native.log')==F2 and not(p/'proof.json').exists()and not(z/'proof.json').exists()
    D10.bind_material_diagnostic(DIAG,MP,AP);x=D10.source(bpy,True)
    bp=D10.ROOT/'baseline-raw/proof.json';assert H(bp)==a['actual_independent_full_raw_D9_baseline_sha256'] and json.loads(bp.read_bytes())['actual_exact_full_raw_D9_ledger_with_roster']==a['actual_original_D9_full_normalized_scene']
    return x,a
def source(bpy,x,a):
    assert D10.verify_twigs(bpy,x,a);D10.verify_taper(x,a['actual_new_taper_keys'])
    assert V.timing_ledger(bpy)==a['actual_exact_original_timing']
    return dict(actual_all_18_new_native_wood_source_meshes_groups_and_501_needle_source_sites_exact=True,actual_exact_all16_new_taper_native_shape_keys=True,actual_original_5488_linked_and_60_carrier_source_context_checked=True,actual_original_3110_axis_timing_camera_source_exact=True,actual_all_previous_D10_canonical_five_new_materials_exact=True,actual_full_old_original_scene_independent_source_not_accepted=True)
def young(bpy,x,a):
    taper=D10.prove_taper(bpy,x,a,43);twigs=D10.prove_twigs(bpy,x,a,43);assert (twigs['actual_real_small_wood_shoot_count'],twigs['actual_individual_new_needles'],twigs['actual_individual_new_open_needles'])==(6,139,139)and twigs['actual_all_real_source_seats_and_surface_error_m']<6e-6
    assert taper['actual_mid_ring_12_new_radius_m']<taper['actual_mid_ring_12_old_radius_m']*.83
    old=read(D.ROOT/'verify-root/proof.json',P.ROOT)['actual_f43_native_continuous_root'];r=D.root_native_pose(bpy,x['c'],x['a'],x['prior']['actual_new_root_native_shape_records'],43,False)
    for k in ('actual_distal_root_tip_highest_m','actual_persistent_socket_error_m','actual_max_local_shape_reconstruction_error_m'):assert abs(r[k]-old[k])<3e-5
    assert r['actual_original_root_count']==7 and r['actual_distal_root_tip_highest_m']<-.08 and r['actual_persistent_socket_error_m']<1e-4 and r['actual_max_local_shape_reconstruction_error_m']<3e-5
    cam=x['a']['ray']['camera'];M=Matrix(cam['matrix']);di=-M.to_3x3().col[2];di.normalize();scale=cam['ortho_scale'];dg=bpy.context.evaluated_depsgraph_get();hits=[];n=0
    for q in old['actual_original_matched_camera_rays']:
        i,j=q['pixel'];origin=M@Vector((((i+.5)/432-.5)*scale*432/832,(.5-(j+.5)/832)*scale,-cam['clip_start']));hit,p,norm,f,obj,_=x['S'].ray_cast(dg,origin,di,distance=20.);assert hit;ob=getattr(obj,'original',obj);ref=q['new_actual_scene_hit'];assert ob.name==ref['object']and int(f)==ref['face_index']and (p-Vector(ref['world_m'])).length<3e-4
        if q['actual_old_distal_exposed_root_hit']:n+=1;assert ob.name not in x['a']['records']
        hits.append(dict(pixel=q['pixel'],actual_hit=ob.name,actual_face=int(f),world=list(p)))
    assert len(hits)==19 and n==7 and old['actual_new_continuous_triangle_samples']['actual_exposed_radius_by_height_m']['0.0']<.014 and old['actual_new_continuous_triangle_samples']['actual_exposed_radius_by_height_m']['0.003']<.012
    return dict(actual_current_D10_f43_taper=taper,actual_current_D10_f43_real_interwhorl_twigs=twigs,actual_original_D9_f43_root_current_actual_pose=r,actual_19_current_same_camera_grade_rays=hits,actual_all_old_7_rods_still_removed=True)
def needles(bpy,x):
    # Exact single f43 specialization of retained D9 source lifecycle.
    # Current D10 taper is allowed to move real host seats, never the
    # original count, source needle template/shape, physiology or old clock.
    c=x['c'];S=x['S'];S.frame_set(43);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();clock=x['C'].evaluated_get(dg);age=float(clock['Years']);day=float(clock['Day']);old=next(q for q in c['oldjuvenile']['actual_growth_and_season_observations']if q['frame']==43)
    active=[0,0];opened=[0,0];gap=0.;long=0.;err=0.;points=[];cache={};proto=c['proto']
    try:
        for k,y in sorted(c['carriers'].items()):
            o=y['obj'];wood=y['wood'];rr=y['new'];g=y['group'];e=o.evaluated_get(dg);m=e.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
            try:
                ids=[j for j,z in enumerate(rr)if float(np.float32(z['birth']))<age<float(np.float32(z['retire']))];active[g]+=len(ids);assert len(m.vertices)==24*len(ids)
                if not ids:continue
                if wood.name not in cache:
                    w=wood.evaluated_get(dg);cache[wood.name]=(w,w.to_mesh())
                w,wm=cache[wood.name];a=m.attributes[V.JR.IDX];b=m.attributes[V.JR.PROIDX];assert len(a.data)==len(b.data)==len(m.vertices)
                groups=collections.defaultdict(dict)
                for vert,j,t in zip(m.vertices,a.data,b.data):assert t.value not in groups[j.value];groups[j.value][t.value]=e.matrix_world@vert.co
                assert set(groups)==set(ids);rot=o.data.attributes['organ_rotation'].data
                for j,p in groups.items():
                    assert set(p)==set(range(24));r=rr[j];seat=w.matrix_world@wm.vertices[r['wood_index0']].co.lerp(wm.vertices[r['wood_index1']].co,r['edge_fraction'])
                    base=sum((p[i]for i in range(4)),Vector((0,0,0)))/4;g0=(base-seat).length;assert g0<3e-5;gap=max(gap,g0)
                    tip=sum((p[i]for i in range(20,24)),Vector((0,0,0)))/4;ln=(tip-base).length;assert ln<.035;long=max(long,ln)
                    r0=dict(r,birth=float(np.float32(r['birth'])),length=float(np.float32(r['length'])));length=V.JR.state(r0,age)[1];T=e.matrix_world.to_3x3()@Euler(rot[j].vector).to_matrix()
                    e0=max((p[i]-(seat+T@(proto.data.vertices[i].co*length))).length for i in range(24));assert e0<3e-5;err=max(err,e0)
                    if ln>.006:opened[g]+=1;points.extend(p.values())
            finally:e.to_mesh_clear()
    finally:
        for w,m in cache.values():w.to_mesh_clear()
    links=[o for o in S.objects if 'shared_distal_site_owner'in o];ledger={o['source_axis_id']:o for o in S.objects if 'distal_spray_sites'in o};assert len(links)==5488;sprays=0
    for o in links:
        i=o['shared_distal_site_owner'];j=o['shared_distal_site_index'];m=ledger[i].data;born=float(m.attributes['organ_birth'].data[j].value);ret=float(m.attributes['organ_retire'].data[j].value);e=o.evaluated_get(dg);on=born<age<ret;assert bool(e.hide_render)==bool(e.hide_viewport)==(not on);sprays+=int(on)
    buds={int(o['d6_early_vegetative_bud_axis']):o for o in S.objects if 'd6_early_vegetative_bud_axis'in o};assert set(buds)==set(c['P'].main[:7]);see=[]
    for i,o in buds.items():
        drv=o.animation_data.drivers;assert o.parent==c['rig'][i]and (o.location-Vector(c['P'].axes[i].at(1.))).length<1e-6 and len(drv)==5 and all(q.driver.is_valid and q.driver.is_simple_expression for q in drv)
        e=o.evaluated_get(dg);on=float(o['d6_bud_birth'])<age<float(o['d6_bud_retire']);assert bool(e.hide_render)==bool(e.hide_viewport)==(not on)
        if on:see.append(i)
    assert [age,day]==[old['actual_age_years'],old['actual_day']]and active==[old['actual_old_direct_needles'],old['actual_new_direct_needles']]==[166,367]and opened==[old['actual_old_opened_needles'],old['actual_new_opened_needles']]==active and len(points)==12792
    assert sprays==old['actual_existing_linked_sprays']==2 and see==old['actual_visible_vegetative_terminal_buds']==[2] and abs(long-old['actual_largest_needle_world_length_m'])<3e-5
    return dict(frame=43,age_years=age,local_day=day,actual_direct_active=active,actual_direct_opened=opened,actual_largest_world_needle_length_m=long,actual_seat_error_m=gap,actual_24_vertex_source_template_reconstruction_error_m=err,actual_linked_sprays=sprays,actual_terminal_buds=see,actual_visible_needle_bounds_m=[[min(p[t]for p in points)for t in range(3)],[max(p[t]for p in points)for t in range(3)]])
def main(bpy,mode,previous,out):
    assert not out.exists();x,a=context(bpy);q=dict(mode=mode,complete=True,native_sha256=MP,source_author_sha256=AP,previous_receipt_sha256=previous,source_material_diagnostic_sha256=DIAG,source_prior_exact_full_native_independent_scope_holds=[F1,F2],actual_artistic_acceptance=False,actual_complete_original_D10_independent_source_acceptance=False)
    if mode=='local-source':assert previous=='-';q['actual_exact_targeted_source']=source(bpy,x,a)
    elif mode in ('f43-physical','f43-original-needles'):
        z=read(ROOT/'local-source/proof.json',previous);assert z['complete']and z['mode']=='local-source'and z['native_sha256']==MP and z['source_author_sha256']==AP and z['actual_exact_targeted_source']['actual_all_18_new_native_wood_source_meshes_groups_and_501_needle_source_sites_exact']
        if mode=='f43-physical':q['actual_f43_native_physical']=young(bpy,x,a)
        else:q['actual_f43_native_original_needle_physical']=needles(bpy,x)
    else:raise AssertionError(mode)
    assert H(D10.MASTER)==MP and H(D10.AUTH)==AP and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    with out.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
if __name__=='__main__':
    import bpy
    mode,prev,out=sys.argv[sys.argv.index('--')+1:];main(bpy,mode,prev,Path(out))
