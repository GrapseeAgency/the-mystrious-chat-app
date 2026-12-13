"""Check pulse interpolation and local age attributes from a fresh file read.
These are coefficient and material checks, not full mesh renders of all poses.
"""
import bpy, hashlib, json, numpy as np, sys
from pathlib import Path
D=bpy.data
s=bpy.context.scene
out=Path(sys.argv[-1])
ledger=json.loads(D.texts['One Bark | four sleeves'].as_string())
times=range(1,s.frame_end+1)
surfaces={}
check=dict(output_sha256=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),frames=len(times))
for nm,q in ledger.items():
    ob=D.objects[nm]
    keys=ob.data.shape_keys
    action=keys.animation_data.action
    controls=[]
    for row in q['rows']:
        k=keys.key_blocks[row['layer']]
        assert not k.mute
        f=action.fcurves.find(k.path_from_id('value'))
        assert f and len(f.keyframe_points)==row['points']
        y=np.array([f.evaluate(t) for t in times])
        assert min(y)>=-1.e-5 and max(y)<=1.00001
        assert abs(y[row['frame']-1]-1)<1.e-5
        controls.append(y)
    controls=np.stack(controls)
    z=controls.sum(0);nz=(controls>1.e-5).sum(0)
    settled=q['rows'][0]['frame']
    assert np.min(z[settled-1:])>=.99999 and np.max(z)<=1.00001
    assert np.max(nz)<=2
    assert np.max(np.abs(z[:q['start']]))==0
    surfaces[nm]=dict(start=q['start'],layers=len(q['rows']),max_active=int(np.max(nz)),
      first_full_weight=settled,worst_error_after_first_key=float(np.max(np.abs(z[settled-1:]-1))))
check['sleeves']=surfaces
assert len(surfaces)==4
wood=D.collections['Source woody axes'].objects
material=wood[0].data.materials[0]
n=material.node_tree
clock=n.nodes['Calendar of the shoot'].outputs[0]
f=n.animation_data.action.fcurves.find(clock.path_from_id('default_value'))
assert f
check['clock_error_frames']=max(abs(f.evaluate(t)-(t+100.)) for t in times)
assert check['clock_error_frames']<.002
assert all(o.data.materials[0]==material for o in wood)
check['organ_count']=len(wood)
check['note']='No new script needed at playback. Readback of saved F-curves only. Growth, attachment and surface fit are checked on separate pose samples.'
(out/'weights.json').write_text(json.dumps(check,indent=2,ensure_ascii=False))
print('WEIGHTS',len(times),len(wood),check['clock_error_frames'],flush=True)

