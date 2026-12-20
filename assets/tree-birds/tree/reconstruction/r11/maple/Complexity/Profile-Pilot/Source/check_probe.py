"""Read-only buffer, arithmetic and semantic model for a guarded Profile experiment."""
import argparse, hashlib, json
from pathlib import Path

import numpy as np

MASTER="9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1"
INVENTORY="617ec45af06e1e93a81509c28d704fc083da8d4e331d2f50f067a77079dccaee"
SLOT01="99673c88cb52dc9caa99386ccf85b94bf03544777e1afb5a92ab09ee9867704c"
SLOT08="885838a18899a445ef362322f99ae3f2c9659a54164188837d8d39705c4a5250"
ASSEMBLY="cf7c12d493b702e81605fbd4c635482c858f14ecb3cf590eec466b2399da60dc"
FIELD_META={"bl_fibre","bl_mix","bl_remaining","bl_source","palmate_ray","seat_local_annual",
            "sv_bands","sv_curve","sv_path","sv_relief","sv_slot","sv_surface"}

def checked(p,digest):
    p=Path(p)
    with p.open("rb") as f: assert hashlib.file_digest(f,"sha256").hexdigest()==digest,p.name
    return p

def json_input(p,digest):return json.loads(checked(p,digest).read_bytes())

def pack_stage(path,digest,fields=False):
    with np.load(checked(path,digest),allow_pickle=False) as p:
        c,t,m=(p[k] for k in ("xyz","tri","mat"))
        assert c.shape==(1863,3) and t.shape==(2802,3) and m.shape==(2802,)
        assert np.isfinite(c).all() and t.min()==0 and t.max()<len(c) and m.min()>=0 and m.max()<16
        assert np.unique(t).size==len(c)
        views={}
        for name,arr,dtype in (("float32_positions",c,"<f4"),("uint16_triangle_indices",t,"<u2"),("uint8_triangle_material_selector",m,"u1")):
            out=np.ascontiguousarray(arr,dtype=dtype).tobytes()
            assert np.array_equal(np.frombuffer(out,dtype=dtype).reshape(arr.shape),arr),name
            views[name]=len(out)
        count_fields=None;field_bytes=None
        if fields:
            assert FIELD_META.issubset(p.files)
            field_bytes=0;count_fields=0
            for k in sorted(FIELD_META):
                source=p[k]
                assert len(source)==len(c) and source.ndim==2 and np.isfinite(source).all()
                a=source.astype("<f4").tobytes()
                assert np.array_equal(np.frombuffer(a,dtype="<f4").reshape(source.shape),source)
                count_fields+=1;field_bytes+=len(a)
        return dict(unique_vertices=len(c),triangles=len(t),actual_stage_buffers=views,
                    geometry_only_raw_bytes=sum(views.values()),float_author_fields=count_fields,
                    source_field_byte_roundtrip=field_bytes)

def legacy_projection(approved_stories, accepted_edge, hours_since_latest):
    # Exact numerical pieces of current Go World projection; no biology claim.
    c=min(10,approved_stories); edge=min(1,accepted_edge)
    stage=min(5,(1+c*3+edge*2).bit_length()-1)
    foliage=35 if hours_since_latest is None else max(35,100-5*int(max(0,hours_since_latest)/2.0))
    return dict(treeStyle="oak",stage=stage,blossoms=min(8,approved_stories),birds=edge,foliage=foliage)

