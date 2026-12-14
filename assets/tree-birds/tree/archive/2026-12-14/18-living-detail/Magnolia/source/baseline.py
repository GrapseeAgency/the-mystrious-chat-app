"""Reopen the matching Velvet project. Observe the prior optics, not only the prior labels."""
from pathlib import Path
import json,hashlib,sys,bpy
D=Path(sys.argv[sys.argv.index('--')+1])
base=Path(bpy.data.filepath)
proof=json.loads((base.parent/'evidence.json').read_text())
assert proof['master_SHA256']==hashlib.sha256(base.read_bytes()).hexdigest()=='1aac5d46ebd414b8762145b3e58e8f1998d450fa6f89b6e91810f4c481e6a5ae'
s=bpy.context.scene
assert s.name.startswith('01')
views={}
refs={}
for name in ['NewLeaf','Twig','Blade','Fork14']:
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
        # Velvet already included camera calibration on the first and last.
        old=json.loads(original.read_text())
        assert rec['name']==old['name'] and rec['lens']==old['lens'] and rec['frame']==old['frame']
        delta=max(abs(x-y)for a,b in zip(rec['matrix'],old['matrix']) for x,y in zip(a,b))
        assert delta<.00001,(name,delta)
    print('Scope',name,rec['name'],rec['frame'],rec['lens'],flush=True)
(D/'baseline'/'inputs.json').write_text(json.dumps(refs,indent=2,ensure_ascii=False)+'\n')
(D/'baseline'/'views.json').write_text(json.dumps(views,indent=2,ensure_ascii=False)+'\n')


