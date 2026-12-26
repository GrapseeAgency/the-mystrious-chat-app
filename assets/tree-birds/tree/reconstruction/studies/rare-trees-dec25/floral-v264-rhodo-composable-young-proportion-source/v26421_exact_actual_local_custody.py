"""Future actual root guarded native V2642 author-only custody and
local neutral derivative. Root provides exact observed native/author
and guard receipt hashes; original retained, no native launch/transfer."""
import json,sys,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;PRE=ROOT/'floral-v26412-old-other164-metric-bark-source-prep';sys.path.insert(0,str(PRE));sys.path.insert(0,str(D))
import guard_actual_v26421_new20_exact_complete_material_fullslots_author as G
from v26412_exact_actual_local_custody import MAX_RAW,FILE,AS,RSS,FLOOR,PATHLIKE
SPEC=G.SPEC;R=G.R;STEM=G.STEM;NAME=G.NAME;A=G.A;need=G.need;sha=G.sha
GUARD='3d0c82e7fd67e60355d5b4e76965c3eb88293cccaa3b5dbc64d493a73ff6fee2';PRIOR_STOCK='bc0e035c2a329d42f8bad5a4bacc40dae58f6d93f16cbbfeb412d7dcba6ab7c6';PRIOR_G='02482a62e88a5011179e5cc6ccbad09343a53010c93d34f7e16ce41dd7b7d0d7'
ORIG=R/(STEM+'-author')/NAME;AR=ORIG.with_name('native-source-receipt.json');GR=ORIG.with_name('guard-receipt.json');CLEAN=R/(STEM+'-clean')/NAME;ACT=R/'native-v26421-actual-original1900-plus-new60-action-proof.json'
def factory_value():return str(R/(STEM+'-author-state')/'home').encode()
def exact(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'actual exact observed root source file differs '+p.name);return json.loads(p.read_text())
def author(o,a,g):
 need(sha(D/'guard_actual_v26421_new20_exact_complete_material_fullslots_author.py')==GUARD,'actual root-only new20 exact saved source guard changed');G.pins();prev,pg=G.actual_prior(PRIOR_STOCK,PRIOR_G);need(ORIG.is_file()and not ORIG.is_symlink()and sha(ORIG)==o and 1000000<ORIG.stat().st_size<FILE and set(x.name for x in ORIG.parent.iterdir())=={NAME,AR.name,GR.name},'actual new20 current local guarded author source differs');r=exact(AR,a);z=exact(GR,g)
 need(r['species']==z['species']==SPEC and r['sha256']==z['actual_new_all319_native_author_sha256']==o and r['file']==NAME and r['size_bytes']==ORIG.stat().st_size and z['mode']=='author'and z['source_pins']==G.PINS and z['output_files']=={NAME:dict(bytes=ORIG.stat().st_size,sha256=o),AR.name:dict(bytes=AR.stat().st_size,sha256=a)}and z['author_only_not_independent_stock_or_optical'] and z['local_only']is True and z['remote_readback_verified']is False and r['local_only']is True and r['remote_readback_verified']is False,'actual complete old-clock new20 native source guard receipt byte identity differs')
 w=z['guard_proof'];v=w['guard'];need(w['rc']==0 and 0<w['seconds']<240 and w['peak_rss_kib']<RSS and w['min_host_kib']>=FLOOR and len(set(v['cpus']))==2 and v['as_bytes']==AS and v['file_bytes']==FILE and v['blocked_syscalls']==21 and v['socket_eperm_proofs']==3 and z['native_binary_sha256']=='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'and z['unchanged_native_supervisor_sha256']==A.SH,'actual new20 guarded original native exact limits/provenance differs')
 q=r['actual_new_20_native_source_scope'];p=r['actual_all319_native_old_clock_physical_world_scope'];need(r['actual_prior_original299_local_clean_sha256']==G.CLEANPIN and r['actual_prior_original299_stock_sha256']==PRIOR_STOCK and r['actual_prior_original299_stock_guard_sha256']==PRIOR_G and r['actual_prior_original299_raw_action_delta_sha256']==G.ACTIONPIN and r['actual_original_all56_readback_body_invariable']==prev['actual_independent_original_56_body_keys']and r['actual_original299_static_roster_untouched']==prev['actual_original_static_source_identity_inventory']and r['actual_previous_all_original_native_source_actors_preserved']and r['actual_original_clock_unretimed']and q['actual_new_fixed_genuine_pair_count']==20 and q['actual_exact_new_fixed_leaf_native_actor_count']==60 and q['actual_all_new_donors_same_native_generator_f32_exact'] and q['actual_exact_new20_pure_donor_source_contract_sha256']==G.NEWPURE and q['actual_original_body_proof_sha256']==G.BODY and sum(v['actual_new_source_support_rows']for v in q['actual_new_native_old_clock_source_support_world_rows'])==3991 and p['actual_native_all_original_old135_plus164_and_new20']==[135,164,20]and p['actual_native_scope_is_original_unretimed_biological_clock']and len(p['actual_native_all319_physical_pair_rows'])==319 and p['actual_native_max_real_same_pair_world_handoff_gap_m']<3e-6 and p['actual_native_max_real_same_pair_world_handoff_rotation_rad']<.008 and p['actual_native_min_ground_upper_m']>=-.003 and p['actual_native_max_ground_lower_m']<=.0009,'actual native all319 old-clock physical source/true lower actor proof differs')
 return r,z
