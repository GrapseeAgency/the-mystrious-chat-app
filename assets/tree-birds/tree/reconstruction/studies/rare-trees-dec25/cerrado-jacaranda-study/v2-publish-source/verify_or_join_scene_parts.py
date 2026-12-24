"""Ordered exact raw native scene parts, not a mesh conversion or partial scene."""
from pathlib import Path
import argparse,hashlib,json
P=Path(__file__).resolve().parent
def digest(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
ap=argparse.ArgumentParser();g=ap.add_mutually_exclusive_group(required=True)
g.add_argument('--verify-only-against',type=Path);g.add_argument('--new-output',type=Path);args=ap.parse_args()
m=json.loads((P/'scene-parts.manifest.json').read_text())
assert m['schema']=='ordered-raw-parts-v1' and m['filename'].endswith('.blend')
expected=m['sha256'];n=0;whole=hashlib.sha256()
if args.new_output:
 p=args.new_output
 assert not p.exists()and p.parent.is_dir();out=p.open('xb');reference=None
else:
 p=args.verify_only_against;assert p.is_file() and digest(p)==expected;reference=p.open('rb');out=None
try:
 for i,row in enumerate(m['parts']):
  name=m['filename']+'.part-%03d'%i
  assert row['path']==name and row['ordinal']==i and row['offset']==n
  assert 0<row['bytes']<=6*1024**2
  f=P/name;assert f.is_file()and not f.is_symlink() and f.stat().st_size==row['bytes']
  part=hashlib.sha256();cs=0
  with f.open('rb')as q:
   while b:=q.read(2**20):
    if reference:assert reference.read(len(b))==b
    if out:out.write(b)
    part.update(b);whole.update(b);cs+=len(b);n+=len(b)
  assert cs==row['bytes'] and part.hexdigest()==row['sha256']
 if reference:assert not reference.read(1)
finally:
 if reference:reference.close()
 if out:out.close()
assert n==m['bytes']and whole.hexdigest()==expected
assert digest(p)==expected
print('EXACT ORDERED RAW NATIVE SOURCE VERIFIED',n,expected,'parts',len(m['parts']))
