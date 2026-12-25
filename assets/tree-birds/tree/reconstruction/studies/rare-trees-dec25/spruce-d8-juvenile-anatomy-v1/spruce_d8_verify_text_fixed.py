"""D8 actual source-bound strict native anatomical checks.
No mutation except temporary evaluation of existing clock. No save/render.
"""
import sys,json,hashlib,math,collections
from pathlib import Path
import numpy as np
from mathutils import Vector,Matrix,Euler
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from spruce_d8_native import *
sys.path.insert(2,str(BASE/'spruce-d7-root-continuity-v1'))
import d7_root_source as R7
from crown_modules import module
import spruce_bark_maturity as SB
CACHE=BASE/'colorado-blue-spruce/native-reopen-clean-d5-1-cached-v1/source-expectations.json'
def rootset(bpy,expected,new=True):
    assert new
    S=bpy.context.scene;C=bpy.data.objects['Clock · plant age apart from local weather'];rig={int(o['native_axis_id']):o for o in S.objects if 'native_axis_id'in o};assert len(rig)==3110
    roots={str(o['replacement_support_id']):o for o in S.objects if o.get('replacement_support_id')in range(32,39)};assert set(roots)==set(expected['source_root_new_key_data'])
    for i,o in roots.items():
        q=expected['source_root_new_key_data'][i];assert o.parent==rig[int(i)]and o.parent.parent==rig[q['source_existing_parent']] and abs(float(o.parent['socket_fraction'])-q['source_socket'])<1e-7
        assert int(o['collar_sides'])==q['sides']and int(o['collar_rings'])==q['rings']
        assert H(json.dumps([tuple(f.vertices)for f in o.data.polygons],separators=(',',':')).encode())==q['faces_sha256']
        assert [tuple(f.vertices)for f in o.data.polygons]==[tuple(f)for f in q['faces']]
        K=o.data.shape_keys.key_blocks;assert old_key_count(o)==3 and len(K)==3+len(D8.AGES)-1 and [a.name for a in list(K)[:2]]==['Young shoulder','Mature integrated shoulder']
        assert H(f32(coords(K[0])))==q['basis_sha256'] and H(f32(coords(K[1])))==q['mature_sha256']
        assert K[2].name==R7.KEY and K[2].relative_key==K[0] and H(f32(coords(K[2])))==q['new_key_sha256']
        a,b=coords(K[0]),coords(K[2]);assert f32(a[:q['sides']])==f32(b[:q['sides']]) and f32(a[:,:2])==f32(b[:,:2])
        fs=[f.driver for f in o.data.shape_keys.animation_data.drivers if f.data_path=='key_blocks["'+R7.KEY+'"].value'];assert len(fs)==1
        d=fs[0];assert d.is_simple_expression and d.is_valid and d.expression==R7.driver_expr() and len(d.variables)==1 and d.variables[0].targets[0].id==C and d.variables[0].targets[0].data_path=='["Years"]'
    return S,C,rig,roots
def root_pose_one(bpy,expected,roots,rig,C,dg):
    S=bpy.context.scene;f=S.frame_current;ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots'].evaluated_get(dg);clock=C.evaluated_get(dg)
    age=float(clock['Years']);day=float(clock['Day']);want=R7.correction(age);err=0.;highest=-1.;tip=-1.;allpts=[];center=rig[0].evaluated_get(dg).matrix_world.translation;seat=0.
    for i,o in roots.items():
        q=expected['source_root_new_key_data'][i];K=o.data.shape_keys.key_blocks;assert abs(float(K[2].value)-want)<1e-6
        desired=local_pose(o,age);e=o.evaluated_get(dg);m=e.to_mesh()
        try:
            a=np.asarray([tuple(v.co)for v in m.vertices],'f8');assert a.shape==desired.shape and np.isfinite(a).all()
            err=max(err,float(np.max(np.linalg.norm(a-desired,axis=1))))
            points=[e.matrix_world@v.co for v in m.vertices];base=sum(points[:q['sides']],Vector((0,0,0)))/q['sides'];seat=max(seat,(base-rig[int(i)].evaluated_get(dg).matrix_world.translation).length)
            for j,p in enumerate(points):
                hit,z,_,_=ground.ray_cast(Vector((p.x,p.y,4.)),Vector((0,0,-1)),distance=9.);assert hit
                h=float(p.z-z.z);r=math.hypot(p.x-center.x,p.y-center.y);allpts.append((r,h));highest=max(highest,h)
                if j>=len(points)-q['sides']:tip=max(tip,h)
        finally:e.to_mesh_clear()
    assert err<3e-5 and seat<1e-4
    radii=[max((r for r,h in allpts if h>=v),default=0.)for v in (-.0015,0.,.003)]
    if f==43:
        assert abs(age-2.8)<1e-5 and abs(day-100.)<1e-5 and radii[1]<.035 and radii[2]<.035 and tip<-.08,(radii,tip)
    if age>=2.8-1e-5:assert tip<.006
    if age>=19.5:assert want==0. and all(all(float(k.value)==0. for k in list(o.data.shape_keys.key_blocks)[2:])for o in roots.values())
    return dict(frame=f,age_years=age,local_day=day,actual_root_burial_shape_value=want,actual_max_root_shape_reconstruction_error_m=err,actual_max_root_socket_gap_m=seat,actual_exposed_root_radius_m=radii[1],actual_root_radius_above_3mm_m=radii[2],actual_camera_selection_with_old_grade_margin_radius_m=radii[0],actual_root_tip_highest_above_grade_m=tip,actual_root_shoulder_maximum_height_m=highest,mature_old_root_shape_exact_when_no_correction=want==0.)
