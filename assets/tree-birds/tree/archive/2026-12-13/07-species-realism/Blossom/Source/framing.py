"""Single camera polish after the native tree pass. The profile cameras, model and all lights stay fixed."""
from pathlib import Path
import sys,bpy
src=Path(bpy.data.filepath).resolve()
dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert dest!=src and not dest.exists() and dest.suffix=='.blend'
s=bpy.context.scene;cam=bpy.data.objects['Yoshino | growing leader'].data
s.frame_set(440);assert cam.shift_y==0 and s['field_members']==1527
assert not any(x.data_path=='shift_y'for x in cam.animation_data.action.fcurves)
# As the camera backs away from the young tree, keep its bottom edge inside the studio field.
# This hidden-margin trim lasts only a few seconds; final framing and the locked camera are unchanged.
for f,y in [(46,0.),(76,.015),(109,0.)]:
 cam.shift_y=y;cam.keyframe_insert('shift_y',frame=f)
channel=next(x for x in cam.animation_data.action.fcurves if x.data_path=='shift_y')
for pt in channel.keyframe_points:pt.interpolation='BEZIER';pt.handle_left_type=pt.handle_right_type='AUTO_CLAMPED'
channel.update()
assert all(abs(channel.evaluate(f))<1.e-8 for f in [1,46,109,440,760])
s.frame_set(440);bpy.context.view_layer.update();bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
