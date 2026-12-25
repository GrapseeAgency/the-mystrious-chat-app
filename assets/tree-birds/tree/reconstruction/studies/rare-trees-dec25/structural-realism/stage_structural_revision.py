"""Stage additive, source-only Euc E or Spruce D3; never invokes Blender.
Usage: python3 -B stage_structural_revision.py spruce|eucalyptus EXACT_PARENT_DIR EXACT_SHARED_MODULE NEW_OUTPUT_DIR [--review]
Output member names are new, not prior master files. Root supplies actual native slot separately.
"""
import ast,hashlib,json,math,statistics,sys,types
from pathlib import Path
from dataclasses import asdict
sys.dont_write_bytecode=True
PINS={
"eucalyptus":("rainbow-eucalyptus","revision-e","7ab71563297730685eea71cb7ab799a18dc016ddb1393dc3fbcc1cd5de16d0f4","73311e28831b5c2ac186dde7a24f0e3ad1bad6d3a17cf81bde415e62abdc5c75"),
"spruce":("colorado-blue-spruce","revision-d3","d54b7345dada324546cea4213ed2e94fd6e9fb59ee6414b026aa059627b79fa1","0c02dab1268b74f6357539c4386ab360b25f5194085118c8324c29fb0d87a683"),
}
WOOD_SHA="219a02d5f9150aeb32cb66e5d6dcea062da084cf052389e880f4bb8f368b3d78"
VERIFY_SOURCE="\"\"\"Independent structural readback; never saves or renders.\"\"\"\nimport collections, json, math, struct\nfrom mathutils import Vector,Matrix\nfrom architecture import build\nfrom continuity_wood import blueprint\ndef f32(x):return struct.pack(\"<f\",x)\ndef exact_vec(a,b):return all(f32(x)==f32(y) for x,y in zip(a,b))\ndef native_driver_channels(o):\n    owners=[o]\n    if o.data and getattr(o.data,\"shape_keys\",None):owners.append(o.data.shape_keys)\n    found=[]\n    for item in owners:\n        if item.animation_data:\n            found.extend(item.animation_data.drivers)\n    for fc in found:\n        assert fc.driver.is_simple_expression and fc.driver.is_valid,(o.name,fc.data_path,fc.driver.expression)\n    return len(found)\ndef verify_structural(bpy,key,rig,C):\n    S=bpy.context.scene\n    P=build(key);B=blueprint(P,key);n=len(B[\"full\"]);F=B[\"faces\"];R=B[\"rings\"];sides=40 if key==\"eucalyptus\" else 32\n    trunk=bpy.data.objects[\"Wood continuous bole · shared annual rings\"]\n    assert not trunk.hide_render and not trunk.hide_viewport and trunk.parent is None and trunk.matrix_world.is_identity\n    assert trunk[\"single_closed_trunk\"] and json.loads(trunk[\"continuous_bole_report\"])==B[\"report\"]\n    assert len(trunk.data.vertices)==n and len(trunk.data.polygons)==len(F)\n    for f,z in zip(trunk.data.polygons,F):assert tuple(f.vertices)==tuple(z)\n    edge=collections.Counter(tuple(sorted((a,b)))for f in F for a,b in zip(f,f[1:]+f[:1]))\n    assert len(edge)==len(trunk.data.edges) and all(c==2 for c in edge.values())\n    assert len(trunk.data.shape_keys.key_blocks)==2\n    for j,k in enumerate(trunk.data.shape_keys.key_blocks):\n        want=B[\"thin\"] if j==0 else B[\"full\"]\n        assert all(exact_vec(q.co,p) for q,p in zip(k.data,want))\n    for j,v in enumerate(trunk.data.vertices):\n        groups=v.groups;assert len(groups)==1 and abs(groups[0].weight-1)<1e-6\n        assert trunk.vertex_groups[groups[0].group].name==f\"Existing axis {B['owner'][j]}\"\n    mods=list(trunk.modifiers);assert len(mods)==len(P.main) and all(m.type==\"HOOK\" for m in mods)\n    assert {m.object[\"native_axis_id\"]for m in mods}==set(P.main)\n    for m in mods:\n        i=m.object[\"native_axis_id\"];assert m.object==rig[i] and m.vertex_group==f\"Existing axis {i}\"\n        ref=Matrix.Translation(-Vector(P.xyz(i)))\n        assert max(abs(m.matrix_inverse[a][b]-ref[a][b]) for a in range(4)for b in range(4))<1e-5\n    old=[q for q in S.objects if q.get(\"legacy_segment_hidden\")]\n    assert len(old)==len(P.main) and {q.parent[\"native_axis_id\"] for q in old}==set(P.main)\n    assert all(q.hide_render and q.hide_viewport for q in old)\n    collar=[q for q in S.objects if \"existing_parent_support_id\" in q]\n    assert collar and all(q.parent and q.parent.parent==rig[q[\"existing_parent_support_id\"]] for q in collar)\n    skins=[q for q in S.objects if q.get(\"actual_longitudinal_peel\")]\n    assert len(skins)==len(B[\"ribbons\"])\n    for i,(o,b) in enumerate(zip(sorted(skins,key=lambda v:v.name),B[\"ribbons\"])):\n        assert abs(float(o[\"strip_clock_offset\"])-b[\"phase\"]*365)<1e-7\n        assert len(o.data.vertices)==len(b[\"full\"]) and len(o.data.polygons)==len(b[\"faces\"])\n        assert all(tuple(f.vertices)==tuple(z)for f,z in zip(o.data.polygons,b[\"faces\"]))\n        assert [q.name for q in o.data.shape_keys.key_blocks]==[\"Young continuous skin\",\"Mature radial cambium\",\"Local released bark curl\"]\n        assert o.data.shape_keys.key_blocks[-1].relative_key==o.data.shape_keys.key_blocks[1]\n        for k,pts in zip(o.data.shape_keys.key_blocks,[b[\"thin\"],b[\"full\"],b[\"curl\"]]):\n            assert all(exact_vec(v.co,p)for v,p in zip(k.data,pts))\n        assert {m.object[\"native_axis_id\"]for m in o.modifiers}==set(b[\"owner\"])\n    phases=[];mx=27.5 if key==\"eucalyptus\" else 34.2\n    for f in (1,43,85,135,241,338,423,506,593,672,696):\n        S.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();clock=C.evaluated_get(dg)\n        age=float(clock[\"Years\"]);day=float(clock[\"Day\"]);x=min(1.,max(0.,age/mx));g=x*(.6+.4*x)\n        visible=0\n        for o in skins:\n            d=(day+float(o[\"strip_clock_offset\"]))%365\n            expected=age<7.8 or d<299\n            z=o.evaluated_get(dg);assert bool(z.hide_render)==bool(z.hide_viewport)==expected\n            native_driver_channels(o);visible+=not expected\n        row=dict(frame=f,age=age,day=day,visible_ribbons=visible)\n        if f in (43,241):\n            ev=trunk.evaluated_get(dg);m=ev.to_mesh()\n            try:\n                assert len(m.vertices)==n\n                trans={i:rig[i].evaluated_get(dg).matrix_world@Matrix.Translation(-Vector(P.xyz(i)))for i in P.main}\n                err=0.\n                for j in range(n):\n                    v=Vector(B[\"thin\"][j]).lerp(Vector(B[\"full\"][j]),g)\n                    p=trans[B[\"owner\"][j]]@v\n                    assert all(math.isfinite(a)for a in m.vertices[j].co)\n                    err=max(err,(m.vertices[j].co-p).length)\n                assert err<3e-4,(f,err)\n            finally:ev.to_mesh_clear()\n            seat=0.;active=0\n            for o in collar:\n                i=o.parent[\"native_axis_id\"];b=P.axes[i]\n                if b.birth>=age or b.retirement<=age:continue\n                eo=o.evaluated_get(dg);me=eo.to_mesh()\n                try:\n                    c=sum((v.co for v in list(me.vertices)[:14]),Vector((0,0,0)))/14\n                    seat=max(seat,(eo.matrix_world@c-rig[i].evaluated_get(dg).matrix_world.translation).length)\n                    active+=1\n                finally:eo.to_mesh_clear()\n            assert seat<1e-4 and active>0\n            row.update(evaluated_hook_vertex_error_m=err,collar_axil_center_error_m=seat,active_collars=active)\n        phases.append(row)\n    assert all(x[\"visible_ribbons\"]==0 for x in phases if x[\"age\"]<7.8)\n    if skins:\n        assert len({x[\"visible_ribbons\"] for x in phases if x[\"age\"]>=7.8})>=2\n    return dict(static_blueprint=B[\"report\"],actual_closed_native_mesh=True,old_leader_meshes_hidden=len(old),actual_embedded_collars=len(collar),native_trunk_simple_valid_driver_channels=native_driver_channels(trunk),native_time_observations=phases,limits=\"Local collars overlap actual shafts; not a Boolean-fused crown. Optical root/trunk/collar acceptance still requires native views.\")\n"
def sha(b):return hashlib.sha256(b).hexdigest()
def jd(q):return (json.dumps(q,indent=2,sort_keys=True,ensure_ascii=False)+"\n").encode()
def once(s,a,b):
    assert s.count(a)==1,repr(a)
    return s.replace(a,b)
