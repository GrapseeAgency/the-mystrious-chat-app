"""D6 focused independent native seedling/young-cambium check.
No save/render. Existing strict D5.1 full readback is a separate bounded leg.
This actual geometry proof checks each visible realized individual needle
against the true evaluated parent wood edge and its original growth/day clock.
"""
import sys,json,hashlib,math,collections,struct
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector,Euler
R=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path.insert(0,str(R))
import spruce_juvenile_d6 as JR
from architecture import build
from continuity_wood import blueprint,branch_geometry
def H(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def f32(x):return np.asarray(x,dtype='<f4').tobytes()
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==4
master_sha,proof_path,proof_sha,out=args;out=Path(out)
master=Path(bpy.data.filepath);assert master.is_file()and H(master)==master_sha and H(proof_path)==proof_sha and not out.exists()
expected=json.loads(Path(proof_path).read_bytes());P=build('spruce');B=blueprint(P,'spruce');plan=JR.prepare(P,B,branch_geometry);pure=JR.pure_proof(P,B,branch_geometry,plan)
assert pure==expected['juvenile_actual_source_proof'],(pure['source_sites_sha256'],expected['juvenile_actual_source_proof']['source_sites_sha256'])
S=bpy.context.scene;C=bpy.data.objects['Clock · plant age apart from local weather'];rig={int(o['native_axis_id']):o for o in S.objects if 'native_axis_id'in o};assert sorted(rig)==list(range(3110))
trunk=bpy.data.objects['Wood continuous bole · shared annual rings'];supports={int(o['replacement_support_id']):o for o in S.objects if 'replacement_support_id'in o}
new={int(o['d6_actual_juvenile_surface_owner']):o for o in S.objects if 'd6_actual_juvenile_surface_owner'in o};assert set(new)==set(plan)
proto=bpy.data.objects['D6 locally realized genuine needle prototype'];orig=bpy.data.objects['Needle · solitary four angled waxed body'];assert len(proto.data.vertices)==len(orig.data.vertices)==24
assert [tuple(q.co)for q in proto.data.vertices]==[tuple(q.co)for q in orig.data.vertices]and [tuple(q.vertices)for q in proto.data.polygons]==[tuple(q.vertices)for q in orig.data.polygons]
assert [v.value for v in proto.data.attributes[JR.PROIDX].data]==list(range(24))and proto.hide_render
for i,rows in plan.items():
    o=new[i];m=o.data;assert o.parent==rig[i] and o['source_axis_id']==i and o['live_station_count']==len(rows)==len(m.vertices)
    assert f32([tuple(v.co)for v in m.vertices])==f32([q['thin']for q in rows])
    for name,key,typ in [(JR.NAMES[0],'thin','vector'),(JR.NAMES[1],'full','vector'),(JR.NAMES[2],'kind','value'),(JR.NAMES[3],'axis_birth','value'),('organ_birth','birth','value'),('organ_retire','retire','value'),('organ_length','length','value'),('tone_seed','tone','value'),('d6_wood_edge_fraction','edge_fraction','value')]:
        a=m.attributes[name];assert a.domain=='POINT'and len(a.data)==len(rows)
        assert f32([tuple(x.vector)if typ=='vector'else x.value for x in a.data])==f32([q[key]for q in rows]),(i,name)
    assert [q.value for q in m.attributes['d6_wood_edge_first'].data]==[q['wood_index0']for q in rows] and [q.value for q in m.attributes['d6_wood_edge_second'].data]==[q['wood_index1']for q in rows]
    rot=m.attributes['organ_rotation'].data
    for q,a in zip(rows,rot):
        z=Vector((0.,0.,1.));z.rotate(Euler(a.vector));assert (z-Vector(q['direction'])).length<3e-6
    assert len(o.modifiers)==1 and o.modifiers[0].type=='NODES'
    g=o.modifiers[0].node_group;assert g.name.endswith('live juvenile cambium')
    assert {q.bl_idname for q in g.nodes}>={'GeometryNodeSetPosition','GeometryNodeRealizeInstances','GeometryNodeInstanceOnPoints','GeometryNodeObjectInfo'}
    assert any(q.bl_idname=='GeometryNodeObjectInfo'and q.inputs['Object'].default_value==proto for q in g.nodes)
    assert len(o.animation_data.drivers)==2 and all(q.driver.is_valid and q.driver.is_simple_expression for q in o.animation_data.drivers)
buds={int(o['d6_early_vegetative_bud_axis']):o for o in S.objects if 'd6_early_vegetative_bud_axis'in o};assert set(buds)==set(P.main[:7])
for i,o in buds.items():
    b=P.axes[i];assert o.parent==rig[i] and (o.location-Vector(b.at(1.))).length<1e-6
    assert abs(o['d6_bud_birth']-(b.birth+b.extension-.075))<1e-7 and abs(o['d6_bud_retire']-(P.axes[P.main[P.main.index(i)+1]].birth+.12))<1e-7
    assert .005<o['d6_bud_length_m']<.012 and len(o.animation_data.drivers)==5 and all(q.driver.is_valid and q.driver.is_simple_expression for q in o.animation_data.drivers)
linked=[o for o in S.objects if 'shared_distal_site_owner'in o];ledger={o['source_axis_id']:o for o in S.objects if 'distal_spray_sites'in o};assert len(linked)==5488
def witness(f):
    S.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();c=C.evaluated_get(dg);age=float(c['Years']);day=float(c['Day'])
    ww=trunk.evaluated_get(dg);wm=ww.to_mesh();active=0;local=0.;measure=0.;visiblepts=[];main_tip=0.
    try:
        for i,rows in plan.items():
            o=new[i];eo=o.evaluated_get(dg);me=eo.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
            actual=[j for j,q in enumerate(rows)if float(np.float32(q['birth']))<age<float(np.float32(q['retire']))]
            active+=len(actual);assert len(me.vertices)==24*len(actual),(f,i,len(me.vertices),len(actual))
            if not actual:
                eo.to_mesh_clear();continue
            b=P.axes[i];wo=ww if b.role=='leader'else supports[i].evaluated_get(dg);m=wm if b.role=='leader'else wo.to_mesh()
            try:
                st=me.attributes[JR.IDX];pv=me.attributes[JR.PROIDX];assert st.domain==pv.domain=='POINT'and len(st.data)==len(me.vertices)==len(pv.data)
                groups=collections.defaultdict(dict)
                for q,j,k in zip(me.vertices,st.data,pv.data):
                    assert k.value not in groups[j.value];groups[j.value][k.value]=eo.matrix_world@q.co
                assert set(groups)==set(actual)
                for j,pts in groups.items():
                    assert set(pts)==set(range(24));row=rows[j];a=m.vertices[row['wood_index0']].co;z=m.vertices[row['wood_index1']].co
                    seat=wo.matrix_world@a.lerp(z,row['edge_fraction']);base=sum((pts[i]for i in range(4)),Vector((0,0,0)))/4
                    err=(seat-base).length;local=max(local,err);assert err<3e-5,(f,i,j,err)
                    tip=sum((pts[i]for i in range(20,24)),Vector((0,0,0)))/4;ln=(tip-base).length;assert ln<.035
                    measure=max(measure,ln)
                    if ln>.006:visiblepts.extend(pts.values())
            finally:
                if b.role!='leader':wo.to_mesh_clear()
                eo.to_mesh_clear()
        # Actual tips of the same persistent original leading wood and true
        # exposed needle geometry, not a frame covering buried 1m roots.
        for i in P.main:
            b=P.axes[i]
            if b.birth<age:
                z=rig[i].evaluated_get(dg).matrix_world@Vector(b.points[-1]);main_tip=max(main_tip,float(z.z))
    finally:ww.to_mesh_clear()
    # Same old mature linked sites, day only affects tone, never a fall drop.
    v=0
    for o in linked:
        i=o['shared_distal_site_owner'];j=o['shared_distal_site_index'];q=ledger[i].data;born=float(q.attributes['organ_birth'].data[j].value);retire=float(q.attributes['organ_retire'].data[j].value)
        e=o.evaluated_get(dg);on=born<age<retire;assert bool(e.hide_render)==bool(e.hide_viewport)==(not on)
        v+=int(on)
    seen=[]
    for i,o in buds.items():
        q=o.evaluated_get(dg);on=float(o['d6_bud_birth'])<age<float(o['d6_bud_retire']);assert bool(q.hide_render)==bool(q.hide_viewport)==(not on)
        if on:seen.append(i)
    result=dict(frame=f,actual_age_years=age,actual_day=day,actual_realized_direct_single_needles=active,actual_largest_needle_world_length_m=measure,actual_max_direct_needle_base_to_physical_wood_edge_m=local,actual_existing_linked_sprays=v,actual_visible_vegetative_terminal_buds=seen,actual_live_leader_tip_height_m=main_tip,actual_visible_needle_points=len(visiblepts))
    if visiblepts:result['actual_visible_needle_bounds_m']=[list(min(p[i]for p in visiblepts)for i in range(3)),list(max(p[i]for p in visiblepts)for i in range(3))]
    return result
old_frame=S.frame_current;obs=[witness(f)for f in (1,43,239,241,593)];S.frame_set(old_frame)
a,b,c,d,e=obs;assert a['actual_realized_direct_single_needles']>=18 and b['actual_realized_direct_single_needles']>=95 and b['actual_visible_vegetative_terminal_buds']
assert a['actual_largest_needle_world_length_m']>.012 and b['actual_largest_needle_world_length_m']>.012 and b['actual_live_leader_tip_height_m']>a['actual_live_leader_tip_height_m']
assert abs(b['actual_day']-c['actual_day'])<1e-5 and c['actual_age_years']>b['actual_age_years'] and c['actual_existing_linked_sprays']>b['actual_existing_linked_sprays']
assert abs(d['actual_age_years']-e['actual_age_years'])<1e-6 and abs(d['actual_day']-e['actual_day'])>1 and d['actual_existing_linked_sprays']==e['actual_existing_linked_sprays']
assert all(z['actual_realized_direct_single_needles']==0 and not z['actual_visible_vegetative_terminal_buds']for z in (c,d,e))
assert H(master)==master_sha and not bpy.utils.blend_paths(absolute=False,packed=False)
q=dict(verified=True,scope='Actual independent juvenile needle seat/lifecycle proof; no art or movie acceptance.',native_sha256=master_sha,native_bytes=master.stat().st_size,actual_old_axes=3110,actual_existing_linked_sprays=5488,source_early_axis_count=len(plan),pure_expected_source_sites_sha256=pure['source_sites_sha256'],actual_verified_new_single_needle_sites=sum(len(v)for v in plan.values()),actual_blue_spruce_early_source_observations=obs,constant_day_growth_f43_f239=True,constant_mature_age_season_f241_f593=True,same_original_single_needle_mesh_coordinates_and_faces=True)
with out.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
