"""Read exact original data-addressed R7 native key payloads from the local
Stock-reopened authored master. R7 stock receipt stores key index/age/SHA,
not names; actual original R6 stock supplies the unchanged key names. This
keeps both actual receipts intact and authenticates the same physical names
and exact new source f32 native payload bytes. No synthetic receipt/native.
"""
import json,struct,sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;sys.path.insert(0,str(B/"paired-fine-root-garden-r3-source-study"))
from selective_native_key_read import Source,parse_sdna,digest
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def actual(k,indices):
 W=B/"paired-native-r7-direct-original-root-fork-source-study";C=W/"native-r8L-distinct-same-ray-geometry-diagnostic";cfg=json.loads((C/f"{k}-actual-R8L-diagnostic-config.json").read_bytes());pin=cfg["input_files"];q=json.loads((C/f"{k}-Actual-R8L-Native-Local-Neutral-Proof.json").read_bytes())["actual_master"];m=json.loads((W/"source-manifest.json").read_bytes())["species"][k];master=B/pin["master"]["path"];rb=B/pin["stock"]["path"];earlier=B/m["prior_readback_relative"];prior_m=json.loads((B/"paired-native-r7-grounded-trunk-flare-source-study"/"source-manifest.json").read_bytes())["species"][k];prev=B/prior_m["prior_readback_relative"]
 encoded=master.read_bytes();receipt=rb.read_bytes();oldrec=prev.read_bytes();old7=earlier.read_bytes();need(digest(receipt)==q["readback_sha"]==pin["stock"]["pin"]["sha256"]and digest(old7)==m["prior_readback"]["sha256"]and digest(oldrec)==prior_m["prior_readback"]["sha256"],"actual exact R8L, original R7 and original R6 same key name lineage")
 r=json.loads(receipt);old=json.loads(oldrec);r7=json.loads(old7);rows=r["actual_new_native_keys"];prior=old["native_key_positions"];need(r["master_sha256"]==q["encoded_sha"]==pin["master"]["pin"]["sha256"]and r["source_unchanged"]and r["prior_native_sha256"]==r7["master_sha256"]==m["master"]["sha256"]and r7["prior_native_sha256"]==old["master_sha256"] and len(rows)==len(prior)==20 and [x["index"]for x in rows]==list(range(20))and [x["actual_old_R7_original_key_sha256"]for x in rows]==[x["sha256"]for x in r7["actual_new_native_keys"]],"actual original R8L new 20 native key bank, original R7 exact key ancestry and named R6")

 s=Source(encoded,q);need(s.take(0,12)==b"BLENDER-v403","actual native v403 encoded stream")
 off=12;blocks=[];data={};dna=None
 while off<s.raw[-1]:
  code,n,ptr,sd,items=struct.unpack("<4sIQII",s.take(off,24));off+=24;need(n<225_000_000 and off+n<=s.raw[-1],"bounded exact native block")
  z=(code,n,ptr,sd,items,off);blocks.append(z)
  if code==b"DATA" and ptr:data.setdefault(ptr,[]).append(z)
  if code==b"DNA1":need(dna is None,"actual one native SDNA");dna=parse_sdna(s.take(off,n))
  off+=n
  if code==b"ENDB":break
 need(off==s.raw[-1]and blocks[-1][0]==b"ENDB"and dna is not None,"actual complete native block header walk")
 wanted={(prior[i]["name"]if "name"in prior[i]else prior[i]["key"]):(i,rows[i]["sha256"])for i in indices};found={}
 for code,n,ptr,sd,items,addr in blocks:
  if code!=b"DATA"or sd>=len(dna)or dna[sd][0]!="KeyBlock":continue
  _,sz,fields=dna[sd];need(n==sz*items and items<=20,"actual bounded native KeyBlock")
  name=next(z for z in fields if z[1]=="name[64]");dp=next(z for z in fields if z[1]=="*data");ct=next(z for z in fields if z[1]=="totelem");payload=s.take(addr,n)
  for i0 in range(items):
   at=i0*sz;label=payload[at+name[2]:at+name[2]+64].split(b"\0",1)[0].decode()
   if label not in wanted:continue
   i,h=wanted[label];need(i not in found,"exact unique R7 original named source key");pp=struct.unpack_from("<Q",payload,at+dp[2])[0];count=struct.unpack_from("<i",payload,at+ct[2])[0];need(pp in data and count==q["vertices"],"actual exact R7 named native vertex addresses");matches=[s.take(z[5],z[1])for z in data[pp]if z[1]==count*12];matches=[z for z in matches if digest(z)==h];need(bool(matches)and all(z==matches[0]for z in matches),"exact actual R7 native f32 payload and original independent stock hash");found[i]=np.frombuffer(matches[0],dtype="<f4").reshape(count,3)
 need(set(found)==set(indices),"actual all requested R7 physical source keys")
 return found,{"actual_R8L_native_master_sha256":q["encoded_sha"],"actual_R8L_native_readback_sha256":q["readback_sha"],"actual_old_R6_named_key_readback_sha256":prior_m["prior_readback"]["sha256"],"actual_requested_original_key_indices":indices,"actual_exact_R8L_key_sha256":[rows[i]["sha256"]for i in indices],"actual_native_frames_decoded":len(s.decoded),"source_scope":"Exact actual separate current R8L stock source data-addressed payloads, verified original unchanged names from actual earlier R6 stock."}
