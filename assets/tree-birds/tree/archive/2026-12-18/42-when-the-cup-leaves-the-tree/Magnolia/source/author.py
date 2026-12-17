"""Save only the accepted native post-landing shape change in a separate Magnolia master."""
import bpy,sys,json,hashlib,shutil
from pathlib import Path
P=Path(sys.argv[-1]);H='1530c7af0b502fff8de4de9e6725e150cb1792dec2390e6e163e34b60d3ad4c4'
def sha(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(bpy.data.filepath)==H
S=P/'Magnolia-When-the-Cup-Leaves-the-Tree.blend'
assert not S.exists() and shutil.disk_usage(P).free>850_000_000
gates={}
for t in ['01','04']:
 p=P/f'pilot-{t}.json'
 q=json.loads(p.read_text())
 assert q['baseline']==H and q['master'] is None and len(q['dates'])==20
 assert sum(r['settled_shape_changes']for r in q['dates'])>100
 assert all(r.get('new_under_datum_count',0)==0 for r in q['dates'])
 gates[t]=sha(p)
vis=P/'visual-gate.json';assert json.loads(vis.read_text())['accepted']
src=P/'pilot.py'; pre=P/'pilot-author.json'; prehash=sha(pre)
exec(compile(src.read_bytes(),str(src),'exec'),{'__file__':str(src),'__name__':'__main__'})
assert sha(pre)==prehash
note=bpy.data.texts.new('Magnolia | When the Cup Leaves the Tree')
note.write('The original spring tepals retain their exact attachment, wind, landing point, pose, spent coloration and clearing calendar. The surface that has already lain on the ground loses breadth and fleshy depth before the long axis yields. Old count, first leaves and bark/fruit seasons remain in the original tree. No ground contact solver or climate calibration; the single copied six-user flower group swaps back to the original for direct rollback.')
bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('01'))
bpy.context.scene.frame_set(9539)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(S),compress=True,check_existing=False)
z=dict(source_commit='9651710f2bfd3d97660fbe8a6a27b410e61a8e65',source_tag='tree-magnolia-41-a-red-seed-on-a-thread',source_sha256=H,
 master_sha256=sha(S),master_bytes=S.stat().st_size,Blender=bpy.app.version_string,
 authored_rig_sha256=sha(src),pilot_geometry_sha256=prehash,native_pilot_gates=gates,visual_pilot_sha256=sha(vis))
(P/'authoring.json').write_text(json.dumps(z,indent=2)+'\n')
