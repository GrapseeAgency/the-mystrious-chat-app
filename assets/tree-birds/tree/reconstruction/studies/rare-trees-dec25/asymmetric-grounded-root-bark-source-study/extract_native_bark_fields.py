"""Read actual prior native saved bark field arrays by independent native SHA.

Reuses the exact streaming DATA reader from the previous key extraction.
No Blender, no writes, only identical native payloads authenticated against
the actual prior reopen (same exact full source decoded proof).
"""
from __future__ import annotations
import json,struct
from pathlib import Path
import numpy as np
from grounded_saved_shape_key_extract_v2 import PINS,Reader,need,digest
def extract_native_bark(master,readback,species):
 c=PINS[species];master=Path(master);readback=Path(readback)
 need(master.is_file() and not master.is_symlink() and master.stat().st_size==c["encoded_bytes"],"actual local native input")
 b=master.read_bytes();rr=readback.read_bytes();need(digest(b)==c["encoded_sha"] and digest(rr)==c["readback_sha"],"exact prior native and actual readback bytes")
 p=json.loads(rr);need(p["master_sha256"]==c["encoded_sha"] and p["source_unchanged"] is True,"actual independently reopened native bark")
 expected=p["bark_fields"];target={q["sha256"]:name for name,q in expected.items()};need(set(expected)=={"rest","flow","birth"} and len(target)==3,"actual three distinct native fields")
 sizes=set(q["bytes"] for q in expected.values());reader=Reader(b,c);need(reader.take(12)==b"BLENDER-v403","exact stock native header")
 got={};duplicates=0
 while True:
  code,n,_,_,_=struct.unpack("<4sIQII",reader.take(24));need(0<=n<225_000_000,"bounded native block")
  if code==b"DATA" and n in sizes:
   data=reader.take(n);h=digest(data)
   if h in target:
    name=target[h];need(expected[name]["bytes"]==n,"native field exact size")
    if name in got:need(got[name]==data,"inconsistent duplicate field");duplicates+=1
    else:got[name]=data
  else:reader.take(n,False)
  if code==b"ENDB":break
 reader.finish(c);need(set(got)==set(expected),"all three exact observed native field payloads must exist")
 fields=tuple(np.frombuffer(got[label],dtype="<f4").reshape(c["vertices"],3) if label!="birth" else np.frombuffer(got[label],dtype="<f4") for label in ("rest","flow","birth"))
 return fields,{"actual_bark_field_payloads":3,"duplicate_byte_identical_payloads":duplicates,"decoded_sha256":reader.h.hexdigest(),"current_readback_sha256":c["readback_sha"]}
