"""No-edit attribution of the matched f699 saved-open fingerprint mismatch."""
from pathlib import Path
import sys,json,hashlib
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_exact_earlier_bloom_f699 import look,sha,fingerprint,BASE_BLEND,BASE_PNG,BASE_PAYLOAD,EARLIER,BIN,require

EXPECTED="749946cf8489e9e80a7c40edba8b9b12a8a4fa303211ac2e7c02bde1fa50a819"
EXPECTED_PNG="8554f07bad7bdc3f67780927504261f88b3da1dc62d2556fee0a652ef613c070"

def some_diff(a,b,p=()):
    if type(a)!=type(b):
        yield (p,a,b);return
    if isinstance(a,dict):
        for k in sorted(set(a)|set(b)):
            if k not in a or k not in b:yield (p+(str(k),),a.get(k),b.get(k))
            else:yield from some_diff(a[k],b[k],p+(str(k),))
    elif isinstance(a,(list,tuple)):
        if len(a)!=len(b):
            yield (p+("length",),len(a),len(b));return
        for i,(x,y) in enumerate(zip(a,b)):
            yield from some_diff(x,y,p+(str(i),))
    elif a!=b:yield(p,a,b)

def checksum(data):
    return hashlib.sha256(json.dumps(data,allow_nan=False,sort_keys=True).encode()).hexdigest()

def snapshot(path,frame,rows):
    require(bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)=={"FINISHED"},"read-only reopen failed")
    s=bpy.context.scene;bpy.context.view_layer.update()
    require(s["original_native_frame"]==frame,"wrong stored native date")
    actual={}
    materials=set()
    for n,w in rows.items():
        o=s.objects[n]
        m=o.data
        f=fingerprint([list(p.co) for p in m.vertices],[tuple(p.vertices) for p in m.polygons])
        require(f==w["geometry_sha256"] and [p.material_index for p in m.polygons]==w["face_slot"] and
            [bool(p.use_smooth) for p in m.polygons]==w["smooth"],
            f"stored {frame} exact geometry, slot or smoothing differs for {n}")
        require([m["authored_original_face_slot_label"] for m in o.data.materials]==[a["name"] for a in w["materials"]],
            f"stored {frame} exact native face roles differ for {n}")
        materials.update(t.name for t in o.data.materials)
        actual[n]=f
    require(not bpy.data.libraries and all(i.source!="FILE" or i.packed_file for i in bpy.data.images),"unexpected external dependence")
    sig=look(s)
    declared={m.name:m.users for m in bpy.data.materials}
    all_matches=sorted(n for n in sig if n!="materials")
    active={k:v for k,v in sig.items() if k!="materials"}
    active["materials"]={r[0]:r for r in sig["materials"] if r[0] in materials}
    inactive={r[0]:r for r in sig["materials"] if r[0] not in materials}
    return {"active":active,"unused":inactive,"used_names":sorted(materials),"all_material_users":declared,
            "all_digest":checksum(sig),"fields":all_matches,"geometry":actual,"stored_look_reference":s.get("unchanged_bloom_study_camera_world_palette_sha256")}

def main(args):
    require(len(args)==7,"pass two detached blends, two detached PNGs, two detached geometry witnesses and a fresh diagnostics file")
    a,b,ap,bp,ag,bg,out=map(Path,args)
    initial=[BASE_BLEND,EXPECTED,BASE_PNG,EXPECTED_PNG,BASE_PAYLOAD,EARLIER]
    require([sha(x) for x in (a,b,ap,bp,ag,bg)]==initial and bpy.app.version==(4,3,2) and sha(bpy.app.binary_path)==BIN and not out.exists(),"wrong immutable detached input")
    native0={r["name"]:r for r in json.loads(ag.read_bytes())["actors"]}
    native1={r["name"]:r for r in json.loads(bg.read_bytes())["actors"]}
    base=snapshot(a,726,native0);next_=snapshot(b,699,native1)
    active=list(some_diff(base["active"],next_["active"]))
    orphan=list(some_diff(base["unused"],next_["unused"]))
    require([sha(x) for x in (a,b,ap,bp,ag,bg)]==initial,"source must be immutable")
    proof={"f726":{"geometry":base["geometry"],"all_material_users":base["all_material_users"],"all_look_sha":base["all_digest"]},
           "f699":{"geometry":next_["geometry"],"all_material_users":next_["all_material_users"],"all_look_sha":next_["all_digest"],
                   "prior_before_render_exact_look_sha":next_["stored_look_reference"]},
           "actual_look_active_sha_f726":checksum(base["active"]),"actual_look_active_sha_f699":checksum(next_["active"]),
           "used_material_names_f726":base["used_names"],"used_material_names_f699":next_["used_names"],
           "exact_active_field_diffs":active[:160],"total_exact_active_field_differences":len(active),
           "unused_material_names_only_f726":sorted(set(base["unused"])-set(next_["unused"])),
           "unused_material_names_only_f699":sorted(set(next_["unused"])-set(base["unused"])),
           "unused_materials_difference_count":len(orphan),"only_read_and_no_render":True}
    with out.open("x",encoding="utf-8") as f:json.dump(proof,f,ensure_ascii=False,allow_nan=False,indent=2)
    print("F699_REOPEN_ATTRIBUTION",len(base["geometry"]),len(next_["geometry"]),len(active),len(orphan),
          proof["unused_material_names_only_f726"],proof["unused_material_names_only_f699"],
          json.dumps(active[:10],ensure_ascii=False),flush=True)

if __name__=="__main__":
    main(sys.argv[sys.argv.index("--")+1:])
