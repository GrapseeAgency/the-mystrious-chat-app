#!/usr/bin/env python3
"""Lossless Blender seekable ZSTD pack and at most 3 exact 6 MiB Git members.
Only existing exact clean B1 raw scene; no Blender invocation or geometry edit.
"""
import hashlib,json,struct,sys
from pathlib import Path
import zstandard as z
ROOT=Path(__file__).resolve().parents[1]
NAME='Rising-Sun-Redbud-Crown-Continuity-B1'
ORIGINAL='b5f1f829bc3e4fb3257cc7b05768638444060085dee85de8751846d0b858d74d'
CLEAN='938d290e5ae8742ab5e5ba85a45ab6ec394f34502a55b0ee3853c78131665f56'
META='914c89edac456c1f519ef8ab6102b66b6557fb8d5621b52e83541f3e3e1f3ec0'
SOURCE='be3ec9b9435f6c3941c0689c02b34e1a9a887acfb88ee8a0d420fdeda27f3773'
AUTHOR='e0ba95f37254b59380e686e3501342b804163a2580ff70f4f0fea1339a33ebc7'
RAW_BYTES=38238348;PART=6*1024**2
ZMAGIC=b'\x28\xb5\x2f\xfd'; SKIP=0x184D2A5E;SEEK=0x8F92EAB1
def need(b,m):
 if not b:raise RuntimeError(m)
def sha(x):return hashlib.sha256(x).hexdigest()
def read(p):
 need(p.is_file() and not p.is_symlink(),'regular exact source needed')
 return p.read_bytes()
def seek_rows(blob):
 need(blob.startswith(ZMAGIC) and len(blob)>=25,'invalid ZSTD file')
 n,flags,magic=struct.unpack_from('<IBI',blob,len(blob)-9)
 need(0<n<8192 and flags==0 and magic==SEEK,'wrong Blender seekable format')
 index=len(blob)-9-8*n-8
 sk,size=struct.unpack_from('<II',blob,index)
 need(sk==SKIP and size==8*n+9,'seek table mismatch')
 rows=[list(struct.unpack_from('<II',blob,index+8+8*i)) for i in range(n)]
 need(sum(x[0] for x in rows)==index and all(c>0 and d>0 for c,d in rows),'bad compressed seek span')
 return rows,index
def unpack(blob):
 rows,index=seek_rows(blob)
 need(sum(r[1] for r in rows)==RAW_BYTES,'wrong decoded total')
 out=[];pos=0
 for c,d in rows:
  raw=z.ZstdDecompressor().decompress(blob[pos:pos+c],max_output_size=d,allow_extra_data=False)
  need(len(raw)==d,'truncated frame')
  out.append(raw);pos+=c
 need(pos==index,'incomplete decode')
 return b''.join(out),rows
