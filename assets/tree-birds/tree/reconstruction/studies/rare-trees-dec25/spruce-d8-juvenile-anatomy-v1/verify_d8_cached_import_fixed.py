"""D7 exact original D5.1/D6 structural native verification plus explicit root-only added shape, no render/save.
Move deterministic original expected data only; all native checks unchanged."""
import collections, json, math, struct, hashlib
import numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from architecture import build
from continuity_wood import integrated_support
import spruce_bark_maturity as SB
from spruce_d8_verify_text_fixed import rootset,root_pose_one,bind,old_key_count,local_pose,pose_anatomy,D8,valid_mats,BARK
from spruce_bark_maturity import NAMES,REST,CENTER,CLOCK_PROP,get_float,get_vec,fields_template,_kcoords,check_rows
def f32(x):return struct.pack("<f",x)
def exact_vec(a,b):return all(f32(x)==f32(y) for x,y in zip(a,b))
def native_driver_channels(o):
    owners=[o]
    if o.data and getattr(o.data,"shape_keys",None):owners.append(o.data.shape_keys)
    found=[]
    for item in owners:
        if item.animation_data:
            found.extend(item.animation_data.drivers)
    for fc in found:
        assert fc.driver.is_simple_expression and fc.driver.is_valid,(o.name,fc.data_path,fc.driver.expression)
    return len(found)
