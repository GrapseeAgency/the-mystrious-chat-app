"""Validate all bytes, portability and ZIP round trip. The input folder is the
only thing added to the portable publication bundle."""
import ctypes,hashlib,json,sys,shutil,zipfile,os
from pathlib import Path
p=Path(sys.argv[1]).resolve()
archive=Path(sys.argv[2]).resolve()
assert p.name=='Magnolia' and not archive.exists()
master=p/'Magnolia-Spring-Span.blend'
def sha(b):return hashlib.sha256(b).hexdigest()
version=json.loads((p/'spring-span-authoring.json').read_text())
assert sha(master.read_bytes())==version['master_SHA256']
sticky=[bytes.fromhex(x).decode()for x in ['2f776f726b73706163652f', '2f686f6d652f', '2f746d702f', '2f6d6e742f64617461', '6768705f', '6769746875625f7061745f', '736b2d70726f6a2d', '786f78622d', '42656172657220', '406f70656e61692e636f6d', '63636172656e765f', '6c696266696c655f']]
Z=ctypes.CDLL('libzstd.so.1')
class In(ctypes.Structure):
    _fields_=[('src',ctypes.c_void_p),('size',ctypes.c_size_t),('pos',ctypes.c_size_t)]
class Out(ctypes.Structure):
    _fields_=[('dst',ctypes.c_void_p),('size',ctypes.c_size_t),('pos',ctypes.c_size_t)]
Z.ZSTD_createDStream.restype=ctypes.c_void_p
Z.ZSTD_initDStream.argtypes=[ctypes.c_void_p]
Z.ZSTD_decompressStream.argtypes=[ctypes.c_void_p,ctypes.POINTER(Out),ctypes.POINTER(In)]
Z.ZSTD_decompressStream.restype=ctypes.c_size_t
Z.ZSTD_isError.argtypes=[ctypes.c_size_t]
Z.ZSTD_freeDStream.argtypes=[ctypes.c_void_p]
def scan(path):
    carry=b''
    def check(data):
        nonlocal carry
        data0=carry+data
        for k in sticky:
            assert k.encode()not in data0,(path.name,k)
        carry=data0[-64:]
    if path==master:
        d=Z.ZSTD_createDStream();assert d;Z.ZSTD_initDStream(d);c0=0;first=True
        with path.open('rb')as f:
            while b:=f.read(1024*1024):
                inp=ctypes.create_string_buffer(b);a=In(ctypes.addressof(inp),len(b),0)
                while a.pos<a.size:
                    out=ctypes.create_string_buffer(1024*1024);v=Out(ctypes.addressof(out),len(out),0)
                    rc=Z.ZSTD_decompressStream(d,ctypes.byref(v),ctypes.byref(a));assert not Z.ZSTD_isError(rc)
                    q=out.raw[:v.pos]
                    if first and q:
                        assert q.startswith(b'BLENDER'),q[:13];first=False
                    check(q);c0+=len(q)
        assert c0>path.stat().st_size and rc==0
        Z.ZSTD_freeDStream(d)
    else:
        q=path.suffix.lower()
        if q in ('.html','.md','.txt','.json','.py','.sh','.cjs','.yaml'):
            check(path.read_bytes())
files=sorted(k for k in p.rglob('*')if k.is_file() and k.name!='SHA256SUMS')
assert all(not k.is_symlink() and k.stat().st_size<=104857600 for k in files)
for f in files:scan(f)
manifest=''.join(f"{sha(k.read_bytes())}  {k.relative_to(p).as_posix()}\n" for k in files)
(p/'SHA256SUMS').write_text(manifest)
files=sorted(files+[p/'SHA256SUMS'])
with zipfile.ZipFile(archive,'w',compresslevel=6,compression=zipfile.ZIP_DEFLATED)as z:
    for k in files:z.write(k,'Magnolia/'+k.relative_to(p).as_posix())
with zipfile.ZipFile(archive)as z:
    assert z.testzip()is None and len(z.infolist())==len(files)
    for k in files:
        a='Magnolia/'+k.relative_to(p).as_posix()
        assert sha(z.read(a))==sha(k.read_bytes()),a
print(json.dumps(dict(archive_SHA256=sha(archive.read_bytes()),manifest_SHA256=sha((p/'SHA256SUMS').read_bytes()),
    master_SHA256=version['master_SHA256'],master_bytes=master.stat().st_size,archive_bytes=archive.stat().st_size,
    count=len(files),expanded_bytes=sum(f.stat().st_size for f in files),parent_SHA256=version['parent_SHA256'],
    path_scan='Private machine paths and token markers checked in text and streaming decompressed native file.')))
