"""D6 actual young whole-tree camera and native needle-seat optical gate.
No save, source alteration, render launch or hidden foreground. Exact existing
D5.1 bark/wood/crown gate is a separate pinned import. The only camera is an
unanimated temporary portrait fitted to the *visible* whole 2.8-year tree, not
the already buried root span. Native frame 43, same species clock and optics.
"""
import math,collections,hashlib
import numpy as np
def direct(bpy,F,authority):
    from mathutils import Vector
    S=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();assert S.frame_current==43
    c=bpy.data.objects['Clock · plant age apart from local weather'].evaluated_get(dg);age=float(c['Years']);day=float(c['Day'])
    assert abs(age-2.8)<1e-5 and abs(day-100.)<1e-5 and authority['verified'] and authority['actual_verified_new_single_needle_sites']==744 and authority['actual_old_axes']==3110 and authority['actual_existing_linked_sprays']==5488
    assert authority['same_original_single_needle_mesh_coordinates_and_faces'] and authority['constant_day_growth_f43_f239'] and authority['constant_mature_age_season_f241_f593']
    old=next(q for q in authority['actual_blue_spruce_early_source_observations']if q['frame']==43)
    rig={int(o['native_axis_id']):o for o in S.objects if 'native_axis_id'in o};assert len(rig)==3110
    wood=bpy.data.objects['Wood continuous bole · shared annual rings']
    support={int(o['replacement_support_id']):o for o in S.objects if 'replacement_support_id'in o}
    carriers={int(o['d6_actual_juvenile_surface_owner']):o for o in S.objects if 'd6_actual_juvenile_surface_owner'in o};assert len(carriers)==30 and sum(len(o.data.vertices)for o in carriers.values())==744
    pr=bpy.data.objects['D6 locally realized genuine needle prototype'];orig=bpy.data.objects['Needle · solitary four angled waxed body']
    assert pr.hide_render and len(pr.data.vertices)==len(orig.data.vertices)==24 and [tuple(v.co)for v in pr.data.vertices]==[tuple(v.co)for v in orig.data.vertices] and [tuple(f.vertices)for f in pr.data.polygons]==[tuple(f.vertices)for f in orig.data.polygons]
    e0=wood.evaluated_get(dg);m0=e0.to_mesh();points=[];active=0;maxgap=0.;longest=0.
    try:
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
                assert set(groups)==ids;active+=len(ids)
                leader=int(m.attributes['d6_surface_kind'].data[0].value)==0
                po=e0 if leader else support[i].evaluated_get(dg);pm=m0 if leader else po.to_mesh()
                try:
                    for j,p in groups.items():
                        assert set(p)==set(range(24))
                        i0=m.attributes['d6_wood_edge_first'].data[j].value;i1=m.attributes['d6_wood_edge_second'].data[j].value;t=float(m.attributes['d6_wood_edge_fraction'].data[j].value)
                        seat=po.matrix_world@pm.vertices[i0].co.lerp(pm.vertices[i1].co,t)
                        base=sum((p[k]for k in range(4)),Vector((0,0,0)))/4
                        gap=(seat-base).length;maxgap=max(maxgap,gap);assert gap<3e-5
                        tip=sum((p[k]for k in range(20,24)),Vector((0,0,0)))/4;ln=(tip-base).length;assert ln<.035;longest=max(longest,ln)
                        if ln>.006:points.extend(p.values())
                finally:
                    if not leader:po.to_mesh_clear()
            finally:e.to_mesh_clear()
    finally:e0.to_mesh_clear()
    assert active==old['actual_realized_direct_single_needles']==166 and len(points)==old['actual_visible_needle_points']==3984 and maxgap<3e-5
    bounds=[[min(p[k]for p in points)for k in range(3)],[max(p[k]for p in points)for k in range(3)]]
    assert max(abs(a-b)for A,B in zip(bounds,old['actual_visible_needle_bounds_m'])for a,b in zip(A,B))<3e-5 and abs(longest-old['actual_largest_needle_world_length_m'])<3e-5
    linked=[o for o in S.objects if 'shared_distal_site_owner'in o and not o.evaluated_get(dg).hide_render];assert len(linked)==old['actual_existing_linked_sprays']==2
    buds=[o for o in S.objects if 'd6_early_vegetative_bud_axis'in o and not o.evaluated_get(dg).hide_render];bid=sorted(int(o['d6_early_vegetative_bud_axis'])for o in buds);assert bid==old['actual_visible_vegetative_terminal_buds']==[2]
    linkedpts=[p for o in linked for p in F.worldpts(o,dg)];budpts=[p for o in buds for p in F.worldpts(o,dg)]
    assert linkedpts and budpts
    return points,linkedpts,budpts,dict(age_years=age,local_day=day,actual_direct_visible_needle_count=active,actual_visible_direct_needle_vertices=len(points),actual_direct_needle_bounds_m=bounds,actual_max_seat_error_m=maxgap,actual_longest_needle_m=longest,actual_existing_linked_sprays=len(linked),actual_visible_linked_geometry_vertices=len(linkedpts),actual_terminal_vegetative_bud_axes=bid,actual_visible_bud_geometry_vertices=len(budpts),actual_original_needle_prototype_unchanged=True)
