"""Future exact actual V248 local author and neutral independent custody.
Pins accepted actual prior complete source; only same original guard and
actual source bytes. No native launch, external transfer or predicted hash.
"""
import ast,json,re,hashlib,sys
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;PREP=ROOT/'floral-v248-additive-native-derivative-prep';GROUND=ROOT/'floral-v248-actual-shade-understory-source';sys.path.insert(0,str(PREP))
from v248_prior_exact_binding import actual_prior,NEW,NEW_NAME,NATIVE_SHA,sha,need,exact_json
AUTHOR_GUARD=PREP/'guard_v248_additive_author_only.py'
AUTHOR_GUARD_SHA='de7c9db6267621f762d8c94f747d69542d1b6bfcaee97c12557b2c22c04099dc'
MAX_RAW=256*1024**2;FILE=96*1024**2;AS=6*1024**3;RSS=2800*1024;FLOOR=4608*1024
PATHLIKE=(b'/workspace/',b'/home/',b'/tmp/',b'/root/',b'/mnt/',b'/var/',b'file://')
def rows():
 need(sha(AUTHOR_GUARD)==AUTHOR_GUARD_SHA,'exact reviewed V248 author guard changed')
 t=ast.parse(AUTHOR_GUARD.read_text());pins=[ast.literal_eval(a.value)for a in t.body if isinstance(a,ast.Assign)and any(isinstance(x,ast.Name)and x.id=='SOURCE_PINS'for x in a.targets)]
 need(len(pins)==1,'exact V248 author source table absent')
 for n,h in pins[0].items():
  p=(PREP/n).resolve();need(p.is_relative_to(ROOT)and p.is_file()and sha(p)==h,'actual exact authored source dependency changed')
 ground=GROUND/'v248-groundcover-readable-source-closure.json'
 for r in json.loads(ground.read_text())['source_files']:
  p=GROUND/r['path'];need(p.is_file()and sha(p)==r['sha256']and p.stat().st_size==r['bytes'],'actual exact readable ground source phase changed')
 return pins[0]
def actual_author(slug,original_sha,author_sha,guard_sha,prior_master,prior_stock,prior_guard):
 pins=rows();previous,rp,gp,rr,gg=actual_prior(slug,prior_master,prior_stock,prior_guard)
 d=ROOT/slug/(NEW+'-author');p=d/NEW_NAME[slug];ar=d/'native-source-receipt.json';gr=d/'guard-receipt.json'
 need(p.is_file()and not p.is_symlink()and sha(p)==original_sha and 1000000<p.stat().st_size<FILE,'actual fresh distinct V248 guarded author source absent')
 need(set(q.name for q in d.iterdir())=={p.name,ar.name,gr.name},'actual distinct source author directory contents differ')
 r=exact_json(ar,author_sha);g=exact_json(gr,guard_sha)
 need(r['file']==p.name and r['sha256']==original_sha and r['size_bytes']==p.stat().st_size and r['species']==g['species']==slug and r['local_only']is True and g['local_only']is True and r['remote_readback_verified']is False and g['remote_readback_verified']is False and g['mode']=='author'and g['author_only_not_independent_stock_or_optical']and g['native_binary_sha256']==NATIVE_SHA and g['source_pins']==pins,'actual V248 original guarded local source receipt identity differs')
 need(g['output_files']=={p.name:dict(bytes=p.stat().st_size,sha256=original_sha),ar.name:dict(bytes=ar.stat().st_size,sha256=author_sha)},'actual V248 author guard exact output bytes differ')
 v=g['guard_proof'];w=v['guard'];need(v['rc']==0 and 0<v['seconds']<240 and v['peak_rss_kib']<RSS and v['min_host_kib']>=FLOOR and len(set(w['cpus']))==2 and w['as_bytes']==AS and w['file_bytes']==FILE and w['blocked_syscalls']==21 and w['socket_eperm_proofs']==3 and g['unchanged_native_supervisor_sha256']=='65262eb19bcff8ff65d1217921bf1260f4ce62b8c40bc174e9771c4982009023','actual derivative author guard does not meet exact original limits')
 need(r['actual_v248_prior_verified_clean_source_sha256']==g['original_stock_verified_local_source_sha256']==prior_master and r['actual_v248_prior_stock_receipt_sha256']==g['original_stock_receipt_sha256']==prior_stock and r['actual_v248_prior_stock_guard_receipt_sha256']==g['original_stock_guard_sha256']==prior_guard and r['actual_existing_original_source_bytes_unchanged']and r['actual_exact_original_native_inventory_unchanged']and r['actual_original_native_scene_inventory']==r['actual_original_native_inventory_after_excluding_new_object'],'actual preserved original accepted body/source inventory mismatch')
 n=r['actual_v248_new_rooted_grass_source'];label='rhododendron'if slug.startswith('rho')else'camellia';cp=GROUND/(label+'-v248-exact-same-bundled-understory-contract.json');c=json.loads(cp.read_text())
 need(n['actual_native_new_true_blades']==c['source_actual_seeded_new_blade_count']==g['actual_v248_new_real_blade_count']and n['actual_source_contract_sha256']==sha(cp)and n['actual_native_source_shape_float32_byte_hashes']==c['source_native_full_float32_stage_key_hashes']and len(n['actual_native_source_shape_float32_byte_hashes'])==6 and n['actual_native_colony_count']==c['source_actual_irregular_colony_count']and n['actual_native_rooted_tuft_count']==c['source_actual_real_tuft_count']and n['original_old_ground_objects_not_modified'],'all exact new local native source/real plant stage identity differs')
 return p,r,g
