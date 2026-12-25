"""Read exact saved shape-key arrays from the already authored grounded Blender file.

Pure bounded binary read, no bpy/native process, no writes. This is an exact
SHA-addressed data extraction, not a Blender reconstruction: only DATA payloads
whose full raw bytes match actual independently reopened native key SHA-256
are accepted. Reject any missing key or unexpected native source/layout.
"""
from __future__ import annotations
import hashlib,struct
from pathlib import Path
import numpy as np
import zstandard as zstd
PINS={
 "ginkgo":{"encoded_bytes":61778890,"encoded_sha":"52144e8ce9ed117a9af3d5933e66634064a26b3fc2fc84b3cd42dbbf993965f9","frames":252,"decoded_bytes":201576699,"decoded_sha":"6dfc8cf8a81e167241828d2b14720c49ba5014dd3103c93068333da5c891df8d","vertices":529964,"readback_sha":"9ff8ad1b1051bdc69723548236edfb83480a8d9d5eaca4d529c1c3d8ca6dc842"},
 "sweetgum":{"encoded_bytes":38016656,"encoded_sha":"138769f31816ac302cf11a188a713d5459dd159b7524ad92fbef7e046af8cf01","frames":164,"decoded_bytes":117792949,"decoded_sha":"877039db511df39060609f16c9ed0358e2e29d6f011c6bea67254a9980070038","vertices":290447,"readback_sha":"8c791f14b3be0df81edb5071c06dcb347a0417aba35ed21e97db8c1c92cdd6d0"}}
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def digest(b):return hashlib.sha256(b).hexdigest()
class Reader:
 def __init__(self,b,params):
  n,desc,magic=struct.unpack_from("<IBI",b,len(b)-9);self.table=len(b)-17-8*n
  need(n==params["frames"] and desc==0 and magic==0x8f92eab1 and struct.unpack_from("<II",b,self.table)==(0x184d2a5e,9+8*n),"exact native seekable table")
  self.idx=[struct.unpack_from("<II",b,self.table+8+8*i) for i in range(n)];need(sum(q[0] for q in self.idx)==self.table and sum(q[1] for q in self.idx)==params["decoded_bytes"] and all(0<x<8_000_000 and 0<y<8_000_000 for x,y in self.idx),"exact bounded native seek layout")
  self.b=b;self.i=0;self.p=0;self.raw=0;self.at=0;self.buf=b"";self.h=hashlib.sha256()
 def advance(self):
  need(self.i<len(self.idx),"native read truncated")
  x,y=self.idx[self.i];c=self.b[self.p:self.p+x];q=zstd.get_frame_parameters(c);need(q.content_size==y and not q.has_checksum and q.dict_id==0,"exact native compressed frame")
  d=zstd.ZstdDecompressor().decompress(c,max_output_size=y);need(len(d)==y,"exact decoded frame length")
  self.p+=x;self.raw+=y;self.i+=1;self.buf=d;self.at=0;self.h.update(d)
 def take(self,n,retain=True):
  need(0<=n<225_000_000,"bounded native data request")
  out=bytearray() if retain else None
  while n:
   if self.at==len(self.buf):self.advance()
   z=min(n,len(self.buf)-self.at)
   if retain:out.extend(self.buf[self.at:self.at+z])
   self.at+=z;n-=z
  return bytes(out) if retain else None
 def finish(self,cfg):
  need(self.i==len(self.idx) and self.p==self.table and self.at==len(self.buf) and self.raw==cfg["decoded_bytes"] and self.h.hexdigest()==cfg["decoded_sha"],"exact full decoded actual native source")
def extract(master,readback,species):
 import json
 c=PINS[species];master=Path(master);readback=Path(readback)
 need(master.is_file() and not master.is_symlink() and master.stat().st_size==c["encoded_bytes"],"exact recorded local native file")
 b=master.read_bytes();need(digest(b)==c["encoded_sha"],"exact current prior native bytes")
 rr=readback.read_bytes();need(digest(rr)==c["readback_sha"],"exact independent native key receipt")
 w=json.loads(rr);need(w["master_sha256"]==c["encoded_sha"] and w["source_unchanged"] is True and len(w["native_key_positions"])==20,"exact actual reopened key bank")
 target=[q["sha256"] for q in w["native_key_positions"]];need(len(set(target))==20,"independent exact distinct native key hashes")
 got={};duplicates=0;rd=Reader(b,c);need(rd.take(12)==b"BLENDER-v403","stock 64-bit little endian v403 native")
 count=0
 while True:
  code,n,old,sdna,items=struct.unpack("<4sIQII",rd.take(24));need(n<225_000_000,"bounded native block")
  if code==b"DATA" and n==c["vertices"]*12:
   data=rd.take(n);h=digest(data);count+=1
   if h in target:
    if h in got:
     # The native mesh position layer and its Basis key may contain identical
     # bytes. The independently witnessed key value is unambiguous only if
     # every matching payload is byte-identical; record duplicates explicitly.
     need(got[h].tobytes()==data,"inconsistent duplicate native key payload");duplicates+=1
    else:got[h]=np.frombuffer(data,dtype="<f4").reshape(c["vertices"],3)
  else:rd.take(n,False)
  if code==b"ENDB":break
 rd.finish(c);need(set(got)==set(target),"missing exact saved native key payload; no approximation")
 return [got[h] for h in target],{"native_key_payloads":len(got),"same_sized_DATA_candidates":count,"duplicate_byte_identical_payloads":duplicates,"full_decoded_sha256":rd.h.hexdigest(),"independent_native_readback_sha256":c["readback_sha"]}