def bind(bpy,proofdir,receipt):
    proof,blob,rows=sources(proofdir);author=json.loads(Path(receipt).read_bytes());assert D8.disk(bpy.data.filepath)==author['native_sha256'] and Path(bpy.data.filepath).stat().st_size==author['native_bytes'] and author['source_D7_sha256']==D8.D7 and author['source_pure_sha256']==PROOF
    name='D8 · living juvenile cambium, needles and mature source contin';assert len(name.encode())==63 and TEXT.startswith(name) and len(TEXT.encode())==67
    matches=[x for x in bpy.data.texts if x.name==name];assert len(matches)==1
    b=matches[0].as_string().encode();assert len(b)==46773 and H(b)=='f511ff4987e0dc8fc9409d69cf072e711b8ecb6102cce2a8c1f80bd32557cb88'
    embedded=json.loads(b);assert embedded=={k:v for k,v in author.items()if k not in ('native_sha256','native_bytes')}
    C=bpy.data.objects['Clock · plant age apart from local weather']
    records=verify_keys(bpy,proof,blob,C,author['actual_original_key_records']);assert timing_ledger(bpy)==author['actual_preserved_timing_parent_camera_sha256']
    valid_mats(bpy,author,records,C)
    return proof,blob,rows,author,records
def valid_mats(bpy,author,records,C):
    b=author['bark'];old=bpy.data.materials[b['old_material']];m=bpy.data.materials[b['new_material']]
    assert old.name.startswith('D5.1 Blue spruce')and m.name==BARK
    assert graph_signature(old.node_tree)==b['old_full'] and graph_signature(old.node_tree,b['old_node_names'],True)==b['old_core']
    assert graph_signature(m.node_tree)==b['new_full'] and graph_signature(m.node_tree,b['old_node_names'],True)==b['old_core']
    mix=[n for n in m.node_tree.nodes if n.type=='MIX_SHADER'and n.label.startswith('D8 original unchanged mature shader')];assert len(mix)==1 and len(mix[0].inputs[0].links)==len(mix[0].inputs[1].links)==len(mix[0].inputs[2].links)==1
    gate=mix[0].inputs[0].links[0].from_node;assert gate.type=='MAP_RANGE' and gate.clamp and gate.interpolation_type=='SMOOTHERSTEP' and gate.inputs['From Min'].default_value==5. and gate.inputs['From Max'].default_value==19.5 and gate.inputs['To Min'].default_value==1. and gate.inputs['To Max'].default_value==0.
    out=next(n for n in old.node_tree.nodes if n.type=='OUTPUT_MATERIAL');original=out.inputs['Surface'].links[0].from_socket
    assert mix[0].inputs[1].links[0].from_node.name==original.node.name and mix[0].inputs[1].links[0].from_socket.identifier==original.identifier
    a=gate.inputs['Value'].links[0].from_node;assert a.type=='VALUE';drv=[f.driver for f in m.node_tree.animation_data.drivers if f.data_path==a.outputs[0].path_from_id('default_value')];assert len(drv)==1
    d=drv[0];assert d.is_valid and d.is_simple_expression and d.expression=='a' and len(d.variables)==1 and d.variables[0].targets[0].id==C and d.variables[0].targets[0].data_path=='["Years"]'
    S=bpy.context.scene;changed={o.name for o in S.objects if o.type=='MESH'and len(o.data.materials)and o.data.materials[0]==m}
    assert changed==set(records)
    n=author['needle'];p=bpy.data.objects[PROTO];prior=bpy.data.objects['D6 locally realized genuine needle prototype'];o=bpy.data.objects['Needle · solitary four angled waxed body']
    assert len(p.data.vertices)==len(prior.data.vertices)==len(o.data.vertices)==24
    assert p.data.materials[0].name==n['new_needle_material']and prior.data.materials[0].name==n['old_needle_material']
    assert graph_signature(p.data.materials[0].node_tree)==n['new_needle_material_sha256'] and graph_signature(prior.data.materials[0].node_tree)==n['old_needle_material_sha256']
    assert [tuple(v.co)for v in p.data.vertices]==[tuple(v.co)for v in prior.data.vertices]==[tuple(v.co)for v in o.data.vertices] and [tuple(v.vertices)for v in p.data.polygons]==[tuple(v.vertices)for v in prior.data.polygons]==[tuple(v.vertices)for v in o.data.polygons]
    assert [v.value for v in p.data.attributes[JR.PROIDX].data]==list(range(24)) and p.hide_render and prior.hide_render
    return old,m
