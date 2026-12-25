#!/usr/bin/env python3
"""Prepare a format-checked portable Blender 4.3.2 derivative; no bpy execution.
Only clear a proven ephemeral factory FileSelectParams.dir. Originals untouched.
Inspect is file-read only; native reopen of the derivative remains obligatory.
"""
import argparse,hashlib,json,os,re,struct,sys
from pathlib import Path
import zstandard
LIMIT=96*1024**2
PATHS=(b'/workspace/',b'/home/',b'/root/',b'/tmp/',b'\\Users\\')
SLUGS=('rising-sun-redbud',)
def verify(yes,why):
 if not yes:raise ValueError(why)
def get_digest(data):return hashlib.sha256(data).hexdigest()
def decode(inp,sha):
 packed=inp.read_bytes()
 verify(0<len(packed)<40*1024**2 and get_digest(packed)==sha,'exact small compressed private original required')
 verify(packed.startswith(b'\x28\xb5\x2f\xfd'),'stock binary ZSTD compressed input required')
 with inp.open('rb') as f, zstandard.ZstdDecompressor().stream_reader(f,read_across_frames=True) as z:
  decoded=z.read(LIMIT+1)
 verify(len(decoded)<=LIMIT and decoded.startswith(b'BLENDER-v403'),'stock raw Blend 4.3.x little-endian 64-bit block format required')
 return decoded
def inventory(data):
 pos=12;out=[];wanted=None
 while pos+24<=len(data):
  code,n,old,sd,nr=struct.unpack_from('<4sIQii',data,pos);p=pos+24;end=p+n
  verify(p<=end<=len(data),'invalid Blender block bounds')
  out.append((code,p,end,sd,nr))
  if code==b'DNA1':
   verify(wanted is None,'expected a single SDNA table');wanted=data[p:end]
  if code==b'ENDB':
   verify(n==0 and end==len(data),'unexpected bytes after ENDB')
   verify(wanted is not None,'missing SDNA table')
   return out,wanted
  pos=end
 raise ValueError('missing complete ENDB record')
def structures(d):
 o=0
 def tag(t):
  nonlocal o
  verify(d[o:o+4]==t,'bad SDNA tag');o+=4
 def int32():
  nonlocal o
  n=struct.unpack_from('<I',d,o)[0];o+=4
  verify(n<16384,'unexpected SDNA array cap');return n
 def names(t):
  nonlocal o
  tag(t);n=int32();xs=[]
  for _ in range(n):
   e=d.index(b'\0',o);xs.append(d[o:e]);o=e+1
  o=(o+3)//4*4;return xs
 tag(b'SDNA')
 f=names(b'NAME');t=names(b'TYPE');tag(b'TLEN')
 sizes=struct.unpack_from('<'+'H'*len(t),d,o);o=(o+2*len(t)+3)//4*4
 tag(b'STRC');n=int32();forms=[]
 for _ in range(n):
  k,count=struct.unpack_from('<HH',d,o);o+=4
  verify(count<800,'unexpected SDNA field count')
  rows=[]
  for _ in range(count):
   ti,fi=struct.unpack_from('<HH',d,o);o+=4;rows.append((t[ti],f[fi]))
  forms.append((t[k],sizes[k],rows))
 return forms
