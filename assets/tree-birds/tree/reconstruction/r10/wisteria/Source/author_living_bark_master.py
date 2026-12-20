"""Scratch-only Wisteria R10 author/save and cold-reopen verification.
Requires exact R9, accepted no-save witness, and pinned living-bark author.
Does not publish. Only the four approved tethers/saddles may be reassigned.
"""
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode=True
args=sys.argv[sys.argv.index("--")+1:]
ROOT=Path(args[0]).resolve(strict=True)
MODE=args[1]
GOOD_FULL_SHA="caa3b0acee470ea1d0873b56a94133b978921f650c58217eed738e7e79a8c627"
GOOD_CHECK_SHA="9d741844957abfc79b1380b7c175a685606aa2683fa46bd6e998644fb3c82b57"
GOOD_FIXTURE_SHA="d20650db81d8bcca321ce608f31fee0adf2bdc204c1b98fdacb38e776873d29f"
PARENT="425dcac305c420878b69ab7f30610d3f0e37081a"
ARCHIVE_MAX=104857600
COLD_COORD_LIMIT=.00002
OUTPUT=ROOT/"master-r10"
SAVETEMP=OUTPUT/"Wisteria-R10-Living-Bark.author.blend"
PACKED=OUTPUT/"Wisteria-R10-Living-Bark.blend"
AUTHOR_MANIFEST=OUTPUT/"Wisteria-R10-Living-Bark.author.json"
COLD_RECEIPT=OUTPUT/"Wisteria-R10-Living-Bark.cold.json"
TIE_NAMES={f"Fujidana · {kind} {i}" for i in range(1,5) for kind in ("batten tether","measured fibre seat")}
ADDED={f"Fujidana · {kind} {i}" for i in range(1,5) for kind in ("living bark seat","fixed rail tie gauge")}


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def module(name,p):
    spec=importlib.util.spec_from_file_location(name,p)
    x=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(x)
    return x


def read(p):
    return json.loads(p.read_text(encoding="utf-8"))


def put(p,v):
    with p.open("x",encoding="utf-8") as f:
        json.dump(v,f,ensure_ascii=False,indent=2,allow_nan=False)
        f.write("\n")


def frozen_graph():
    # Whole original object/body linkage, not evaluation of every dormant object.
    # Native per-sample geometry/material/action parity is checked independently.
    rows=[]
    for o in sorted(bpy.data.objects,key=lambda x:x.name):
        if o.name in TIE_NAMES|ADDED:
            continue
        a=o.animation_data
        rows.append((o.name,o.type,o.data.name if o.data else None,o.parent.name if o.parent else None,
                     o.parent_type,tuple(o.parent_vertices),tuple(sorted(c.name for c in o.users_collection)),
                     tuple(m.material.name if m.material else None for m in o.material_slots),
                     tuple((m.name,m.type,
                            getattr(m,"object",None).name if getattr(m,"object",None) else None)
                            for m in o.modifiers),
                     a.action.name if a and a.action else None,
                     tuple((t.name,tuple((s.name,s.action.name if s.action else None) for s in t.strips))
                           for t in a.nla_tracks) if a else (),
                     tuple((x.data_path,x.array_index) for x in a.drivers) if a else ()))
    scenes=[]
    for s in sorted(bpy.data.scenes,key=lambda x:x.name):
        scenes.append((s.name,s.frame_current,s.frame_subframe,s.camera.name if s.camera else None,
                       tuple(sorted(x.name for x in s.objects if x.name not in ADDED)),
                       tuple((x.name,x.frame,x.camera.name if x.camera else None) for x in s.timeline_markers),
                       s.frame_start,s.frame_end,s.render.fps,s.render.fps_base,
                       s.render.resolution_x,s.render.resolution_y,s.world.name if s.world else None))
    return {"original_untargeted_objects":len(rows),"object_graph_sha256":fn.json_digest(rows),
            "original_scenes":len(scenes),"scene_clock_camera_inventory_sha256":fn.json_digest(scenes),
            "all_camera_objects":sorted(o.name for o in bpy.data.objects if o.type=="CAMERA")}


