"""Optional read-only portability gate. No recompression or new file is created."""
from pathlib import Path
import hashlib,json,sys
import zstandard as z
BASE=Path(__file__).resolve().parent
S={'persian-silk-tree':('a94f438b07a973c348087347268a35e6f1f525c4e4750b00e6bee9b236688e5d','e69d44f0662caefc91963fefc9d18da0c753ef4bcf6c6b6ced3897344deb0a60'),
   'cerrado-jacaranda-study':('20df01f19937da3f24ee899e1fc1fb472fb65b0c14dc31c586d9d5c7a8d77189','a26af949e217d3433e370a8d2e944312371a322b2153f11c3307f25fe715d7ce')}
slug=sys.argv[1];assert slug in S
root=BASE/slug/'neutral-factory-ui-v1'
original=root/(slug+'-native-v1-neutral-ui.blend');proof=root/'neutral-factory-ui-proof.json'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(original)==S[slug][0]and sha(proof)==S[slug][1]
q=json.loads(proof.read_text())
candidate=Path(sys.argv[2]).resolve() if len(sys.argv)==3 else original
assert candidate.is_relative_to(root)and candidate.is_file()and not candidate.is_symlink()
H=hashlib.sha256();total=0
with original.open('rb')as u,candidate.open('rb')as v:
 with z.ZstdDecompressor().stream_reader(u,read_across_frames=True)as a,z.ZstdDecompressor().stream_reader(v,read_across_frames=True)as b:
  while True:
   x,y=a.read(2**21),b.read(2**21)
   assert x==y
   if not x:break
   H.update(x);total+=len(x)
assert total==q['decoded_original_bytes'] and H.hexdigest()==q['decoded_derived_sha256']
print('COMPRESSED PORTABLE DECODE IS EXACT NEUTRAL RAW',slug,total,H.hexdigest(),sha(candidate),candidate.stat().st_size)