def canvas_requests(g):
    # API operations in only the tree art Canvas at the current code positions.
    # The true draw/show cost is not this source-level count.
    density=max(0,min(100,g["foliage"]))
    cluster=min(12,((2+2*g["stage"])*density+50)//100)
    return 4+cluster+min(12,g["blossoms"])+g["birds"]

def policy(*,review_current,visible,lab_enabled,explicit_specimen,assets_verified,surface_ready):
    if not (review_current and visible): return "no tree pixels"
    if not (lab_enabled and explicit_specimen=="maple/adult/summer" and assets_verified and surface_ready):
        return "existing Canvas"
    return "one fixture candidate in existing Profile tree slot"

def main(a):
    inv=json_input(a.inventory,INVENTORY);ns=json_input(a.assembly,ASSEMBLY)
    assert inv["archive_sha256"]==ns["published_master_sha256"]==MASTER
    s=inv["samples"]["adult-summer"];w=inv["samples"]["adult-winter"]
    assert s["frame"]==2897 and w["frame"]==3004
    scene=s["classification_totals"]["triangles_if_expanded"]
    leaf=s["class_summary"]["leaf organs / banks"]
    proto={v["source"]:v for v in s["instance_prototypes"]}
    assert s["instance_eval_buffers"]["mesh_ids"]==52
    one,other=map(proto.get,("Leaf · seven lobes · 01","Leaf · seven lobes · 08"))
    assert len({(p["occurrences"],p["triangles"]) for p in (one,other)})==1
    uses=one["occurrences"];assert one["triangles"]//uses==7006 and uses==1727
    a1=pack_stage(a.slot01,SLOT01);a8=pack_stage(a.slot08,SLOT08,True)
    assert len(ns["authored_fields_digest"])==12 and ns["triangles"]==a1["triangles"]
    saved=(7006-a1["triangles"])*uses
    foliage_cohorts={k:v["instance_triangles"] for k,v in s["top_30_owners"]
                     if k in {"Acer | cohort stations 3","Acer | cohort stations 4"}}
    assert foliage_cohorts=={"Acer | cohort stations 4":126042132,"Acer | cohort stations 3":73959468}
    litter=[v for v in w["instance_prototypes"] if v["source"].startswith("Windrow · ")]
    assert len(litter)==19
    same_wire_for_summer_and_winter=legacy_projection(10,1,2.25)
    assert same_wire_for_summer_and_winter==dict(treeStyle="oak",stage=5,blossoms=8,birds=1,foliage=95)
    empty_season=legacy_projection(0,1,None)
    assert empty_season["foliage"]==35 and empty_season["birds"]==1
    ready=dict(review_current=True,visible=True,lab_enabled=True,explicit_specimen="maple/adult/summer",
               assets_verified=True,surface_ready=True)
    assert policy(**ready).startswith("one fixture")
    assert policy(**(ready|{"review_current":False}))=="no tree pixels"
    assert policy(**(ready|{"visible":False}))=="no tree pixels"
    assert policy(**(ready|{"assets_verified":False}))=="existing Canvas"
    assert policy(**(ready|{"surface_ready":False}))=="existing Canvas"
    assert policy(**(ready|{"explicit_specimen":"maple/adult/winter"}))=="existing Canvas"
    assert policy(**(ready|{"explicit_specimen":None}))=="existing Canvas"
    combined=a1["geometry_only_raw_bytes"]+a8["geometry_only_raw_bytes"]
    measured=dict(schema="maple-r11-profile-handoff-measured-inputs/1",
         source_commit="5593abf167cb595431aa0c5a9ca3071004fd7b8c",
         current_profile_file_snapshot="75939d80871ba9d72bb26edaee40986d6f7dc2bd",
         retained_blender_slot01_commit="41a4a61780d3246fabe5385c5caf10be57ee21dc",
         raw_expanded_summer_scene_triangles=scene,single_native_slot01_uses=uses,
         slot01_replacement_arithmetic_triangles_saved=saved,
         slot01_replacement_arithmetic_fraction_of_scene=saved/scene,
         counterfactual_total_after_replacing_slot01_only=scene-saved,
         dominant_real_cohort_instance_triangles=foliage_cohorts,
         dominant_cohorts_fraction_scene=sum(foliage_cohorts.values())/scene,
         all_leaf_bank_occurrences=leaf["instance_occurrences"],
         all_leaf_bank_raw_expanded_triangles=leaf["instance_triangles"],
         separate_winter_litter=dict(native_prototypes=len(litter),occurrences=sum(x["occurrences"] for x in litter),
                expanded_instance_triangles=sum(x["triangles"] for x in litter)),
         actual_leaf_buffer_probe=dict(slot01_five_lobed=a1,slot08_true_seven_lobed=a8,geometry_raw_bytes_both=combined,
                scope="Positions/indices/material-selector in-memory roundtrip only; does not include normals, renderer upload, resident GPU buffers, wood, mounts, imagery, or an asset format.",
                minimal_arithmetic_examples={str(n):n*2802 for n in (2,12,24,48)}),
         exact_legacy_payload_collision=dict(adult_summer_lab_case=same_wire_for_summer_and_winter,
                   adult_winter_lab_case=same_wire_for_summer_and_winter,distinct_equal_payloads=True,
                   legacy_zero_story_foliage_and_bird_case=empty_season,
                   baseline_canvas_art_api_operations_in_example=canvas_requests(same_wire_for_summer_and_winter)),
         scope="Scratch model only; policy truth table, exact source arrays and arithmetic verified. No built app, renderer, phone data, market GPU budget, or synthetic still delivery.")
    p=Path(a.receipt);assert not p.exists();p.write_text(json.dumps(measured,indent=2,sort_keys=True)+"\n")
    print(json.dumps(measured,indent=2,sort_keys=True))

if __name__=="__main__":
    a=argparse.ArgumentParser()
    for name in ("inventory","assembly","slot01","slot08","receipt"):a.add_argument(name)
    main(a.parse_args())
