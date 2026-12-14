"""Reopen the matching Axil project. Observe the prior optics, not only the prior labels."""
from pathlib import Path
import json,hashlib,sys,bpy
D=Path(sys.argv[sys.argv.index('--')+1])
base=Path(bpy.data.filepath)
proof=json.loads((base.parent/'evidence.json').read_text())
assert proof['master_SHA256']==hashlib.sha256(base.read_bytes()).hexdigest()=='3b5242b57f40bccc33481a0ace0a8bf016d6ad92dc4c1cdfb28e8954bbfc2a7f'
s=bpy.context.scene
assert s.name.startswith('01')
views={}
refs={}
for name in ['Network','Twig','Hem14']:
    ref=proof['images'][name];refs[name]=ref
    assert (base.parent/'renders'/(name+'.png')).read_bytes()==(D/'baseline'/(name+'.png')).read_bytes()
    s.render.resolution_percentage=100
    s.render.resolution_x=ref['width'];s.render.resolution_y=ref['height']
    s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(ref['camera']))
    s.frame_set(ref['frame'])
    obj=s.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
    rec=dict(name=obj.name,lens=obj.data.lens,stop=obj.data.dof.aperture_fstop,focus=obj.data.dof.focus_distance,
        matrix=[list(row)for row in obj.matrix_world],frame=ref['frame'])
    views[name]=rec
    original=base.parent/'optics'/(name+'.json')
    if original.exists():
        # Axil already included camera calibration on the first and last.
        old=json.loads(original.read_text())
        assert rec['name']==old['name'] and rec['lens']==old['lens'] and rec['frame']==old['frame']
        delta=max(abs(x-y)for a,b in zip(rec['matrix'],old['matrix']) for x,y in zip(a,b))
        assert delta<.00001,(name,delta)
    print('Scope',name,rec['name'],rec['frame'],rec['lens'],flush=True)

# The matched lower-edge lens did not yet exist in Axil. Bring this one
# camera alone into the previous project in memory, never save that file.
import runpy
name='Nap'
lens=json.loads((D/'optics'/'Nap.json').read_text())
with bpy.data.libraries.load(str((D/'Magnolia-Unfurl.blend').resolve()),link=False) as (src,dst):
    assert lens['name'] in src.objects
    dst.objects=[lens['name']]
cam=dst.objects[0];assert cam.type=='CAMERA' and not cam.constraints and not cam.parent
s.collection.objects.link(cam)
s.camera=cam
s.render.resolution_x=lens['width'];s.render.resolution_y=lens['width']
s.render.resolution_percentage=100
s.frame_set(1319)
obj=cam.evaluated_get(bpy.context.evaluated_depsgraph_get())
rec=dict(name=obj.name,lens=obj.data.lens,stop=obj.data.dof.aperture_fstop,focus=obj.data.dof.focus_distance,
         matrix=[list(row)for row in obj.matrix_world],frame=1319)
refs[name]=dict(camera='Nap',frame=1319,width=lens['width'],height=lens['width'],samples=lens['samples'],
  note='New native photograph of the unedited Axil file using only the new camera in memory. No previous .blend saved or replaced.')
views[name]=rec
(D/'baseline'/'inputs.json').write_text(json.dumps(refs,indent=2,ensure_ascii=False)+'\n')
(D/'baseline'/'views.json').write_text(json.dumps(views,indent=2,ensure_ascii=False)+'\n')
sys.argv=['blender','--',str(D/'baseline'),str(lens['samples']),'01:Nap:1319:%s:%s:Nap'%(lens['width'],lens['width'])]
runpy.run_path(str(Path(__file__).resolve().with_name('render.py')),run_name='__main__')

