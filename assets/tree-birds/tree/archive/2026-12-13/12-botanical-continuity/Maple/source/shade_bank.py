"""Let the low moss colonise the shade only after the first crown spreads.
Use immediately after source/rootward.py on the first, separately saved stage.
"""
from pathlib import Path
import bpy,sys
D=bpy.data;s=bpy.context.scene;out=Path(sys.argv[-1]).resolve()
assert not out.exists() and s.frame_end==2772
assert s['wood_ridges']==7 and s['moss_blades']==18432
bpy.context.preferences.filepaths.save_version=0
s.frame_set(1)
# When this bank is still in the dark the young maple has formed very
# little shelter. The moss layer and its fine shoots establish together
# as the rising canopy begins to shade the open gaps left by the sedge.
led=[]
for title in ('Under the keys | moss hummocks','Under the keys | fine grass'):
    ob=D.objects[title]
    assert not ob.animation_data and ob.location.length<1.e-7
    for t,h in ((1,-.058),(1260,-.058),(1390,-.022),(1510,-.012),(1610,-.0056),(1710,0.),(2772,0.)):
        ob.location.z=h
        ob.keyframe_insert('location',index=2,frame=t)
    fc=ob.animation_data.action.fcurves.find('location',index=2)
    for p in fc.keyframe_points:
        p.interpolation='BEZIER';p.handle_left_type=p.handle_right_type='AUTO_CLAMPED'
    fc.update()
    assert all(fc.evaluate(t)==0. for t in range(1710,2773))
    assert all(fc.evaluate(t)<-.0579 for t in range(1,1261))
    led.append(ob.name)
s['moss_emergence']='The bank rises gradually into the light under the growing crown from frame 1260 to 1710.'
s.frame_set(1);bpy.context.view_layer.update()
D.texts.new('Source · shade_bank.py').from_string(Path(__file__).read_text())
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print('SHADE SAVED',led,out.stat().st_size,flush=True)