def native_jobs_saved(scene,manifest):
    jobs=[]
    for i in range(1,5):
        tie=scene.objects[f"Fujidana · batten tether {i}"]
        saddle=scene.objects[f"Fujidana · measured fibre seat {i}"]
        anchor=scene.objects[f"Fujidana · living bark seat {i}"]
        gauge=scene.objects[f"Fujidana · fixed rail tie gauge {i}"]
        src=manifest["seat_targets"][tie.name]
        arm=scene.objects[src["native_host"]]
        assert anchor.parent==arm and anchor.parent_type=="VERTEX_3" and list(anchor.parent_vertices)==src["triangle"]
        assert gauge.parent is None and gauge.type=="EMPTY" and saddle.parent==anchor
        hook=tie.modifiers.get("Living shoulder moves only bark-side point")
        assert hook and hook.type=="HOOK" and hook.object==anchor
        # Blender versions differ in exposing the bound index list. The native
        # endpoint/middle/rail checks below enforce its effective behavior.
        indices=getattr(hook,"vertex_indices",None)
        if indices is not None:
            assert tuple(indices)==(2,)
        assert len(tie.data.splines)==1 and len(tie.data.splines[0].points)==3
        for o in (saddle,tie):
            assert o.animation_data.action is None and len(o.animation_data.drivers)==2
            assert {cv.data_path for cv in o.animation_data.drivers}=={"hide_viewport","hide_render"}
            for cv in o.animation_data.drivers:
                d=cv.driver
                assert d.is_simple_expression and not cv.mute
                assert d.expression==f"frame < 420 or wood_hidden > 0.5 or seat_distance > {src['reach_m']:.8f}"
                assert {v.name for v in d.variables}=={"wood_hidden","seat_distance"}
                assert d.variables["wood_hidden"].targets[0].id==arm
                t=d.variables["seat_distance"].targets
                assert [t[k].id for k in (0,1)]==[gauge,anchor]
        pts=tuple(p.co.xyz.copy() for p in tie.data.splines[0].points)
        jobs.append((tie,hook,pts,arm,saddle,anchor))
    return jobs


def as_live_frames(obj):
    # JSON converts the validator's two-component digest tuples to lists.
    # Restore only representation. A changed native/raw SHA is still rejected.
    restored={}
    for frame, value in obj.items():
        original={}
        for name, pair in value["protected"].items():
            assert isinstance(pair,list) and len(pair)==2, (frame,name,pair)
            for x in pair:
                assert x is None or (isinstance(x,str) and len(x)==64 and all(ch in "0123456789abcdef" for ch in x)),(frame,name,x)
            original[name]=tuple(pair)
        restored[int(frame)]={"protected":original,"contacts":value["contacts"]}
    return restored


def compare_to_passed_after(now,recorded):
    largest=0.0
    native_exact=0
    paired=0
    for f in fn.DOMAINS:
        p=now[f];q=recorded[f]
        assert fn.json_digest(p["protected"])==fn.json_digest(q["protected"]),(f,"accepted protected native digest changed")
        native_exact+=sum(v[1] is not None for v in p["protected"].values())
        assert p["contacts"].keys()==q["contacts"].keys()
        for name,a in p["contacts"].items():
            b=q["contacts"][name]
            for k in ("tie_flags","saddle_flags","arm_flags"):
                assert list(a[k])==list(b[k]),(f,name,k)
            assert (a["center"] is None)==(b["center"] is None),(f,name,"accepted contact visibility changed")
            if a["center"] is None:
                assert a.keys()==b.keys(),(f,name,"withheld pose rationale changed")
                continue
            assert a["rim_vertex_count"]==b["rim_vertex_count"]==16
            deltas=[math.dist(a[k],b[k]) for k in ("rail","middle","center")]
            for k in ("center_distance_m","rim_minimum_surface_gap_m","signed_center_normal_m",
                      "saddle_nearest_control_gap_m","curve_vs_hook_center_m",
                      "rendered_rim_center_residual_m"):
                deltas.append(abs(a[k]-b[k]))
            largest=max(largest,*deltas)
            assert max(deltas)<=COLD_COORD_LIMIT,(f,name,max(deltas),"different attachment result than exact accepted witness")
            paired+=1
    assert paired==32 and native_exact==98
    return {"paired_active_contacts":paired,"max_versus_accepted_delta_m":largest,
            "exact_visible_native_probe_pairs":native_exact,
            "exact_protected_raw_metadata_pairs":len(fn.DOMAINS)*len(fn.PROTECT)}


