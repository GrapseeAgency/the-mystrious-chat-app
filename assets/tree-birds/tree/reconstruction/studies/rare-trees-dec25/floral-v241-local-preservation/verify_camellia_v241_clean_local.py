"""Independent read-only local Camellia V241 metadata/whole-clean check.
No Blender, no packaging or transfer, no remote claim. Print the actual
clean compressed SHA and exact local read-only reopen invocation for root
review; does not execute it."""
import hashlib,json,ast,zstandard as z
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent/'camellia-japonica'
name='Camellia-Japonica-Winter-Rose-v2.4.1-Surface-Laterals.blend'
src=R/'native-v241-surface-laterals-author'/name;clean=R/'native-v241-surface-laterals-clean'/name
mr=clean.parent/'metadata-neutralization-receipt.json';ar=src.parent/'native-source-receipt.json';ag=src.parent/'guard-receipt.json'
E=D.parent/'floral-v241-juvenile-surface-seats';guard=E/'guard_native_v241.py'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def raw(p):
 chunks=[];total=0
 with p.open('rb') as f,z.ZstdDecompressor().stream_reader(f) as r:
  while True:
   b=r.read(1024*1024)
   if not b:break
   total+=len(b);assert total<=256*1024**2;chunks.append(b)
 return b''.join(chunks)
assert sha(D/'neutralize_camellia_v241_local.py')=='cf261d3b8e157871fb711bdb0520f75cc402974acfbaa1129078a3e347193f1c'
assert sha(guard)=='974a28433f1e19f9cb5f1da1165b3b88f3d034b672688a81eaa69fb2f68eeb62'
for p,h in ((src,'ceb30c1eee77948310964418723332765a5c57da427254c8296d7c6e9d8ab2ba'),(ar,'e07aba6f11db32bb0da5b23bde7c6593b77a6d55705fcd8fc1f24f3e9d2d1157'),(ag,'484536c8b0a70da4f80a3640c020f8509d33d4eb0c07eab71bb9638ad8c31c4a')):
 assert p.is_file() and not p.is_symlink() and sha(p)==h
assert clean.is_file() and not clean.is_symlink() and clean.stat().st_size<96*1024**2 and mr.is_file() and not mr.is_symlink()
meta=json.loads(mr.read_bytes());before=raw(src);after=raw(clean);offset=171624;length=99
assert len(before)==len(after)==112444080 and hashlib.sha256(before).hexdigest()=='9c27ad59d56c1e032d01fb5a7beae765143b026ae61d31245e8eb03e7b33eacf' and hashlib.sha256(after).hexdigest()=='ae34503b40106ccb9c75bc14c375022491756a3282fe03a852cc87176b8d5356'
assert before[:offset]==after[:offset] and before[offset+length:]==after[offset+length:] and after[offset:offset+length]==b'\0'*length
assert meta['absolute_raw_offset']==offset and meta['cleared_value_bytes']==length and meta['derivative_sha256']==sha(clean) and meta['derivative_bytes']==clean.stat().st_size and meta['original_retained'] and meta['local_only'] and meta['remote_readback_verified'] is False
assert not any(x in after for x in (b'/workspace/',b'/home/',b'/tmp/',b'/root/',b'/mnt/',b'/var/',b'file://'))
out=R/'native-v241-surface-laterals-clean-reopen';state=R/'native-v241-surface-laterals-clean-reopen-state'
assert not out.exists() and not state.exists(),'fresh independent local reopen paths needed'
print(json.dumps(dict(species='camellia-japonica',actual_local_clean_sha256=sha(clean),actual_clean_bytes=clean.stat().st_size,metadata_receipt_sha256=sha(mr),decoded_bytes=len(after),decoded_sha256=hashlib.sha256(after).hexdigest(),original_unchanged=True,remote_readback_verified=False,local_only=True,reviewed_native_guard_sha256=sha(guard),scope='Local read-only exact whole master metadata equality; native independent reopen not yet performed.'),indent=2))
print('Future root-reviewed invocation only:')
print('flock -n /tmp/anuxeve-native.lock /usr/bin/python3 -I -B',str(guard),'--permit ROOT_COORDINATED_FLORAL_V241_SURFACE_LATERALS_NATIVE_ONLY --mode reopen --species camellia-japonica --input',str(clean),'--sha256',sha(clean),'--output',str(out),'--state',str(state))
