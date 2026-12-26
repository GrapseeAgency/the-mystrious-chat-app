#!/usr/bin/env python3
"""Read-only actual native R10C exact local identity and complete metadata-neutral scan; no rewrite or native launch."""
import json,hashlib,sys,struct,runpy
from pathlib import Path
Q=Path(__file__).resolve().parent;B=Q.parent.parent
sys.path.insert(0,str(B/'paired-fine-root-garden-r3-source-study'))
from selective_native_key_read import Source,parse_sdna
def dig(v):return hashlib.sha256(v).hexdigest()
def main(k):
 c=json.loads((Q/f'{k}-actual-R10C-root-crest-bark-config.json').read_bytes());pin=c['input_files'];m=B/pin['master']['path'];rb=B/pin['stock']['path'];b=m.read_bytes();r=rb.read_bytes();assert len(b)==pin['master']['pin']['bytes']and dig(b)==pin['master']['pin']['sha256']and len(r)==pin['stock']['pin']['bytes']and dig(r)==pin['stock']['pin']['sha256'];j=json.loads(r);assert j['source_unchanged']and j['master_sha256']==dig(b)and j['anatomy_in_editable']['native_new_direct_lateral_root_welds']==2
 n,desc,magic=struct.unpack_from('<IBI',b,len(b)-9);t=len(b)-17-8*n;assert desc==0 and magic==0x8f92eab1 and struct.unpack_from('<II',b,t)==(0x184d2a5e,9+8*n);rows=[struct.unpack_from('<II',b,t+8+8*i)for i in range(n)];assert sum(v[0]for v in rows)==t
 p={'encoded_bytes':len(b),'encoded_sha':dig(b),'decoded_bytes':sum(v[1]for v in rows),'frames':n,'vertices':j['anatomy_in_editable']['native_surface_vertices'],'readback_sha':dig(r)};s=Source(b,p);h=hashlib.sha256();pref=[b'/workspace/',b'/home/agent/',b'/mnt/',b'/tmp/'];hits=0;tail=b''
 for i in range(n):
  z=s.frame(i);h.update(z);v=tail+z;hits+=sum(v.count(a)for a in pref);tail=z[-16:]
 pos=12;blocks=[];dna=None
 while pos<s.raw[-1]:
  code,n,ptr,sd,items=struct.unpack('<4sIQII',s.take(pos,24));pos+=24;assert n<225_000_000 and pos+n<=s.raw[-1];blocks.append((code,n,ptr,sd,items,pos))
  if code==b'DNA1':dna=parse_sdna(s.take(pos,n))
  pos+=n
  if code==b'ENDB':break
 assert pos==s.raw[-1]and dna is not None;ui=[]
 for code,n,ptr,sd,items,pos in blocks:
  if code!=b'DATA'or sd>=len(dna)or dna[sd][0]!='FileSelectParams':continue
  name,sz,fs=dna[sd];f=next(v for v in fs if v[1]=='dir[1090]');assert n==items*sz
  for i in range(items):
   a=pos+i*sz+f[2];z=s.take(a,f[3]);ui.append({'structure':name,'field':f[1],'field_offset':a,'bytes':len(z),'sha256':dig(z),'exact_relative_neutral':z==b'//'+b'\0'*1088})
 assert hits==0 and len(ui)==1 and ui[0]['exact_relative_neutral'];q=Q/f'{k}-Actual-R10C-Native-Local-Neutral-Proof.json';o={'schema':'anuxeve.rare-tree.r10C-root-crest-weathered-bark-actual-native-neutral-identity.v1','species':k,'actual_master':p,'actual_full_decoded_sha256':h.hexdigest(),'actual_independent_stock_source_sha256':dig(r),'exact_factory_ui_relative_neutral':ui,'host_prefix_hits':hits,'scope':'Exact full decoded actual local R10C source, neutral metadata, independent native root crest and weathered bark stock readback. No rewrite, transfer or optics.'}
 with q.open('x')as f:json.dump(o,f,sort_keys=True,indent=2);f.write('\n')
 print(q.name,q.stat().st_size,dig(q.read_bytes()),flush=True)
if __name__=='__main__':main(sys.argv[1])