def actions(o,a,h):
 q=exact(ACT,h);need(q['species']==SPEC and q['actual_source_sha256']==o and q['actual_native_author_receipt_sha256']==a and q['actual_original_1900_native_actions_exact'] and len(q['actual_new_60_native_action_names'])==len(q['actual_new_60_genuine_actor_names'])==len(q['actual_new_60_native_action_semantic_ledger'])==60 and q['actual_source_action_count']==1960 and q['actual_all_original_native_source_clock_unchanged']and q['local_only']is True and q['remote_readback_verified']is False,'actual raw original1900+new60 action source custody differs');return q
def neutral(o,a,g,c,m):
 r,z=author(o,a,g);q=exact(CLEAN.with_name('metadata-neutralization-receipt.json'),m);need(CLEAN.is_file()and not CLEAN.is_symlink()and sha(CLEAN)==c and 1000000<CLEAN.stat().st_size<FILE and set(x.name for x in CLEAN.parent.iterdir())=={NAME,'metadata-neutralization-receipt.json'}and q['species']==SPEC and q['source_sha256']==o and q['derivative_sha256']==c and q['source_file']==q['derivative_file']==NAME and q['source_bytes']==ORIG.stat().st_size and q['derivative_bytes']==CLEAN.stat().st_size and q['source_raw_bytes']==q['derivative_raw_bytes']<=MAX_RAW and q['raw_equal_outside_exact_value']and q['original_retained']and q['private_path_scan_clear']and q['native_reopen_pending']and q['local_only']is True and q['remote_readback_verified']is False and q['original_author_receipt_sha256']==a and q['original_author_guard_receipt_sha256']==g and q['native_source_guard_sha256']==GUARD,'actual exact current local neutral native derivative and previous source custody differs')
 if q['cleared_value_bytes']==0:need(q['operation']=='Already neutral actual source, exact byte-identical local derivative'and q['absolute_raw_offset']is None and q['sdna_structure']is None and q['sdna_field']is None and q['source_raw_sha256']==q['derivative_raw_sha256']and o==c,'actual already-neutral exact original source mismatch')
 else:need(q['operation']=='Only exact known factory UI FileSelectParams.dir neutralized'and q['cleared_value_bytes']==len(factory_value())and q['sdna_structure']=='FileSelectParams'and q['sdna_field']=='char dir[1090]'and q['field_offset']==96 and q['field_size']==1090 and 12<q['absolute_raw_offset']<q['source_raw_bytes'],'actual known UI local neutral boundary differs')
 return q,r,z
# Exact previously reviewed independent raw SDNA neutral compare algorithm:
# adapt only explicit new ORIGINAL/CLEAN paths and factory UI value.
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
