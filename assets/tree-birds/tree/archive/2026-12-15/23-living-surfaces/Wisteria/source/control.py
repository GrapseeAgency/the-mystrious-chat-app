"""Two fixed comparisons on the prior verified editable. Append only the leaf lens."""
from pathlib import Path
import os,bpy,sys,hashlib
D=bpy.data;s=bpy.context.scene
source=Path(os.environ['REFERENCE']).resolve()
assert s.name.startswith('Grain')and source!=Path(D.filepath).resolve()
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()=='bd7b08f4c2648afdd4a71cb6226a8d8e893d3162859243cbcb4b5511216d4c09'
before={o.name for o in D.objects}
with D.libraries.load(str(source),link=False)as (incoming,selected):
    selected.objects=[name for name in incoming.objects if name.startswith('81 ·')]
assert len(selected.objects)==1
cam=selected.objects[0]
assert cam.type=='CAMERA' and not cam.parent and not cam.constraints
assert cam.library is None and cam.data.library is None and cam.animation_data.action.library is None
s.collection.objects.link(cam)
assert {o.name for o in D.objects}-before=={cam.name}
assert all(o.library is None for o in D.objects)
script=Path(__file__).with_name('still.py')
exec(compile(script.read_text(),str(script),'exec'),{'__file__':str(script)})
