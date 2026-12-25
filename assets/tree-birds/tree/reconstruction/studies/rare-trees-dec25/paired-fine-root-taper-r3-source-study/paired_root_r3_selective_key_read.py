"""Exact single-key read from stock seekable Blender 4.3.2 source without bpy.

The compressed complete source is SHA-pinned from actual independent native
readback. Decode only random-access frames needed for block headers, SDNA,
KeyBlock metadata and the precisely addressed requested native key payload.
Its original actual saved SHA must match the independent stock receipt.
This does not claim a new full decoded-stream audit or native launch.
"""
from __future__ import annotations
import bisect,hashlib,struct,re,json
from pathlib import Path
import numpy as np
import zstandard as zstd
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def digest(q):return hashlib.sha256(q).hexdigest()
class Source:
 def __init__(self,encoded,pin):
  need(len(encoded)==pin["encoded_bytes"] and digest(encoded)==pin["encoded_sha"],"exact actual stored native source")
  self.b=encoded;self.pin=pin;n,desc,magic=struct.unpack_from("<IBI",encoded,len(encoded)-9);table=len(encoded)-17-8*n
  need(n==pin["frames"] and desc==0 and magic==0x8f92eab1 and struct.unpack_from("<II",encoded,table)==(0x184d2a5e,9+8*n),"exact source seek table")
  rows=[struct.unpack_from("<II",encoded,table+8+8*i) for i in range(n)];self.comp=[0];self.raw=[0]
  for x,y in rows:
   need(0<x<=8_000_000 and 0<y<=8_000_000,"bounded exact direct native frame")
   self.comp.append(self.comp[-1]+x);self.raw.append(self.raw[-1]+y)
  need(self.comp[-1]==table and self.raw[-1]==pin["decoded_bytes"],"exact source frame table totals")
  self.memo={};self.decoded=set()
 def frame(self,i):
  if i in self.memo:return self.memo[i]
  q=self.b[self.comp[i]:self.comp[i+1]];p=zstd.get_frame_parameters(q);n=self.raw[i+1]-self.raw[i]
  need(p.content_size==n and not p.has_checksum and p.dict_id==0,"exact source native seek frame shape")
  b=zstd.ZstdDecompressor().decompress(q,max_output_size=n);need(len(b)==n,"exact decoded seek slice")
  self.decoded.add(i)
  # Strict frame cache <= three native frames, not an unbounded binary decode.
  if len(self.memo)>=3:self.memo.pop(next(iter(self.memo)))
  self.memo[i]=b;return b
 def take(self,off,n):
  need(0<=off<=self.raw[-1] and 0<=n and off+n<=self.raw[-1],"bounded exact addressed native range")
  out=bytearray()
  while n:
   i=bisect.bisect_right(self.raw,off)-1;f=self.frame(i);start=off-self.raw[i];z=min(n,len(f)-start)
   out.extend(f[start:start+z]);off+=z;n-=z
  return bytes(out)
def parse_sdna(v):
 pos=4;need(v[:4]==b"SDNA","exact native SDNA")
 def strings(label):
  nonlocal pos
  need(v[pos:pos+4]==label,"SDNA label");pos+=4;n=struct.unpack_from("<I",v,pos)[0];pos+=4;need(n<40000,"bounded SDNA list");out=[]
  for _ in range(n):
   i=v.index(0,pos);out.append(v[pos:i].decode("ascii"));pos=i+1
  pos=(pos+3)&~3;return out
 names=strings(b"NAME");types=strings(b"TYPE");need(v[pos:pos+4]==b"TLEN","SDNA lengths");pos+=4;sizes=struct.unpack_from("<"+"H"*len(types),v,pos);pos+=len(types)*2;pos=(pos+3)&~3
 need(v[pos:pos+4]==b"STRC","SDNA structures");pos+=4;n=struct.unpack_from("<I",v,pos)[0];pos+=4;need(n<10000,"bounded SDNA structures")
 entries=[]
 for _ in range(n):
  ti,cnt=struct.unpack_from("<HH",v,pos);pos+=4;f=[];off=0
  for _ in range(cnt):
   t,fn=struct.unpack_from("<HH",v,pos);pos+=4;name=names[fn];sz=8 if "*" in name else sizes[t]
   for u in re.findall(r"\[(\d+)\]",name):sz*=int(u)
   f.append((types[t],name,off,sz));off+=sz
  entries.append((types[ti],sizes[ti],f))
 return entries
