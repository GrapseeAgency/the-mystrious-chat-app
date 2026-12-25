"""Metadata-safe exact seven-part Persian V4.2 source publication staging.
Root only after actual neutral identity copy. No native, upload, Git write or originals change.
"""
from pathlib import Path
import hashlib,json,os,re,shutil
os.umask(0o077)
W=Path(__file__).resolve().parent;B=W.parent.parent
P=B/'persian-silk-tree';clean=P/'v42-supported-emergence-clean-native-source'
target=P/'v42-publish-source'
name='persian-silk-tree-native-v42-supported-emergence.blend'
master=clean/name;author=master.with_suffix('.author.json');proof=clean/'neutral-factory-ui-identity-proof.json'
verifier=P/'v3-1-publish-source/verify_or_join_scene_parts.py'
plan=W/'scene-parts.manifest.json';pub=W/'exact-publication-members.json'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink(),p.name
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def describe(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def actual_blob(p):
 with p.open('rb')as f:
  n=p.stat().st_size;h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(n).encode()+b'\0')
  while b:=f.read(2**20):h.update(b);g.update(b)
 return dict(bytes=n,sha256=h.hexdigest(),git_blob=g.hexdigest())
def match(p,row):
 x=actual_blob(p);assert all(x[k]==row[k]for k in ('bytes','sha256','git_blob')),(p.name,x,row)
def copy_fresh(p,q):
 assert not q.exists()and not q.is_symlink()
 with p.open('rb')as i,q.open('xb')as o:
  shutil.copyfileobj(i,o,length=2**20);o.flush();os.fsync(o.fileno())
 assert not os.path.samestat(q.stat(),p.stat())
assert not target.exists()and not target.is_symlink()
assert all(p.is_file()and not p.is_symlink()for p in (master,author,proof,verifier,plan,pub))
assert sha(master)=='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57' and master.stat().st_size==41718076
assert sha(author)=='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8'
assert sha(proof)=='41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4'
assert sha(verifier)=='89684b45faf4b5eded9fdcb55a3f263d788644bed1c9d2342b380a8675012703'
assert sha(plan)=='94a857d57b4ed4d81e92644427a72ed86135ed73d72cb3ef93c1725a59d43977'
assert sha(pub)=='8f32fbc9695ba38a38e09445a9469a0d6764c9f6638863a8a93bcd5f52d800c9'
private=re.compile(rb'(?:/(?:workspace|home|root|Users|mnt|media|private|var|opt|etc)/|[A-Za-z]:[\\/]Users[\\/])')
for p in (author,proof,plan,pub):
 b=p.read_bytes();assert not private.search(b),(p.name,'private path pattern')
 # Generic /tmp/ retained once in exact approved neutral Scene field only.
 if p==proof:assert b.count(b'/tmp/')==1
 else:assert b'/tmp/'not in b
m=json.loads(plan.read_text());r=json.loads(pub.read_text());identity=json.loads(proof.read_text());A=json.loads(author.read_text())
assert m['schema']=='ordered-raw-parts-v1'and m['filename']==name and m['sha256']==sha(master)and m['bytes']==master.stat().st_size and len(m['parts'])==7
assert A['sha256']==m['sha256']and A['nbytes']==m['bytes']and A['supported_juvenile_emergence_revision']['actual_adult_float32_exact_matrix_rows']==15549
assert identity['clean_master_sha256']==m['sha256']and identity['clean_master_bytes']==m['bytes']and identity['author_receipt_sha256']==sha(author)
assert identity['matching_source_and_clean_bytes']and identity['actual_private_browser_path_count']==0
assert r['member_count']==len(r['members'])==11 and r['exact_master_sha256']==m['sha256']
members={row['path']:row for row in r['members']};assert len(members)==11
for row in r['members']:assert row['git_mode']=='100644'and '/'not in row['path'] and '\\'not in row['path']
match(author,m['native_author_receipt']);match(proof,m['neutral_identity_proof']);match(verifier,m['reassembly_verifier_exact'])
assert shutil.disk_usage(P).free>=536870912
target.mkdir(mode=0o700)
for p in (author,proof,verifier,plan,pub):copy_fresh(p,target/p.name)
whole=hashlib.sha256();pos=0
with master.open('rb')as f:
 for i,row in enumerate(m['parts']):
  assert row['path']==name+'.part-%03d'%i and row['ordinal']==i and row['offset']==pos
  assert 0<row['bytes']<=6291456
  b=f.read(row['bytes']);assert len(b)==row['bytes'] and describe(b)=={k:row[k]for k in ('bytes','sha256','git_blob')}
  with (target/row['path']).open('xb')as q:q.write(b);q.flush();os.fsync(q.fileno())
  whole.update(b);pos+=len(b)
 assert not f.read(1)
assert pos==m['bytes']and whole.hexdigest()==m['sha256']
# Independent byte-for-byte reassembly against original clean source without
# constructing another large full scene copy.
whole2=hashlib.sha256();n=0
with master.open('rb')as original:
 for row in m['parts']:
  q=target/row['path'];match(q,row)
  with q.open('rb')as f:
   while b:=f.read(2**20):
    assert original.read(len(b))==b
    whole2.update(b);n+=len(b)
 assert not original.read(1)
assert n==m['bytes'] and whole2.hexdigest()==m['sha256']
assert set(q.name for q in target.iterdir())==set(members)|{'exact-publication-members.json'}
for k,row in members.items():match(target/k,row)
assert sha(target/'exact-publication-members.json')==sha(pub)
assert sha(master)==m['sha256'] and sha(author)==m['native_author_receipt']['sha256'] and sha(proof)==m['neutral_identity_proof']['sha256']
print('EXACT V4.2 SEVEN RAW PARTS + AUTHOR + IDENTITY + VERIFIER + MANIFEST VERIFIED',n,m['sha256'],len(members),sha(pub),flush=True)