def verify_structural(bpy,key,rig,C,cache,rootproof,proofdir,authorpath):
    S=bpy.context.scene
    assert key=='spruce'
    proof,blob,rows,author,records=bind(bpy,proofdir,authorpath)
    old_mat=bpy.data.materials[author['bark']['old_material']];new_mat=bpy.data.materials[author['bark']['new_material']]
    import d7_root_source as D7
    rootproof=json.loads(Path(rootproof).read_bytes());assert rootproof['source_D6_clean_master_sha256']==D7.D6_MASTER and rootproof['source_D6_bounds_native_receipt_sha256']==D7.D6_BOUNDS
    d7_rows=rootproof['source_root_new_key_data'];assert set(d7_rows)==set(map(str,range(32,39)))
    _,c7,rig7,roots7=rootset(bpy,rootproof,True);assert c7==C and rig7==rig;actual_root_grade=[]
    payload=Path(cache).read_bytes();assert len(payload)==23068128 and hashlib.sha256(payload).hexdigest()=='8ec617390c2a30d5d51a8b940ebdc80447e7b32257190f607ed51f6792082801'
    expected=json.loads(payload);assert expected['source_manifest_sha256']=='1cd4c25d6c8cf7fdd99fdf70427718d3a7e206ff1e06cdcdce9defea65916e98'
    assert expected['stock_python']=='3.13.5'and expected['stock_numpy']=='2.2.4'
    P=build(key);B=expected['blueprint'];n=len(B["full"]);F=B["faces"];R=B["rings"];sides=40 if key=="eucalyptus" else 32
    ids=[b.id for b in P.axes if integrated_support(P,b)];assert set(expected['branches'])==set(expected['source_bark_fields']['support'])==set(map(str,ids))
    B["report"]["actual_single_tube_proximal_supports"]=len(ids)
    B["report"]["proximal_union_style"]="Embedded matched shaft and same bark field; no duplicated outer collar. Not Boolean-fused."
    trunk=bpy.data.objects["Wood continuous bole · shared annual rings"]
    assert not trunk.hide_render and not trunk.hide_viewport and trunk.parent is None and trunk.matrix_world.is_identity
    assert trunk["single_closed_trunk"] and json.loads(trunk["continuous_bole_report"])==B["report"]
    assert len(trunk.data.vertices)==n and len(trunk.data.polygons)==len(F)
    for f,z in zip(trunk.data.polygons,F):assert tuple(f.vertices)==tuple(z)
    edge=collections.Counter(tuple(sorted((a,b)))for f in F for a,b in zip(f,f[1:]+f[:1]))
    assert len(edge)==len(trunk.data.edges) and all(c==2 for c in edge.values())
    SB.check_rows(trunk.data,expected['source_bark_fields']['trunk'])
    assert old_key_count(trunk)==2 and len(trunk.data.shape_keys.key_blocks)==2+len(records[trunk.name]['keys']) and trunk.data.materials[0]==new_mat
    for j,k in enumerate(list(trunk.data.shape_keys.key_blocks)[:2]):
        want=B["thin"] if j==0 else B["full"]
        assert all(exact_vec(q.co,p) for q,p in zip(k.data,want))
    for j,v in enumerate(trunk.data.vertices):
        groups=v.groups;assert len(groups)==1 and abs(groups[0].weight-1)<1e-6
        assert trunk.vertex_groups[groups[0].group].name==f"Existing axis {B['owner'][j]}"
    mods=list(trunk.modifiers);assert len(mods)==len(P.main) and all(m.type=="HOOK" for m in mods)
    assert {m.object["native_axis_id"]for m in mods}==set(P.main)
    for m in mods:
        i=m.object["native_axis_id"];assert m.object==rig[i] and m.vertex_group==f"Existing axis {i}"
        ref=Matrix.Translation(-Vector(P.xyz(i)))
        assert max(abs(m.matrix_inverse[a][b]-ref[a][b]) for a in range(4)for b in range(4))<1e-5
    old=[q for q in S.objects if q.get("legacy_segment_hidden")]
    assert len(old)==len(P.main) and {q.parent["native_axis_id"] for q in old}==set(P.main)
    assert all(q.hide_render and q.hide_viewport for q in old)
    collar=[q for q in S.objects if "existing_parent_support_id" in q]
    assert len(collar)==len(ids) and {q["replacement_support_id"] for q in collar}==set(ids)
    by={q["replacement_support_id"]:q for q in collar};prior={}
    for i in ids:
        b=P.axes[i];o=by[i];assert o.parent==rig[i] and o.parent.parent==rig[b.parent]
        assert o["existing_parent_support_id"]==b.parent and bpy.data.objects.get("Wood %04d · %s"%(i,b.role)) is None
        q=expected['branches'][str(i)];prior[i]=q
        assert o["collar_sides"]==q["sides"] and o["collar_rings"]==q["rings"]
        assert len(o.data.vertices)==len(q["full"]) and len(o.data.polygons)==len(q["faces"])
        assert all(tuple(f.vertices)==tuple(z) for f,z in zip(o.data.polygons,q["faces"]))
        assert o.data.materials[0]==(new_mat if o.name in records else old_mat)
        SB.check_rows(o.data,expected['source_bark_fields']['support'][str(i)])
        assert all(f32(a.value)==f32(z)for a,z in zip(o.data.attributes["local_bark_phase"].data,q["phase"]))
        assert all(exact_vec(a.vector,z)for a,z in zip(o.data.attributes["bark_rest_position"].data,q["world"]))
        K=o.data.shape_keys.key_blocks
        original_key_count=3 if b.parent in prior else 2
        D8_n=len(records[o.name]['keys'])if o.name in records else 0
        if b.role=='root':
            assert i in range(32,39) and original_key_count==2 and old_key_count(o)==3 and len(K)==3+D8_n and K[2].name==D7.KEY and K[2].relative_key==K[0]
            row=d7_rows[str(i)];assert all(exact_vec(a.co,z)for a,z in zip(K[2].data,row['new_key'])) and len(K[2].data)==len(row['new_key'])
            assert all(exact_vec(a.co,z.co)for a,z in zip(list(K[2].data)[:q['sides']],list(K[0].data)[:q['sides']]))
            dr=[f.driver for f in o.data.shape_keys.animation_data.drivers if f.data_path=='key_blocks["'+D7.KEY+'"].value'];assert len(dr)==1 and dr[0].expression==D7.driver_expr() and dr[0].is_simple_expression and dr[0].is_valid and len(dr[0].variables)==1 and dr[0].variables[0].targets[0].id==C and dr[0].variables[0].targets[0].data_path=='["Years"]'
        else:assert old_key_count(o)==original_key_count and len(K)==original_key_count+D8_n
        assert all(exact_vec(a.co,z)for a,z in zip(K[0].data,q["thin"]))
        N=q["sides"]
        wanted=q["thin"][:N]+q["full"][N:] if b.parent in prior else q["full"]
        assert all(exact_vec(a.co,z)for a,z in zip(K[1].data,wanted))
        if b.parent in prior:
            p0=prior[b.parent];assert max((Vector(a)-Vector(z)).length for a,z in zip(p0["world"][-N:],q["world"][:N]))<1e-7
            assert all(exact_vec(a.co,z)for a,z in zip(K[2].data,q["full"][:N]+q["thin"][N:]))
    assert not any(q.name.startswith("Wood integrated collar sleeve")for q in S.objects)
    if key=='eucalyptus':
        scars=[o for o in S.objects if o.name.startswith('Wood scar ')]
        assert all(o.data.materials[0]==trunk.data.materials[0] and 'local_bark_phase' in o.data.attributes and 'bark_rest_position' in o.data.attributes for o in scars)
    skins=[q for q in S.objects if q.get("actual_longitudinal_peel")]
    assert len(skins)==len(B["ribbons"])
    for i,(o,b) in enumerate(zip(sorted(skins,key=lambda v:v.name),B["ribbons"])):
        assert abs(float(o["strip_clock_offset"])-b["phase"]*365)<1e-7
        assert len(o.data.vertices)==len(b["full"]) and len(o.data.polygons)==len(b["faces"])
        assert all(tuple(f.vertices)==tuple(z)for f,z in zip(o.data.polygons,b["faces"]))
        assert [q.name for q in o.data.shape_keys.key_blocks]==["Young continuous skin","Mature radial cambium","Local released bark curl"]
        assert o.data.shape_keys.key_blocks[-1].relative_key==o.data.shape_keys.key_blocks[1]
        for k,pts in zip(o.data.shape_keys.key_blocks,[b["thin"],b["full"],b["curl"]]):
            assert all(exact_vec(v.co,p)for v,p in zip(k.data,pts))
        assert {m.object["native_axis_id"]for m in o.modifiers}==set(b["owner"])
    planted_proof=verify_terrain_cached(bpy,P,key,expected['terrain'],expected['source_contact_proof'])
    skin_proof=verify_other_skin_D8(bpy,P,C,trunk,by,old_mat,new_mat,records)
    phases=[];mx=27.5 if key=="eucalyptus" else 34.2
    for f in (1,43,85,135,241,338,423,506,593,672,696):
        S.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();clock=C.evaluated_get(dg)
        age=float(clock["Years"]);day=float(clock["Day"]);x=min(1.,max(0.,age/mx));g=x*(.6+.4*x)
        visible=0
        for o in skins:
            d=(day+float(o["strip_clock_offset"]))%365
            expected=age<7.8 or d<299
            z=o.evaluated_get(dg);assert bool(z.hide_render)==bool(z.hide_viewport)==expected
            native_driver_channels(o);visible+=not expected
        row=dict(frame=f,age=age,day=day,visible_ribbons=visible)
        if age>=19.5:
            assert all(all(float(k.value)==0. for k in list(bpy.data.objects[name].data.shape_keys.key_blocks)[old_key_count(bpy.data.objects[name]):])for name in records)
        actual_root_grade.append(root_pose_one(bpy,rootproof,roots7,rig,C,dg))
        if f in (43,241):
            ev=trunk.evaluated_get(dg);m=ev.to_mesh()
            try:
                assert len(m.vertices)==n
                trans={i:rig[i].evaluated_get(dg).matrix_world@Matrix.Translation(-Vector(P.xyz(i)))for i in P.main}
                err=0.;desired=local_pose(trunk,age)
                for j in range(n):
                    v=Vector(desired[j])
                    p=trans[B["owner"][j]]@v
                    assert all(math.isfinite(a)for a in m.vertices[j].co)
                    err=max(err,(m.vertices[j].co-p).length)
                assert err<3e-4,(f,err)
            finally:ev.to_mesh_clear()
            seat=0.;active=0;max_joint_gap=0.
            for o in collar:
                i=o.parent["native_axis_id"];b=P.axes[i]
                if b.birth>=age or b.retirement<=age:continue
                eo=o.evaluated_get(dg);me=eo.to_mesh()
                try:
                    c=sum((v.co for v in list(me.vertices)[:int(o['collar_sides'])]),Vector((0,0,0)))/int(o['collar_sides'])
                    seat=max(seat,(eo.matrix_world@c-rig[i].evaluated_get(dg).matrix_world.translation).length)
                    active+=1
                    native_driver_channels(o)
                finally:eo.to_mesh_clear()
            assert seat<1e-4 and active>0
            row.update(evaluated_hook_vertex_error_m=err,collar_axil_center_error_m=seat,active_collars=active)
        if f in (1,43,85):row['D8_actual_corrected_cambial_pose']=pose_anatomy(bpy,P,B,by,rig,dg,age,records,author)
        if f in (241,423):row['D5.1_actual_live_skin_radius_and_age']=native_pose_measure_D7(bpy,P,B,trunk,by,prior,rig,dg,age)
        phases.append(row)
    assert all(x["visible_ribbons"]==0 for x in phases if x["age"]<7.8)
    if skins:
        assert len({x["visible_ribbons"] for x in phases if x["age"]>=7.8})>=2
    assert len(actual_root_grade)==11
    return dict(D8_actual_root_grade=dict(actual_same_original_root_axes=7,actual_original_root_two_native_keys_and_first_ring_exact=True,actual_original_root_XY_exact=True,actual_age_grade_observations=actual_root_grade,actual_f43_root_exposure_reduced_for_real_physical_reason=True),actual_D8_static_key_count=sum(len(v['keys'])for v in records.values()),static_blueprint=B["report"],actual_reopened_root_terrain=planted_proof,local_skin_age_and_radius=skin_proof,actual_closed_native_mesh=True,old_leader_meshes_hidden=len(old),actual_replacement_proximal_tubes=len(collar),native_trunk_simple_valid_driver_channels=native_driver_channels(trunk),native_time_observations=phases,limits="One source-rooted replacement shaft per proximal axis, no separate outer sleeve; same pigment field and matched continuation rings. Trunk/branch surfaces overlap, not a Boolean-fused crown; optical seam acceptance requires native close views.")

