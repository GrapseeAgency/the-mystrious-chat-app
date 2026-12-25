"""Persian Silk V4.2 exact offline neutral-native identity proof.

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
src=P/'v42-supported-emergence-author-attempt1/persian-silk-tree-native-v42-supported-emergence.blend'
author=src.with_suffix('.author.json')
dest=P/'v42-supported-emergence-clean-native-source'
helper=B/'neutral_factory_ui.py'
MASTER='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'
AUTHOR='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8'
RAW='2a8ec787d6287438a9ec5e8e1a345032398a0cc9f6383b2bf5d8c720818c1fd4'
DNA='26245ba53e256375178f5cd806cdcfdbed9a3b1d40e3a5f7f525afefd6eeceaa'
FIELD='69863f92c97b81c25611418b62f7acf019f2624aa06189ffa6f12b54591f7850'
assert len(sys.argv)==2 and sys.argv[1]in ('--inspect-only','--materialize')
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink(),p.name
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(src)==MASTER and src.stat().st_size==41718076
assert sha(author)==AUTHOR and author.stat().st_size==950650
assert sha(helper)=='61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d'
PAT=re.compile(rb'(?:/(?:workspace|home|tmp|root|Users|mnt|media|private|var|opt|etc)/|[A-Za-z]:[\\/]Users[\\/])')
author_bytes=author.read_bytes();assert not PAT.search(author_bytes)
a=json.loads(author_bytes);assert a['sha256']==MASTER and a['nbytes']==41718076 and a['master']==src.name
assert a['species']=='Albizia julibrissin Durazz.'
rev=a['supported_juvenile_emergence_revision']
assert rev['revision']=='V4.2 Supported juvenile emergence and dependency-graph-correct native audit'
assert rev['exact_prior_v4_master_sha256']=='bc5db4765cee193f3cbcd136cdce977d9c70efa31a1890c18152826da1339a28'
assert rev['exact_prior_v4_author_sha256']=='0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe'
assert rev['exact_pure_precompute_receipt_sha256']=='e6a4b0db2021fee9e9291816ffcadd5b3eeeb01eabaa6ef6eb9f77511e3648a2'
assert rev['exact_transform_archive_sha256']=='8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486'
assert rev['all_existing_native_absolute_wood_key_payloads_byte_identical_count']==22731
assert rev['actual_organ_native_parent_bindings']==4607 and rev['actual_adult_matrix_rows_matched']==15549
assert rev['actual_adult_float32_exact_matrix_rows']==15549 and rev['maximum_actual_adult_world_matrix_difference']==0.
assert rev['maximum_actual_adult_visible_depsgraph_matrix_difference']==0. and rev['maximum_actual_adult_forced_hidden_depsgraph_matrix_difference']==0.
# The pinned helper also contains a historic top-level author loop; do not
# import or execute it. Only these seven pure read-only definitions are used.
names={'sha','blocks','dnabytes','sdna','seek_unpack','textpath','audit_paths'}
sel=[n for n in ast.parse(helper.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names]
assert {n.name for n in sel}==names and len(sel)==7
env=dict(hashlib=hashlib,struct=struct,re=re,math=math,z=z,PAT=PAT)
exec(compile(ast.Module(body=sel,type_ignores=[]),'pure-pinned-sdna-helper','exec'),env)
raw,ch=env['seek_unpack'](src.read_bytes());bs=env['blocks'](raw)
dna=env['dnabytes'](raw,bs);types=env['sdna'](dna);rawhash=env['sha'](raw)
assert len(raw)==252759021 and len(ch)==134 and len(bs)==286591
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
 clean_master_bytes=41718076,author_receipt_sha256=AUTHOR,author_receipt_bytes=950650,
 decoded_raw_sha256=RAW,decoded_raw_bytes=252759021,exact_SDna_sha256=DNA,native_BHead_records=286591,all_compression_frames_byte_identical=134,
 pinned_SDna_field='FileSelectParams.dir[1090]',browser_field_sha256=FIELD,neutral_browser_value='//',browser_field_uncompressed_offset=171624,
 actual_private_browser_path_count=0,actual_private_author_receipt_path_pattern_count=0,neutral_generic_render_output_default_retained='/tmp/',
 matching_source_and_clean_bytes=True,matching_source_and_clean_author_receipts=True,unchanged_original=True,
 source_authored_but_not_stock_reopened_or_visually_reviewed=True,
 clean_materialization='Fresh independent exact byte copies, no hard links; no source rewrite or art change.')
body=(json.dumps(q,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
assert len(body)==1500 and hashlib.sha256(body).hexdigest()=='41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4'

print('PERSIAN V4.2 EXPECTED NEUTRAL EXACT IDENTITY PROOF',len(body),hashlib.sha256(body).hexdigest(),flush=True)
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
