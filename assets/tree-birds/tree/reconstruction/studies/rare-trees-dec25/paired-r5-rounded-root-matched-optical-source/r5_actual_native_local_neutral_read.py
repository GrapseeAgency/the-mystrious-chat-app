"""Actual local R5 native source identity, exact metadata and source key pins.
Read-only stock source; no native launch or binary transfer.
"""
import hashlib,json,struct,sys,re
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent
sys.path[:0]=[str(B/"paired-fine-root-garden-r3-source-study")]
from selective_native_key_read import Source,parse_sdna,extract_keys
CFG={'ginkgo': {'author': 'autumn-gold-ginkgo-v52r5-rounded-root-bodies-native-author-first', 'reopen': 'autumn-gold-ginkgo-v52r5-rounded-root-bodies-native-reopen-exact-scene-id-first', 'name': 'Autumn-Gold-Ginkgo-Rounded-Root-Bodies-v5.2r5.blend', 'bytes': 72115862, 'sha': '543a057960a4078ffee219d9c6519d8b7e45383f19030f349b004380f896c8aa', 'rb': '6ab8e1534d87da86c432dc933cb741b4f2699b1aaed53d133b956680401dd13b', 'vertices': 529964}, 'sweetgum': {'author': 'american-sweetgum-v41r5-rounded-root-bodies-native-author-first', 'reopen': 'american-sweetgum-v41r5-rounded-root-bodies-native-reopen-exact-scene-id-first', 'name': 'American-Sweetgum-Rounded-Root-Bodies-v4.1r5.blend', 'bytes': 47818500, 'sha': '625a90e9f5204d446470f1beeaa9828cdb56123c033b730a6e5c0e1d67b46cdd', 'rb': '89975edb0235bc876e11646a2492457de9e36e97e4160b24c1ff98193766ee8e', 'vertices': 290447}}
def dig(b):return hashlib.sha256(b).hexdigest()
def pin(k):
 q=CFG[k];m=B/q["author"]/q["name"];rb=B/q["reopen"]/"Native-Lifecycle-Readback.json";b=m.read_bytes();assert len(b)==q["bytes"] and dig(b)==q["sha"] and dig(rb.read_bytes())==q["rb"]
 n,desc,magic=struct.unpack_from("<IBI",b,len(b)-9);t=len(b)-17-8*n;assert desc==0 and magic==0x8f92eab1 and struct.unpack_from("<II",b,t)==(0x184d2a5e,9+8*n)
 rows=[struct.unpack_from("<II",b,t+8+8*j)for j in range(n)];assert sum(v[0] for v in rows)==t
 p={"encoded_bytes":len(b),"encoded_sha":q["sha"],"decoded_bytes":sum(v[1] for v in rows),"frames":n,"vertices":q["vertices"],"readback_sha":q["rb"]}
 return m,rb,b,p
def scan(k):
 m,rb,b,p=pin(k);s=Source(b,p);h=hashlib.sha256();prefix=[b"/workspace/",b"/home/agent/",b"/mnt/",b"/tmp/"];hits=0;tail=b""
 for i in range(p["frames"]):
  z=s.frame(i);h.update(z);v=tail+z;hits+=sum(v.count(a) for a in prefix);tail=z[-16:]
 pos=12;blocks=[];dna=None
 while pos<s.raw[-1]:
  code,n,ptr,sd,items=struct.unpack("<4sIQII",s.take(pos,24));pos+=24;assert n<225_000_000 and pos+n<=s.raw[-1]
  blocks.append((code,n,ptr,sd,items,pos))
  if code==b"DNA1":dna=parse_sdna(s.take(pos,n))
  pos+=n
  if code==b"ENDB":break
 assert pos==s.raw[-1] and dna is not None
 ui=[]
 for code,n,ptr,sd,items,pos in blocks:
  if code!=b"DATA" or sd>=len(dna) or dna[sd][0]!="FileSelectParams":continue
  name,sz,fs=dna[sd];f=next(v for v in fs if v[1]=="dir[1090]");assert n==items*sz
  for i in range(items):
   t=pos+i*sz+f[2];raw=s.take(t,f[3]);ui.append({"structure":name,"field":f[1],"field_offset":t,"bytes":len(raw),"sha256":dig(raw),"exact_relative_neutral":raw==b"//"+b"\0"*1088})
 assert hits==0 and len(ui)==1 and ui[0]["exact_relative_neutral"]
 return {"schema":"anuxeve.rare-tree.r5-actual-native-local-neutral-identity.v1","species":k,"actual_master":p,"actual_full_decoded_sha256":h.hexdigest(),"exact_factory_ui_relative_neutral":ui,"host_prefix_hits":hits,"actual_independent_stock_source_sha256":p["readback_sha"],"scope":"Actual exact local native editable fully decoded and factory UI metadata relative. No rewrite, transfer, native launch or visual acceptance."}
if __name__=="__main__":
 j={k:scan(k) for k in CFG};q=P/"Paired-R5-Actual-Native-Local-Neutral-Proof.json"
 with q.open("x") as f:json.dump(j,f,sort_keys=True,indent=2)
 print(q.name,dig(q.read_bytes()),flush=True)
