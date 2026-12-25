#!/usr/bin/env python3
"""Exact standard Blender seekable ZSTD neutral C2 (one native .blend, no ZIP)."""
from pathlib import Path
import hashlib,json,struct,sys
import zstandard as z
ROOT=Path(__file__).resolve().parents[1];N='Rising-Sun-Redbud-Cambial-Rootplate-C2'
ORIGINAL='79dd64aa6644eff305a08b245cf63ee6da8c473b6ced61319555dcce14ccb914'
RAW='1635d6f53bfe5959e70c788e096673175401cdc9ba437880874a4ce2127a5f3f';L=62547386
META='cef5bd3680aebcb86654f5e7474668ee3387ad17728cb0860f4d45c5589e4477';SRC='a17bbb47da5ad327e7e3a9c2565af836e351f105bdde558a22f817abdfe7603b';AUTHOR='c7b6842e558d2b97e1265fa07732a4562dfb7be5511d74fd98849b227ecbaeef'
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
 need(ROOT.name=='revision-c2-rootplate' and ROOT.parent.name=='rising-sun-redbud','exact isolated C2')
 m=read(ROOT/'SOURCE-CHECKPOINT-C2.json');need(sha(m)==SRC,'sealed C2 source manifest')
 for n,r in json.loads(m)['files'].items():q=read(ROOT/n);need(len(q)==r['bytes'] and sha(q)==r['sha256'],'source closure changed')
 orig=ROOT/'deliver'/(N+'.blend');author=ROOT/'deliver'/(N+'.author.json');rawpath=ROOT/'sanitized-v1'/(N+'.portable.blend');meta=ROOT/'sanitized-v1'/(N+'.metadata-only.json')
 old=read(orig);raw=read(rawpath);mb=read(meta);need(len(old)==33297955 and sha(old)==ORIGINAL and sha(read(author))==AUTHOR and len(raw)==L and sha(raw)==RAW and sha(mb)==META,'exact native lineage/neutral bytes')
 old_raw,_=unpack(old);r=json.loads(mb);x=r['changes'][0];i=x['offset'];j=i+1090
 need(len(r['changes'])==1 and x['block']=='FileSelectParams' and x['field']=='dir[1090]' and x['beforeLength']==102 and i==171816 and sha(old_raw)==r['originalDecodedSHA256'] and raw[:i]==old_raw[:i] and raw[j:]==old_raw[j:] and raw[i:j]==bytes(1090) and sum(a!=b for a,b in zip(raw,old_raw))==102,'only exact UI field may differ')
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
 report={'format':'Blender-native ZSTD seekable, single data frame, standard seek table descriptor 0','encoder':'zstandard 0.25.0 level12 checksum and content size','sourceManifestSHA256':SRC,'authorReceiptSHA256':AUTHOR,'originalNativeSHA256':ORIGINAL,'originalNativeBytes':len(old),'originalDecodedSHA256':sha(old_raw),'neutralRawSHA256':RAW,'neutralRawBytes':L,'metadataOnlyReceiptSHA256':META,'uiBytesChanged':102,'everythingOutsideFileBrowserPathFieldByteIdentical':True,'compressedSHA256':sha(b),'compressedBytes':len(b),'seekRows':rows,'fullDecodedBytesEqualNeutralRaw':True,'originalAndRawPreserved':True,'nativeReopenPerformed':False}
 if sys.argv[1]=='pack':
  with receipt.open('x') as f:json.dump(report,f,sort_keys=True,indent=2);f.write('\n')
 else:need(json.loads(read(receipt))==report,'prior compact result differs')
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