def pose_anatomy(bpy,P,B,by,rig,dg,age,record,author):
    S=bpy.context.scene;f=S.frame_current;trunk=bpy.data.objects['Wood continuous bole · shared annual rings'];ev=trunk.evaluated_get(dg);me=ev.to_mesh();w=[]
    try:
        A=local_pose(trunk,age);assert len(A)==len(me.vertices)
        trans={i:rig[i].evaluated_get(dg).matrix_world@Matrix.Translation(-Vector(P.xyz(i)))for i in P.main}
        err=max((v.co-trans[B['owner'][j]]@Vector(A[j])).length for j,v in enumerate(me.vertices));assert err<3e-4,(f,err)
        active=[i for i in P.main if P.axes[i].birth<age];owner=active[-1];tip=max(j for j,r in enumerate(B['rings'])if r['owner']==owner)
        for j in (0,tip):
            r=B['rings'][j];M=trans[r['owner']];radius=(me.vertices[j*32].co-M@Vector(r['p'])).length;w.append(radius)
    finally:ev.to_mesh_clear()
    mx=0.;seat=0.;arms=[];active=[]
    for k,o in by.items():
        b=P.axes[k]
        if b.birth>=age or b.retirement<=age:continue
        e=o.evaluated_get(dg);m=e.to_mesh();expected=local_pose(o,age);n=int(o['collar_sides'])
        try:
            a=np.asarray([tuple(v.co)for v in m.vertices],'f8');localerr=float(np.max(np.linalg.norm(a-expected,axis=1)));assert localerr<3e-5,(k,age,localerr);mx=max(mx,localerr)
            c=sum((v.co for v in list(m.vertices)[:n]),Vector((0,0,0)))/n;seat=max(seat,(e.matrix_world@c-rig[k].evaluated_get(dg).matrix_world.translation).length)
            if b.role!='root' and o.name in record:
                z=sum((v.co for v in list(m.vertices)[-n:]),Vector((0,0,0)))/n;arms.append([k,(e.matrix_world@m.vertices[0].co-e.matrix_world@c).length,(e.matrix_world@m.vertices[-1].co-e.matrix_world@z).length])
            active.append(k)
        finally:e.to_mesh_clear()
    assert seat<1e-4 and active
    if f==43:
        assert .003<w[0]<.008 and .0004<w[1]<.002 and arms and all(a<.007 and z<.003 for _,a,z in arms),(w,arms)
    if f==1:assert w[0]<.003
    if age>=19.5:
        for name in record:
            o=bpy.data.objects[name];assert all(float(k.value)==0. for k in list(o.data.shape_keys.key_blocks)[old_key_count(o):])
    return dict(frame=f,age=age,actual_new_bole_base_radius_m=w[0],actual_new_live_tip_radius_m=w[1],actual_active_juvenile_support_radii=arms,actual_world_hook_max_reconstruction_error_m=err,actual_active_support_max_error_m=mx,actual_parent_seat_gap_m=seat,actual_current_active_original_axes=len(active),D8_corrections_zero_after_19p5=age>=19.5)
