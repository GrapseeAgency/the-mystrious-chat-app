#!/usr/bin/env python3
"""Exact standard Blender seekable ZSTD neutral C1 (one native .blend, no ZIP)."""
from pathlib import Path
import hashlib,json,struct,sys
import zstandard as z
ROOT=Path(__file__).resolve().parents[1];N='Rising-Sun-Redbud-Cambial-Continuity-C1'
ORIGINAL='0b5ea84244cbde7dfb7d3df9411b4625e4d8e93fe06ad9a39261ea1b243632e4'
RAW='62f4cbc8f00805ea89b76c47abe2eb32f28bd8771044c4fc8838695ef7d1a4d1';L=58970722
META='c5e3e3665c812624fdd359e2fc6c888112d1e90265557b4a064e7251efeb6eb2';SRC='e7ff0485096240f97cb6ebb43f7086828335ab4447d87d9378554a99eb5fbbd5';AUTHOR='5d4d789e182ab2ef6089b5e6bc0c713cac82e89587303553fb2eb87edc00f2d4'
ZMAGIC=b'\x28\xb5\x2f\xfd';SKIP=0x184D2A5E;SEEK=0x8F92EAB1

def need(b,m):
 if not b:raise RuntimeError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
 need(p.is_file() and not p.is_symlink(),'regular sealed input');return p.read_bytes()
def seek_rows(b):
 need(b.startswith(ZMAGIC) and len(b)>=25,'stock seekable ZSTD')
 n,flags,magic=struct.unpack_from('<IBI',b,len(b)-9);need(0<n<8192 and flags==0 and magic==SEEK,'stock Blender seek descriptor and footer')
 i=len(b)-9-8*n-8;skip,size=struct.unpack_from('<II',b,i);need(skip==SKIP and size==8*n+9,'seek skippable header')
 rows=[list(struct.unpack_from('<II',b,i+8+8*j)) for j in range(n)];need(sum(c for c,d in rows)==i and sum(d for c,d in rows)==L and all(c>0 and d>0 for c,d in rows),'exact decoded bounds')
 return rows,i

def unpack(b):
 rows,end=seek_rows(b);parts=[];p=0
 for c,d in rows:
  r=z.ZstdDecompressor().decompress(b[p:p+c],max_output_size=d,allow_extra_data=False);need(len(r)==d,'decoded ZSTD length');parts.append(r);p+=c
 need(p==end,'entire stream consumed');return b''.join(parts),rows

def main():
 need(len(sys.argv)==2 and sys.argv[1] in ('pack','verify') and z.__version__=='0.25.0','exact supported source operation and codec')
 need(ROOT.name=='revision-c1-cambial' and ROOT.parent.name=='rising-sun-redbud','exact isolated C1')
 m=read(ROOT/'SOURCE-CHECKPOINT-C1.json');need(sha(m)==SRC,'sealed C1 source manifest')
 for n,r in json.loads(m)['files'].items():q=read(ROOT/n);need(len(q)==r['bytes'] and sha(q)==r['sha256'],'source closure changed')
 orig=ROOT/'deliver'/(N+'.blend');author=ROOT/'deliver'/(N+'.author.json');rawpath=ROOT/'sanitized-v1'/(N+'.portable.blend');meta=ROOT/'sanitized-v1'/(N+'.metadata-only.json')
 old=read(orig);raw=read(rawpath);mb=read(meta);need(len(old)==31159187 and sha(old)==ORIGINAL and sha(read(author))==AUTHOR and len(raw)==L and sha(raw)==RAW and sha(mb)==META,'exact native lineage/neutral bytes')
 old_raw,_=unpack(old);r=json.loads(mb);x=r['changes'][0];i=x['offset'];j=i+1090
 need(len(r['changes'])==1 and x['block']=='FileSelectParams' and x['field']=='dir[1090]' and x['beforeLength']==100 and i==171816 and sha(old_raw)==r['originalDecodedSHA256'] and raw[:i]==old_raw[:i] and raw[j:]==old_raw[j:] and raw[i:j]==bytes(1090) and sum(a!=b for a,b in zip(raw,old_raw))==100,'only exact UI field may differ')
 need(raw.startswith(b'BLENDER-v403') and not any(k in raw for k in (b'/workspace/',b'/root/',b'/home/',b'/tmp/',b'\\Users\\')),'neutral native raw')
 out=ROOT/'compressed-portable-v1';need(out.is_dir() and not out.is_symlink(),'isolated compact output')
 packed=out/(N+'.portable.blend');receipt=out/(N+'.compression-only.json')
 if sys.argv[1]=='pack':
  need(not packed.exists() and not receipt.exists() and not packed.is_symlink() and not receipt.is_symlink(),'fresh additive compact only')
  c=z.ZstdCompressor(level=12,threads=0,write_checksum=True,write_content_size=True).compress(raw)
  # Single valid ZSTD frame plus the same standard 25-byte stock .blend
  # seek table used and native-reopened in the B2 lineage.
  b=c+struct.pack('<IIIIIBI',SKIP,17,len(c),L,1,0,SEEK)
  decoded,rows=unpack(b);need(decoded==raw and len(b)<40*1024**2,'complete native decompression and size budget')
  with packed.open('xb') as h:h.write(b)
 b=read(packed);decoded,rows=unpack(b);need(decoded==raw and sha(decoded)==RAW and len(rows)==1,'readback identical decoded neutral raw')
 need(sha(read(orig))==ORIGINAL and sha(read(rawpath))==RAW and sha(read(meta))==META and sha(read(author))==AUTHOR,'original or raw changed')
 report={'format':'Blender-native ZSTD seekable, single data frame, standard seek table descriptor 0','encoder':'zstandard 0.25.0 level12 checksum and content size','sourceManifestSHA256':SRC,'authorReceiptSHA256':AUTHOR,'originalNativeSHA256':ORIGINAL,'originalNativeBytes':len(old),'originalDecodedSHA256':sha(old_raw),'neutralRawSHA256':RAW,'neutralRawBytes':L,'metadataOnlyReceiptSHA256':META,'uiBytesChanged':100,'everythingOutsideFileBrowserPathFieldByteIdentical':True,'compressedSHA256':sha(b),'compressedBytes':len(b),'seekRows':rows,'fullDecodedBytesEqualNeutralRaw':True,'originalAndRawPreserved':True,'nativeReopenPerformed':False}
 if sys.argv[1]=='pack':
  with receipt.open('x') as f:json.dump(report,f,sort_keys=True,indent=2);f.write('\n')
 else:need(json.loads(read(receipt))==report,'prior compact result differs')
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
