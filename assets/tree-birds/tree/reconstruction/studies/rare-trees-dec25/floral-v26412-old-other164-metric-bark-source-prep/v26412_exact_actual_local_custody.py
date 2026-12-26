"""Future exact root actual native V26412 author and local neutral source
custody. Actual hashes are explicit inputs only after guarded result.
No predicted source SHA, native launch, original edit or remote transfer."""
import sys,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;PREV=ROOT/'floral-v2641-raw-native-low-leaf-custody-correction'
sys.path.insert(0,str(PREV))
from v26412_prior_exact_raw_native_stock_importfix_binding import SPEC,R,NEXTSTEM,NAME,A,need,sha
import guard_actual_v26412_after_raw_native_stock_importfix_author as G
GPIN='b31667777ae5891f184064d09fdce83d99eae551c966fa27a67a80044b8fbbfa';PREV_CLEAN='29a2add22d091a4a2d0e907fb93778fdd38c7418b6959def96bd8b15e74cb22a';META='8cd316cb52e24ca596e2bc141730b8836c31cef494bd42223ffd8aadb0283cef';PREV_STOCK='91cc3b53a366d00fc0ea8e7eb8f685a1bb099958198e50e8c0237e760f20a1ca';PREV_GUARD='220890b7e75df91fcdb5d25de08d971ee4fa0f346f295a12fb0af735df515109'
PREV_RAW_ACT='e5e7d0f3ef75be571c05c942a91f35bfeb85dffc73a7fb1afad8d8dd72e90ffc'
ORIG=R/(NEXTSTEM+'-author')/NAME;AR=ORIG.with_name('native-source-receipt.json');GR=ORIG.with_name('guard-receipt.json');CLEAN=R/(NEXTSTEM+'-clean')/NAME;ACT=R/'native-v26412-actual-only-other164-target-action-delta.json'
MAX_RAW=256*1024**2;FILE=96*1024**2;AS=6*1024**3;RSS=2800*1024;FLOOR=4608*1024;PATHLIKE=(b'/workspace/',b'/home/',b'/tmp/',b'/root/',b'/mnt/',b'/var/',b'file://')
def factory_value():return str(R/(NEXTSTEM+'-author-state')/'home').encode()
def exact(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'actual exact local source identity differs '+p.name);return json.loads(p.read_text())
def actual_author(orig_sha,ar_sha,gr_sha):
 need(sha(D/'guard_actual_v26412_after_raw_native_stock_importfix_author.py')==GPIN,'exact native author source guard changed');G.pins();need(ORIG.is_file()and not ORIG.is_symlink()and sha(ORIG)==orig_sha and 1000000<ORIG.stat().st_size<FILE and set(x.name for x in ORIG.parent.iterdir())=={ORIG.name,AR.name,GR.name},'exact actual authored local source required')
 r=exact(AR,ar_sha);g=exact(GR,gr_sha);need(r['species']==g['species']==SPEC and r['sha256']==g['actual_new_partial_native_author_sha256']==orig_sha and r['file']==NAME and r['size_bytes']==ORIG.stat().st_size and g['mode']=='author'and g['source_pins']==G.PINS and g['output_files']=={NAME:dict(bytes=ORIG.stat().st_size,sha256=orig_sha),AR.name:dict(bytes=AR.stat().st_size,sha256=ar_sha)}and r['local_only']is True and g['local_only']is True and r['remote_readback_verified']is False and g['remote_readback_verified']is False and g['author_only_not_independent_stock_or_optical']is True,'actual exact local authored and guarded byte provenance differs')
 need(r['actual_prior_corrected_old135_clean_master_sha256']==g['actual_original_135_prior_local_clean_sha256']==PREV_CLEAN and r['actual_prior_corrected_old135_stock_sha256']==g['actual_original_135_prior_stock_sha256']==PREV_STOCK and r['actual_prior_corrected_old135_guard_sha256']==g['actual_original_135_prior_stock_guard_sha256']==PREV_GUARD and r['actual_prior_corrected_old135_metadata_sha256']==META and r['actual_original_body_and_static_ids_unchanged'] and r['actual_original_global_clock_unchanged'],'actual exact earlier proven original physical135 source differs')
 v=g['guard_proof'];w=v['guard'];need(v['rc']==0 and 0<v['seconds']<240 and v['peak_rss_kib']<RSS and v['min_host_kib']>=FLOOR and len(set(w['cpus']))==2 and w['as_bytes']==AS and w['file_bytes']==FILE and w['blocked_syscalls']==21 and w['socket_eperm_proofs']==3 and g['native_binary_sha256']=='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'and g['unchanged_native_supervisor_sha256']==A.SH,'actual unchanged guarded author resource/provenance differs')
 o=r['actual_old_other164_metric_and_local_bark_scope'];h=o['actual_new_other164_metric_source_scope'];p=r['actual_native_original299_old_clock_physical_pair_scope'];need(o['actual_partial_old_other_leaf_count']==164 and len(h['actual_original_native_unique_target_scale_actions'])==328 and h['actual_native_genuine_same_metric_pair_count']==164 and o['actual_no_new20_leaf_actors_yet']and o['actual_native_local_juvenile_bark_source']['actual_original_mature_root_bark_recovered_by_zero_gate']and p['actual_native_original_old135_plus164_before_new20']==[135,164,0]and p['actual_native_scope_is_original_unretimed_biological_clock']and len(p['actual_native_original299_physical_pair_rows'])==299 and p['actual_native_max_real_same_pair_world_handoff_gap_m']<3e-6 and p['actual_native_max_real_same_pair_world_handoff_rotation_rad']<.008 and p['actual_native_min_ground_upper_m']>=-.003 and p['actual_native_max_ground_lower_m']<=.0009,'actual new original299 partial local exact physical source scope differs')
 return r,g