def verify_terrain_cached(bpy,P,key,q,source_contact_proof):
    import struct
    q['root_geo']={int(i):v for i,v in q['root_geo'].items()}
    def f32(x):return struct.pack('<f',x)
    for n,tag in [('Uneven continuous terrain under and beyond real roots','ground'),('Fine curved rooted ground blades','grass'),('Individual curved fallen eucalyptus leaves'if key=='eucalyptus'else'Individual fallen spruce needles','litter')]:
        o=bpy.data.objects[n];a=q[tag];v,f=a[:2]
        assert len(o.data.vertices)==len(v) and len(o.data.polygons)==len(f)
        assert all(all(f32(x)==f32(y)for x,y in zip(a.co,b))for a,b in zip(o.data.vertices,v))
        assert all(tuple(a.vertices)==tuple(b)for a,b in zip(o.data.polygons,f))
        if tag!='ground':assert all(a.material_index==b for a,b in zip(o.data.polygons,q[tag][2]))
    from mathutils import Vector
    S=bpy.context.scene;original=S.frame_current;ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots'];root_objects={o['replacement_support_id']:o for o in S.objects if 'replacement_support_id'in o and P.axes[int(o['replacement_support_id'])].role=='root'}
    assert len(root_objects)==len(q['root_geo'])
    observation=[]
    try:
        for f in (43,85,241,423):
            S.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();geo=ground.evaluated_get(dg);highest=-1.
            for i,o in root_objects.items():
                ev=o.evaluated_get(dg);m=ev.to_mesh()
                try:
                    n=q['root_geo'][i]['sides']
                    for v in list(m.vertices)[-n:]:
                        w=ev.matrix_world@v.co;hit,p,normal,idx=geo.ray_cast(Vector((w.x,w.y,4.)),Vector((0,0,-1.)),distance=9.)
                        assert hit;highest=max(highest,w.z-p.z)
                finally:ev.to_mesh_clear()
            assert highest<.006,(f,highest)
            observation.append(dict(frame=f,max_evaluated_root_tip_above_real_terrain_m=highest))
    finally:S.frame_set(original)
    return dict(native_evaluated_root_grade_over_growth_and_season=observation,root_grade_contact=source_contact_proof,actual_terrain_vertices=len(q['ground'][0]),actual_curved_grass_quads=len(q['grass'][1]),actual_litter_quads=len(q['litter'][1]))

