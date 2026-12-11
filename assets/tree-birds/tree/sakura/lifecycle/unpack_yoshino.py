#!/usr/bin/env python3
"""Reassemble and validate the exact editable, offline Yoshino authoring files."""
import argparse,hashlib,json,shutil,tarfile,tempfile
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parent
digest=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('destination',type=Path)
a=p.parse_args(); dst=a.destination.resolve()
if dst.exists():p.error('choose a new destination directory')
m=json.loads((ROOT/'MANIFEST.json').read_text())
if m.get('format')!='yoshino-editable-release-v1' or [r.get('directory') for r in m.get('bundles',[])]!=['structural','mature','early-season']:
 raise ValueError('unexpected release manifest')
with tempfile.TemporaryDirectory(prefix='yoshino-unpack-',dir=dst.parent) as spool:
 work=Path(spool)
 for pack in m['bundles']:
  archive=work/'content.tar.gz'
  h=hashlib.sha256()
  with archive.open('wb') as out:
   for row in pack['chunks']:
    safe=PurePosixPath(row['path'])
    if len(safe.parts)!=2 or safe.parts[0]!='chunks' or '..' in safe.parts: raise ValueError('unexpected chunk path')
    data=(ROOT/str(safe)).read_bytes()
    if len(data)!=row['bytes'] or digest(data)!=row['sha256']:raise ValueError('chunk digest mismatch: '+str(safe))
    out.write(data);h.update(data)
  if h.hexdigest()!=pack['sha256'] or archive.stat().st_size!=pack['bytes']: raise ValueError('bundle digest mismatch')
  award=work/'finished'/pack['directory'];award.mkdir(parents=True)
  with tarfile.open(archive,'r:gz') as archive:
   for item in archive:
    path=PurePosixPath(item.name)
    if path.is_absolute() or '..' in path.parts or not (item.isfile() or item.isdir()):raise ValueError('unsafe archive member')
    target=award/str(path)
    if item.isdir():target.mkdir(parents=True,exist_ok=True);continue
    target.parent.mkdir(parents=True,exist_ok=True)
    with archive.extractfile(item) as source,target.open('xb') as out:shutil.copyfileobj(source,out)
 for f in m['assets']:
  path=PurePosixPath(f['path'])
  if path.is_absolute() or '..' in path.parts:raise ValueError('unsafe manifest asset')
  loc=work/'finished'/str(path)
  with loc.open('rb') as r:sha=hashlib.file_digest(r,'sha256').hexdigest()
  if loc.stat().st_size!=f['bytes'] or sha!=f['sha256']:raise ValueError('asset digest mismatch: '+str(path))
 shutil.copytree(ROOT/'motion',work/'finished/motion')
 (work/'finished/README.md').write_bytes((ROOT/'README.md').read_bytes())
 (work/'finished').rename(dst)
print(f'OK: verified all chunks and {len(m["assets"])} editable Blender files in {dst}')