def strip(raw,slug):
 blocks,dna=inventory(raw);forms=structures(dna)
 expected=re.compile(rb'^/workspace/shared/rare-trees-dec25/'+slug.encode()+rb'/revision-c2-rootplate/deliver/\.slot-[a-zA-Z0-9._-]{6,22}/home/?$')
 tar=bytearray(raw);updates=[]
 for code,p,end,sd,nr in blocks:
  if code!=b'DATA':continue
  verify(0<=sd<len(forms),'unknown SDNA block type')
  name,size,fields=forms[sd]
  if name!=b'FileSelectParams':continue
  verify((size,nr,end-p)==(2088,1,2088) and fields[:2]==[(b'char',b'title[96]'),(b'char',b'dir[1090]')],
         'stock FileSelectParams schema changed')
  i=p+96;j=i+1090;current=raw[i:j]
  if not current.startswith(b'/'):continue
  head,sep,tail=current.partition(b'\0')
  verify(sep and expected.fullmatch(head) and not any(tail),'foreign absolute data in FileSelectParams.dir: held')
  tar[i:j]=b'\0'*1090
  updates.append({'block':'FileSelectParams','field':'dir[1090]','offset':i,'beforeLength':len(head),'afterLength':0,
                  'replacement':'empty, all 1090 field bytes zero; no replacement path'})
 verify(len(updates)==1,'expect exactly one factory temporary home field')
 # These categories are fail-closed checks, not a universal high-entropy leak
 # detector. No raw embedded path is ever included in the machine receipt.
 verify(all(needle not in tar for needle in PATHS),'unexpected local path outside isolated browser field')
 i=updates[0]['offset'];j=i+1090
 verify(tar[:i]==raw[:i] and tar[j:]==raw[j:],'unrelated decoded byte changed')
 verify(inventory(tar)==(blocks,dna),'block model changed after isolated metadata edit')
 verify(tar[i:j]==b'\0'*1090,'unexpected final factory browser data')
 return bytes(tar),updates
def main():
 p=argparse.ArgumentParser()
 p.add_argument('operation',choices=('inspect','write'))
 p.add_argument('--species',required=True,choices=SLUGS);p.add_argument('--input',required=True,type=Path);p.add_argument('--source-sha256',required=True)
 p.add_argument('--new-blend',type=Path);p.add_argument('--receipt',type=Path)
 a=p.parse_args()
 verify(a.input.is_absolute() and a.input.is_file() and not a.input.is_symlink() and a.input.parent.name=='deliver' and a.input.parent.parent.name=='revision-c2-rootplate' and a.input.parent.parent.parent.name==a.species,
        'require privately sealed exact species deliver input')
 verify(a.source_sha256=='79dd64aa6644eff305a08b245cf63ee6da8c473b6ced61319555dcce14ccb914' and a.input.stat().st_size==33297955,'exact C2 author source required')
 raw=decode(a.input,a.source_sha256); clean,updates=strip(raw,a.species)
 rec={'species':a.species,'sealedOriginalSHA256':a.source_sha256,'sealedOriginalBytes':a.input.stat().st_size,
      'originalDecodedSHA256':get_digest(raw),'candidateUncompressedNativeSHA256':get_digest(clean),
      'candidateBytes':len(clean),'changes':updates,'originalCloudSaveUnchanged':get_digest(a.input.read_bytes())==a.source_sha256,
      'bytesOutsideFieldUnchanged':True,'nativeReopenPerformed':False,'changedByteCount':sum(x!=y for x,y in zip(raw,clean)),
      'scope':'Metadata-only portable derivative; requires separately coordinated native reopen before publication.'}
 verify(rec['originalCloudSaveUnchanged'],'private master identity changed')
 blob=json.dumps(rec,sort_keys=True,indent=2)+'\n'
 if a.operation=='inspect':
  verify(a.new_blend is None and a.receipt is None,'inspect never writes files')
  sys.stdout.write(blob);return
 verify(a.new_blend and a.receipt and a.new_blend.parent==a.receipt.parent and a.new_blend.parent.name=='sanitized-v1'
        and a.new_blend.parent.parent==a.input.parent.parent and a.new_blend.parent.is_dir()
        and not a.new_blend.parent.is_symlink() and a.new_blend.is_absolute() and a.new_blend.suffix=='.blend'
        and a.new_blend!=a.input and not a.new_blend.exists() and not a.receipt.exists()
        and not a.new_blend.is_symlink() and not a.receipt.is_symlink(),'require untouched additive derivative location')
 with a.new_blend.open('xb') as f:f.write(clean)
 verify(get_digest(a.new_blend.read_bytes())==rec['candidateUncompressedNativeSHA256'],'derivative readback digest mismatch')
 with a.receipt.open('x') as f:f.write(blob)
if __name__=='__main__':main()
