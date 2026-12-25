#!/usr/bin/env python3
"""Losslessly neutralize one proven Blender factory FileSelectParams.dir field.
No native Blender, no original writes, no other changes. Ginkgo Cambial V5.1 only after an actual guarded author receipt.
"""
import argparse,hashlib,io,json,re,struct,sys
from pathlib import Path
import zstandard as zstd
NAME="Autumn-Gold-Ginkgo-Cambial-Crown-v5.1.blend"
MANIFEST_SHA="ffe48e8464b57645251ad246c9a33cc7aa6c69b4d747c2e0c2e42da0c32aa71d"
AUTH_SCHEMA="anuxeve.rare-tree-cambial-author-native-slot.ginkgo.v5.1"
CACHE_SHA="2888154105dbeaa30751b839f484ecbfc9187ae308399b39dd5234c9cd095481"
SOURCE_SHA="c505615d04b68a2f36a7980f2fb75a18e9f5af43ad304e43fbd2ba66da5ea57d"
AUTHOR_SHA="12cc17e71c7cbdde32b212a4818a6880016a7669278a91219a4b2430e543b1f4"
STOCK="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
STATE_NAME="autumn-gold-ginkgo-v51-native-state-20261225-cambial"
RECEIPT="Rare-Cambial-V51-Portable-Metadata-Receipt.json"
SCHEMA="anuxeve.rare-trees.cambial.ginkgo.v5.1.lossless-ui-portability"
FIELD=171624;FIELD_WIDTH=1090
CAP=225_000_000
PREFIXES=(b"/workspace/",b"/home/",b"/tmp/",b"/root/",b"/mnt/",b"/Users/",b"/opt/",b"/var/",b"/usr/",b"/etc/",b"/private/",b"/run/user/",b"file://")
def need(x,m):
 if not x:raise RuntimeError(m)
def dig(b):return hashlib.sha256(b).hexdigest()
def rec(b):return {"bytes":len(b),"sha256":dig(b)}
def raw_read(p,cap=CAP):
 need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=cap,"exact regular bounded source")
 return p.read_bytes()
def layout(b):
 need(len(b)<80_000_000 and b.startswith(b"\x28\xb5\x2f\xfd") and len(b)>=17,"not pinned Blender seekable Zstd")
 n,f,magic=struct.unpack_from("<IBI",b,len(b)-9)
 need(1<=n<=320 and f==0 and magic==0x8f92eab1,"unrecognized seek table")
 t=len(b)-17-8*n
 need(t>20 and struct.unpack_from("<II",b,t)==(0x184d2a5e,9+8*n),"bad seek table skippable header")
 info=[struct.unpack_from("<II",b,t+8+8*i) for i in range(n)]
 need(sum(x[0] for x in info)==t and sum(x[1] for x in info)<=CAP and all(x>0 and 0<y<=16_000_000 for x,y in info),"native frame index malformed")
 cc=rr=0;frames=[];decoded=[]
 for sec,un in info:
  enc=b[cc:cc+sec];p=zstd.get_frame_parameters(enc)
  need(p.content_size==un and not p.has_checksum and p.dict_id==0 and p.window_size<=16_000_000,"unexpected native frame settings")
  d=zstd.ZstdDecompressor().decompress(enc,max_output_size=un)
  need(len(d)==un,"decoded frame length mismatch")
  frames.append((rr,cc,enc,d));decoded.append(d);cc+=sec;rr+=un
 need(cc==t,"unbounded native frames")
 return frames,b"".join(decoded)