def verify_site_data(o,rows,P,rig,proto,G,ident,wood):
    m=o.data;i=int(o['source_axis_id']);assert o.parent==rig[i] and len(m.vertices)==len(rows)==int(o['live_station_count'])
    assert f32([tuple(v.co)for v in m.vertices])==f32([q['thin']for q in rows])
    for name,key,typ in [(JR.NAMES[0],'thin','vector'),(JR.NAMES[1],'full','vector'),(JR.NAMES[2],'kind','value'),(JR.NAMES[3],'axis_birth','value'),('organ_birth','birth','value'),('organ_retire','retire','value'),('organ_length','length','value'),('tone_seed','tone','value'),('d6_wood_edge_fraction','edge_fraction','value')]:
        a=m.attributes[name];assert a.domain=='POINT'and len(a.data)==len(rows)
        assert f32([tuple(x.vector)if typ=='vector'else x.value for x in a.data])==f32([q[key]for q in rows]),(i,name)
    assert [q.value for q in m.attributes['d6_wood_edge_first'].data]==[q['wood_index0']for q in rows] and [q.value for q in m.attributes['d6_wood_edge_second'].data]==[q['wood_index1']for q in rows]
    for row,a in zip(rows,m.attributes['organ_rotation'].data):
        z=Vector((0.,0.,1.));z.rotate(Euler(a.vector));assert (z-Vector(row['direction'])).length<3e-6
    assert len(o.modifiers)==1 and o.modifiers[0].type=='NODES'and o.modifiers[0].node_group==G and o.modifiers[0][ident]==wood
    assert len(o.animation_data.drivers)==2 and all(q.driver.is_valid and q.driver.is_simple_expression for q in o.animation_data.drivers)
    assert all(q['wood_index0']<len(wood.data.vertices)and q['wood_index1']<len(wood.data.vertices) for q in rows)
def check_gn(bpy,author,G,proto):
    assert G.name==NEW_G
    assert bpy.data.node_groups[OLD_G].use_fake_user
    assert {q.bl_idname for q in G.nodes}>={'GeometryNodeSetPosition','GeometryNodeRealizeInstances','GeometryNodeInstanceOnPoints','GeometryNodeObjectInfo','GeometryNodeSampleIndex'}
    samples=[n for n in G.nodes if n.bl_idname=='GeometryNodeSampleIndex'];assert len(samples)==2
    indices=set()
    for n in samples:
        assert n.data_type=='FLOAT_VECTOR'and n.domain=='POINT'and not n.clamp and len(n.inputs['Geometry'].links)==len(socket(n,'in','Value').links)==len(n.inputs['Index'].links)==1
        a=n.inputs['Geometry'].links[0].from_node;assert a.bl_idname=='GeometryNodeObjectInfo'and a.transform_space=='RELATIVE' and not a.inputs['As Instance'].default_value and a.inputs['Object'].links[0].from_node.type=='GROUP_INPUT'
        assert socket(n,'in','Value').links[0].from_node.bl_idname=='GeometryNodeInputPosition'
        attr=n.inputs['Index'].links[0].from_node;assert attr.bl_idname=='GeometryNodeInputNamedAttribute'and attr.data_type=='INT';indices.add(attr.inputs['Name'].default_value)
    assert indices=={'d6_wood_edge_first','d6_wood_edge_second'}
    place=next(n for n in G.nodes if n.bl_idname=='GeometryNodeSetPosition');assert place.inputs['Position'].links[0].from_node.label=='D8 real current living woody surface'
    assert len([n for n in G.nodes if n.bl_idname=='GeometryNodeObjectInfo'and n.inputs['Object'].default_value==proto])==1
    assert any(q.identifier==author['needle']['wood_identifier'] and q.name=='Actual living cambium object' for q in G.interface.items_tree if q.item_type=='SOCKET')
