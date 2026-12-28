from pathlib import Path
import hashlib,json,sys
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path.insert(0,str(HERE))
import bpy
from native_v707_fresh_material_copy_geometry_custody import snapshot,mutate
from native_v706_current_f423_three_lip_specimen import reopen,pins
B=Path('/workspace/scratch/95c7f6fd97aa/euc-dec28-v706-fresh-current-f423-specimen-v1');M=B/'Eucalyptus-V706-Three-Admitted-Lips-F423-Installed432.blend';A=B/'current-specimen-author-seal.json';T=B/'current-specimen-reopen-seal.json';MH='b0518c7d3d228be82b297a6001de210b63179c93359f362f3852938b82843cda';AH='83a037041be94ebb10782d4e40cadbb66e3a7a47e4b460b7cbde5fdcee89307b';TH='9688bf42c2fa60a34fe0b7e0f72126fbd65b23c5a05194b8cddbadff41a2acb7'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def gate():
 assert M.stat().st_size==38205279 and sha(M)==MH and sha(A)==AH and sha(T)==TH
 a=json.loads(A.read_bytes());t=json.loads(T.read_bytes());assert a['actual_specimen_author_pass']and t['actual_independent_specimen_reopen_pass']and a['actual_specimen_sha256']==t['actual_specimen_sha256']==MH and t['author_seal_sha256']==AH and t['same_date_only']and not t['art_accepted'];return a,t
assert bpy.app.version==(4,3,2)and not bpy.context.preferences.filepaths.use_scripts_auto_execute;pins();a,t=gate();argv=sys.argv[sys.argv.index('--')+1:];mode=argv[0];S=bpy.context.scene;D=bpy.data
if mode=='author':
 assert len(argv)==3 and argv[2]=='ROOT_COORDINATED_EUC_V707_FRESH_MATERIAL_ONLY_AUTHOR';o=Path(argv[1]);assert not o.exists()and not o.is_symlink()and bpy.data.filepath==str(M.resolve());fact=mutate(bpy,S,D);assert fact['same_native_geometry_roles_and_clocks'];gate();fact.update(source_master_sha256=MH,source_author_sha256=AH,source_stock_sha256=TH,same_date_only=True,art_accepted=False);D.texts.new('V707 fresh material-only source custody').write(json.dumps(fact,sort_keys=True));assert not bpy.utils.blend_paths(absolute=False,packed=False);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(o.resolve()),compress=True,check_existing=False);gate();fact.update(actual_material_master_sha256=sha(o),actual_material_master_bytes=o.stat().st_size);print(json.dumps(fact,sort_keys=True),flush=True)
elif mode=='reopen':
 assert len(argv)==5 and argv[4]=='ROOT_COORDINATED_EUC_V707_FRESH_MATERIAL_ONLY_REOPEN';m=Path(argv[1]);h=argv[2];s=Path(argv[3]);q=json.loads(s.read_bytes());assert q['actual_material_author_pass']and q['actual_material_master_sha256']==h and sha(m)==h and bpy.data.filepath==str(m.resolve());r=q['actual_author_report'];z=snapshot(bpy,S,D);assert z==r['after'];physical=reopen(bpy,S,D,a['actual_author_report']);assert physical['actual_native_candidate_ready']and physical['actual_same_delta_source_float32_sha256']==a['actual_author_report']['actual_delta_source_float32_sha256'];gate();assert sha(m)==h and not bpy.utils.blend_paths(absolute=False,packed=False);print(json.dumps({'actual_same_material_copy_independent_stock':True,'actual_material_master_sha256':h,'actual_unchanged_geometry_roles_and_clocks':True,'same_date_only':True,'art_accepted':False,'actual_snapshot':z,'actual_v706_native_physical_stock':physical},sort_keys=True),flush=True)
else:raise SystemExit('unknown fresh material only mode')
