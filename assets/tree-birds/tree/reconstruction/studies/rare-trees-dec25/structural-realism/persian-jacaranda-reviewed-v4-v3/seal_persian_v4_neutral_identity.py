"""Persian Silk V4 exact offline neutral-native identity proof.

Only the already pinned pure SDNA helper definitions are evaluated.
Inspect mode reads only. Materialize mode creates a fresh byte-for-byte
independent copy of the source and exact author receipt; never changes the
original or any decoded data. No Blender execution or network access.
"""
from pathlib import Path
import ast,hashlib,json,math,os,re,shutil,struct,sys
import zstandard as z
W=Path(__file__).resolve().parent;B=W.parent.parent
P=B/'persian-silk-tree'
src=P/'v4-structural-native-author-attempt1/persian-silk-tree-native-v4-living-junctions.blend'
author=src.with_suffix('.author.json')
dest=P/'v4-structural-clean-native-source'
helper=B/'neutral_factory_ui.py'
MASTER='bc5db4765cee193f3cbcd136cdce977d9c70efa31a1890c18152826da1339a28'
AUTHOR='0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe'
RAW='76ff0b6cdc176295c9df36de3173eab9d092c574ae5c7ca01aa6191eff855f6e'
DNA='26245ba53e256375178f5cd806cdcfdbed9a3b1d40e3a5f7f525afefd6eeceaa'
FIELD='69863f92c97b81c25611418b62f7acf019f2624aa06189ffa6f12b54591f7850'
assert len(sys.argv)==2 and sys.argv[1]in ('--inspect-only','--materialize')
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink(),p.name
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(src)==MASTER and src.stat().st_size==40871315
assert sha(author)==AUTHOR and author.stat().st_size==921974
assert sha(helper)=='61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d'
PAT=re.compile(rb'(?:/(?:workspace|home|tmp|root|Users|mnt|media|private|var|opt|etc)/|[A-Za-z]:[\\/]Users[\\/])')
author_bytes=author.read_bytes();assert not PAT.search(author_bytes)
a=json.loads(author_bytes);assert a['sha256']==MASTER and a['nbytes']==40871315 and a['master']==src.name
assert a['species']=='Albizia julibrissin Durazz.'
rev=a['structural_living_junction_revision']
assert rev['exact_prior_native_master_sha256']=='846b6d42d5de0778e64668da617f6cc09e4498b41cd52569b291b74d638e3dd3'
assert rev['exact_prior_native_author_sha256']=='cdfaf6f0f9ad16931fbb8b7934738618f596e28d642c6d51a2ea48b3c2204583'
assert rev['exact_offline_full_stored_key_precompute_receipt_sha256']=='820a36b788efb42574314b1ffb2bdcd46238b3643cdbbfa0e1be98dd165842b4'
assert rev['exact_offline_corrected_array_archive_sha256']=='2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a'
assert rev['existing_wood_axes_retained']==576 and rev['existing_absolute_key_blocks_structurally_corrected']==22731
assert rev['existing_leaf_flower_and_fruit_actors_reseated']==4607
# The pinned helper also contains a historic top-level author loop; do not
# import or execute it. Only these seven pure read-only definitions are used.
names={'sha','blocks','dnabytes','sdna','seek_unpack','textpath','audit_paths'}
sel=[n for n in ast.parse(helper.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names]
assert {n.name for n in sel}==names and len(sel)==7
env=dict(hashlib=hashlib,struct=struct,re=re,math=math,z=z,PAT=PAT)
exec(compile(ast.Module(body=sel,type_ignores=[]),'pure-pinned-sdna-helper','exec'),env)
raw,ch=env['seek_unpack'](src.read_bytes());bs=env['blocks'](raw)
dna=env['dnabytes'](raw,bs);types=env['sdna'](dna);rawhash=env['sha'](raw)
assert len(raw)==229966269 and len(ch)==123 and len(bs)==276146
assert rawhash==RAW and env['sha'](dna)==DNA
scene=next(t for t in types if t['type']=='Scene');ren=next(t for t in types if t['type']=='RenderData')
assert scene['sum']==scene['sdna_size'] and ren['sum']==ren['sdna_size']
pic_relative=scene['fields']['r']['offset']+ren['fields']['pic[1024]']['offset'];assert pic_relative==1028
paths=env['audit_paths'](raw,bs,types);assert paths==[dict(path='/tmp/',type='Scene',block_relative=pic_relative)]
browser=next(v for v in types if v['type']=='FileSelectParams');assert browser['sdna_size']==browser['sum']==2088
assert browser['fields']['dir[1090]']==dict(offset=96,bytes=1090,ctype='char')
x=[v for v in bs if v['index']==browser['index']];assert len(x)==1 and x[0]['count']==1 and x[0]['length']==2088
off=x[0]['off']+96;assert off==171624
field=bytes(raw[off:off+1090]);assert field==b'//'+bytes(1088) and env['sha'](field)==FIELD
# An exact copy is the clean derivative; no recompression, field patch or
# author receipt rewrite. Native author already contains neutral browser data.
q=dict(derivation='Identity handoff: native author already preserved neutral browser data. No raw patch or recompression necessary.',
 original_exact_authored_master_sha256=MASTER,clean_master_sha256=MASTER,
 clean_master_bytes=40871315,author_receipt_sha256=AUTHOR,author_receipt_bytes=921974,
 decoded_raw_sha256=RAW,decoded_raw_bytes=229966269,exact_SDna_sha256=DNA,native_BHead_records=276146,all_compression_frames_byte_identical=123,
 pinned_SDna_field='FileSelectParams.dir[1090]',browser_field_sha256=FIELD,neutral_browser_value='//',browser_field_uncompressed_offset=171624,
 actual_private_browser_path_count=0,actual_private_author_receipt_path_pattern_count=0,neutral_generic_render_output_default_retained='/tmp/',
 matching_source_and_clean_bytes=True,matching_source_and_clean_author_receipts=True,unchanged_original=True,
 source_authored_but_not_stock_reopened_or_visually_reviewed=True,
 clean_materialization='Fresh independent exact byte copies, no hard links; no source rewrite or art change.')
body=(json.dumps(q,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
assert len(body)==1500 and hashlib.sha256(body).hexdigest()=='42974c94ad8272a34ee4781075536c3d73300e3d3f2dfed4ebb2ca7fd4565f2b'
print('PERSIAN V4 EXPECTED NEUTRAL EXACT IDENTITY PROOF',len(body),hashlib.sha256(body).hexdigest(),flush=True)
if sys.argv[1]=='--materialize':
 assert P.is_dir()and not P.is_symlink()
 assert not dest.exists()and not dest.is_symlink()
 assert shutil.disk_usage(P).free>=536870912
 dest.mkdir(mode=0o700)
 for original,expected in ((src,MASTER),(author,AUTHOR)):
  target=dest/original.name
  with original.open('rb')as source,target.open('xb')as output:
   shutil.copyfileobj(source,output,length=1024**2);output.flush();os.fsync(output.fileno())
  assert not target.is_symlink()and sha(target)==sha(original)==expected
  assert target.stat().st_size==original.stat().st_size and not os.path.samestat(target.stat(),original.stat())
 proof=dest/'neutral-factory-ui-identity-proof.json'
 with proof.open('xb')as f:f.write(body);f.flush();os.fsync(f.fileno())
 assert sha(proof)==hashlib.sha256(body).hexdigest()
 print('EXACT CLEAN NATIVE MASTER',src.name,MASTER,src.stat().st_size,flush=True)
 print('EXACT CLEAN AUTHOR',author.name,AUTHOR,author.stat().st_size,flush=True)
assert sha(src)==MASTER and sha(author)==AUTHOR
print(body.decode('utf-8'),end='')
