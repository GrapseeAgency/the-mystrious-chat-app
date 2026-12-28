from pathlib import Path
import hashlib,json,sys
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path.insert(0,str(HERE))
import bpy
assert bpy.app.version==(4,3,2) and not bpy.context.preferences.filepaths.use_scripts_auto_execute
from native_rebuild_from_exact_replay_source_v61 import load
from verify_fresh_replayed_native_v65_date_core import date as wooddate
from verify_native_euc_v65_actual_refined_shell_stock import static as shellstatic,date as shelldate
C=Path('/workspace/scratch/95c7f6fd97aa/euc-dec28-fresh-source-reconstruction-run1/caches')
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==3 and args[2]=='ROOT_COORDINATED_EUC_FRESH_INSTALLED432_F423_REOPEN_ONLY';master=Path(args[0]);pin=args[1]
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert bpy.data.filepath==str(master.resolve()) and sha(master)==pin
q,blobs,proof=load(C/'cache',C/'chart',C/'late',C/'peel');S=bpy.context.scene;D=bpy.data;S.frame_set(423);bpy.context.view_layer.update();clock=next(x for x in S.objects if x.name.startswith('Clock · plant age apart from local weather'));assert float(clock['Years'])==27.5 and float(clock['Day'])==203.
static=shellstatic(S,D,C/'shell-v61',C/'shell-v631',C/'fibres-v641')
wood=wooddate(bpy,S,D,q,blobs,423,(C/'root-flank/new-root-tube-crest-target.f32').read_bytes(),(C/'living-relief/new-cortex-day-relief-poses.f32').read_bytes(),(C/'root-v62/young-root-foot-target.f32').read_bytes())
old=[json.loads((C/p).read_bytes())for p in ('independent-peel-age-layer/new-accepted-peel-source.json','secondary-witness/new-accepted-secondary-flake-source.json','broad-witness/new-accepted-broad-primary-lamina-source.json')]
shell=shelldate(bpy,S,D,C/'shell-v61',C/'shell-v631',C/'fibres-v641',q['blueprint'],*old)
cam=D.objects['Detail · trunk sheets and fine dry lips'];assert cam.type=='CAMERA' and cam.data.type=='ORTHO' and abs(cam.data.ortho_scale-2.84)<1e-6;assert 'Uneven continuous terrain under and beyond real roots' in D.objects
assert not bpy.utils.blend_paths(absolute=False,packed=False) and sha(master)==pin
print(json.dumps({'scope':'Fresh installed432 f423 independent native source stock, no historical recovery, no render or artistic acceptance','actual_master_sha256':pin,'actual_frame':423,'actual_years':float(clock['Years']),'actual_day':float(clock['Day']),'actual_wind':float(clock['Wind']),'actual_camera_matrix':[list(x)for x in cam.matrix_world],'actual_camera_ortho':cam.data.ortho_scale,'actual_original_source_receipts':proof,'actual_wood_date':wood,'actual_refined_static':static,'actual_refined_date':shell,'actual_candidate_ready':True,'historical_native_recovered':False},sort_keys=True),flush=True)