def fit(bpy,F,expected,authority):
    from mathutils import Vector,Matrix
    S,dg=F.setframe(bpy,43);dp,lp,bp,proof=direct(bpy,F,authority)
    ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots'];center=bpy.data.objects['Clock · plant age apart from local weather']
    rig={int(x['native_axis_id']):x for x in S.objects if 'native_axis_id'in x}
    base=rig[0].evaluated_get(dg).matrix_world.translation;soil=F.ground_z(ground,base.x,base.y)
    wood=bpy.data.objects['Wood continuous bole · shared annual rings'];age=proof['age_years']
    # All actually emerged woody surface from the same plant. The far buried
    # root tips are not included as framing targets, but remain fully rendered.
    branch=[]
    for o in S.objects:
        if o==wood or not o.name.startswith('Wood ') or o.hide_render or o.parent is None or 'native_axis_id'not in o.parent:continue
        i=int(o.parent['native_axis_id']);q=expected['source_rig_ancestry'][str(i)]
        if float(q[1])>=age or o.evaluated_get(dg).hide_render:continue
        branch.extend(F.worldpts(o,dg))
    wp=F.worldpts(wood,dg)+branch
    visible=[p for p in wp if p.z>soil-.08 and p.z>=F.ground_z(ground,p.x,p.y)-.0015]
    assert visible
    old=next(q for q in authority['actual_blue_spruce_early_source_observations']if q['frame']==43);tip=old['actual_live_leader_tip_height_m']
    # A true rooted whole tree plus actual visible needles, linked needle
    # sprays and buds. No hand-selected visual crop or invented plant geometry.
    pts=visible+dp+lp+bp;top=max(p.z for p in pts);assert top>tip-.025 and top<tip+.18
    az=expected['branch_source']['root_azimuth']+.92
    groundpts=[Vector((base.x+x,base.y+y,F.ground_z(ground,base.x+x,base.y+y)))for x,y in ((-.08,-.08),(-.08,.08),(.08,-.08),(.08,.08))]
    pts+=groundpts;aim=F.vmean([Vector((base.x,base.y,soil)),Vector((base.x,base.y,top))])
    direction=Vector((math.cos(az),math.sin(az),0));dist=max(1.10,3.1*(top-soil));eye=aim+direction*dist+Vector((0,0,.35*dist))
    rot=(aim-eye).to_track_quat('-Z','Y');basis=rot.to_matrix();right=basis.col[0];up=basis.col[1]
    xx=[float((p-aim).dot(right))for p in pts];yy=[float((p-aim).dot(up))for p in pts]
    shift=right*((min(xx)+max(xx))*.5)+up*((min(yy)+max(yy))*.5);aim+=shift;eye+=shift
    aspect=432/832;scale=max(.23,(max(yy)-min(yy))*1.20,(max(xx)-min(xx))*1.20/aspect)
    fw=-basis.col[2]
    for k in range(3):
        low=[eye+right*x*scale*aspect*.5-up*scale*.5 for x in (-1.,0.,1.)]
        min_clear=min(p.z-F.ground_z(ground,p.x,p.y)for p in low)
        if min_clear>.025:break
        assert fw.z<-.08;eye-=fw*((.04-min_clear)/(-fw.z)+.02)
    low=[eye+right*x*scale*aspect*.5-up*scale*.5 for x in (-1.,0.,1.)]
    min_clear=min(p.z-F.ground_z(ground,p.x,p.y)for p in low);assert min_clear>.02
    cam,oldcam=F.camera_exact(bpy,Matrix.Translation(eye)@basis.to_4x4(),scale)
    inv=cam.matrix_world.inverted();pr=[inv@p for p in pts];assert all(p.z<0 for p in pr)
    px=[.5+p.x/(scale*aspect)for p in pr];py=[.5+p.y/scale for p in pr]
    assert min(px)>.02 and max(px)<.98 and min(py)>.02 and max(py)<.98
    plant=[inv@p for p in visible+dp+lp+bp];py0=[.5+p.y/scale for p in plant]
    assert max(py0)-min(py0)>.45 and scale<1.45
    proof.update(actual_whole_young_tree_framed=True,actual_visible_wood_vertices=len(visible),actual_visible_native_plant_height_m=float(top-soil),actual_native_leader_tip_height_m=tip,actual_temporary_camera_matrix=[list(q)for q in cam.matrix_world],ortho_scale_m=float(cam.data.ortho_scale),portrait_width=432,portrait_height=832,actual_full_plant_normalized_bounds=[min(px),max(px),min(py),max(py)],actual_visible_plant_height_fraction=max(py0)-min(py0),actual_lowest_orthographic_ray_clearance_m=min_clear,buried_root_span_not_framing_target_but_geometry_unmodified=True,original_scene_camera_not_overwritten=True)
    return cam,oldcam,proof