assert MODE in ("author","cold") and bpy.app.version==(4,3,2)
fn_file=ROOT/"living-bark-functional.py"
author_file=ROOT/"author-living-seats.pinned.py"
witness_path=ROOT/"Wisteria-R10-Living-Bark-Functional.scratch.json"
assert sha(fn_file)==GOOD_CHECK_SHA and sha(witness_path)==GOOD_FULL_SHA
assert sha(ROOT/"living-bark-functional.fixture.py")==GOOD_FIXTURE_SHA
fn=module("functional_validator",fn_file)
assert fn.object_sha(author_file.read_bytes())==fn.AUTHOR_BLOB
author=module("wisteria_pinned_tie_author",author_file)
accepted=read(witness_path)
assert accepted["status"]=="bounded_native_functional_improvement_no_save"
assert accepted["source_sha256"]==fn.BASE and accepted["masters_unchanged"]
baseline=as_live_frames(accepted["baseline"])
old_after=as_live_frames(accepted["after"])
OUTPUT.mkdir(exist_ok=True)
scene=bpy.data.scenes["Ochiba • Japanese wisteria"]
bpy.context.window.scene=scene
c=bpy.data.collections[author.PREFIX+"editable support"]
probes=tuple(scene.objects[n] for n in fn.PROTECT)
opened=Path(bpy.data.filepath).resolve(strict=True)
original_file=ROOT/"wisteria.blend"
assert sha(original_file)==fn.BASE and original_file.stat().st_size==104721496
start=(scene.frame_current,scene.frame_subframe)
scene.frame_set(start[0],subframe=start[1])
all_before={o.name for o in bpy.data.objects}
assert TIE_NAMES<=all_before
if MODE=="author":
    assert opened==original_file and not SAVETEMP.exists() and not AUTHOR_MANIFEST.exists()
    assert not (all_before&ADDED)
    root_graph=frozen_graph()
    assert root_graph["original_untargeted_objects"]>12000
    jobs=fn.build_jobs(c,scene,author)
    seats={}
    updated=fn.edit(c,scene,jobs,author,seats)
    assert seats==accepted["seat_targets"],"different native triangle/range than accepted"
    assert {o.name for o in bpy.data.objects} == all_before|ADDED
    after=fn.sample(scene,probes,updated,author)
    validation={}
    fn.assess(baseline,after,validation,author.BIND)
    relation=compare_to_passed_after(after,old_after)
    scene.frame_set(author.BIND)
    support=tuple(o for row in updated for o in (row[0],row[4]))
    mats=fn.mat_fingerprint(probes+support)
    assert mats==accepted["protected_material_digests"]
    scene.frame_set(start[0],subframe=start[1])
    assert frozen_graph()==root_graph,"original object/scene/audio/camera topology changed"
    assert bpy.ops.wm.save_as_mainfile(filepath=str(SAVETEMP),compress=True,copy=True,relative_remap=False)=={"FINISHED"}
    assert sha(original_file)==fn.BASE and Path(bpy.data.filepath).resolve()==opened
    put(AUTHOR_MANIFEST,{"parent_master_commit":PARENT,"parent_sha256":fn.BASE,
        "parent_bytes":original_file.stat().st_size,"pinned_living_bark_author_blob":fn.AUTHOR_BLOB,
        "accepted_no_save_functional_sha256":GOOD_FULL_SHA,"functional_method_sha256":GOOD_CHECK_SHA,
        "author_archive_sha256":sha(SAVETEMP),"author_archive_bytes":SAVETEMP.stat().st_size,
        "old_graph":root_graph,"catalogue_start_frame":list(start),
        "expected_added_empties":sorted(ADDED),"expected_intentional_reassignments":sorted(TIE_NAMES),
        "seat_targets":seats,"same_file_accepted_witness":relation,"verified_pair_metrics":validation,
        "scope":"Additive living-bark tie attachments only. Original Wisteria R9 and no camera edits."})
    print("WISTERIA_R10_AUTHOR_PRODUCT",SAVETEMP.stat().st_size,sha(SAVETEMP),flush=True)
else:
    assert opened==PACKED and PACKED.stat().st_size<ARCHIVE_MAX and not COLD_RECEIPT.exists()
    codec=read(OUTPUT/"Wisteria-R10-Living-Bark.codec.json")
    saved=read(AUTHOR_MANIFEST)
    assert sha(PACKED)==codec["archive_sha256"] and PACKED.stat().st_size==codec["bytes"]
    assert codec["input_sha256"]==saved["author_archive_sha256"]
    assert ADDED<=all_before and saved["expected_added_empties"]==sorted(ADDED)
    assert list(start)==saved["catalogue_start_frame"] and frozen_graph()==saved["old_graph"]
    cold_jobs=native_jobs_saved(scene,saved)
    now=fn.sample(scene,probes,cold_jobs,author)
    scene.frame_set(author.BIND)
    owners=tuple(o for row in cold_jobs for o in (row[0],row[4]))
    assert fn.mat_fingerprint(probes+owners)==accepted["protected_material_digests"],"native material drift"
    relation=compare_to_passed_after(now,old_after)
    validation={}
    fn.assess(baseline,now,validation,author.BIND)
    scene.frame_set(start[0],subframe=start[1])
    assert frozen_graph()==saved["old_graph"] and sha(original_file)==fn.BASE
    put(COLD_RECEIPT,{"master_sha256":codec["archive_sha256"],"master_bytes":PACKED.stat().st_size,
        "cold_runtime":bpy.app.version_string,"parent_sha256_unchanged":fn.BASE,"parent_master_commit":PARENT,
        "expected_added_vertex_parent_anchors_and_gauges":sorted(ADDED),
        "verified_scratch_author_manifest_sha256":sha(AUTHOR_MANIFEST),
        "functional_baseline_sha256":GOOD_FULL_SHA,"native_method_sha256":GOOD_CHECK_SHA,
        "author_source_git_blob":fn.AUTHOR_BLOB,"whole_original_graph":saved["old_graph"],
        "frozen_frame_978":True,"sample_frames":fn.DOMAINS,"scope":"Cold native reopen of additive tie-only master; no camera changes, not app integration or full unsampled motion QA.",
        "native_parity":relation,"reopened_pair_metrics":validation,"matches_blender_native_stream_sha256":codec["native_uncompressed_sha256"]})
    print("WISTERIA_R10_COLD_VERIFIED",PACKED.stat().st_size,sha(PACKED),flush=True)
