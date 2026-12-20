"""Profile-only no-save parity witness for the published Studio nursery cork source.

Pin the original Profile binary, the actual paired SDNA chart/material snapshot,
and the already published Studio source. The R9 Profile framing and native
branch-mounted animal remain unchanged; this is not Studio footage or a render.
"""
from hashlib import file_digest
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
import argparse
import json
import sys
import bpy

PROFILE="06986040c73eb12faf343091e0fcce57f008abdf895978daa0e774b5d416773e"
STUDIO_AUTHOR="15de103b6c7e7081e1384b143991a94d98c9a0d0fe97a7a75e37954345f65750"
STUDIO_AUDIT="ece7ed3c1674992fdc8ca80b848c55c77e75c12e9bb6dc4f5b60ba79dbed77f7"
RAW_PROFILE="8253a2b3eae4cd6159f592bc0f2b3b04bef7bc2c7cad773c612d3abc4ac4ce7c"
RAW_BANK="55f0eb8d52b067424bf7a323ac2ad8b6c9a891b843d230e21071745870ad3eaf"

def sha(path):
    with path.open("rb") as f:return file_digest(f,"sha256").hexdigest()

def scene_witness():
    return {s.name:{"camera":s.camera.name if s.camera else "","frame":s.frame_current,
             "subframe":s.frame_subframe,"resolution":[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage],
             "active_camera_world_matrix":[list(row) for row in s.camera.matrix_world] if s.camera else None}
             for s in bpy.data.scenes}

def branch_witness():
    c=bpy.data.collections["Yoshino R9 | Verified mature woodland perch"]
    m,=[o for o in c.objects if o.type=="EMPTY" and o.get("native_branch")]
    h=bpy.data.objects[m["native_branch"]]
    assert h.type=="MESH" and h.get("native_parent")
    return {"collection":c.name,"members":sorted(o.name for o in c.objects),
            "mount":m.name,"verified_native_perch_date":m["verified_window"],
            "unchanged_branch":h.name,"unchanged_host":h["native_parent"],
            "original_branch_mesh_vertices":len(h.data.vertices),"original_branch_mesh_faces":len(h.data.polygons)}

def main(raw):
    ap=argparse.ArgumentParser()
    for k in ("author","studio-audit","profile-raw","bank-raw","profile-author-audit","receipt"):
        ap.add_argument("--"+k,required=True,type=Path)
    args=ap.parse_args(raw)
    p=Path(bpy.data.filepath)
    assert bpy.app.version==(4,3,2) and bpy.app.background
    assert sha(p)==PROFILE and p.stat().st_size==89270454
    for path,h in ((args.author,STUDIO_AUTHOR),(args.studio_audit,STUDIO_AUDIT),
                  (args.profile_raw,RAW_PROFILE),(args.bank_raw,RAW_BANK)):
        assert sha(path)==h,path.name
    assert not args.profile_author_audit.exists() and not args.receipt.exists()
    profile_static=json.loads(args.profile_raw.read_text())
    bank_static=json.loads(args.bank_raw.read_text())
    reference=json.loads(args.studio_audit.read_text())
    assert profile_static["exact_R9_sha256"]==PROFILE
    assert list(profile_static["source_scenes"])==["Fork / Portrait"]
    assert profile_static["source_scenes"]["Fork / Portrait"]=={"camera":"Profile | 390 × 844","frame":203,"subframe":0.}
    assert set(profile_static["actual_templates"])==set(bank_static["targets"])
    before=scene_witness()
    assert before["Fork / Portrait"]["camera"]=="Profile | 390 × 844"
    bird_before=branch_witness()
    assert "Yoshino R10 | On the Living Lateral" not in bpy.data.objects
    assert bpy.context.window.scene.name=="Fork / Portrait"
    # The edit itself is the immutable published Studio source. This wrapper
    # changes only the accepted input lineage and never offers a save option.
    spec=spec_from_file_location("reviewed_nursery_author",args.author)
    mod=module_from_spec(spec); spec.loader.exec_module(mod)
    mod.BASE_SHA={PROFILE:"Profile"}
    old_argv=sys.argv
    try:
        sys.argv=[old_argv[0],"--","--receipt",str(args.profile_author_audit)]
        mod.main()
    finally:
        sys.argv=old_argv
    result=json.loads(args.profile_author_audit.read_text())
    assert result["form"]=="Profile" and result["source_sha256"]==PROFILE and not result["master_saved"]
    assert result["actual_native_templates"]==reference["actual_native_templates"]
    assert result["unchanged_source_collection_info"]==reference["unchanged_source_collection_info"]
    assert result["new_separate_material"]==reference["new_separate_material"]
    assert result["templates"]==28 and result["uv_wrap_faces"]==224
    assert before==scene_witness() and bird_before==branch_witness()
    assert "Yoshino R10 | On the Living Lateral" not in bpy.data.objects and sha(p)==PROFILE
    report={
        "form":"Profile, not Studio",
        "source_profile_commit":"9d850395d209222565a50f28d8a59d6e0c8d6e0d",
        "source_profile_sha256":PROFILE,
        "source_profile_bytes":p.stat().st_size,
        "published_studio_author_commit":"8bf9abf28342632657ed28d0048d78eb86bd27f4",
        "published_studio_author_sha256":STUDIO_AUTHOR,
        "static_profile_original_geometry_sha256":RAW_PROFILE,
        "paired_static_bank_material_sha256":RAW_BANK,
        "activated_native_profile_author_receipt_sha256":sha(args.profile_author_audit),
        "profile_camera_frame_and_native_perch_before_after_equal":True,
        "profile_original_staged_pose":before,
        "profile_original_native_perch":bird_before,
        "native_template_receipts_match_published_studio":True,
        "geometry_coordinates_topology_transforms_preserved":result["geometry_coordinate_topology_transform_native_equality"],
        "profile_templates":result["templates"],
        "profile_uv_wrap_faces":result["uv_wrap_faces"],
        "profile_original_material_users_preserved":result["protected_base_material_users"],
        "rejected_hero_excluded":True,
        "rendered":False,"saved_blender_master":False,"app_verified":False,
    }
    with args.receipt.open("x",encoding="utf-8") as f:
        json.dump(report,f,indent=2,sort_keys=True)
    print("YOSHINO_PROFILE_NURSERY_NATIVE_PARITY_OK",json.dumps(report,sort_keys=True),flush=True)

if __name__=="__main__":
    main(sys.argv[sys.argv.index("--")+1:])
