"""Actual local R7 native source identity, exact metadata and source key pins.
Read-only stock source; no native launch or binary transfer.
"""
import hashlib,json,struct,sys,re
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent
sys.path[:0]=[str(B/"paired-fine-root-garden-r3-source-study")]
from selective_native_key_read import Source,parse_sdna,extract_keys
CFG={}
def configure(k):
 from prepare_r7_exact_broad_foot_optics import ACTUAL
 q=ACTUAL[k];m=json.loads((P/k/"source-handoff-manifest.json").read_bytes());a=B/(q["dir"]+"-native-author-first");rb=B/(q["dir"]+"-native-reopen-first")/"Native-Lifecycle-Readback.json";p=json.loads((B/"paired-native-r7-grounded-trunk-flare-source-study"/"source-manifest.json").read_bytes())["species"][k];assert m["actual_native_master"]=={"bytes":q["master"][0],"sha256":q["master"][1]} and hashlib.sha256(rb.read_bytes()).hexdigest()==m["actual_native_stock"]["sha256"]
 CFG[k]={"author":a.name,"reopen":rb.parent.name,"name":p["new_master_name"],"bytes":q["master"][0],"sha":q["master"][1],"rb":m["actual_native_stock"]["sha256"],"vertices":529964 if k=="ginkgo"else 290447}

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
 return {"schema":"anuxeve.rare-tree.r7-broad-foot-actual-native-local-neutral-identity.v1","species":k,"actual_master":p,"actual_full_decoded_sha256":h.hexdigest(),"exact_factory_ui_relative_neutral":ui,"host_prefix_hits":hits,"actual_independent_stock_source_sha256":p["readback_sha"],"scope":"Actual exact local native editable fully decoded and factory UI metadata relative. No rewrite, transfer, native launch or visual acceptance."}
if __name__=="__main__":
 k=sys.argv[1];configure(k);j=scan(k);q=P/k/"Actual-R7-Native-Local-Neutral-Proof.json"
 with q.open("x")as f:json.dump(j,f,sort_keys=True,indent=2);f.write("\n")
 print(q.name,dig(q.read_bytes()),flush=True)
