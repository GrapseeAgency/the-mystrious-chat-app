"""One-process actual Maple R9 crown + perch reconstruction, no save by default.

blender -b <exact published R8> -t 2 --python-exit-code 17 \
  --python rebuild_maple_r9.py -- <small receipt.json> [<new editable .blend>]
Only use optional binary output once the one-off GitHub validation/publish step has
a verified exact-byte route. Never masquerade reconstructed as original R9.
"""
from hashlib import file_digest
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
from air_between_the_boughs import (MASTER, COMMIT, NS, SCENE, ORIGIN, R8_NOTE,
                                    math_audit, make_graph, targets, require)
from perched_white_eyes import BNS, install as install_birds

def main(receipt,out=None):
    d=bpy.data;s=d.scenes[SCENE];old=d.scenes[ORIGIN]
    with Path(d.filepath).open("rb") as f:h=file_digest(f,"sha256").hexdigest()
    require(h==MASTER and d.texts.get(R8_NOTE) is not None,"not exact published R8")
    require(d.texts.get(NS) is None and d.texts.get(BNS) is None,"previous output supplied as input")
    require(not receipt.exists() and (out is None or not out.exists()),"refusing replacement")
    chosen,actors,fruit=targets(s)
    choose={o.name for o in chosen}
    require(not choose.intersection(old.objects.keys()),"origin scene must stay exact")
    require(100<=sum(o.name.startswith("Wood ") for o in chosen),"insufficient real wood for multi-tier crown")
    require(len(actors)==12 and len(fruit)>300,"native actor set unexpectedly altered")
    proof=math_audit()
    original_scene=bpy.context.window.scene
    orig_frame=s.frame_current;orig_subframe=s.frame_subframe
    g=make_graph()
    for o in chosen:
        x=o.modifiers.new(NS,"NODES")
        x.node_group=g
        require(x==o.modifiers[-1],"physical crown layer must follow native animation and instancing stack")
    known=dict(input_commit=COMMIT,input_sha256=h,root_id=s["tree_root_id"],
               targets=sorted(choose),original_leaf_bank_count=len(actors),analytic_field=proof,
               edited_object_classes=dict(source_wood=sum(o.name.startswith("Wood ") for o in chosen),
                                          original_leaf_banks=len(actors),bloom_and_seed=sum(o in fruit for o in chosen)),
               scope="Fresh reconstruction of air between the original Maple boughs; not byte recovery of R9.")
    d.texts.new(NS).from_string(json.dumps(known,ensure_ascii=False,indent=2))
    bpy.context.window.scene=s
    bird=install_birds(s)
    known["perch_studies"]=bird
    require(len(bird["subjects"])==2,"expected two proven branch-mounted seasonal perch studies")
    s.frame_set(orig_frame,subframe=orig_subframe)
    bpy.context.window.scene=original_scene
    if out:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
        with out.open("rb") as f:known["saved_sha256"]=file_digest(f,"sha256").hexdigest()
    with receipt.open("x",encoding="utf-8") as f:
        json.dump(known,f,ensure_ascii=False,indent=2);f.write("\n")
    print("MAPLE R9 AUTHORED",len(chosen),"original organ targets; two seasonal attached bird studies",flush=True)

if __name__=="__main__":
    main(*map(Path,sys.argv[sys.argv.index("--")+1:]))
