"""Register the original, unretouched Unfurl shots against the opening camera matrices.
For the 5.2 mm field the original camera was temporary: use its own measured
matrix and SHA-bound recipe. Only the continuing master carries that camera.
"""
from pathlib import Path
import hashlib,json,bpy,sys,numpy as np,shutil
D=Path(sys.argv[sys.argv.index('--')+1]);old=Path(bpy.data.filepath)
folder=old.parent
assert hashlib.sha256(old.read_bytes()).hexdigest()=='5a0fa9bf6ef389ee4bd4d2323db2114c53cbaf6e935ce3870b04fba9f6e8e312'
assert hashlib.sha256((folder/'SHA256SUMS.txt').read_bytes()).hexdigest()=='66bec6875306cb54e1631bc17b6804c411b91257ba2028ea32be5a9bf3687d29'
data=json.loads((folder/'evidence.json').read_text())
assert data['master_SHA256']=='5a0fa9bf6ef389ee4bd4d2323db2114c53cbaf6e935ce3870b04fba9f6e8e312'
s=next(sc for sc in bpy.data.scenes if sc.name.startswith('01'))
bpy.context.window.scene=s
views={};inputs={};dest=D/'baseline';dest.mkdir(exist_ok=True)
for name in ['Back','Under','Network','AutumnUnder','Loupe']:
    src=folder/'renders'/(name+'.png')
    out=dest/src.name
    assert out.resolve()!=src.resolve()
    shutil.copyfile(src,out)
    assert src.read_bytes()==out.read_bytes()
    if name=='Loupe':
        r=json.loads((folder/'loupe-Unfurl.json').read_text())
        h=r['lens']
        assert r['sha256']==data['master_SHA256'] and r['frame']==1319 and not h['depth_of_field']
        views[name]=dict(name='Loupe / lower surface',frame=r['frame'],matrix=h['camera_matrix'],focus=h['focus_mm']/1000.,lens=h['lens_mm'],width=640,
           sensor_mm=h['sensor_mm'],dof=False,source='Original published camera values from loupe-Unfurl.json.')
        inputs[name]=dict(camera='Loupe / lower surface',samples=r['samples'],width=r['width'],frame=r['frame'])
    else:
        inp=inputs[name]=data['images'][name].copy()
        s.camera=next(q for q in s.objects if q.name.startswith(inp['camera'])and q.type=='CAMERA')
        s.frame_set(inp['frame']);dg=bpy.context.evaluated_depsgraph_get()
        c=s.camera.evaluated_get(dg)
        views[name]=dict(name=c.name,frame=s.frame_current,matrix=np.asarray(c.matrix_world).tolist(),
          focus=c.data.dof.focus_distance,lens=c.data.lens,width=inp['width'],sensor_mm=c.data.sensor_width,dof=c.data.dof.use_dof,stop=c.data.dof.aperture_fstop)
    inputs[name]['file_SHA256']=hashlib.sha256(src.read_bytes()).hexdigest()
for key,entry in [('views',views),('inputs',inputs)]:
    (dest/(key+'.json')).write_text(json.dumps(entry,ensure_ascii=False,indent=2)+'\n')
print('Original optics registered',list(views),flush=True)