def actual_action(orig_sha,ar_sha,act_sha):
 a=exact(ACT,act_sha);need(a['actual_source_sha256']==orig_sha and a['actual_native_author_receipt_sha256']==ar_sha and a['actual_prior_raw_action_proof_sha256']==PREV_RAW_ACT and a['actual_previous_270_lower_pair_actions_remained_exact']and a['actual_new_original_other_target_action_count']==328 and a['actual_unchanged_prior_action_count']==1572 and a['actual_prior_global_clock_and_no_unrelated_action_changes']and a['local_only']is True and a['remote_readback_verified']is False,'actual exact new scoped source action audit differs');return a
def actual_neutral(orig_sha,ar_sha,gr_sha,clean_sha,meta_sha):
 r,g=actual_author(orig_sha,ar_sha,gr_sha);mr=CLEAN.with_name('metadata-neutralization-receipt.json');m=exact(mr,meta_sha)
 need(CLEAN.is_file()and not CLEAN.is_symlink()and sha(CLEAN)==clean_sha and 1_000_000<CLEAN.stat().st_size<FILE and set(x.name for x in CLEAN.parent.iterdir())=={CLEAN.name,mr.name}and m['species']==SPEC and m['source_sha256']==orig_sha and m['derivative_sha256']==clean_sha and m['source_bytes']==ORIG.stat().st_size and m['derivative_bytes']==CLEAN.stat().st_size and m['source_file']==m['derivative_file']==NAME and m['source_raw_bytes']==m['derivative_raw_bytes']<=MAX_RAW and m['raw_equal_outside_exact_value'] and m['original_retained'] and m['private_path_scan_clear'] and m['native_reopen_pending'] and m['local_only']is True and m['remote_readback_verified']is False and m['original_author_receipt_sha256']==ar_sha and m['original_author_guard_receipt_sha256']==gr_sha and m['native_source_guard_sha256']==GPIN,'actual exact neutral derivative author provenance differs')
 if m['cleared_value_bytes']==0:need(m['operation']=='Already neutral actual source, exact byte-identical local derivative'and m['absolute_raw_offset']is None and m['sdna_structure']is None and m['sdna_field']is None and m['source_raw_sha256']==m['derivative_raw_sha256']and orig_sha==clean_sha,'actual already-neutral exact source mismatch')
 else:need(m['operation']=='Only exact known factory UI FileSelectParams.dir neutralized'and m['cleared_value_bytes']==len(factory_value())and m['sdna_structure']=='FileSelectParams'and m['sdna_field']=='char dir[1090]'and m['field_offset']==96 and m['field_size']==1090 and 12<m['absolute_raw_offset']<m['source_raw_bytes'],'actual exact local known factory UI field boundary differs')
 return m,r,g
def stream(m):
 import zstandard as z
 n=m['cleared_value_bytes'];start=m['absolute_raw_offset']if n else 0;expected=factory_value()if n else b'';end=start+n;need(len(expected)==n,'actual exact native metadata boundary differs')
 def grab(f,num):
  b=bytearray()
  while len(b)<num:
   q=f.read(num-len(b))
   if not q:break
   b.extend(q)
  return bytes(b)
 a1=hashlib.sha256();a2=hashlib.sha256();off=0;seen=0;val=bytearray();tail=b''
 with ORIG.open('rb')as a,CLEAN.open('rb')as b,z.ZstdDecompressor().stream_reader(a)as x,z.ZstdDecompressor().stream_reader(b)as y:
  while True:
   v=grab(x,1024**2);w=grab(y,1024**2);need(len(v)==len(w),'actual original raw native byte length differs')
   if not v:break
   if off==0:need(v[:12]==w[:12]==b'BLENDER-v403','actual native format differs')
   need(not any(k in tail+w for k in PATHLIKE),'actual neutral local path field remains');tail=w[-16:];a1.update(v);a2.update(w);lo=max(0,start-off);hi=min(len(v),end-off)
   if lo<hi:val.extend(v[lo:hi]);need(v[:lo]==w[:lo]and v[hi:]==w[hi:]and not any(w[lo:hi]),'actual native model bytes differ beyond exact known UI value');seen+=hi-lo
   else:need(v==w,'actual original native model bytes changed')
   off+=len(v);need(off<=MAX_RAW,'actual local raw stream cap crossed')
 need(off==m['source_raw_bytes']==m['derivative_raw_bytes']and seen==n and bytes(val)==expected and a1.hexdigest()==m['source_raw_sha256']and a2.hexdigest()==m['derivative_raw_sha256'],'actual independent decoded raw equality proof differs')
 return dict(local_independent_raw_byte_equality_outside_exact_ui_value=True,raw_bytes=off,cleared_value_bytes=seen,original_raw_sha256=a1.hexdigest(),neutral_raw_sha256=a2.hexdigest(),remote_readback_verified=False)
