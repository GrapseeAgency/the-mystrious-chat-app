"""Prepare an additive, metadata-neutral copy of an exact V2.2 Blender source.
Never runs Blender or edits the original; only the single verified FileSelectParams.dir
field value (a UI file-browser directory) may be zeroed. No geometry or animation changes.
"""
import argparse,hashlib,json,re,struct,math
from pathlib import Path
import zstandard as z
p=argparse.ArgumentParser();p.add_argument("--input",required=True);p.add_argument("--sha256",required=True);p.add_argument("--output-dir",required=True)
a=p.parse_args();src=Path(a.input);out=Path(a.output_dir)
NAME={"Rhododendron-Arboreum-Crimson-Corymb-v2.2-Root-Bark.blend":"rhododendron-arboreum","Camellia-Japonica-Winter-Rose-v2.2-Root-Bark.blend":"camellia-japonica"}
def need(x,m):
 if not x:raise RuntimeError(m)
def sha_bytes(b):return hashlib.sha256(b).hexdigest()
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def raw(p):
 with p.open('rb') as f:
  with z.ZstdDecompressor().stream_reader(f) as r:
   chunks=[];total=0
   while True:
    b=r.read(1024*1024)
    if not b:break
    total+=len(b);need(total<=256*1024**2,"unexpected large decompressed Blender file");chunks.append(b)
 return b''.join(chunks)
need(src.is_file() and not src.is_symlink() and src.name in NAME and digest(src)==a.sha256,"unexpected pinned native source")
need(out.parent.is_dir() and not out.exists(),"fresh derivative directory required")
before=raw(src);need(before[:12]==b'BLENDER-v403',"unsupported Blender header/layout")
expected=(str(src.parent.parent/"native-v22-root-bark-state"/"home")).encode()
need(before.count(b'/workspace/')==1 and before.count(expected)==1,"expected exactly one known private factory browsing directory")
need(not any(x in before for x in (b'/home/',b'/tmp/',b'/root/',b'/mnt/',b'/var/',b'file://')),"unexpected second path-like value")
hit_offset=before.index(expected)
# Strict parse Blender 64-bit little-endian BHeads and its own SDNA.
pos=12;hit=None;dna=None;end_ok=False
while pos+24<=len(before):
 code,ln,old,s,n=struct.unpack_from('<4siQii',before,pos);x=pos+24;y=x+ln
 need(ln>=0 and y<=len(before),"invalid BHead size")
 if x<=hit_offset<y:hit=(code,ln,s,n,x,hit_offset-x)
 if code==b'DNA1':need(dna is None,"duplicate SDNA");dna=before[x:y]
 if code==b'ENDB':end_ok=(y==len(before));break
 pos=y
need(hit and dna and end_ok,"missing Blender BHead or SDNA")
def align4(n):return (n+3)&~3
def strings(ptr,tag):
 need(dna[ptr:ptr+4]==tag,"invalid SDNA "+repr(tag));k=struct.unpack_from('<i',dna,ptr+4)[0];ptr+=8;v=[]
 for _ in range(k):
  end=dna.index(b'\0',ptr);v.append(dna[ptr:end].decode('ascii','strict'));ptr=end+1
 return v,align4(ptr)
need(dna[:4]==b'SDNA',"bad SDNA header")
names,ptr=strings(4,b'NAME');types,ptr=strings(ptr,b'TYPE')
need(dna[ptr:ptr+4]==b'TLEN',"bad TLEN");ptr+=4;lens=struct.unpack_from('<'+'H'*len(types),dna,ptr);ptr=align4(ptr+2*len(types))
need(dna[ptr:ptr+4]==b'STRC',"bad STRC");tot=struct.unpack_from('<i',dna,ptr+4)[0];ptr+=8;defs=[]
for _ in range(tot):
 typ,nf=struct.unpack_from('<HH',dna,ptr);ptr+=4;fields=[]
 for __ in range(nf):
  ti,ni=struct.unpack_from('<HH',dna,ptr);ptr+=4;fields.append((ti,ni))
 defs.append((typ,fields))
code,ln,k,n,start,rel=hit;typ,fields=defs[k];need(code==b'DATA' and n==1 and ln==lens[typ] and types[typ]=='FileSelectParams',"path not in exact FileSelectParams metadata")
current=0;field=None
for ti,ni in fields:
 name=names[ni];count=math.prod(int(x) for x in re.findall(r'\[(\d+)\]',name));size=(8 if '*' in name else lens[ti])*count
 if current<=rel<current+size:field=(types[ti],name,current,size)
 current+=size
need(current==lens[typ] and field==('char','dir[1090]',96,1090) and rel==96,"path not at FileSelectParams.dir field start")
field_raw=before[hit_offset:hit_offset+1090]
need(field_raw[:len(expected)]==expected and not any(field_raw[len(expected):]),"factory field has nonzero additional content or noncanonical string")
after=before[:hit_offset]+b'\0'*len(expected)+before[hit_offset+len(expected):]
need(len(after)==len(before) and after[:hit_offset]==before[:hit_offset] and after[hit_offset+len(expected):]==before[hit_offset+len(expected):],"raw data changed outside exact metadata field value")
need(not any(x in after for x in (b'/workspace/',b'/home/',b'/tmp/',b'/root/',b'/mnt/',b'/var/',b'file://')),"private path remains")
out.mkdir(mode=0o700);target=out/src.name
# Stock Blender 4.3.2 accepts Zstandard-compressed .blend streams. Native reopen is a separate step.
c=z.ZstdCompressor(level=5,write_content_size=True,write_checksum=True)
with target.open('xb') as f:f.write(c.compress(after))
back=raw(target);need(back==after,"derivative raw readback mismatch")
need(digest(src)==a.sha256,"original changed")
rec={"species":NAME[src.name],"operation":"One verified UI factory-browse FileSelectParams.dir value neutralized, no native model edits","source_file":src.name,
 "source_bytes":src.stat().st_size,"source_sha256":a.sha256,"source_raw_bytes":len(before),"source_raw_sha256":sha_bytes(before),
 "derivative_file":target.name,"derivative_bytes":target.stat().st_size,"derivative_sha256":digest(target),"derivative_raw_bytes":len(back),"derivative_raw_sha256":sha_bytes(back),
 "sdna_structure":"FileSelectParams","sdna_field":"char dir[1090]","field_offset":rel,"field_size":1090,"absolute_raw_offset":hit_offset,"cleared_value_bytes":len(expected),
 "raw_equal_outside_exact_value":True,"original_retained":True,"private_path_scan_clear":True,"native_reopen_pending":True,"scope":"Byte-level neutral source copy, no native rebuild, render, or app integration."}
(out/'metadata-neutralization-receipt.json').write_text(json.dumps(rec,indent=2)+'\n')
print("SEALED_NEUTRAL_METADATA_SOURCE",json.dumps(rec))
