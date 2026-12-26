"""Future root-only exact actual successful V249 guarded author and local
UI-neutral derivative custody. No predicted source hash, source edit,
native run, transfer, or remote readback claim. Original V248 full source
and stock still required; exact same bounded source author proof.
"""
import sys,ast,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;PREP=ROOT/'floral-v249-camellia-additive-native-source';PREV=ROOT/'floral-v248-local-preserve-reopen-prep';sys.path.insert(0,str(PREV));sys.path.insert(0,str(PREP))
from v249_actual_prior_camellia import current_accepted,SPECIES,NEW_NAME,NEW_STEM,CLEAN,STOCK,SG,sha,need,exact_json
AUTHOR_GUARD=PREP/'guard_v249_camellia_three_distal_author_only.py';AUTHOR_GUARD_SHA='f60b3eeb1cac7983a8c5077f6bfdb7f726ac8fab954559d964520961fbb62714'
NATIVE_SHA='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4';MAX_RAW=256*1024**2;FILE=96*1024**2;AS=6*1024**3;RSS=2800*1024;FLOOR=4608*1024
PATHLIKE=(b'/workspace/',b'/home/',b'/tmp/',b'/root/',b'/mnt/',b'/var/',b'file://')
EXPECTED_NAMES=sorted('V249 '+q+' %05d'%i for i in (20000,20001,20002)for q in ('distal actual node','attached true distal leaf','fallen true distal leaf'))
def rows():
 need(sha(AUTHOR_GUARD)==AUTHOR_GUARD_SHA,'exact reviewed V249 author source guard changed');a=ast.parse(AUTHOR_GUARD.read_text());p=[ast.literal_eval(x.value)for x in a.body if isinstance(x,ast.Assign)and any(isinstance(q,ast.Name)and q.id=='SOURCE_PINS'for q in x.targets)];need(len(p)==1,'actual original author source closure absent')
 for n,h in p[0].items():
  q=(PREP/n).resolve();need(q.is_relative_to(ROOT)and q.is_file()and sha(q)==h,'exact original new derivative author closure changed')
 return p[0]
def actual_author(original_sha,author_sha,guard_sha):
 pins=rows();src,sp,gp,rr,gg=current_accepted(verify_decoded=True);d=ROOT/SPECIES/(NEW_STEM+'-author');o=d/NEW_NAME;ar=d/'native-source-receipt.json';gr=d/'guard-receipt.json'
 need(o.is_file()and not o.is_symlink()and set(q.name for q in d.iterdir())=={o.name,ar.name,gr.name}and sha(o)==original_sha and 1000000<o.stat().st_size<FILE,'actual distinct native guarded V249 source absent or unexpected roster')
 r=exact_json(ar,author_sha);g=exact_json(gr,guard_sha)
 need(r['species']==g['species']==SPECIES and r['file']==o.name and r['size_bytes']==o.stat().st_size and r['sha256']==original_sha and g['mode']=='author'and g['native_binary_sha256']==NATIVE_SHA and g['author_only_not_independent_stock_or_optical']and g['source_pins']==pins and r['local_only']is g['local_only']is True and r['remote_readback_verified']is g['remote_readback_verified']is False,'actual successful V249 distinct author source provenance differs')
 need(g['output_files']=={o.name:dict(bytes=o.stat().st_size,sha256=original_sha),ar.name:dict(bytes=ar.stat().st_size,sha256=author_sha)},'exact native author guard output file bytes differ')
 v=g['guard_proof'];w=v['guard'];need(v['rc']==0 and 0<v['seconds']<240 and v['peak_rss_kib']<RSS and v['min_host_kib']>=FLOOR and len(set(w['cpus']))==2 and w['as_bytes']==AS and w['file_bytes']==FILE and w['blocked_syscalls']==21 and w['socket_eperm_proofs']==3,'actual author exact approved native resource proof differs')
 need(r['actual_prior_full_native_master_sha256']==g['prior_full_accepted_native_source_sha256']==CLEAN and r['actual_prior_native_stock_sha256']==g['prior_full_native_stock_sha256']==STOCK and r['actual_prior_native_stock_guard_sha256']==g['prior_full_native_stock_guard_sha256']==SG and r['actual_existing_original_source_bytes_unchanged'] and r['actual_original_whole_native_inventory_unchanged'] and g['actual_original_native_whole_scene_inventory_unchanged'] and r['actual_original_native_inventory']==r['actual_original_native_inventory_after_excluding_nine_new_actors'],'actual unchanged whole native accepted V248 source custody/inventory differs')
 need(r['actual_new_distal_actor_names']==EXPECTED_NAMES and r['actual_new_distal_individual_leaf_count']==g['actual_new_true_branch_leaf_count']==3 and r['actual_new_distal_support_sample_count']==g['actual_new_distal_support_sample_count']==546 and len(r['actual_new_distal_finite_donor_vertex_counts'])==3 and all(n>100 for n in r['actual_new_distal_finite_donor_vertex_counts']) and r['actual_new_distal_source_node_sha256']=='1a9ad190f47bca46af7e5caafdc1202ff696c64c625802e3d9a5ac944a134c82'and r['actual_new_distal_source_physical_candidate_sha256']=='714ec2301ffd85c96156db216298907bf1530e5eda196130ccc3c66db6355694','actual new physically proven source three distal node author evidence differs')
 return o,r,g

