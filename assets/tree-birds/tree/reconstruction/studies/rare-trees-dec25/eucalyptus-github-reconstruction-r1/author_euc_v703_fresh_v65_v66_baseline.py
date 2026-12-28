from pathlib import Path
import hashlib,json,sys
import bpy
assert bpy.app.version==(4,3,2) and not bpy.context.preferences.filepaths.use_scripts_auto_execute
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path.insert(0,str(HERE))
import native_rebuild_from_exact_replay_source_v61 as cold
import native_install_v61_temporally_separated_host_bound_cortex as shell
from native_install_v62_young_root_foot import install_young_root_foot
from native_install_v631_v641_exact_inset_cortex_and_metric_fibres import install_refined_paper
from native_patch_euc_v66_actual_living_cortex_mineral_grain import install as mineral
from native_install_v67_early_closed_ovate_leaf import install as earlyleaf
C=Path('/workspace/scratch/95c7f6fd97aa/euc-dec28-fresh-source-reconstruction-run1/caches')
receipt=json.loads((C.parent/'fresh-source-reconstruction-complete.json').read_bytes());assert len(receipt['actual_outputs_exact'])==60
for row in receipt['actual_outputs_exact']:
 p=C/row['stage']/row['filename'];assert p.is_file() and p.stat().st_size==row['bytes']
 with p.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
original=shell.add_shells
def add(*args):
 fact=original(*args);bpy,S,D,K,driver,VA,VD,source=args
 fact['fresh_root_v62']=install_young_root_foot(bpy,S,D,K,C/'root-v62')
 fact['fresh_refined_v631']=install_refined_paper(bpy,S,D,K,C/'shell-v61',C/'shell-v631',C/'fibres-v641')
 fact['fresh_mineral_v66']=mineral(bpy,S,D,K,C/'mineral-v66')
 fact['fresh_juvenile_leaf_v67']=earlyleaf(bpy,S,D,C/'leaf-v67')
 return fact
shell.add_shells=add
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==2 and args[1]=='ROOT_COORDINATED_EUC_FRESH_V703_BASELINE_ONLY';out=Path(args[0]);assert not out.exists()
sys.argv=[sys.argv[0],'--',str(out),*[str(C/n)for n in ('cache','chart','late','peel','combined','fields','clearance','independent-peel-age-layer','secondary-witness','broad-witness','root-flank','living-relief','relief-separation','shell-v61')],'--permit','ROOT_COORDINATED_FRESH_E5_REPLAY_SOURCE_ONLY_AUTHOR'];cold.main()
