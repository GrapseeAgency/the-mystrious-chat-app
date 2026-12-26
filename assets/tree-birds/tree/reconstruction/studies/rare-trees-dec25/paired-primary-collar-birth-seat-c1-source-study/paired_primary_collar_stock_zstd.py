"""Tiny pinned system libzstd read-only adapter for stock NumPy proof.
No encoder, file writer, external dependency install, Blender, or subprocess.
All actual native decoded payloads still match independent saved-native SHA.
"""
import ctypes as C
import hashlib
from pathlib import Path
from types import SimpleNamespace
LIB=Path("/lib/x86_64-linux-gnu/libzstd.so.1")
PIN="2b6086dc619ad12d716a5a6a6cec162b7ff9a71bd772b1d07b51751c503afefd"
assert hashlib.sha256(LIB.read_bytes()).hexdigest()==PIN
Z=C.CDLL(str(LIB));Z.ZSTD_versionNumber.restype=C.c_uint
assert Z.ZSTD_versionNumber()==10507
class Header(C.Structure):
    _fields_=[("fcs",C.c_ulonglong),("window",C.c_ulonglong),("maxblock",C.c_uint),("type",C.c_int),("headersize",C.c_uint),("dictid",C.c_uint),("checksum",C.c_uint),("reserved1",C.c_uint),("reserved2",C.c_uint)]
Z.ZSTD_getFrameHeader.argtypes=[C.POINTER(Header),C.c_void_p,C.c_size_t];Z.ZSTD_getFrameHeader.restype=C.c_size_t
Z.ZSTD_findFrameCompressedSize.argtypes=[C.c_void_p,C.c_size_t];Z.ZSTD_findFrameCompressedSize.restype=C.c_size_t
Z.ZSTD_decompress.argtypes=[C.c_void_p,C.c_size_t,C.c_void_p,C.c_size_t];Z.ZSTD_decompress.restype=C.c_size_t
Z.ZSTD_isError.argtypes=[C.c_size_t];Z.ZSTD_isError.restype=C.c_uint
def header(b):
    h=Header();src=C.create_string_buffer(b);r=Z.ZSTD_getFrameHeader(C.byref(h),src,len(b));assert r==0 and h.type==0 and h.reserved1==h.reserved2==0
    n=Z.ZSTD_findFrameCompressedSize(src,len(b));assert not Z.ZSTD_isError(n) and n==len(b)
    return h
def get_frame_parameters(b):
    h=header(b);return SimpleNamespace(content_size=h.fcs,dict_id=h.dictid,has_checksum=bool(h.checksum))
class ZstdDecompressor:
    def decompress(self,b,max_output_size):
        assert 0<max_output_size<=8_000_000
        h=header(b);assert h.fcs==max_output_size and h.dictid==0 and not h.checksum
        src=C.create_string_buffer(b);out=C.create_string_buffer(max_output_size);n=Z.ZSTD_decompress(out,max_output_size,src,len(b))
        assert not Z.ZSTD_isError(n) and n==max_output_size
        return out.raw