def factory_value(slug):
 return str(ROOT/slug/(NEW+'-author-state')/'home').encode()
def actual_neutral(slug,original_sha,author_sha,guard_sha,prior_master,prior_stock,prior_guard,clean,clean_sha,meta_sha):
 orig,r,g=actual_author(slug,original_sha,author_sha,guard_sha,prior_master,prior_stock,prior_guard)
 expected=ROOT/slug/(NEW+'-clean')/NEW_NAME[slug];clean=Path(clean).absolute()
 need(clean==expected and clean.is_file()and not clean.is_symlink()and sha(clean)==clean_sha and 1000000<clean.stat().st_size<FILE,'exact distinct local neutral derivative differs')
 recp=clean.parent/'metadata-neutralization-receipt.json';m=exact_json(recp,meta_sha)
 need(set(q.name for q in clean.parent.iterdir())=={clean.name,recp.name}and m['species']==slug and m['original_author_receipt_sha256']==author_sha and m['original_author_guard_receipt_sha256']==guard_sha and m['native_source_guard_sha256']==AUTHOR_GUARD_SHA and m['source_sha256']==original_sha and m['derivative_sha256']==clean_sha and m['source_file']==m['derivative_file']==clean.name and m['source_bytes']==orig.stat().st_size and m['derivative_bytes']==clean.stat().st_size and m['source_raw_bytes']==m['derivative_raw_bytes']<=MAX_RAW and m['raw_equal_outside_exact_value']and m['private_path_scan_clear']and m['original_retained']and m['native_reopen_pending']and m['local_only']is True and m['remote_readback_verified']is False,'actual exact local metadata derivative/source custody differs')
 need(m['actual_prior_verified_master_sha256']==prior_master and m['actual_prior_stock_sha256']==prior_stock and m['actual_prior_stock_guard_sha256']==prior_guard and m['actual_new_rooted_grass_shape_key_hashes']==r['actual_v248_new_rooted_grass_source']['actual_native_source_shape_float32_byte_hashes'],'actual neutral receipt lost original full source/shape proof')
 if m['cleared_value_bytes']==0:
  need(m['operation']=='Already neutral actual source, exact byte-identical local derivative'and m['absolute_raw_offset']is None and m['sdna_structure']is None and m['sdna_field']is None and m['source_raw_sha256']==m['derivative_raw_sha256']and original_sha==clean_sha,'actual already-neutral source not byte identical')
 else:
  need(m['operation']=='Only exact known factory UI FileSelectParams.dir neutralized'and m['cleared_value_bytes']==len(factory_value(slug)) and m['sdna_structure']=='FileSelectParams'and m['sdna_field']=='char dir[1090]'and m['field_offset']==96 and m['field_size']==1090 and 12<m['absolute_raw_offset']<m['source_raw_bytes'],'actual exact only private UI metadata neutralization wrong')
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
