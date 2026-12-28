from pathlib import Path
import hashlib,json,sys
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path.insert(0,str(HERE))
import bpy
from native_v706_current_f423_three_lip_specimen import author,reopen,pins
assert bpy.app.version==(4,3,2)and not bpy.context.preferences.filepaths.use_scripts_auto_execute;pins()
B=Path('/workspace/scratch/95c7f6fd97aa/euc-dec28-v703-fresh-installed432-baseline-v1');MASTER=B/'Eucalyptus-V703-Fresh-Baseline-Installed432.blend';STOCK=B/'fresh-f423-stock-scope-fix-v1-seal.json';AH=B/'fresh-author-seal.json';SNEW='53540dbbd6bdce9e5f9c0597ea418cb330d531ac9cdb15ca8745d14bf6f1d70e';MNEW='a10598955388ac7ee0b203aa3ca986ce30b538095bb2b928cbe8805cdf9131c8';ANEW='5503e46c634c67f452b13fe4852c431d8ccc57c9e8b32e722d0387c07211cb41'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def baseline():
 assert MASTER.is_file()and MASTER.stat().st_size==38298041 and sha(MASTER)==MNEW and sha(STOCK)==SNEW and sha(AH)==ANEW
 s=json.loads(STOCK.read_bytes());assert s['actual_fresh_independent_f423_stock_pass']and s['master_sha256']==MNEW and s['author_seal_sha256']==ANEW and s['specimen_correction_pending']and not s['historical_native_recovered']
 r=s['actual_f423_report'];assert r['actual_frame']==423 and r['actual_years']==27.5 and r['actual_day']==203. and r['actual_wind']==.58 and r['actual_refined_date']['actual_v65_visible_source_shell_count']==11 and r['actual_refined_date']['actual_v65_visible_source_clock_conflict_count']==0 and r['actual_refined_date']['actual_v65_actual_refined_source_vertex_error_m']<.00004
 return r
r0=baseline();a=sys.argv[sys.argv.index('--')+1:];mode=a[0];S=bpy.context.scene;D=bpy.data
if mode=='author':
 assert len(a)==3 and a[2]=='ROOT_COORDINATED_EUC_V706_NATIVE_CURRENT_DATE_SPECIMEN_AUTHOR_ONLY';out=Path(a[1]);assert not out.exists()and not out.is_symlink()and bpy.data.filepath==str(MASTER.resolve());fact=author(bpy,S,D);assert fact['actual_native_candidate_ready'];baseline()
 fact.update({'original_baseline_master_sha256':MNEW,'original_baseline_stock_seal_sha256':SNEW,'actual_frame':423,'actual_date':203.,'actual_age':27.5,'actual_wind':.58});D.texts.new('V706 current-date-only actual three-lip native custody').write(json.dumps(fact,sort_keys=True));assert not bpy.utils.blend_paths(absolute=False,packed=False);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,check_existing=False);baseline();fact.update({'actual_specimen_sha256':sha(out),'actual_specimen_bytes':out.stat().st_size});print(json.dumps(fact,sort_keys=True),flush=True)
elif mode=='reopen':
 assert len(a)==5 and a[4]=='ROOT_COORDINATED_EUC_V706_NATIVE_CURRENT_DATE_SPECIMEN_REOPEN_ONLY';master=Path(a[1]);pin=a[2];aseal=Path(a[3]);assert sha(master)==pin and bpy.data.filepath==str(master.resolve());q=json.loads(aseal.read_bytes());assert q['actual_specimen_author_pass']and q['actual_specimen_sha256']==pin and q['baseline_master_sha256']==MNEW and q['baseline_stock_seal_sha256']==SNEW
 fact=reopen(bpy,S,D,q['actual_author_report']);baseline();assert sha(master)==pin and not bpy.utils.blend_paths(absolute=False,packed=False);fact.update({'actual_specimen_sha256':pin,'actual_frame':423,'actual_date':203.,'actual_age':27.5,'actual_wind':.58,'original_baseline_master_sha256':MNEW,'original_baseline_stock_seal_sha256':SNEW});print(json.dumps(fact,sort_keys=True),flush=True)
else:raise SystemExit('unknown distinct specimen mode')
