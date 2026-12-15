"""New paired observations: the two outer-crown lenses on the exact prior Unfurl tree.
Only two cameras are added in memory. Never save the original scene.
"""
from pathlib import Path
import bpy, sys, json,runpy,hashlib
D=Path(sys.argv[sys.argv.index('--')+1]).resolve()
source=Path(bpy.data.filepath);s=bpy.context.scene
assert s['Edition'].startswith('Unfurl') and s.name.startswith('01')
assert hashlib.sha256(source.read_bytes()).hexdigest()=='5a0fa9bf6ef389ee4bd4d2323db2114c53cbaf6e935ce3870b04fba9f6e8e312'
seed=D/'Magnolia-Silk.blend'
pin=json.loads((D/'continuity.json').read_text())
assert hashlib.sha256(seed.read_bytes()).hexdigest()==pin['output_SHA256']
with bpy.data.libraries.load(str(seed),link=False)as (a,b):
    b.objects=[n for n in a.objects if n.startswith(('Bower •','Ripple •'))]
assert len(b.objects)==2
for obj in b.objects:
    assert obj.type=='CAMERA' and not obj.constraints and obj.parent is None
    s.collection.objects.link(obj)
    assert obj.get('Reference frame')==9721
folder=D/'baseline';views=json.loads((folder/'views.json').read_text())
records=json.loads((folder/'inputs.json').read_text())
s.frame_set(9721);dg=bpy.context.evaluated_depsgraph_get()
names=['Bower','Ripple']
for tag in names:
    c=next(o for o in b.objects if o.name.startswith(tag)).evaluated_get(dg)
    views[tag]=dict(name=c.name,frame=s.frame_current,matrix=[list(a)for a in c.matrix_world],
      focus=c.data.dof.focus_distance,lens=c.data.lens,width=768,sensor_mm=c.data.sensor_width,dof=c.data.dof.use_dof,
      stop=c.data.dof.aperture_fstop,source='Fresh render of Unfurl with the two fixed inspection lenses from Silk. The lenses alone were linked as copies, not foliage or scene data.')
sys.argv=['blender','--',str(folder),'6']+['01:%s:9721:768:768:%s'%(a,a)for a in names if not (folder/(a+'.png')).exists()]
if len(sys.argv)>4:runpy.run_path(str(Path(__file__).resolve().with_name('render.py')),run_name='__main__')
for tag in names:
    records[tag]=dict(camera=tag,width=768,height=768,samples=6,frame=9721,file_SHA256=hashlib.sha256((folder/(tag+'.png')).read_bytes()).hexdigest())
for name,a in [('inputs',records),('views',views)]:
    (folder/(name+'.json')).write_text(json.dumps(a,indent=2,ensure_ascii=False)+'\n')
print('Crown reference registered',list(views),flush=True)
