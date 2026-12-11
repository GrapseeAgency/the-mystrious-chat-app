"""Exact serialized pose deltas against the published authored day1080. No interpolation."""
import copy,gzip,hashlib,json,sys
from pathlib import Path
here=Path(__file__).parent;source=Path(sys.argv[1]);dest=Path(sys.argv[2]);day=sys.argv[3]
manifest=json.loads((here/'inputs/checksums.json').read_text());raw=source.read_bytes();assert hashlib.sha256(raw).hexdigest()==manifest['base1080SHA256']
patch=(here/f'inputs/pose-{day}.delta.json.gz').read_bytes();assert hashlib.sha256(patch).hexdigest()==manifest['poses'][day]['deltaSHA256']
def apply(a,p):
 if p[0]=='s':return p[1]
 if p[0]=='d':
  a=copy.deepcopy(a)
  for k in p[2]:del a[k]
  for k,v in p[1].items():a[k]=apply(a.get(k),v)
  return a
 if p[0]=='l':
  a=copy.deepcopy(a[:p[1]])
  while len(a)<p[1]:a.append(None)
  for k,v in p[2].items():a[int(k)]=apply(a[int(k)],v)
  return a
 raise ValueError('unknown patch kind')
result=json.dumps(apply(json.loads(raw),json.loads(gzip.decompress(patch))),separators=(',',':')).encode();assert hashlib.sha256(result).hexdigest()==manifest['poses'][day]['poseSHA256'];dest.write_bytes(result)
assert dest.read_bytes()==result