def factory_value(slug):
 need(slug==SPECIES,'only exact Cam distinct author UI state')
 return str(ROOT/SPECIES/(NEW_STEM+'-author-state')/'home').encode()

def actual_neutral(original_sha,author_sha,guard_sha,clean,clean_sha,meta_sha):
 orig,r,g=actual_author(original_sha,author_sha,guard_sha);expected=ROOT/SPECIES/(NEW_STEM+'-clean')/NEW_NAME;clean=Path(clean).absolute()
 need(clean==expected and clean.is_file()and not clean.is_symlink()and sha(clean)==clean_sha and 1000000<clean.stat().st_size<FILE,'exact distinct local V249 neutral source differs');recp=clean.parent/'metadata-neutralization-receipt.json';m=exact_json(recp,meta_sha)
 need(set(q.name for q in clean.parent.iterdir())=={clean.name,recp.name}and m['species']==SPECIES and m['original_author_receipt_sha256']==author_sha and m['original_author_guard_receipt_sha256']==guard_sha and m['native_source_guard_sha256']==AUTHOR_GUARD_SHA and m['source_sha256']==original_sha and m['derivative_sha256']==clean_sha and m['source_file']==m['derivative_file']==clean.name and m['source_bytes']==orig.stat().st_size and m['derivative_bytes']==clean.stat().st_size and m['source_raw_bytes']==m['derivative_raw_bytes']<=MAX_RAW and m['raw_equal_outside_exact_value']and m['private_path_scan_clear']and m['original_retained']and m['native_reopen_pending']and m['local_only']is True and m['remote_readback_verified']is False,'exact unchanged native local metadata derivative receipt missing')
 need(m['actual_prior_verified_master_sha256']==CLEAN and m['actual_prior_stock_sha256']==STOCK and m['actual_prior_stock_guard_sha256']==SG and m['actual_new_distal_ledger_sha256']==r['actual_new_distal_exact_node_ledger_sha256'] and m['actual_new_distal_physical_candidate_sha256']==r['actual_new_distal_source_physical_candidate_sha256'],'exact original and three new true distal source lineage differs')
 if m['cleared_value_bytes']==0:
  need(m['operation']=='Already neutral actual source, exact byte-identical local derivative'and m['absolute_raw_offset'] is None and m['sdna_structure']is None and m['sdna_field']is None and m['source_raw_sha256']==m['derivative_raw_sha256'] and original_sha==clean_sha,'already neutral exact source bytes differ')
 else:
  need(m['operation']=='Only exact known factory UI FileSelectParams.dir neutralized'and m['cleared_value_bytes']==len(factory_value(SPECIES))and m['sdna_structure']=='FileSelectParams'and m['sdna_field']=='char dir[1090]' and m['field_offset']==96 and m['field_size']==1090 and 12<m['absolute_raw_offset']<m['source_raw_bytes'],'actual distinct native allowed UI-only field differs')
 return orig,m

def independent_stream_compare(slug,original,neutral,m):
 import zstandard as z
 n=m['cleared_value_bytes'];start=m['absolute_raw_offset']if n else 0;expected=factory_value(slug)if n else b'';end=start+n;need(n==len(expected),'exact metadata boundary')
 def grab(f,num):
  buf=bytearray()
  while len(buf)<num:
   b=f.read(num-len(buf))
   if not b:break
   buf.extend(b)
  return bytes(buf)
 a1=hashlib.sha256();a2=hashlib.sha256();off=0;seen=0;value=bytearray();tail=b''
 with original.open('rb')as aa,neutral.open('rb')as bb,z.ZstdDecompressor().stream_reader(aa)as x,z.ZstdDecompressor().stream_reader(bb)as y:
  while True:
   v=grab(x,1024**2);w=grab(y,1024**2);need(len(v)==len(w),'changed raw native byte length')
   if not v:break
   if off==0:need(v[:12]==w[:12]==b'BLENDER-v403','exact native raw format')
   need(not any(k in tail+w for k in PATHLIKE),'unexpected private path on actual new local neutral source');tail=w[-16:]
   a1.update(v);a2.update(w);lo=max(0,start-off);hi=min(len(v),end-off)
   if lo<hi:
    value.extend(v[lo:hi]);need(v[:lo]==w[:lo]and v[hi:]==w[hi:]and not any(w[lo:hi]),'native raw data changed outside exact UI metadata');seen+=hi-lo
   else:need(v==w,'actual native raw geometry/data bytes changed')
   off+=len(v);need(off<=MAX_RAW,'actual raw stream cap crossed')
 need(off==m['source_raw_bytes']==m['derivative_raw_bytes']and seen==n and bytes(value)==expected and a1.hexdigest()==m['source_raw_sha256']and a2.hexdigest()==m['derivative_raw_sha256'],'independent decoded byte equality outside exact known UI failed')
 return dict(local_independent_raw_byte_equality_outside_exact_ui_value=True,raw_bytes=off,cleared_value_bytes=seen,original_raw_sha256=a1.hexdigest(),neutral_raw_sha256=a2.hexdigest(),remote_readback_verified=False)
