"""Rejoin only the exact fixed Maple f760 archive; never overwrite a file."""
from pathlib import Path
import hashlib
import json
import os
import stat
import sys
import tempfile

SIZE=19823495
CAP=1228800
COUNT=17
SHA='80971dc883ff1d15622cfad423a3d51f741cea1618dea7a69c1fedb33014d6c2'
BLOB='c63ced9282fe47cbc2746c3cff1d7cb4a5325a4c'
MANIFEST_SHA='e0aa8b5098303dac05adac2fe6111c3683d94c71c40d00113cdf78821b56249b'
EXPECTED_BASENAME='f760-R10-Established-Geometry-Not-Profile.meshzip'

def need(ok,msg):
    if not ok: raise ValueError(msg)

def exact_read(path, cap, size=None):
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    with os.fdopen(fd,'rb') as f:
        st=os.fstat(f.fileno())
        need(stat.S_ISREG(st.st_mode) and 0<st.st_size<=cap and (size is None or st.st_size==size),'invalid local segment or manifest file size/type')
        b=f.read(cap+1)
        end=os.fstat(f.fileno())
        need(len(b)==st.st_size and (st.st_size,st.st_mtime_ns,st.st_ctime_ns)==(end.st_size,end.st_mtime_ns,end.st_ctime_ns),'file changed during read')
        return b

def join(destination):
    here=Path(__file__).resolve().parent
    b=exact_read(here/'archive-parts.json',65536)
    need(hashlib.sha256(b).hexdigest()==MANIFEST_SHA,'unexpected ordered manifest SHA-256')
    m=json.loads(b)
    need(m['schema']=='maple-f760-established-archive-segments-v1' and m['chunk_max_bytes']==CAP and
         m['chunk_count']==COUNT and m['archive_basename']==EXPECTED_BASENAME and len(m['parts'])==COUNT
         and m['archive']=={'bytes':SIZE,'sha256':SHA,'git_blob_sha1':BLOB},'unexpected archive declaration')
    parts=here/'parts'
    need(parts.is_dir() and not parts.is_symlink(),'unexpected parts directory')
    wanted={f'f760-archive-{i:02d}.bin' for i in range(1,COUNT+1)}
    need({x.name for x in parts.iterdir()}==wanted,'missing or extra part')
    told=Path(destination)
    target=told.parent.resolve(strict=True)/told.name
    need(target.name==EXPECTED_BASENAME and not target.exists() and not target.is_symlink(),'output must be a fresh exact archive basename')
    fd,tempname=tempfile.mkstemp(prefix='.maple-f760-assemble-',suffix='.partial',dir=target.parent)
    temp=Path(tempname)
    sha=hashlib.sha256()
    blob=hashlib.sha1(f'blob {SIZE}\0'.encode())
    offset=0
    try:
        with os.fdopen(fd,'wb') as out:
            for i,x in enumerate(m['parts'],1):
                label=f'f760-archive-{i:02d}.bin'
                expected=min(CAP,SIZE-offset)
                need(x['index']==i and x['offset']==offset and x['bytes']==expected and
                     x['path']==f'parts/{label}' and 0<expected<=CAP,'incorrect index, path, offset or part length')
                b=exact_read(parts/label,CAP,expected)
                need(hashlib.sha256(b).hexdigest()==x['sha256'],'part SHA-256 mismatch')
                need(hashlib.sha1(f'blob {expected}\0'.encode()+b).hexdigest()==x['git_blob_sha1'],'part Git blob ID mismatch')
                out.write(b)
                sha.update(b)
                blob.update(b)
                offset+=len(b)
            need(offset==SIZE and sha.hexdigest()==SHA and blob.hexdigest()==BLOB,'rejoined archive identity mismatch')
            out.flush()
            os.fsync(out.fileno())
        os.link(temp,target,follow_symlinks=False)
    finally:
        temp.unlink(missing_ok=True)
    print(f'Archive verified: {offset} bytes  SHA-256 {SHA}')

if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit('usage: python3 assemble_archive.py /NEW/DIR/'+EXPECTED_BASENAME)
    join(sys.argv[1])
