"""Two fixed comparisons on the prior verified editable. Append only the two new fruit-stalk lenses."""
from pathlib import Path
import os,bpy,sys,hashlib
D=bpy.data;s=bpy.context.scene
source=Path(os.environ['REFERENCE']).resolve()
assert s.name.startswith('Hibiki')and source!=Path(D.filepath).resolve()
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()=='73b523db7446843929f5d027df9a4362681004899a0131e3ae9dfff839672c1b'
before={o.name for o in D.objects}
with D.libraries.load(str(source),link=False)as (incoming,selected):
    selected.objects=[name for name in incoming.objects if name.startswith(('82 ·','83 ·'))]
assert len(selected.objects)==2
for cam in selected.objects:
    assert cam.type=='CAMERA' and not cam.parent and not cam.constraints
    assert cam.library is None and cam.data.library is None and cam.animation_data.action.library is None
    s.collection.objects.link(cam)
assert {o.name for o in D.objects}-before=={cam.name for cam in selected.objects}
assert all(o.library is None for o in D.objects)
script=Path(__file__).with_name('still.py')
exec(compile(script.read_text(),str(script),'exec'),{'__file__':str(script)})
