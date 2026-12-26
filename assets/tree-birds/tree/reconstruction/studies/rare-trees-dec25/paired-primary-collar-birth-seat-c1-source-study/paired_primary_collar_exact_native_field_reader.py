"""Exact actual stock-reopened source bark field read without Blender.
Native seekable block addresses, current source SHA and independent stock
receipt pin every P/D/A field. No file modification and no native launch.
"""
from pathlib import Path
import struct,json,numpy as np
from selective_native_key_read import Source,need,digest
def extract_fields(master,readback,pin):
 b=Path(master).read_bytes();rb=Path(readback).read_bytes()
 need(digest(rb)==pin["readback_sha"],"exact actual independent native readback")
 rr=json.loads(rb);need(rr["master_sha256"]==pin["encoded_sha"] and rr["source_unchanged"] is True,"actual same native source identity")
 expected=rr["bark_fields"];target={q["sha256"]:name for name,q in expected.items()};need(set(expected)=={"rest","flow","birth"} and len(target)==3,"three exact actual distinct original field arrays")
 sizes=set(q["bytes"] for q in expected.values());s=Source(b,pin);need(s.take(0,12)==b"BLENDER-v403","exact native stock 64-bit source")
 found={};dups=0;o=12;blocks=0
 while o<s.raw[-1]:
  code,n,ptr,sd,items=struct.unpack("<4sIQII",s.take(o,24));o+=24;blocks+=1
  need(n<225_000_000 and o+n<=s.raw[-1],"bounded exact native DATA block")
  if code==b"DATA" and n in sizes:
   p=s.take(o,n);h=digest(p)
   if h in target:
    k=target[h];need(expected[k]["bytes"]==n,"actual native saved field byte count")
    if k in found:need(p==found[k],"duplicate same actual exact field");dups+=1
    else:found[k]=p
  o+=n
  if code==b"ENDB":break
 need(code==b"ENDB" and o==s.raw[-1] and set(found)==set(expected),"every exact prior native field found in real source")
 fields=tuple(np.frombuffer(found[k],dtype="<f4").reshape(pin["vertices"],3) if k!="birth" else np.frombuffer(found[k],dtype="<f4") for k in ("rest","flow","birth"))
 return fields,{"current_actual_native_sha256":pin["encoded_sha"],"actual_stock_readback_sha256":pin["readback_sha"],"actual_field_payloads":expected,"duplicate_exact_field_payloads":dups,"actual_block_header_count":blocks,"native_frames_decoded":len(s.decoded),"total_native_frames":pin["frames"],"scope":"Exact compressed current source pinned, actual independently reopened field payloads all matched. No full decoded stream claim."}
