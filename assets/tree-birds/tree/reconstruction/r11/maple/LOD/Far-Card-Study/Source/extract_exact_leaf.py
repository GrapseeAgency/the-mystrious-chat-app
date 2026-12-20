"""Sample the exact summer shared R11 leaf; build only a detached scratch render input."""
from collections import Counter
from hashlib import file_digest,sha256
import json
from pathlib import Path
import sys
import bpy
import numpy as np

HERE=Path(__file__).resolve().parent
LOD=Path(sys.argv[sys.argv.index("--")+1])
COMMON=LOD/"leaf_lod_native_v2.py"
ev=COMMON.read_text().rsplit("\nmain()",1)[0]
exec(compile(ev,str(COMMON),"exec"))
OBJ="Maple R11 | exact detached summer 01 reference"
out=HERE/"exact-reference"
with Path(bpy.data.filepath).open("rb") as f: require(file_digest(f,"sha256").hexdigest()==ARCHIVE,"not immutable R11")
require(tuple(bpy.app.version)==(4,3,2),bpy.app.version)
require(not out.exists(),"never replace existing measured evidence")
s=bpy.data.scenes[SCENE];o=bpy.data.objects[LEAF]
ledger=json.loads(bpy.data.texts["Maple | Five and Seven reconstruction"].as_string())
require(1 in ledger["five_lobed_indices"],"exact 01 morphology changed")
bpy.context.window.scene=s;s.frame_set(STAGED_FRAME);bpy.context.view_layer.update()
dep=bpy.context.evaluated_depsgraph_get()
native=Counter();mids=set()
for item in dep.object_instances:
    if item.is_instance and item.show_self and item.object and item.object.original==o:
        if item.parent and item.parent.hide_render:continue
        native[item.parent.original.name if item.parent else "<no owner>"]+=1
        mids.add(item.object.data.as_pointer())
require(sum(native.values())==1727 and len(mids)==1,(sum(native.values()),len(mids)))
e=o.evaluated_get(dep)
require(e.data.as_pointer() in mids,"not the counted shared prototype")
m=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dep)
p=coords(m);t,mi=tris(m)
old=LOD/"pilot-v2"/"exact-source-geometry.npz"
with np.load(old,allow_pickle=False) as base:
    require(np.array_equal(base["xyz"],p) and np.array_equal(base["tri"],t) and np.array_equal(base["mat"],mi),
            "render geometry differs from exact accepted slot 01 source")
mat=material_record(tuple(m.materials))
old_native=json.loads((LOD/"pilot-v2"/"native-source-and-candidate.json").read_text())
require(mat==old_native["source_materials"] and public_attrs(m)=={k:tuple(v) for k,v in old_native["source_attributes"].items()},
        "render material/semantic definitions differ from accepted source")
out.mkdir()
obj=bpy.data.objects.new(OBJ,m)
obj["scope"]="Detached exact evaluated prototype; no original bank or motion."
lib=out/"reference.blend"
bpy.data.libraries.write(str(lib),{obj},fake_user=True,compress=True)
with lib.open("rb") as f: asset=file_digest(f,"sha256").hexdigest()
(out/"extraction.json").write_text(json.dumps(dict(master_archive_sha256=ARCHIVE,master_commit="5593abf167cb595431aa0c5a9ca3071004fd7b8c",
     raw_triangles=len(t),vertices=len(p),actual_source_owners=dict(native),source_view_scene=s.name,
     summer_frame=STAGED_FRAME,prototype_variant=1,actual_morphology="five-lobed; legacy seven-lobes object name",
     object_name=OBJ,library_sha256=asset,library_bytes=lib.stat().st_size,material_definitions=mat,
     positions_sha256=sha256(p.tobytes()).hexdigest(),triangles_sha256=sha256(t.tobytes()).hexdigest(),
     topology_material_index_sha256=sha256(mi.tobytes()).hexdigest(),named_point_fields=public_attrs(m)),indent=2,sort_keys=True)+"\n")
print("MAPLE_FAR_EXACT_REFERENCE",len(t),len(p),asset,flush=True)
