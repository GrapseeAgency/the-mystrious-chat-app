"""Seal source, native audits and exact file receipts. Do not write or change Git."""
from pathlib import Path
import hashlib,struct,json,zipfile,sys,os,shutil
import zstandard as Z
R=Path(sys.argv[1]).resolve();A=Path(sys.argv[2]).resolve()
H=lambda q:hashlib.sha256(q).hexdigest()
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
M=R/'Maple-In-the-New-Leaf.blend'
roots=R/'checks'; E=json.loads((roots/'native-opening-age.json').read_text());B=json.loads((roots/'archive.json').read_text())
S=json.loads((roots/'matched-review.json').read_text())
assert E['exact_master_sha256']==sha(M)==B['archive_sha256'] and E['exact_parent_sha256']=='f66626792f21f6b642e3bc6093ced20de05eac7ae7035535035dd51ff3b19dcf'
assert E['existing_origin_motion_curves_exact']and E['cameras_and_editable_strips_exact']and E['camera_count']==72
assert {n['key']for n in S if n['pixel_exact']}>={'phone-seam'}
assert sum(n['pixels_changed_more_than_three']>40 for n in S if n['key'].startswith('origin-'))>=2
for n in S:
    if n['key']=='phone-young':assert n['pixels_changed_more_than_three']>5
known=tuple(b'/'+t+b'/' for t in (b'workspace',b'home/agent',b'mnt/data',b'tmp',b'Users',b'var/tmp'))+(
    bytes((92,))+b'Users'+bytes((92,)),b'ccar'+b'env_',b'lib'+b'file_')
raw=M.read_bytes();n,flags,magic=struct.unpack('<IBI',raw[-9:]);assert flags==0 and magic==0x8f92eab1 and M.stat().st_size<104857600
sizes=struct.unpack_from('<'+('II'*n),raw,len(raw)-9-8*n)
u=hashlib.sha256();x=0;last=b'';dc=Z.ZstdDecompressor()
for j in range(n):
    size,width=sizes[j*2:j*2+2];p=dc.decompress(raw[x:x+size],max_output_size=width)
    assert len(p)==width and not any(t in last+p for t in known)
    u.update(p);x+=size;last=p[-max(map(len,known)):]
assert u.hexdigest()==B['native_uncompressed_sha256']
(roots/'privacy.json').write_text(json.dumps(dict(native_host_path_matches=0,master_sha256=sha(M),native_uncompressed_sha256=u.hexdigest(),archive_contains_review_media=False),indent=2)+'\n')
paths=sorted(p for p in R.rglob('*')if p.is_file()and p.name!='SHA256SUMS')
for p in paths:
    assert p.suffix not in ('.png','.jpg','.webm','.mp4','.log','.pyc','.zip','.blend1')and not any(n.startswith('.')or n=='__pycache__'for n in p.relative_to(R).parts)
    if p.suffix!='.blend':assert not any(w in p.read_bytes()for w in known)
manifest=R/'SHA256SUMS';manifest.write_text(''.join(f'{sha(p)}  {p.relative_to(R).as_posix()}\n'for p in paths))
paths+=[manifest]
assert not A.exists() and shutil.disk_usage(A.parent).free>536870912
os.umask(0o077);A.mkdir();ZP=A/(M.stem+'.zip')
pending=ZP.with_suffix('.partial')
with zipfile.ZipFile(pending,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
    for f in paths:z.write(f,f.relative_to(R).as_posix())
with zipfile.ZipFile(pending)as z:
    assert z.testzip()is None and len(z.namelist())==len(paths)
    rows=[]
    for name in sorted(z.namelist()):
        d=z.read(name);assert H(d)==sha(R/name)
        rows.append(dict(path=name,bytes=len(d),sha256=H(d),git_blob=hashlib.sha1(('blob '+str(len(d))+'\0').encode()+d).hexdigest()))
    assert pending.stat().st_size<104857600
rec=dict(archive=ZP.name,archive_bytes=pending.stat().st_size,archive_sha256=sha(pending),manifest_sha256=sha(manifest),members=len(rows),
   master_bytes=M.stat().st_size,master_sha256=sha(M),master_blob=next(r['git_blob']for r in rows if r['path']==M.name),
   unpacked_bytes=sum(r['bytes']for r in rows),native_uncompressed_sha256=u.hexdigest(),main_parent='c4765ba0a02db5a57d4b3e5d9914a4ea5f42e6fa',parent_master_sha256=E['exact_parent_sha256'],review_media_in_zip=False)
pending.rename(ZP);(A/'receipt.json').write_text(json.dumps(rec,indent=2)+'\n')
(A/'per-file-sha-git.json').write_text(json.dumps({**rec,'files':rows},indent=2,ensure_ascii=False)+'\n')
(A/(ZP.name+'.sha256')).write_text(f"{rec['archive_sha256']}  {ZP.name}\n")
print(json.dumps(rec,indent=2));print('per-file',sha(A/'per-file-sha-git.json'))