def module(name,s):
    m=types.ModuleType(name);sys.modules[name]=m;exec(compile(s,name,"exec"),m.__dict__);return m
def stage(key,base,wood_bytes):
    slug,rev,parent_sha,prev_master=PINS[key];M=base/"checks/source-checkpoint.json"
    assert M.is_file() and not M.is_symlink() and sha(M.read_bytes())==parent_sha
    parent=json.loads(M.read_bytes());files={}
    for row in parent["paths"]:
        p=Path(row["path"]);assert not p.is_absolute() and ".."not in p.parts
        f=base/p;assert f.is_file()and not f.is_symlink()
        b=f.read_bytes();assert len(b)==row["bytes"]and sha(b)==row["sha256"]
        files[str(p)]=b
    assert sha(wood_bytes)==WOOD_SHA
    arch=files["Source/architecture.py"].decode();auth=files["Source/build_tree.py"].decode();op=files["Source/reopen_native.py"].decode()
    oldarch=module("structural_arch_parent",arch);old=oldarch.build(key)
    if key=="spruce":
        # Keep every local arm/needle socket and birth clock. Only cumulative leader
        # internode heights acquire deterministic, unequal seasonal increment length,
        # normalized to identical adult overall endpoint and no altered RNG draws.
        arch=once(arch,"\n return p\ndef eucalyptus():","\n # Native D3 persistent variable annual internodes; unchanged total adult height.\n lens=[p.axes[i].points[-1][2]for i in p.main]\n gains=[1+.10*math.sin(j*1.47)+.065*math.sin(j*.47)for j in range(len(lens))]\n total=sum(lens)/sum(a*b for a,b in zip(lens,gains))\n for i,k in zip(p.main,gains):\n  b=p.axes[i];b.points=tuple((x,y,z*k*total)for x,y,z in b.points)\n return p\ndef eucalyptus():")
    newarch=module("structural_arch_candidate",arch);new=newarch.build(key)
    assert len(old.axes)==len(new.axes) and old.main==new.main and old.ages==new.ages and old.seasonal==new.seasonal
    changed=[]
    for a,b in zip(old.axes,new.axes):
        x,y=asdict(a),asdict(b)
        if x["points"]!=y["points"]:assert a.role=="leader" and key=="spruce";changed.append(a.id)
        x.pop("points");y.pop("points");assert x==y
    assert bool(changed)==(key=="spruce")
    assert abs(sum(old.axes[i].points[-1][2]for i in old.main)-sum(new.axes[i].points[-1][2]for i in new.main))<1e-10
    cm=module("structural_crown_pinned",files["Source/crown_modules.py"].decode())
    before=[cm.stations(key,a)for a in old.axes];after=[cm.stations(key,a)for a in new.axes]
    assert before==after,"distal site plan changed"
    cwood=module("structural_wood_pinned",wood_bytes.decode());B=cwood.blueprint(new,key)
    assert B["report"]["boundary_edges"]==B["report"]["internal_annual_caps"]==0
    auth=once(auth,"from architecture import build,e\n","from architecture import build,e\nfrom continuity_wood import install as install_continuous_wood\n")
    auth=once(auth," s=tubular(b);s.parent=q\n"," s=tubular(b);s.parent=q\n if b.role=='leader':\n  assert b.retirement>=80.\n  s.hide_render=True;s.hide_viewport=True;s['legacy_segment_hidden']=True\n")
    if key=="eucalyptus":
        start=auth.index(" flake,fg,fbs=material('Dry bark ribbon")
        stop=auth.index("\ndef terrain():",start)
        auth=auth[:start]+" # Advance the unchanged original four RNG draws per prior 52 strips so terrain/grass/randomized later optics are not silently replaced.\n for _ in range(52*4):rng.random()\n"+auth[stop:]
    auth=once(auth,"\ndef terrain():","\nSTRUCTURAL=install_continuous_wood(P,K,rigged,wood,C,BM,mesh,driver,floatattr,vecattr,material,ramp)\nD.texts.new('Additive continuous bark and wood source').write(json.dumps(STRUCTURAL,indent=2))\n\ndef terrain():")
    if key=="eucalyptus":
        auth=once(auth,"Rainbow Eucalyptus | A canopy above the peeling bole","Rainbow Eucalyptus E | The living ribbon")
        start=op.index("bark_proof=None\n")
        stop=op.index("p=Path(bpy.data.filepath);h=",start)
        op=op[:start]+"from verify_continuity import verify_structural\nbark_proof=verify_structural(bpy,key,rig,C)\n"+op[stop:]
    else:
        original={a.id:a.points for a in old.axes if a.role=="leader"}
        auth=once(auth,"rigged={}\n", "D3_ORIGINAL_LEADER_POINTS="+repr(original)+"\nrigged={}\n")
        # Keep original cohort count and exact RNG draw schedule; positions follow revised continuous axis.\n        auth=once(auth,"L=sum((Vector(a)-Vector(q)).length for a,q in zip(b.points,b.points[1:]))","cohort_path=D3_ORIGINAL_LEADER_POINTS.get(b.id,b.points);L=sum((Vector(a)-Vector(q)).length for a,q in zip(cohort_path,cohort_path[1:]))")
        auth=once(auth,"Colorado Blue Spruce | Low whorls holding their needles","Colorado Blue Spruce D3 | Irregular living whorls")
        op=once(op,"p=Path(bpy.data.filepath);h=","from verify_continuity import verify_structural\nstructural_proof=verify_structural(bpy,key,rig,C)\np=Path(bpy.data.filepath);h=")
        op=once(op,"isolated_native_observations=phase,film_and_visuals=","isolated_native_observations=phase,structural_realism=structural_proof,film_and_visuals=")
    # Euc original reopen lacked source directory import; independent native reader must resolve only its own pinned source.
    op=once(op,"from mathutils import Vector\n","from mathutils import Vector\nsys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))\n")
    for code in (arch,auth,op,VERIFY_SOURCE,wood_bytes.decode()):ast.parse(code)
    old_z=[old.axes[i].points[-1][2]for i in old.main];new_z=[new.axes[i].points[-1][2]for i in new.main]
    source_proof=dict(scope="SOURCE ONLY; no Blender or vision acceptance",species=slug,parent_manifest_sha256=parent_sha,parent_clean_master_sha256=prev_master,
        persistent_original_axis_ids=len(old.axes),changed_leader_increments=changed,unchanged_child_local_axes=len(old.axes)-len(changed),unchanged_distal_station_records=sum(map(len,before)),
        previous_total_leader_z=sum(old_z),revised_total_leader_z=sum(new_z),
        previous_adjacent_increment_spread=statistics.pstdev([a-b for a,b in zip(old_z[1:],old_z[:-1])]),
        revised_adjacent_increment_spread=statistics.pstdev([a-b for a,b in zip(new_z[1:],new_z[:-1])]),
        static_closed_bole=B["report"],verification="Exact indexed Hook and basis topology, same leaf templates and physical seats, actual rooted collar seats, strict native safe-expression and asymmetric bark visibility. No claim of fused collar topology or optical completion.")
    out={"Source/architecture.py":arch.encode(),"Source/build_tree.py":auth.encode(),"Source/reopen_native.py":op.encode(),
         "Source/crown_modules.py":files["Source/crown_modules.py"],"Source/continuity_wood.py":wood_bytes,"Source/verify_continuity.py":VERIFY_SOURCE.encode(),
         "checks/wood-genome-final.json":jd(new.ledger()),"checks/structural-source-proof.json":jd(source_proof),
         "README.md":(f"# {slug} {rev}: persistent living wood\n\nAdditive source-only candidate from exact {parent_sha}. Older source, native masters, and all film evidence untouched. Morphology only; no native run or photoreal claim. Preserved distal organs/storage, stable parent IDs and local support clocks. Spruce changes only leader increment lengths. Eucalyptus green/blue/purple/orange/maroon bark fields renew locally; original reproductive and evergreen crown retained. Require separate guarded native author and independent reopen; a clear close root, collar and trunk surface review is mandatory.\n").encode()}
    manifest=jd(dict(scope="structural realism source-only candidate",species=slug,phase=rev,parent_source_sha=parent_sha,paths=[dict(path=k,sha256=sha(b),bytes=len(b))for k,b in sorted(out.items())]))
    out["checks/source-checkpoint.json"]=manifest
    return out,source_proof
if __name__=="__main__":
    key,base,wood,out,*rest=sys.argv[1:];base=Path(base);out=Path(out);p=Path(wood)
    assert key in PINS and p.is_file() and not p.is_symlink()
    assert out.name==PINS[key][1] and not out.exists() and not out.is_symlink()
    assert rest in ([],["--review"])
    files,proof=stage(key,base,p.read_bytes())
    print(json.dumps(proof,indent=2))
    print("NEW_SOURCE_MANIFEST_SHA256",sha(files["checks/source-checkpoint.json"]))
    if not rest:
        out.mkdir(mode=0o700,parents=False,exist_ok=False)
        for k,b in files.items():
            t=out/k;t.parent.mkdir(parents=True,exist_ok=True)
            with t.open("xb")as f:f.write(b)
