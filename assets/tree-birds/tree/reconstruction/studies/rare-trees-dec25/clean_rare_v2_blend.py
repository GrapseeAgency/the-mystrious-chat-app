#!/usr/bin/env python3
"""Losslessly neutralize one proven Blender factory FileSelectParams.dir field.
No native Blender, no original writes, no other changes. Exact two V2 master inputs only.
"""
import argparse,hashlib,io,json,re,struct,sys
from pathlib import Path
import zstandard as zstd
NAMES={
 "sweetgum":("American-Sweetgum-The-First-Star-Opens-v2.blend","american-sweetgum-v2",
  7708577,"633ee9b9b3bd330d7279c07120fbbbe07ad7f2341573c11cbf3cec689c4513cb",
  29929825,"f0ee8f4284c14f38380e9c4618df76ed81cb7c360d8076c672f7919962c66509",30),
 "ginkgo":("Autumn-Gold-Ginkgo-Short-Shoots-Clear-Light-v2.blend","autumn-gold-ginkgo-v2",
  9799520,"92a298c4fc6c4fec06e77738f5ee56a53c73f58e1f7748b1256ccb1d63f6a1d9",
  37833499,"856a87bf4ee331adeb25106bb91ebab9eeed3213be2be81f8334c4fb97166839",35)}
RECEIPT="Rare-V2-Portable-Metadata-Receipt.json"
SCHEMA="anuxeve.rare-trees.v2.lossless-ui-portability"
FIELD=171624;FIELD_WIDTH=1090
CAP=80_000_000
PREFIXES=(b"/workspace/",b"/home/",b"/tmp/",b"/root/",b"/mnt/",b"/Users/",b"/opt/",b"/var/",b"/usr/",b"/etc/",b"/private/",b"/run/user/",b"file://")
def need(x,m):
 if not x:raise RuntimeError(m)
def dig(b):return hashlib.sha256(b).hexdigest()
def rec(b):return {"bytes":len(b),"sha256":dig(b)}
def raw_read(p,cap=CAP):
 need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=cap,"exact regular bounded source")
 return p.read_bytes()
def layout(b):
 need(len(b)<20_000_000 and b.startswith(b"\x28\xb5\x2f\xfd") and len(b)>=17,"not pinned Blender seekable Zstd")
 n,f,magic=struct.unpack_from("<IBI",b,len(b)-9)
 need(1<=n<=100 and f==0 and magic==0x8f92eab1,"unrecognized seek table")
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
def make(kind,b):
 name,folder,cz,cs,dz,ds,fc=NAMES[kind]
 need(rec(b)=={"bytes":cz,"sha256":cs},"wrong exact authored compressed master")
 need(zstd.__version__=="0.25.0" and zstd.ZSTD_VERSION==(1,5,7),"exact independently confirmed Zstd encoder")
 frames,d=layout(b);need(len(frames)==fc and rec(d)=={"bytes":dz,"sha256":ds},"wrong native decoded source")
 field=sdna_field(d);check_paths(d,[FIELD])
 n0=(f"/workspace/shared/rare-trees-dec25/{folder}-author-state-20261225/home").encode("ascii")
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
 result={"schema":SCHEMA,"species":kind,"original_compressed":rec(b),"clean_compressed":rec(final),
         "original_decoded":rec(d),"clean_decoded":rec(decoded),"decoded_bytes_changed":changes,
         "ui_field":field,"replacement":"//","old_ui_dir_sha256":dig(n0),"native_frame_count":fc,
         "unchanged_original_encoded_frames":fc-1,"only_reencoded_frame":changed[0],"seek_table_rebuilt_for_compressed_sizes":True,
         "encoder":{"python_zstandard":"0.25.0","libzstd":"1.5.7","level":3,"single_thread":True,
                    "original_affected_frame_reproduction_exact":True},
         "non_ui_decoded_bytes_equal":True,"absolute_host_paths_remaining":0,
         "scope":"Lossless native UI-path portability only. No authored mesh, animation, material, camera, rig, or optics modified. No native engine launched."}
 return final,result
def encode_receipt(r):return (json.dumps(r,indent=2,sort_keys=True)+"\n").encode()
def verify_pair(kind,source,clean,receipt):
 original=raw_read(source);wanted,m=make(kind,original);b=raw_read(clean)
 need(b==wanted and raw_read(receipt,20_000)==encode_receipt(m),"clean master or audited receipt differs from exact deterministic output")
 return m
def main():
 p=argparse.ArgumentParser();p.add_argument("--species",choices=tuple(NAMES),required=True);p.add_argument("--source",type=Path,required=True)
 p.add_argument("--out",type=Path);p.add_argument("--verify-clean",type=Path);p.add_argument("--verify-receipt",type=Path)
 a=p.parse_args();name=NAMES[a.species][0]
 need(a.source.name==name,"exact original author basename")
 if a.verify_clean is not None:
  need(a.out is None and a.verify_receipt is not None and a.verify_clean.name==name and a.verify_clean.resolve()!=a.source.resolve(),"separate exact clean master")
  j=verify_pair(a.species,a.source,a.verify_clean,a.verify_receipt)
 else:
  need(a.out is not None and a.verify_receipt is None and a.out.is_dir() and not a.out.is_symlink() and not list(a.out.iterdir()) and
       a.source.resolve().parent!=a.out.resolve(),"empty separate clean output")
  before=raw_read(a.source);b,j=make(a.species,before)
  dest=a.out/name
  with dest.open("xb") as f:f.write(b)
  with (a.out/RECEIPT).open("xb") as f:f.write(encode_receipt(j))
  need(raw_read(a.source)==before and verify_pair(a.species,a.source,dest,a.out/RECEIPT)==j,"original/clean pair or receipt readback failed")
 print(json.dumps({"species":a.species,"clean":j["clean_compressed"],"receipt":rec(encode_receipt(j)),"decoded_delta":j["decoded_bytes_changed"]},sort_keys=True))
if __name__=="__main__":main()