def sdna_field(d):
 need(d[:12]==b"BLENDER-v403","expected native Blender 64-bit little-endian v403")
 blocks=[];j=12
 while j+24<=len(d):
  code,n,old,sd,cnt=struct.unpack_from("<4sIQII",d,j);blocks.append((j,code,n,sd,cnt))
  need(j+24+n<=len(d),"truncated native block")
  j+=24+n
  if code==b"ENDB":break
 need(blocks[-1][1]==b"ENDB" and j==len(d),"native block stream must end exactly")
 z=[b for b in blocks if b[1]==b"DNA1"];need(len(z)==1,"unique SDNA")
 a,n=z[0][0],z[0][2];v=d[a+24:a+24+n];need(v[:4]==b"SDNA","bad SDNA")
 pos=4
 def strings(label):
  nonlocal pos
  need(v[pos:pos+4]==label,"SDNA label")
  pos+=4;c=struct.unpack_from("<I",v,pos)[0];pos+=4;vals=[]
  need(c<40000,"bounded SDNA string count")
  for _ in range(c):
   k=v.index(b"\0",pos);vals.append(v[pos:k].decode("ascii"));pos=k+1
  pos=(pos+3)&~3
  return vals
 names=strings(b"NAME");types=strings(b"TYPE");need(v[pos:pos+4]==b"TLEN","SDNA type length")
 pos+=4;sizes=struct.unpack_from("<"+"H"*len(types),v,pos);pos+=2*len(types);pos=(pos+3)&~3
 need(v[pos:pos+4]==b"STRC","SDNA structures")
 pos+=4;nt=struct.unpack_from("<I",v,pos)[0];pos+=4;ss=[]
 need(nt<10000,"SDNA structure cap")
 for i in range(nt):
  ti,k=struct.unpack_from("<HH",v,pos);pos+=4;fields=[]
  for _ in range(k):
   ft,fname=struct.unpack_from("<HH",v,pos);pos+=4;fields.append((ft,fname))
  ss.append((ti,fields))
 own=[b for b in blocks if b[0]+24<=FIELD<b[0]+24+b[2]]
 need(len(own)==1,"one source block owner")
 offset,code,bytes_,index,n=own[0];t,entries=ss[index]
 need(code==b"DATA" and n==1 and types[t]=="FileSelectParams" and sizes[t]==bytes_==2088,"not factory file browser state")
 off=0;matches=[]
 for ft,fn in entries:
  name=names[fn];mult=1
  for num in re.findall(r"\[(\d+)\]",name):mult*=int(num)
  width=(8 if "*" in name else sizes[ft])*mult
  if name=="dir[1090]":matches.append((offset+24+off,types[ft],width))
  off+=width
 need(off==bytes_ and matches==[(FIELD,"char",FIELD_WIDTH)],"exact SDNA field offset/width")
 return {"structure":"FileSelectParams","member":"dir[1090]","block_offset":offset,"block_sdna_index":index,"field_offset":FIELD,"field_bytes":FIELD_WIDTH}
def check_paths(raw,allowed):
 matches=[]
 for target in PREFIXES:
  matches.extend(m.start() for m in re.finditer(re.escape(target),raw))
 need(sorted(matches)==allowed,"unexpected additional host path; do not publish or replace")
 # Binary float bytes containing drive-looking punctuation are not path strings;
 # require printable multi-component path syntax.
 for m in re.finditer(rb"[A-Za-z]:[\\/](?:[A-Za-z0-9._ -]+[\\/]){1,}[A-Za-z0-9._ -]{2,}",raw):
  raise RuntimeError("coherent Windows-style local path outside known UI field")
