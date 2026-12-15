"""Use only the new animated lens on a transient copy of Sprig.
Blender can retain a Library *record* on append even with link=False.
Check the camera, optics and action are local, not the library count.
No historical file is saved, modified on disk or made dependent on Grain.
"""
from pathlib import Path
import os,bpy,sys,hashlib
D=bpy.data;s=bpy.context.scene
source=Path(os.environ['TARGET']).resolve()
assert s.name.startswith('Sprig')and source!=Path(D.filepath).resolve()
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()=='1fc7e786c227a331513cebf288b21084a0d68cf1d11430199b587a8e61d025c7'
required={v.split(':')[0]for v in sys.argv[sys.argv.index('--')+1:]}
assert required=={'76'}
before={o.name for o in D.objects}
with D.libraries.load(str(source),link=False)as (incoming,selected):
    selected.objects=[name for name in incoming.objects if name.startswith('76 ·')]
assert len(selected.objects)==1
cam=selected.objects[0]
assert cam.type=='CAMERA' and not cam.parent and not cam.constraints
assert cam.library is None and cam.data.library is None and cam.animation_data.action.library is None
s.collection.objects.link(cam)
assert {o.name for o in D.objects}-before=={cam.name}
assert not [o for o in D.objects if o.library is not None]
print('LOCAL CAMERA',cam.name,cam.data.lens,len(cam.animation_data.action.fcurves),flush=True)
os.environ.pop('MATCH',None)
script=Path(__file__).with_name('still.py')
exec(compile(script.read_text(),str(script),'exec'),{'__file__':str(script)})
