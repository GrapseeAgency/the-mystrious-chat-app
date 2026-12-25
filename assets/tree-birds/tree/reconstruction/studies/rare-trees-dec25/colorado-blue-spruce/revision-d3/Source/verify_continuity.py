"""Independent structural readback; never saves or renders."""
import collections, json, math, struct
from mathutils import Vector,Matrix
from architecture import build
from continuity_wood import blueprint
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
def verify_structural(bpy,key,rig,C):
    S=bpy.context.scene
    P=build(key);B=blueprint(P,key);n=len(B["full"]);F=B["faces"];R=B["rings"];sides=40 if key=="eucalyptus" else 32
    trunk=bpy.data.objects["Wood continuous bole · shared annual rings"]
    assert not trunk.hide_render and not trunk.hide_viewport and trunk.parent is None and trunk.matrix_world.is_identity
    assert trunk["single_closed_trunk"] and json.loads(trunk["continuous_bole_report"])==B["report"]
    assert len(trunk.data.vertices)==n and len(trunk.data.polygons)==len(F)
    for f,z in zip(trunk.data.polygons,F):assert tuple(f.vertices)==tuple(z)
    edge=collections.Counter(tuple(sorted((a,b)))for f in F for a,b in zip(f,f[1:]+f[:1]))
    assert len(edge)==len(trunk.data.edges) and all(c==2 for c in edge.values())
    assert len(trunk.data.shape_keys.key_blocks)==2
    for j,k in enumerate(trunk.data.shape_keys.key_blocks):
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
    assert collar and all(q.parent and q.parent.parent==rig[q["existing_parent_support_id"]] for q in collar)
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
                    p=trans[B["owner"][j]]@v
                    assert all(math.isfinite(a)for a in m.vertices[j].co)
                    err=max(err,(m.vertices[j].co-p).length)
                assert err<3e-4,(f,err)
            finally:ev.to_mesh_clear()
            seat=0.;active=0
            for o in collar:
                i=o.parent["native_axis_id"];b=P.axes[i]
                if b.birth>=age or b.retirement<=age:continue
                eo=o.evaluated_get(dg);me=eo.to_mesh()
                try:
                    c=sum((v.co for v in list(me.vertices)[:14]),Vector((0,0,0)))/14
                    seat=max(seat,(eo.matrix_world@c-rig[i].evaluated_get(dg).matrix_world.translation).length)
                    active+=1
                finally:eo.to_mesh_clear()
            assert seat<1e-4 and active>0
            row.update(evaluated_hook_vertex_error_m=err,collar_axil_center_error_m=seat,active_collars=active)
        phases.append(row)
    assert all(x["visible_ribbons"]==0 for x in phases if x["age"]<7.8)
    if skins:
        assert len({x["visible_ribbons"] for x in phases if x["age"]>=7.8})>=2
    return dict(static_blueprint=B["report"],actual_closed_native_mesh=True,old_leader_meshes_hidden=len(old),actual_embedded_collars=len(collar),native_trunk_simple_valid_driver_channels=native_driver_channels(trunk),native_time_observations=phases,limits="Local collars overlap actual shafts; not a Boolean-fused crown. Optical root/trunk/collar acceptance still requires native views.")