def native_pose_measure_D7(bpy,P,B,trunk,by,prior,rig,dg,age):
    from mathutils import Matrix,Vector
    # Use actual evaluated vertices + the real original stored ring centres, not guessed radius.
    ev=trunk.evaluated_get(dg);me=ev.to_mesh();observations=[];err=0.;scale_error=0.
    try:
        active=[j for j,r in enumerate(B['rings'])if P.axes[r['owner']].birth+.06<age]
        use=sorted(set([0,active[len(active)//2],active[-1]]))if active else [0]
        for j in use:
            r=B['rings'][j];b=P.axes[r['owner']]
            if age<=b.birth+.06:continue
            i=j*32;raw=SB._native_row(trunk.data,i);q=SB.state(raw,age)
            m=rig[b.id].evaluated_get(dg).matrix_world;M=m@Matrix.Translation(-Vector(P.xyz(b.id)))
            measured=(me.vertices[i].co-M@Vector(r['p'])).length
            want=max(.000035,SB.smooth((age-b.birth)/b.extension));scale_error=max(scale_error,abs(m.to_scale().x-want))
            err=max(err,abs(measured-q['live_radius_m']))
            observations.append(dict(kind='shared_bole',axis=b.id,ring=j,measured_live_radius_m=measured,**q))
    finally:ev.to_mesh_clear()
    for i in (32,438,446):
        if i not in by or P.axes[i].birth+.06>=age:continue
        o=by[i];e=o.evaluated_get(dg);Q=prior[i];me=e.to_mesh();scale=e.matrix_world.to_scale()
        try:
            assert max(abs(v-scale.x)for v in scale)<1e-5
            for j in (0,Q['rings']//2,Q['rings']-1):
                k=j*Q['sides'];raw=SB._native_row(o.data,k);q=SB.state(raw,age,scale.x)
                center=Vector(Q['centers'][j])
                if P.axes[i].role=='root':
                    K=o.data.shape_keys.key_blocks;d=K[2].data[k].co-K[0].data[k].co
                    assert abs(d.x)<1e-9 and abs(d.y)<1e-9
                    center+=d*float(K[2].value)
                measured=(e.matrix_world@me.vertices[k].co-e.matrix_world@center).length
                err=max(err,abs(measured-q['live_radius_m']))
                observations.append(dict(kind='actual_existing_support',axis=i,ring=j,measured_live_radius_m=measured,**q))
        finally:e.to_mesh_clear()
    # Tiny actual shared shoot, if one is live: real underlying tube radius
    # transformed by evaluated object scale; local site birth copied from ledger.
    for o in bpy.context.scene.objects:
        if 'shared_distal_site_owner' not in o or o.evaluated_get(dg).hide_render:continue
        ev=o.evaluated_get(dg);scale=ev.matrix_world.to_scale();assert max(abs(v-scale.x)for v in scale)<1e-5
        raw=SB._native_row(o.data,0);q=SB.state(raw,age,scale.x,float(o[SB.CLOCK_PROP]))
        v=o.data.vertices[0].co;c=Vector(raw[7]);measured=(ev.matrix_world@v-ev.matrix_world@c).length
        err=max(err,abs(measured-q['live_radius_m']));assert q['mature_bark_fraction']<.001
        observations.append(dict(kind='actual_linked_twig',owner=int(o['shared_distal_site_owner']),site=int(o['shared_distal_site_index']),measured_live_radius_m=measured,**q));break
    assert observations and err<3e-5 and scale_error<3e-5,(age,err,scale_error)
    return dict(actual_live_radius_reconstruction_max_error_m=err,actual_hook_scale_max_error=scale_error,actual_radius_and_age_witnesses=observations,scope='Actual evaluated native geometric radius, source scalar maturity graph; visual acceptance separately required.')

# Original D5.1 strict material/site/linked source proof; only the exact D8
# material assignment differs on the explicitly identified changed wood objects.
def verify_other_skin_D8(bpy,P,C,trunk,by,old,new,records):
    from crown_modules import module
    S=bpy.context.scene;mat=old;assert mat.name.startswith('D5.1 Blue spruce')and trunk.data.materials[0]==new
    g=mat.node_tree;nodes=g.nodes
    a={n.attribute_name for n in nodes if n.type=='ATTRIBUTE'and n.attribute_type=='GEOMETRY'};assert a==set(NAMES)|{REST}
    obj=[n for n in nodes if n.type=='ATTRIBUTE'and n.attribute_type=='OBJECT'];assert len(obj)==1 and obj[0].attribute_name==CLOCK_PROP
    tr=[n for n in nodes if n.bl_idname=='ShaderNodeVectorTransform'];assert len(tr)==1 and tr[0].vector_type=='VECTOR'and tr[0].convert_from=='OBJECT'and tr[0].convert_to=='WORLD'
    drivers=list(g.animation_data.drivers);assert len(drivers)==1
    d=drivers[0].driver;assert d.is_simple_expression and d.is_valid and d.expression=='a' and len(d.variables)==1 and d.variables[0].targets[0].id==C and d.variables[0].targets[0].data_path=='["Years"]'
    b=[n for n in nodes if n.type=='BUMP'];assert len(b)==1 and b[0].inputs['Distance'].is_linked and b[0].inputs['Strength'].is_linked
    assert any(n.type=='TEX_VORONOI'and n.feature=='DISTANCE_TO_EDGE'for n in nodes)
    assert all(o.data.materials[0]==(new if o.name in records else mat)for o in by.values())
    # Original fine twig tubes still use exact D5 shape keys. Verify new fields
    # against their actual stored paired coordinates, not another generated tube.
    fine=0;max_center=max_radius=max_rest=0.
    for o in bpy.data.collections['02 · continuous stem sections'].objects:
        if o==trunk or 'replacement_support_id'in o:continue
        assert o.name.startswith('Wood ')and o.parent and 'native_axis_id'in o.parent
        q=P.axes[int(o.parent['native_axis_id'])];assert o.data.materials[0]==mat;K=o.data.shape_keys.key_blocks;assert len(K)==2
        thin,full=_kcoords(K[0]),_kcoords(K[1]);center=(thin-.018*full)/.982;radius=np.linalg.norm(full-center,axis=1)
        S0=14 if q.role=='leader'else 8;N0=11 if q.role=='leader'else 6;assert len(full)==S0*N0
        tissue=np.repeat(np.array([q.birth+q.extension*(j/(N0-1))for j in range(N0)],np.float32),S0)
        assert np.array_equal(get_float(o.data,NAMES[1]),tissue)
        for n,w in zip(NAMES[2:],(q.birth,q.extension,q.birth,4. if q.role in('leader','root')else 2.)):
            assert np.all(get_float(o.data,n)==np.float32(w)),n
        origin=np.asarray(P.xyz(q.id),dtype=np.float64)
        er=float(np.max(np.abs(get_float(o.data,NAMES[0]).astype(np.float64)-radius)))
        ec=float(np.max(np.abs(get_vec(o.data,CENTER).astype(np.float64)-(center+origin))))
        ee=float(np.max(np.abs(get_vec(o.data,REST).astype(np.float64)-(full+origin))))
        assert max(er,ec,ee)<3e-6,(o.name,er,ec,ee);max_radius=max(max_radius,er);max_center=max(max_center,ec);max_rest=max(max_rest,ee);fine+=1
    assert fine>2000
    protos=[o for o in S.objects if 'individual_distal_organs'in o];assert len(protos)==2
    by_digest={o['template_geometry_sha256']:o for o in protos}
    for i in (0,1):
        t=module('spruce',i);digest=hashlib.sha256(json.dumps([t.vertices,t.faces,t.material],separators=(',',':')).encode()).hexdigest();o=by_digest[digest];assert o.data.materials[0]==mat
        check_rows(o.data,fields_template(t))
    led={o['source_axis_id']:o for o in S.objects if 'distal_spray_sites'in o};linked=[o for o in S.objects if 'shared_distal_site_owner'in o];assert len(linked)==5488
    for o in linked:
        i=o['shared_distal_site_owner'];j=o['shared_distal_site_index'];assert float(o[CLOCK_PROP])==float(led[i].data.attributes['organ_birth'].data[j].value)
        assert len(o.animation_data.drivers)==6 and all(d.driver.is_valid and d.driver.is_simple_expression for d in o.animation_data.drivers)
    return dict(actual_bark_graph_sealed=True,actual_original_clock_driver_simple_valid=True,actual_fine_wood_meshes_checked=fine,actual_template_wood_fields=2,actual_linked_local_birth_records=5488,new_linked_dynamic_drivers=0,fine_measured_radius_field_max_error_m=max_radius,fine_measured_center_field_max_error_m=max_center,fine_rest_coordinate_max_error_m=max_rest)
