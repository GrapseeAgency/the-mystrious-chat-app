"""Future exact actual successful Cam V2521 material author and metadata
neutral local derivative custody. Cumulative ACTUAL previous V249 native
body/ground/three distal leaf stock required. No predicted native hashes,
no geometry rewrite, native launch, external binary transfer or app claim.
"""
import sys,ast,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;P=ROOT/'floral-v2521-camellia-future-native-periderm-derivative';OLD=ROOT/'floral-v249-camellia-local-preserve-reopen-prep';sys.path.insert(0,str(OLD));sys.path.insert(0,str(P))
from v2521_exact_prior_camellia_v249 import SPECIES,V2521_STEM,V2521_NAME,NATIVE_SHA,AS,FILE,RSS,FLOOR,actual_prior,sha,need,exact_json
MAX_RAW=256*1024**2;PATHLIKE=(b'/workspace/',b'/home/',b'/tmp/',b'/root/',b'/mnt/',b'/var/',b'file://')
AUTHOR_GUARD=P/'guard_v2521_camellia_future_native_periderm_author_only.py';AUTHOR_GUARD_SHA='3b8cdad0a9da9a9331abe24ebb10bfc2de21d76126d1087dc26f1b6861080cef'
PRIOR_NAMES=('prior-original-sha256','prior-author-sha256','prior-author-guard-sha256','prior-clean-sha256','prior-metadata-sha256','prior-stock-sha256','prior-stock-guard-sha256')
def prior_values(a):return tuple(getattr(a,n.replace('-','_'))for n in PRIOR_NAMES)
def rows():
 need(sha(AUTHOR_GUARD)==AUTHOR_GUARD_SHA,'actual exact reviewed V2521 source author guard changed');a=ast.parse(AUTHOR_GUARD.read_text());p=[ast.literal_eval(x.value)for x in a.body if isinstance(x,ast.Assign)and any(isinstance(q,ast.Name)and q.id=='PINS'for q in x.targets)];need(len(p)==1,'actual distinct previous source author closure missing')
 for n,h in p[0].items():
  q=(P/n).resolve();need(q.is_relative_to(ROOT)and q.is_file()and sha(q)==h,'actual complete new source author closure changed')
 return p[0]
def actual_author(original_sha,author_sha,guard_sha,previous):
 pins=rows();src,rp,gp,prior,prg=actual_prior(*previous,verify_decoded=True);d=ROOT/SPECIES/(V2521_STEM+'-author');o=d/V2521_NAME;ar=d/'native-source-receipt.json';gr=d/'guard-receipt.json'
 need(o.is_file()and not o.is_symlink()and set(q.name for q in d.iterdir())=={o.name,ar.name,gr.name}and sha(o)==original_sha and 1000000<o.stat().st_size<FILE,'actual successful distinct new material native author source/receipt roster missing');r=exact_json(ar,author_sha);g=exact_json(gr,guard_sha)
 need(r['species']==g['species']==SPECIES and r['file']==o.name and r['size_bytes']==o.stat().st_size and r['sha256']==original_sha and g['mode']=='author'and g['native_binary_sha256']==NATIVE_SHA and g['author_only_not_independent_stock_or_optical']and g['source_pins']==pins and r['local_only']is g['local_only']is True and r['remote_readback_verified']is g['remote_readback_verified']is False,'actual distinct guarded V2521 local material author source identity differs')
 need(g['output_files']=={o.name:dict(bytes=o.stat().st_size,sha256=original_sha),ar.name:dict(bytes=ar.stat().st_size,sha256=author_sha)},'actual native source bytes and author guard output differ')
 x=g['guard_proof'];w=x['guard'];need(x['rc']==0 and 0<x['seconds']<240 and x['peak_rss_kib']<RSS and x['min_host_kib']>=FLOOR and len(set(w['cpus']))==2 and w['as_bytes']==AS and w['file_bytes']==FILE and w['blocked_syscalls']==21 and w['socket_eperm_proofs']==3,'actual native exact original author source resource/network proof differs')
 need(r['actual_prior_native_clean_master_sha256']==g['prior_full_accepted_native_source_sha256']==previous[3] and r['actual_prior_native_full_stock_sha256']==g['prior_full_native_stock_sha256']==previous[5] and r['actual_prior_native_stock_guard_sha256']==g['prior_full_native_stock_guard_sha256']==previous[6] and r['actual_native_original_source_bytes_preserved']and r['actual_native_original_whole_scene_inventory_unchanged']and g['actual_native_original_whole_scene_inventory_unchanged']and r['actual_native_all_56_old_body_keys_equal_current_accepted_prior']and g['actual_original_body_all_56_shape_keys_unchanged']and g['actual_original_rooted_ground_all_6_shape_keys_unchanged']and len(r['actual_native_original_ground_six_shape_key_hashes'])==6 and r['actual_native_full_body_key_hashes']==prior['v24731_actual_native_independent_body_and_owner_motion']['actual_independent_native_all_body_float32_keys_verified']['actual_native_full_float32_body_key_hashes'],'actual old cumulative accepted original native body/ground/scene/source preservation missing')
 c=r['actual_new_native_periderm_shader_contract'];old=r['actual_old_material_native_full_snapshot'];need(c['species']==SPECIES and hashlib.sha256(json.dumps(c,sort_keys=True,separators=(',',':')).encode()).hexdigest()==r['actual_new_native_periderm_source_contract_sha256']and c['actual_prior_exact_native_material_snapshot']==old and len(c['new_true_native_shader_nodes'])==g['actual_new_native_shader_nodes']==22 and g['actual_prior_native_material_full_snapshot_unchanged']and old['source_original_native_output_socket_defaults_also_fingerprinted']and old['source_original_native_editor_layout_also_fingerprinted']and old['original_native_material_animation_channel_count']>=2 and old['original_native_animation_key_count']>=8 and c['old_original_material_nodes_and_nonterminal_links_unchanged']and c['old_scene_geometry_and_original_chronology_not_modified'],'actual native exact retained old bark layer/defaults/animation and new species physical shader material contract differs')
 return o,r,g

