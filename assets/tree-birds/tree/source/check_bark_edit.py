"""Compare geometry of the input and bark edit at five predetermined ages."""
import hashlib
import json
from pathlib import Path
import sys

import bpy
import numpy as np

DAYS=(0,156,335,515,720)
KINDS={"source-wood","source-leaf","source-bud"}


def geometric_digest(path):
    bpy.ops.wm.open_mainfile(filepath=path, load_ui=False)
    scene=bpy.context.scene
    chosen=sorted((o for o in scene.objects if o.get("kind") in KINDS),
                  key=lambda o: (o.get("kind"), o.name))
    assert chosen
    physical=hashlib.sha256()
    for obj in chosen:
        physical.update((obj.get("kind")+":"+obj.name).encode())
        for key in obj.data.shape_keys.key_blocks:
            coordinates=np.empty(len(key.data)*3, dtype=np.float32)
            key.data.foreach_get("co",coordinates)
            physical.update(key.name.encode())
            physical.update(coordinates.astype("<f4",copy=False).tobytes())
    snaps={}
    for day in DAYS:
        scene.frame_set(day)
        dep=bpy.context.evaluated_depsgraph_get()
        snap=hashlib.sha256()
        for source in chosen:
            obj=source.evaluated_get(dep)
            snap.update(np.asarray(obj.matrix_world,dtype="<f8").tobytes())
            snap.update(bytes((bool(obj.hide_render),bool(obj.hide_viewport))))
            for key in obj.data.shape_keys.key_blocks:
                snap.update(np.asarray([key.value],dtype="<f8").tobytes())
        snap.update(np.asarray(scene.camera.matrix_world,dtype="<f8").tobytes())
        snap.update(np.asarray([scene.camera.data.lens],dtype="<f8").tobytes())
        snaps[day]=snap.hexdigest()
    return {"object_count": len(chosen), "base_shapes_sha256": physical.hexdigest(), "day_rest_sha256": snaps}


if __name__=="__main__":
    original, authored, out = sys.argv[sys.argv.index("--")+1:]
    first=geometric_digest(original)
    second=geometric_digest(authored)
    assert first==second, (first,second)
    result={"status":"identical geometry, attachment transforms, shape weights and camera at five fixed dates", **first}
    Path(out).write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result))