def make(b,private_dir):
 need(zstd.__version__=="0.25.0" and zstd.ZSTD_VERSION==(1,5,7),"exact independently confirmed Zstd encoder")
 frames,d=layout(b);fc=len(frames)
 field=sdna_field(d);check_paths(d,[FIELD])
 n0=private_dir.encode("ascii")
 fld=d[FIELD:FIELD+FIELD_WIDTH]
 need(fld==n0+b"\0"*(FIELD_WIDTH-len(n0)),"only exact proven private factory directory and its zero padding")
 repl=b"//"+b"\0"*(FIELD_WIDTH-2)
 q=d[:FIELD]+repl+d[FIELD+FIELD_WIDTH:]
 need(len(q)==len(d) and d[:FIELD]==q[:FIELD] and d[FIELD+FIELD_WIDTH:]==q[FIELD+FIELD_WIDTH:],"unexpected native data difference")
 need(sdna_field(q)==field,"structural metadata map changed");check_paths(q,[])
 out=[];indices=[];changed=[]
 for i,(raw0,comp0,enc,decoded) in enumerate(frames):
  new=q[raw0:raw0+len(decoded)]
  if new!=decoded:
   need(raw0<=FIELD and FIELD+FIELD_WIDTH<=raw0+len(decoded),"UI field crossed native frame boundary")
   compressor=zstd.ZstdCompressor(level=3,threads=0,write_content_size=True,write_checksum=False)
   need(compressor.compress(decoded)==enc,"exact existing frame reproduction with pinned level-3 encoder")
   f=compressor.compress(new);changed.append({"native_frame_index":i,"original_encoded":rec(enc),"sanitized_encoded":rec(f)})
  else:f=enc
  out.append(f);indices.append((len(f),len(new)))
 need(len(changed)==1 and changed[0]["native_frame_index"]==3,"only the exact native UI-frame can change")
 table=struct.pack("<II",0x184d2a5e,9+8*len(indices))+b"".join(struct.pack("<II",x,y) for x,y in indices)+struct.pack("<IBI",len(indices),0,0x8f92eab1)
 final=b"".join(out)+table
 ff,decoded=layout(final)
 need(decoded==q and len(ff)==fc and all(f0[2]==g0[2] for i,(f0,g0) in enumerate(zip(frames,ff)) if i!=3),"compressed preservation/native full decode")
 changes=sum(x!=y for x,y in zip(d,decoded))
 result={"schema":SCHEMA,"species":"ginkgo","original_compressed":rec(b),"clean_compressed":rec(final),
         "original_decoded":rec(d),"clean_decoded":rec(decoded),"decoded_bytes_changed":changes,
         "ui_field":field,"replacement":"//","old_ui_dir_sha256":dig(n0),"native_frame_count":fc,
         "unchanged_original_encoded_frames":fc-1,"only_reencoded_frame":changed[0],"seek_table_rebuilt_for_compressed_sizes":True,
         "encoder":{"python_zstandard":"0.25.0","libzstd":"1.5.7","level":3,"single_thread":True,
                    "original_affected_frame_reproduction_exact":True},
         "non_ui_decoded_bytes_equal":True,"absolute_host_paths_remaining":0,
         "actual_source_cache_manifest_sha256":CACHE_SHA,"author_guard_sha256":AUTHOR_SHA,
         "scope":"Lossless native UI-path portability only. No authored mesh, animation, material, camera, rig, or optics modified. No native engine launched."}
 return final,result
def encode_receipt(r):return (json.dumps(r,indent=2,sort_keys=True)+"\n").encode()
def actual_source(source,stage,author_receipt,author_sha,source_sha):
 need(source.name==NAME and source.is_file() and not source.is_symlink() and source_sha==SOURCE_SHA and author_sha==AUTHOR_SHA,"exact independently pinned actual original and author receipt")
 need(author_receipt.name=="Rare-Tree-Guard-Receipt.json" and author_receipt.parent.name==STATE_NAME,"exact coordinated new author state")
 need(stage.is_dir() and not stage.is_symlink(),"actual exact sealed Ginkgo source stage")
 man=raw_read(stage/"source-manifest.json",20_000);need(dig(man)==MANIFEST_SHA,"exact published Ginkgo V5.1 closure")
 m=json.loads(man);ar=raw_read(author_receipt,20_000);need(dig(ar)==author_sha,"actual independently pinned native author")
 a=json.loads(ar);pins={k:m["files"][k]["sha256"] for k in ("botanical_geometry.py","botanical_presets.py","botanical_nodes.py","cambial_geometry.py","cambial_v51_cache.py","author_rare_tree.py","reopen_rare_tree.py")}
 for k,v in m["files"].items():
  p=stage/k;need(rec(raw_read(p,96*1024))=={"bytes":v["bytes"],"sha256":v["sha256"]},"exact sealed source member")
 o=raw_read(source,80_000_000);need(dig(o)==source_sha and a["schema"]==AUTH_SCHEMA and a["mode"]=="author" and a["species"]=="ginkgo" and a["result"]=="success" and
  a["blender_sha256"]==STOCK and a["exact_source_cache_manifest_sha256"]==CACHE_SHA and a["input_bytes_unchanged"] is True and a["source_pins"]==pins and a["outputs"][NAME]==rec(o),"actual original author/source exact")
 old_dir=str(author_receipt.parent.resolve()/"home")
 need(old_dir=="/workspace/shared/rare-trees-dec25/"+STATE_NAME+"/home","exact known author private home; no arbitrary metadata edits")
 return o,old_dir
