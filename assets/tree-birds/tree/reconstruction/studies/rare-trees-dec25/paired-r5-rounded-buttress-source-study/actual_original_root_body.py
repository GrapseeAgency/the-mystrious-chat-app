"""Read exact original pre-burial root ring body, not regenerated geometry.
Ginkgo uses the independently verified exact original native source cache.
Sweetgum addresses original native V4 clean KeyBlock bytes against the
earlier grounded source's exact old-key hash witness. Original masters read
only; no native launch.
"""
from pathlib import Path
import hashlib,json,struct
import numpy as np
from root_r4_actual_section_read import B,R3
def sha(b):return hashlib.sha256(b).hexdigest()
def read_original(species,indices):
 p=R3[species];ground=B/"grounded-cambial-pair-v52-v41-source";pr=(ground/p["proof"]).read_bytes();assert sha(pr)==p["proof_sha"];proof=json.loads(pr)
 expected={i:r["old_key_sha256"] for i,r in enumerate(proof["keys"])}
 if species=="ginkgo":
  cache=B/p["cache"];mb=(cache/"Exact-Ginkgo-Cambial-Cache-Manifest.json").read_bytes();assert sha(mb)==proof["existing_cache_sha256"]
  m=json.loads(mb);out={}
  for i in indices:
   n=proof["keys"][i]["key"];b=(cache/n).read_bytes();v=m["members"][n];assert len(b)==v["bytes"] and sha(b)==v["sha256"]==expected[i];out[i]=np.frombuffer(b,"<f4").reshape(p["vertices"],3)
  return out,{"actual_earlier_native_wood_key_witness_sha256":p["proof_sha"],"actual_exact_original_key_sha256s":[expected[i] for i in indices],"actual_original_cache_manifest_sha256":sha(mb),"scope":"Exact independently witnessed prior actual source key bytes; no regenerated geometry."}
 from selective_native_key_read import Source,parse_sdna
 pin={"encoded_bytes":34353187,"encoded_sha":"ee4547f1bf104ca9c6613f79e2ad62ade1256e322875e9013457152b1835481b","decoded_bytes":109270733,"frames":151,"vertices":290447}
 master=B/"american-sweetgum-v4-cambial-clean"/"American-Sweetgum-Cambial-Crown-v4.blend";b=master.read_bytes();assert proof["old_master_sha256"]==pin["encoded_sha"]
 s=Source(b,pin);assert s.take(0,12)==b"BLENDER-v403";off=12;blocks=[];data={};dna=None
 while off<s.raw[-1]:
  code,n,ptr,sd,items=struct.unpack("<4sIQII",s.take(off,24));off+=24;assert n<225_000_000 and off+n<=s.raw[-1]
  row=(code,n,ptr,sd,items,off);blocks.append(row)
  if code==b"DATA" and ptr:data.setdefault(ptr,[]).append(row)
  if code==b"DNA1":dna=parse_sdna(s.take(off,n))
  off+=n
  if code==b"ENDB":break
 assert off==s.raw[-1] and dna is not None
 # Exact original native key names and the earlier successful native
 # grounded author's old-key proof, not assumed source coordinate arrays.
 age=[float(q["key"][9:-6].replace("p",".")) for q in proof["keys"]]
 names={("Basis | living nursery stem" if i==0 else f"Age {i:02d} | {age[i]:.3f} structural envelope"):(i,expected[i]) for i in indices}
 found={}
 for code,n,ptr,sd,items,off in blocks:
  if code!=b"DATA" or sd>=len(dna) or dna[sd][0]!="KeyBlock":continue
  _,sz,fields=dna[sd];assert n==sz*items and items<=20
  name=next(q for q in fields if q[1]=="name[64]");dp=next(q for q in fields if q[1]=="*data");ct=next(q for q in fields if q[1]=="totelem")
  a=s.take(off,n)
  for k in range(items):
   base=k*sz;label=a[base+name[2]:base+name[2]+64].split(b"\0",1)[0].decode("utf-8")
   if label not in names:continue
   i,h=names[label];assert i not in found;pp=struct.unpack_from("<Q",a,base+dp[2])[0];cnt=struct.unpack_from("<i",a,base+ct[2])[0];assert pp in data and cnt==pin["vertices"]
   q=[s.take(r[5],r[1]) for r in data[pp] if r[1]==cnt*12];v=[z for z in q if sha(z)==h];assert v and all(z==v[0] for z in v);found[i]=np.frombuffer(v[0],"<f4").reshape(cnt,3)
 assert set(found)==set(indices)
 return found,{"actual_original_native_master_sha256":pin["encoded_sha"],"actual_earlier_native_wood_key_witness_sha256":p["proof_sha"],"actual_exact_original_key_sha256s":[expected[i] for i in indices],"actual_native_frames_decoded":len(s.decoded),"scope":"Exact actual original native V4 KeyBlock-address payloads matching prior exact native grounded author source witness; no regeneration."}