def juvenile(bpy,proof,rows,author):
    S=bpy.context.scene;C=bpy.data.objects['Clock · plant age apart from local weather'];P=build('spruce');B=blueprint(P,'spruce');plan=JR.prepare(P,B,branch_geometry);pure=JR.pure_proof(P,B,branch_geometry,plan)
    prior=json.loads((BASE/'colorado-blue-spruce/revision-d6/checks/juvenile-source-proof.json').read_bytes());assert pure==prior['juvenile_actual_source_proof'] and sum(map(len,plan.values()))==744
    rig={int(o['native_axis_id']):o for o in S.objects if 'native_axis_id'in o};assert sorted(rig)==list(range(3110))
    trunk=bpy.data.objects['Wood continuous bole · shared annual rings'];supports={int(o['replacement_support_id']):o for o in S.objects if 'replacement_support_id'in o};new={int(o['d6_actual_juvenile_surface_owner']):o for o in S.objects if 'd6_actual_juvenile_surface_owner'in o};extra={int(o['d8_supplement_owner']):o for o in S.objects if 'd8_supplement_owner'in o}
    assert set(new)==set(plan)==set(rows) and set(extra)=={i for i,q in rows.items()if q};assert sum(map(len,rows.values()))==1635
    G=bpy.data.node_groups[NEW_G];proto=bpy.data.objects[PROTO];ident=author['needle']['wood_identifier'];check_gn(bpy,author,G,proto)
    carriers=[]
    for i,old in sorted(new.items()):
        wo=trunk if P.axes[i].role=='leader'else supports[i]
        verify_site_data(old,plan[i],P,rig,proto,G,ident,wo);carriers.append((i,old,plan[i],wo,False))
        if i in extra:
            verify_site_data(extra[i],rows[i],P,rig,proto,G,ident,wo);carriers.append((i,extra[i],rows[i],wo,True))
    buds={int(o['d6_early_vegetative_bud_axis']):o for o in S.objects if 'd6_early_vegetative_bud_axis'in o};assert set(buds)==set(P.main[:7])
    for i,o in buds.items():
        b=P.axes[i];assert o.parent==rig[i] and (o.location-Vector(b.at(1.))).length<1e-6
        assert abs(o['d6_bud_birth']-(b.birth+b.extension-.075))<1e-7 and abs(o['d6_bud_retire']-(P.axes[P.main[P.main.index(i)+1]].birth+.12))<1e-7 and .005<o['d6_bud_length_m']<.012
        assert len(o.animation_data.drivers)==5 and all(q.driver.is_valid and q.driver.is_simple_expression for q in o.animation_data.drivers)
    linked=[o for o in S.objects if 'shared_distal_site_owner'in o];ledger={o['source_axis_id']:o for o in S.objects if 'distal_spray_sites'in o};assert len(linked)==5488
    def witness(f):
        S.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();c=C.evaluated_get(dg);age=float(c['Years']);day=float(c['Day']);active=[0,0];opened=[0,0];local=0.;long=0.;visiblepts=[];main_tip=0.;cache={}
        try:
            for i,o,rr,wood,newgroup in carriers:
                eo=o.evaluated_get(dg);me=eo.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
                try:
                    actual=[j for j,q in enumerate(rr)if float(np.float32(q['birth']))<age<float(np.float32(q['retire']))];active[int(newgroup)]+=len(actual);assert len(me.vertices)==24*len(actual),(f,i,len(me.vertices),len(actual))
                    if not actual:continue
                    if wood.name not in cache:
                        ev=wood.evaluated_get(dg);cache[wood.name]=(ev,ev.to_mesh())
                    wo,m=cache[wood.name];st=me.attributes[JR.IDX];pv=me.attributes[JR.PROIDX];assert st.domain==pv.domain=='POINT'and len(st.data)==len(me.vertices)==len(pv.data)
                    groups=collections.defaultdict(dict)
                    for q,j,k in zip(me.vertices,st.data,pv.data):
                        assert k.value not in groups[j.value];groups[j.value][k.value]=eo.matrix_world@q.co
                    assert set(groups)==set(actual)
                    for j,pts in groups.items():
                        assert set(pts)==set(range(24));r=rr[j];a=m.vertices[r['wood_index0']].co;z=m.vertices[r['wood_index1']].co
                        seat=wo.matrix_world@a.lerp(z,r['edge_fraction']);base=sum((pts[i]for i in range(4)),Vector((0,0,0)))/4
                        err=(seat-base).length;local=max(local,err);assert err<3e-5,(f,i,j,newgroup,err)
                        tip=sum((pts[i]for i in range(20,24)),Vector((0,0,0)))/4;ln=(tip-base).length;assert ln<.035;long=max(long,ln)
                        if ln>.006:visiblepts.extend(pts.values());opened[int(newgroup)]+=1
                finally:eo.to_mesh_clear()
            for i in P.main:
                b=P.axes[i]
                if b.birth<age:main_tip=max(main_tip,float((rig[i].evaluated_get(dg).matrix_world@Vector(b.points[-1])).z))
        finally:
            for wo,m in cache.values():wo.to_mesh_clear()
        v=0
        for o in linked:
            i=o['shared_distal_site_owner'];j=o['shared_distal_site_index'];q=ledger[i].data;born=float(q.attributes['organ_birth'].data[j].value);retire=float(q.attributes['organ_retire'].data[j].value)
            e=o.evaluated_get(dg);on=born<age<retire;assert bool(e.hide_render)==bool(e.hide_viewport)==(not on);v+=int(on)
        seen=[]
        for i,o in buds.items():
            q=o.evaluated_get(dg);on=float(o['d6_bud_birth'])<age<float(o['d6_bud_retire']);assert bool(q.hide_render)==bool(q.hide_viewport)==(not on)
            if on:seen.append(i)
        result=dict(frame=f,actual_age_years=age,actual_day=day,actual_old_direct_needles=active[0],actual_new_direct_needles=active[1],actual_old_opened_needles=opened[0],actual_new_opened_needles=opened[1],actual_largest_needle_world_length_m=long,actual_max_direct_needle_base_to_physical_wood_edge_m=local,actual_existing_linked_sprays=v,actual_visible_vegetative_terminal_buds=seen,actual_live_leader_tip_height_m=main_tip,actual_visible_needle_points=len(visiblepts))
        if visiblepts:result['actual_visible_needle_bounds_m']=[list(min(p[i]for p in visiblepts)for i in range(3)),list(max(p[i]for p in visiblepts)for i in range(3))]
        return result
    old_frame=S.frame_current;obs=[witness(f)for f in (1,43,85,239,241,593)];S.frame_set(old_frame)
    a,b,y,c,d,e=obs
    assert a['actual_old_direct_needles']==30 and a['actual_new_direct_needles']==67 and b['actual_old_direct_needles']==166 and b['actual_new_direct_needles']==367 and b['actual_old_opened_needles']+b['actual_new_opened_needles']>420 and y['actual_old_direct_needles']==630 and y['actual_new_direct_needles']==1388,(a,b,y)
    assert a['actual_largest_needle_world_length_m']>.012 and b['actual_largest_needle_world_length_m']>.012 and b['actual_visible_vegetative_terminal_buds'] and b['actual_live_leader_tip_height_m']>a['actual_live_leader_tip_height_m']
    assert abs(b['actual_day']-c['actual_day'])<1e-5 and c['actual_age_years']>b['actual_age_years'] and c['actual_existing_linked_sprays']>b['actual_existing_linked_sprays']
    assert abs(d['actual_age_years']-e['actual_age_years'])<1e-6 and abs(d['actual_day']-e['actual_day'])>1 and d['actual_existing_linked_sprays']==e['actual_existing_linked_sprays']
    assert all(z['actual_old_direct_needles']==z['actual_new_direct_needles']==0 and not z['actual_visible_vegetative_terminal_buds']for z in (c,d,e))
    return dict(verified=True,scope='Actual independent D8 native genuine individual needle seats, terminal bud and ordered lifecycle. No artistic acceptance.',actual_original_3110_axes=3110,actual_old_linked_sprays=5488,actual_744_original_direct_sites=744,actual_1635_new_true_direct_sites=1635,source_early_axis_count=len(plan),actual_growth_and_season_observations=obs,constant_day_growth_f43_f239=True,constant_mature_age_season_f241_f593=True)
if __name__=='__main__':
    import bpy
    proofdir,receipt,out=sys.argv[sys.argv.index('--')+1:];out=Path(out);assert not out.exists()
    proof,blob,rows,author,records=bind(bpy,Path(proofdir),receipt)
    q=juvenile(bpy,proof,rows,author);q.update(native_sha256=D8.disk(bpy.data.filepath),native_bytes=Path(bpy.data.filepath).stat().st_size)
    assert q['native_sha256']==author['native_sha256']and not bpy.utils.blend_paths(absolute=False,packed=False)
    with out.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