def factory_value(slug):
 need(slug==SPECIES,'only exact Cam V2521 source state');return str(ROOT/SPECIES/(V2521_STEM+'-author-state')/'home').encode()

def actual_neutral(original_sha,author_sha,guard_sha,previous,clean,clean_sha,meta_sha):
 orig,r,g=actual_author(original_sha,author_sha,guard_sha,previous);expected=ROOT/SPECIES/(V2521_STEM+'-clean')/V2521_NAME;clean=Path(clean).absolute();need(clean==expected and clean.is_file()and not clean.is_symlink()and sha(clean)==clean_sha and 1000000<clean.stat().st_size<FILE,'exact separate current local neutral material source differs');recp=clean.parent/'metadata-neutralization-receipt.json';m=exact_json(recp,meta_sha)
 need(set(q.name for q in clean.parent.iterdir())=={clean.name,recp.name}and m['species']==SPECIES and m['original_author_receipt_sha256']==author_sha and m['original_author_guard_receipt_sha256']==guard_sha and m['native_source_guard_sha256']==AUTHOR_GUARD_SHA and m['source_sha256']==original_sha and m['derivative_sha256']==clean_sha and m['source_file']==m['derivative_file']==clean.name and m['source_bytes']==orig.stat().st_size and m['derivative_bytes']==clean.stat().st_size and m['source_raw_bytes']==m['derivative_raw_bytes']<=MAX_RAW and m['raw_equal_outside_exact_value']and m['private_path_scan_clear']and m['original_retained']and m['native_reopen_pending']and m['local_only']is True and m['remote_readback_verified']is False,'actual exact local UI-only native derivative source and receipt missing')
 need(m['actual_prior_verified_master_sha256']==previous[3] and m['actual_prior_stock_sha256']==previous[5] and m['actual_prior_stock_guard_sha256']==previous[6] and m['actual_new_native_periderm_source_contract_sha256']==r['actual_new_native_periderm_source_contract_sha256'],'actual exact cumulative previous stock/new material source lineage changed')
 if m['cleared_value_bytes']==0:
  need(m['operation']=='Already neutral actual source, exact byte-identical local derivative'and m['absolute_raw_offset'] is None and m['sdna_structure']is None and m['sdna_field']is None and m['source_raw_sha256']==m['derivative_raw_sha256'] and original_sha==clean_sha,'exact already neutral local material source bytes differ')
 else:
  need(m['operation']=='Only exact known factory UI FileSelectParams.dir neutralized'and m['cleared_value_bytes']==len(factory_value(SPECIES)) and m['sdna_structure']=='FileSelectParams'and m['sdna_field']=='char dir[1090]' and m['field_offset']==96 and m['field_size']==1090 and 12<m['absolute_raw_offset']<m['source_raw_bytes'],'actual exact allowed single UI source field differs')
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