def main():
 need(len(sys.argv)==2 and sys.argv[1] in ('pack','verify'),'pack or verify')
 need(z.__version__=='0.25.0' and ROOT.name=='revision-b1' and ROOT.parent.name=='rising-sun-redbud','exact supported editor revision/codec')
 manifest=read(ROOT/'SOURCE-CHECKPOINT-B1.json');need(sha(manifest)==SOURCE,'exact author source manifest')
 for f,row in json.loads(manifest)['files'].items():need(sha(read(ROOT/f))==row['sha256'],'source closure member changed')
 orig=ROOT/'deliver'/(NAME+'.blend');author=ROOT/'deliver'/(NAME+'.author.json')
 rawpath=ROOT/'sanitized-v1'/(NAME+'.portable.blend');meta=ROOT/'sanitized-v1'/(NAME+'.metadata-only.json')
 old=read(orig);raw=read(rawpath);meta_bytes=read(meta)
 need(sha(old)==ORIGINAL and sha(read(author))==AUTHOR and len(raw)==RAW_BYTES and sha(raw)==CLEAN and sha(meta_bytes)==META,'exact author, clean derivative and metadata-only linkage required')
 need(raw.startswith(b'BLENDER-v403') and not any(x in raw for x in (b'/workspace/',b'/root/',b'/home/',b'/tmp/',b'\\Users\\')),'clean machine paths expected')
 initial_rows,_=seek_rows(old);need(sum(v[1] for v in initial_rows)==RAW_BYTES,'original seekable decoded length changed')
 # Re-prove that only the exact known native FileSelectParams 1090-byte field
 # can differ, on the full original decoded byte stream.
 original_decoded,_=unpack(old);m=json.loads(meta_bytes);x=m['changes'][0];offset=x['offset'];end=offset+1090
 need(len(m['changes'])==1 and x['block']=='FileSelectParams' and x['field']=='dir[1090]' and x['beforeLength']==92
      and sha(original_decoded)==m['originalDecodedSHA256'] and raw[:offset]==original_decoded[:offset] and raw[end:]==original_decoded[end:]
      and raw[offset:end]==bytes(1090) and sum(a!=b for a,b in zip(raw,original_decoded))==92,'metadata-only proof discrepancy')
 out=ROOT/'compressed-portable-v1';parts=out/'parts'
 need(out.is_dir() and parts.is_dir() and not out.is_symlink() and not parts.is_symlink(),'isolated exact fresh directory')
 packed=out/(NAME+'.portable.blend');receipt=out/(NAME+'.parts-receipt.json')
 if sys.argv[1]=='pack':
  need(not packed.exists() and not receipt.exists() and not packed.is_symlink() and not receipt.is_symlink() and not any(parts.iterdir()),'fresh additive outputs required')
  c=z.ZstdCompressor(level=12,threads=0,write_checksum=True,write_content_size=True).compress(raw)
  # Exact 25-byte standard ZSTD native seek table from stock .blend format.
  blob=c+struct.pack('<IIIIIBI',SKIP,17,len(c),RAW_BYTES,1,0,SEEK)
  decoded,rr=unpack(blob)
  need(decoded==raw and 0<len(blob)<=3*PART,'compression or part count guard')
  with packed.open('xb') as f:f.write(blob)
  for i,k in enumerate(range(0,len(blob),PART),1):
   q=parts/(NAME+'.portable.blend.part%02d'%i)
   with q.open('xb') as f:f.write(blob[k:k+PART])
 blob=read(packed);decoded,rr=unpack(blob)
 need(decoded==raw and sha(decoded)==CLEAN,'full decoded data mismatch')
 fs=sorted(parts.iterdir());need(1<=len(fs)<=3,'wrong part count')
 joined=[];rows=[];position=0
 for i,p in enumerate(fs,1):
  data=read(p);need(p.name==NAME+'.portable.blend.part%02d'%i and 0<len(data)<=PART,'part order/size')
  rows.append({'name':p.name,'bytes':len(data),'sha256':sha(data),'offset':position});position+=len(data);joined.append(data)
 rebuilt=b''.join(joined)
 need(rebuilt==blob and unpack(rebuilt)[0]==raw,'part reassembly failed complete decoded byte identity')
 need(sha(read(orig))==ORIGINAL and sha(read(rawpath))==CLEAN and sha(read(meta))==META and sha(read(author))==AUTHOR,'prior artifacts altered')
 report={'sourceManifestSHA256':SOURCE,'authorReceiptSHA256':AUTHOR,'originalNativeSHA256':ORIGINAL,
  'metadataOnlyReceiptSHA256':META,'originalDecodedSHA256':sha(original_decoded),'cleanRawSHA256':CLEAN,'cleanRawBytes':RAW_BYTES,
  'uiBytesChanged':92,'everythingOutsideFileBrowserPathFieldByteIdentical':True,'compressedSHA256':sha(blob),'compressedBytes':len(blob),
  'encoder':'zstandard 0.25.0 level12 checksum/content size; native seek table descriptor 0','seekRows':rr,
  'maximumPartSizeBytes':PART,'partCount':len(rows),'parts':rows,'completePartReassemblyAndDecodedBytesExact':True,
  'nativeReopenPerformed':False,'originalPreserved':True}
 if sys.argv[1]=='pack':
  with receipt.open('x') as f:json.dump(report,f,sort_keys=True,indent=2);f.write('\n')
 else:need(json.loads(read(receipt))==report,'prior part receipt mismatch')
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
