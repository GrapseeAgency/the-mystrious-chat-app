"""Seal a raw independent release without duplicating a Blender body."""
from pathlib import Path
import hashlib,sys,json
R=Path(sys.argv[1]); out=Path(sys.argv[2])
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def git_blob(p):
 h=hashlib.sha1(f"blob {p.stat().st_size}\0".encode())
 with p.open('rb')as a:
  while c:=a.read(1048576):h.update(c)
 return h.hexdigest()
def row(x):
 return dict(path=x.relative_to(R).as_posix(),bytes=x.stat().st_size,sha256=sha(x),git_blob_sha1=git_blob(x))
F=sorted(p for p in R.rglob('*') if p.is_file())
assert not out.exists() and not (R/'SHA256SUMS').exists()
assert all(not p.is_symlink()and p.suffix in ('.json','.py','.blend','.md')for p in F)
assert len([p for p in F if p.suffix=='.blend'])==2
rows=[row(p)for p in F]
s=R/'SHA256SUMS'
s.write_text(''.join(x['sha256']+'  '+x['path']+'\n' for x in rows))
rows.append(row(s))
assert all(sha(R/x['path'])==x['sha256'] for x in rows)
r=dict(title='Yoshino · Before the Leaves Let Go',source_commit='9651710f2bfd3d97660fbe8a6a27b410e61a8e65',
       count=len(rows),size_bytes=sum(x['bytes']for x in rows),manifest_sha256=sha(s),members=rows)
out.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print(r['count'],r['size_bytes'],r['manifest_sha256'],sha(out))
