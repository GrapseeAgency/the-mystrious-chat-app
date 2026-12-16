"""Continue the sealed cloud Maple without changing a repository reference."""
import hashlib,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from first_green_utils import *
from grain_seams import main,NS
MASTER='4a8142523de5fdbf1d3586d62f3c1bc8519172e9501e0745ea9d3367041a24a4'
MASTER_BLOB='6ecb726fecca140fa98762bc46ebc443d9ec4e67'
SEALED_PACKAGE='833d5a901417cb5da067a8576406ea6f92ce0aa14f14d9b1341a848ed2228d84'
PREVIOUS_PUBLIC='101f39206eb3b88ce8e9bd0fa931359660501904'
S=D.scenes['Maple | Between the Lobes'];O=D.scenes['Maple | Where the Wing Fell · origin'];T=D.scenes['Maple | One continuous life']
out=Path(sys.argv[-1]);src=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()
assert src==MASTER and not out.exists()
bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
assert len(D.scenes)==3 and (O.frame_end,S.frame_end,T.frame_end)==(168,3120,3287)
assert [(s.frame_final_start,s.frame_final_end)for s in sorted(T.sequence_editor.sequences,key=lambda o:o.frame_start)]==[(1,168),(168,3288)]
W=bpy.context.window;W.scene=S;S.frame_set(1)
log=main(S)
S['through_grain_parent_sha256']=src
cache=dict(sealed_parent='Maple | The Same Fork',parent_sha256=src,parent_blob=MASTER_BLOB,internal_dependency_archive_sha256=SEALED_PACKAGE,
           last_public_ancestor=PREVIOUS_PUBLIC,original_scenes=[O.name,S.name,T.name],original_camera_names=[O.camera.name,S.camera.name],
           original_scene_strip_ranges=[[1,168],[168,3288]],wood=log)
D.texts.new(NS+'Native ledger').from_string(json.dumps(cache,ensure_ascii=False,separators=(',',':')))
D.texts.new(NS+'Start here').from_string('''Same maple, from first shoots to its older bare and leafy silhouettes. The four stacked changes of section in the existing lower leader now have a living bark transition rather than abrupt sleeves.
The native tools still use the original five axial meshes, shape keys and seasonal controls. Only the small regions beside their existing equal-phase rings are continued. At the shared ring, the original internal caps are suppressed without deleting them from the source mesh. The first woodland pose and origin stay exact.
Parent: the sealed cloud checkpoint Maple | The Same Fork. This editable does not imply that either archive has been pushed.
''')
for p in ('through_grain.py','grain_seams.py','seats.py','first_green_utils.py'):
    D.texts.new(NS+p).from_string((H/p).read_text())
S.frame_set(1);O.frame_set(1);W.scene=S
bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
print('GRAIN AUTHOR SAVED',out.stat().st_size,flush=True)