def actor_hex(s):return isinstance(s,str) and bool(re.fullmatch("[a-f0-9]{64}",s))
def inspect(o,old_dir):
 b,j=make(o,old_dir);r=encode_receipt(j)
 items=[]
 for i,k in enumerate(range(0,len(b),6291456)):
  q=b[k:k+6291456];items.append({"file":NAME+f".part{i+1:02d}","bytes":len(q),"sha256":dig(q),
    "git_blob_sha1":hashlib.sha1(b"blob "+str(len(q)).encode()+bytes([0])+q).hexdigest()})
 v={"schema":"anuxeve.rare-tree.ginkgo-cambial-v5.1.portability-inspection","original":rec(o),"clean":rec(b),"receipt":rec(r),"metadata":j,
  "parts":items,"scope":"Only the independently proved one factory UI field; no native launch, no original write."}
 return b,r,v
def main():
 p=argparse.ArgumentParser();p.add_argument("--mode",choices=("inspect","materialize","verify"),required=True)
 for n in ("source","stage","author-receipt"):p.add_argument("--"+n,type=Path,required=True)
 p.add_argument("--source-sha",required=True);p.add_argument("--author-receipt-sha",required=True)
 p.add_argument("--expected-clean-sha");p.add_argument("--expected-receipt-sha")
 p.add_argument("--out",type=Path);p.add_argument("--verify-clean",type=Path);p.add_argument("--verify-receipt",type=Path)
 a=p.parse_args();o,old_dir=actual_source(a.source,a.stage,a.author_receipt,a.author_receipt_sha,a.source_sha);b,r,v=inspect(o,old_dir)
 if a.mode=="inspect":
  need(a.out is None and a.verify_clean is None and a.verify_receipt is None and a.expected_clean_sha is None and a.expected_receipt_sha is None,"inspection has no write destination")
 else:
  need(a.expected_clean_sha==dig(b) and a.expected_receipt_sha==dig(r),"independently inspected actual clean and receipt pins")
  if a.mode=="materialize":
   need(a.out is not None and a.out.is_dir() and not a.out.is_symlink() and not list(a.out.iterdir()) and a.out.resolve()!=a.source.parent.resolve() and a.verify_clean is None and a.verify_receipt is None,"fresh separate clean output only")
   with (a.out/NAME).open("xb") as f:f.write(b)
   with (a.out/RECEIPT).open("xb") as f:f.write(r)
   need(raw_read(a.out/NAME,80_000_000)==b and raw_read(a.out/RECEIPT,20_000)==r,"exact clean derivative and receipt readback")
  else:
   need(a.out is None and a.verify_clean is not None and a.verify_receipt is not None and a.verify_clean.name==NAME and a.verify_clean.resolve()!=a.source.resolve(),"explicit separate clean artifact and receipt")
   need(raw_read(a.verify_clean,80_000_000)==b and raw_read(a.verify_receipt,20_000)==r,"independently replayed exact clean artifact")
 need(raw_read(a.source,80_000_000)==o,"original unchanged")
 print(json.dumps(v,sort_keys=True,indent=2))
if __name__=="__main__":main()
