"""E5 strict independent native readback with immutable pure-source cache.
Never saves or renders. Actual old per-field and dynamic native checks retained,
new root plate and third actual shape key additionally verified."""
import collections, json, math, struct, hashlib
from pathlib import Path
from mathutils import Vector,Matrix
from architecture import build
from continuity_wood import integrated_support
import bark_field_e5 as BF
import root_plate_e5 as RP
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
def verify_structural(bpy,key,rig,C,cache,expected_cache_sha):
    S=bpy.context.scene
    assert key=='eucalyptus'
    z=Path(cache).read_bytes();assert hashlib.sha256(z).hexdigest()==expected_cache_sha
    expected=json.loads(z);assert expected['parent_source_manifest']=='881358d50fa1048eef1c166a37b639486fb2e4ef5373d4331181388d971eaf83'
    assert expected['stock_python']=='3.13.5'and expected['stock_numpy']=='2.2.4'
    for n,h in expected['source_code_hashes'].items():
        q=Path(n);assert q.name==n and hashlib.sha256((Path(__file__).resolve().parent/q).read_bytes()).hexdigest()==h
    P=build(key);B=expected['blueprint'];n=len(B["full"]);F=B["faces"];R=B["rings"];sides=64 if key=="eucalyptus" else 32
    ids=[b.id for b in P.axes if integrated_support(P,b)];assert set(expected['branches'])==set(map(str,ids))
    B["report"]["actual_single_tube_proximal_supports"]=len(ids)
    B["report"]["proximal_union_style"]="Actual oriented root plate shares bole ring and follows original root extension. Existing root tubes extend below soil; proximal branches remain embedded matching shafts, not Boolean-fused."
    trunk=bpy.data.objects["Wood continuous bole · shared annual rings"]
    assert not trunk.hide_render and not trunk.hide_viewport and trunk.parent is None and trunk.matrix_world.is_identity
    assert trunk["single_closed_trunk"] and json.loads(trunk["continuous_bole_report"])==B["report"]
    assert len(trunk.data.vertices)==n and len(trunk.data.polygons)==len(F)
    for f,z in zip(trunk.data.polygons,F):assert tuple(f.vertices)==tuple(z)
    edge=collections.Counter(tuple(sorted((a,b)))for f in F for a,b in zip(f,f[1:]+f[:1]))
    assert len(edge)==len(trunk.data.edges) and all(c==2 for c in edge.values())
    assert BF.verify_image(bpy,B,trunk.data.materials[0])==[B['bark_field']['proof']['primary_atlas_bytes_sha256'],B['bark_field']['proof']['neighbour_atlas_bytes_sha256']]
    BF.uv_verify(trunk.data,B['uv'])
    assert all(f32(v.value)==f32(p)for v,p in zip(trunk.data.attributes['local_bark_phase'].data,B['phase'])) and len(trunk.data.attributes['local_bark_phase'].data)==n
    assert all(exact_vec(v.vector,p)for v,p in zip(trunk.data.attributes['bark_rest_position'].data,B['root_full'])) and len(trunk.data.attributes['bark_rest_position'].data)==n
    K=trunk.data.shape_keys.key_blocks
    assert len(K)==3 and [q.name for q in K]==['Young continuous skin','Mature radial cambium','Root plate follows real root extension']
    assert K[2].relative_key==K[1] and trunk['integrated_root_plate'] and abs(trunk['source_root_birth_year']-.8)<1e-10 and abs(trunk['source_root_extension_years']-3.6)<1e-10
    df=[q for q in trunk.data.shape_keys.animation_data.drivers if q.data_path=='key_blocks["Root plate follows real root extension"].value'];assert len(df)==1 and df[0].driver.is_simple_expression and df[0].driver.is_valid and df[0].driver.expression==RP.age_driver_expression()
    assert len(df[0].driver.variables)==1 and df[0].driver.variables[0].targets[0].id==C and df[0].driver.variables[0].targets[0].data_path=='["Years"]'
    for j,k in enumerate(K):
        want=[B["thin"],B["full"],B["root_full"]][j]
        assert len(k.data)==len(want) and all(exact_vec(q.co,p) for q,p in zip(k.data,want))
    mat=trunk.data.materials[0];nodes=mat.node_tree.nodes
    assert mat.name.startswith('E5 Rainbow eucalyptus') and sum(q.type=='MATH'and q.operation=='ARCTAN2'for q in nodes)==2
    colors=[q for q in nodes if q.type=='VALTORGB'and q.label.startswith('Actual irregular local exposure')];assert len(colors)==2
    for q in colors:
        assert len(q.color_ramp.elements)==len(BF.PALETTE)
        for e,(x,y) in zip(q.color_ramp.elements,BF.PALETTE):assert abs(e.position-x)<1e-7 and all(abs(a-b)<1e-7 for a,b in zip(e.color,y))
    assert sum(q.type=='TEX_NOISE'for q in nodes)>=3 and any(q.type=='TEX_VORONOI'for q in nodes) and any(q.type=='BUMP'for q in nodes)
    assert len(mat.node_tree.animation_data.drivers)==2 and all(q.driver.is_valid and q.driver.is_simple_expression for q in mat.node_tree.animation_data.drivers)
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
        assert o.data.materials[0]==trunk.data.materials[0]
        BF.uv_verify(o.data,q['uv'])
        assert all(f32(a.value)==f32(z)for a,z in zip(o.data.attributes["local_bark_phase"].data,q["phase"]))
        assert all(exact_vec(a.vector,z)for a,z in zip(o.data.attributes["bark_rest_position"].data,q["world"]))
        K=o.data.shape_keys.key_blocks;assert len(K)==(3 if b.parent in prior else 2)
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
        for o in scars:
            origin=P.xyz(int(o.parent['native_axis_id']));world=[tuple(x+y for x,y in zip(origin,v.co))for v in o.data.shape_keys.key_blocks[-1].data]
            BF.uv_verify(o.data,BF.projected_uv(R,world))
    skins=[q for q in S.objects if q.get("actual_longitudinal_peel")]
    assert len(skins)==len(B["ribbons"])
    for i,(o,b) in enumerate(zip(sorted(skins,key=lambda v:v.name),B["ribbons"])):
        assert abs(float(o["strip_clock_offset"])-b["phase"]*365)<1e-7
        assert all(f32(a.value)==f32(z)for a,z in zip(o.data.attributes['peel_lip'].data,b['lip']))
        assert all(f32(a.value)==f32(b['phase'])for a in o.data.attributes['peel_phase'].data)
        assert all(exact_vec(a.vector,z)for a,z in zip(o.data.attributes['bark_rest_position'].data,b['full']))
        assert len(o.data.vertices)==len(b["full"]) and len(o.data.polygons)==len(b["faces"])
        assert all(tuple(f.vertices)==tuple(z)for f,z in zip(o.data.polygons,b["faces"]))
        e=collections.Counter(tuple(sorted((a,z)))for f in b['faces']for a,z in zip(f,f[1:]+f[:1]));assert all(k==2 for k in e.values()) and len(e)==len(o.data.edges)
        assert [q.name for q in o.data.shape_keys.key_blocks]==["Young continuous skin","Mature radial cambium","Local released bark curl"]
        assert o.data.shape_keys.key_blocks[-1].relative_key==o.data.shape_keys.key_blocks[1]
        for k,pts in zip(o.data.shape_keys.key_blocks,[b["thin"],b["full"],b["curl"]]):
            assert all(exact_vec(v.co,p)for v,p in zip(k.data,pts))
        assert {m.object["native_axis_id"]for m in o.modifiers}==set(b["owner"])
    planted_proof=verify_terrain_cached(bpy,P,key,expected['terrain'],expected['source_contact_proof'])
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
        if f in (43,241):
            ev=trunk.evaluated_get(dg);m=ev.to_mesh()
            try:
                assert len(m.vertices)==n
                trans={i:rig[i].evaluated_get(dg).matrix_world@Matrix.Translation(-Vector(P.xyz(i)))for i in P.main}
                err=0.
                for j in range(n):
                    v=Vector(B["thin"][j]).lerp(Vector(B["full"][j]),g)
                    v+=(Vector(B['root_full'][j])-Vector(B['full'][j]))*(g*RP.root_progress(age))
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
        if f in (43,85,241,423):
            ev=trunk.evaluated_get(dg);mesh=ev.to_mesh();ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots'].evaluated_get(dg)
            try:
                high=-1.;visible=-1.
                for i in B['root_outer_ring']:
                    z=mesh.vertices[i].co;hit,p,n0,idx=ground.ray_cast(Vector((z.x,z.y,4.)),Vector((0,0,-1)),distance=9.);assert hit;high=max(high,z.z-p.z)
                for i in sum(B['root_new_loops'][:-1],[]):
                    z=mesh.vertices[i].co;hit,p,n0,idx=ground.ray_cast(Vector((z.x,z.y,4.)),Vector((0,0,-1)),distance=9.);assert hit;visible=max(visible,z.z-p.z)
                assert high<.006,(f,high)
                if age>=27.49:assert visible>.035
                expect=g*RP.root_progress(age);actual=float(trunk.data.shape_keys.key_blocks['Root plate follows real root extension'].value);assert abs(actual-expect)<1e-6,(f,actual,expect)
                rootobs=dict(actual_outer_integrated_root_tip_above_grade_m=high,actual_integrated_shoulder_m=visible,actual_root_extension_shape_value=actual)
            finally:ev.to_mesh_clear()
            if age>=27.49:
                tailmax=-1.
                for i in range(26,34):
                    o=by[i];e=o.evaluated_get(dg);m=e.to_mesh()
                    try:
                        ns=int(o['collar_sides']);nr=int(o['collar_rings'])
                        for q in list(m.vertices)[math.ceil((nr-1)*.36)*ns:]:
                            z=e.matrix_world@q.co;hit,p,_,_=ground.ray_cast(Vector((z.x,z.y,4.)),Vector((0,0,-1)),distance=9.);assert hit;tailmax=max(tailmax,z.z-p.z)
                    finally:e.to_mesh_clear()
                assert tailmax<.006,(f,tailmax);rootobs['actual_old_root_continuations_buried_36pct_to_tip_m']=tailmax
            row['E5_actual_connected_root_plate']=rootobs
        phases.append(row)
    assert all(x["visible_ribbons"]==0 for x in phases if x["age"]<7.8)
    if skins:
        assert len({x["visible_ribbons"] for x in phases if x["age"]>=7.8})>=2
    return dict(static_blueprint=B["report"],actual_reopened_root_terrain=planted_proof,actual_closed_native_mesh=True,old_leader_meshes_hidden=len(old),actual_replacement_proximal_tubes=len(collar),native_trunk_simple_valid_driver_channels=native_driver_channels(trunk),native_time_observations=phases,limits="Actual integrated oriented root plate shares living bole rim and follows original root extension; old root continuations remain underground. All old proximal branches retain actual separate overlapping shafts and same living pigment, not a Boolean-fused crown. Native optics separate.")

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