def extract_keys(master,readback,pin,indices):
 master=Path(master);readback=Path(readback);need(master.is_file() and not master.is_symlink() and readback.is_file() and not readback.is_symlink(),"actual regular local native and receipt")
 encoded=master.read_bytes();receipt=readback.read_bytes();need(digest(receipt)==pin["readback_sha"],"actual independent exact key readback")
 r=json.loads(receipt);need(r["master_sha256"]==pin["encoded_sha"] and r["source_unchanged"] is True and len(r["native_key_positions"])==20,"same exact stock-reopened source")
 s=Source(encoded,pin);need(s.take(0,12)==b"BLENDER-v403","native stock little-endian 64-bit v403")
 # Header-only traverse preserves each exact BHead old pointer and payload offset.
 off=12;blocks=[];data={};dna=None
 while off<s.raw[-1]:
  code,n,ptr,sd,items=struct.unpack("<4sIQII",s.take(off,24));off+=24
  need(n<225_000_000 and off+n<=s.raw[-1],"bounded native block")
  row=(code,n,ptr,sd,items,off);blocks.append(row)
  if code==b"DATA" and ptr:
   data.setdefault(ptr,[]).append(row)
  if code==b"DNA1":
   need(dna is None,"one native SDNA block");dna=parse_sdna(s.take(off,n))
  off+=n
  if code==b"ENDB":break
 need(off==s.raw[-1] and blocks[-1][0]==b"ENDB" and dna is not None,"exact complete block header walk")
 wanted={r["native_key_positions"][i]["name"] if "name" in r["native_key_positions"][i] else r["native_key_positions"][i]["key"]:(i,r["native_key_positions"][i]["sha256"]) for i in indices}
 found={}
 for code,n,ptr,sd,items,off in blocks:
  if code!=b"DATA" or sd>=len(dna) or dna[sd][0]!="KeyBlock":continue
  _,sz,fields=dna[sd];need(n==sz*items and items<=20,"bounded native KeyBlock payload")
  name=next(q for q in fields if q[1]=="name[64]");dp=next(q for q in fields if q[1]=="*data");ct=next(q for q in fields if q[1]=="totelem")
  a=s.take(off,n)
  for k in range(items):
   base=k*sz;label=a[base+name[2]:base+name[2]+64].split(b"\0",1)[0].decode("utf-8")
   if label not in wanted:continue
   i,h=wanted[label];need(i not in found,"exact unique requested native key name")
   pp=struct.unpack_from("<Q",a,base+dp[2])[0];count=struct.unpack_from("<i",a,base+ct[2])[0]
   need(pp in data and count==pin["vertices"],"exact actual KeyBlock data pointer and vertex count")
   candidate=[s.take(q[5],q[1]) for q in data[pp] if q[1]==count*12];matching=[q for q in candidate if digest(q)==h]
   need(matching and all(q==matching[0] for q in matching),"actual unique native addressed float32 key payload and independent reopened SHA")
   raw_key=matching[0]
   found[i]=np.frombuffer(raw_key,dtype="<f4").reshape(count,3)
 need(set(found)==set(indices),"all exact requested native keys")
 return found,{"source_compressed_sha256":pin["encoded_sha"],"requested_keys":indices,"actual_exact_key_sha256s":[r["native_key_positions"][i]["sha256"] for i in indices],"native_frames_decoded":len(s.decoded),"total_native_frames":pin["frames"],"block_header_counts":len(blocks),"scope":"Exact SHA-pinned compressed native master, selective addressed key payloads independently stock hash matched. No full decoded stream claim."}
