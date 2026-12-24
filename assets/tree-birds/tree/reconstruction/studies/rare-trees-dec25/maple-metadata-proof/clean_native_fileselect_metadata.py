"""Precisely remove the solitary factory file-browser starting folder; never edits the source .blend."""
import hashlib,json,math,re,struct,sys
from pathlib import Path
import zstandard

def sha(d):return hashlib.sha256(d).hexdigest()
def decode(p):
 with p.open('rb') as f,zstandard.ZstdDecompressor().stream_reader(f,read_across_frames=True) as r:return r.read()

def sdna(raw):
 pos=8;assert raw[:8]==b'SDNANAME'
 def count():
  nonlocal pos
  r=struct.unpack_from('<I',raw,pos)[0];pos+=4;return r
 def strings(n):
  nonlocal pos
  a=[]
  for _ in range(n):
   end=raw.index(0,pos);a.append(raw[pos:end].decode('ascii'));pos=end+1
  pos=(pos+3)&~3;return a
 def tag(s):
  nonlocal pos
  assert raw[pos:pos+4]==s;pos+=4
 names=strings(count());tag(b'TYPE');types=strings(count());tag(b'TLEN')
 sizes=struct.unpack_from('<'+'H'*len(types),raw,pos);pos=(pos+2*len(types)+3)&~3;tag(b'STRC')
 structs=[]
 for _ in range(count()):
  typ,n=struct.unpack_from('<HH',raw,pos);pos+=4
  fields=[struct.unpack_from('<HH',raw,pos+4*j)for j in range(n)];pos+=4*n
  structs.append((typ,fields))
 return names,types,sizes,structs

def blocks(raw):
 assert raw[:12]==b'BLENDER-v403','Only verified Blender 4.3 little-endian 64-bit format allowed'
 pos=12
 while pos+24<=len(raw):
  code,n,ptr,t,c=struct.unpack_from('<4siQii',raw,pos);start=pos+24;end=start+n
  assert n>=0 and end<=len(raw)
  yield code,n,ptr,t,c,start,end
  if code==b'ENDB':
   assert n==0 and end==len(raw);return
  pos=end
 raise ValueError('BLENDER ENDB missing')

def clean(src,dst,expected,receipt):
 assert src.is_file()and not src.is_symlink() and not dst.exists() and not receipt.exists()
 assert dst.parent.is_dir() and src.parent.resolve()!=dst.parent.resolve()
 orig=src.read_bytes();assert sha(orig)==expected
 raw=decode(src);assert len(raw)<256*1024**2
 old=(str(src.parent.resolve()/'home')).encode();assert b'/workspace/'in old and raw.count(old)==1
 hit=raw.index(old);found=None;dna=None
 for row in blocks(raw):
  code,n,ptr,t,c,lo,hi=row
  if lo<=hit<hi:assert found is None;found=row
  if code==b'DNA1':assert dna is None;dna=raw[lo:hi]
 assert found is not None and dna is not None
 names,types,sizes,structures=sdna(dna);code,n,ptr,t,c,lo,hi=found
 struct_type,fields=structures[t];assert types[struct_type]=='FileSelectParams' and code==b'DATA' and c==1 and n==sizes[struct_type]==2088
 cur=0;target=None
 for type_idx,name_idx in fields:
  name=names[name_idx];sz=math.prod(int(q)for q in re.findall(r'\[(\d+)\]',name))*(8 if '*'in name else sizes[type_idx])
  if name=='dir[1090]':assert types[type_idx]=='char' and target is None;target=(cur,sz)
  cur+=sz
 assert cur==n and target==(96,1090) and hit==lo+target[0]
 start=hit;end=hit+target[1]
 # Whitelist the exact relative directory value. No byte outside this one declared char array will be modified.
 assert raw[start:end]==old.ljust(1090,b'\0');new=bytearray(raw);new[start:end]=b'//'.ljust(1090,b'\0')
 assert len(new)==len(raw) and memoryview(raw)[:start]==memoryview(new)[:start] and memoryview(raw)[end:]==memoryview(new)[end:]
 # Only the generic Blender factory render output directory may remain; verify exactly its Scene SDNA field.
 assert new.count(b'/tmp/')==1
 tmp_hit=new.index(b'/tmp/');tmp_row=next(row for row in blocks(raw) if row[-2]<=tmp_hit<row[-1]);cc,nn,_,ti,ci,lb,hb=tmp_row
 assert cc==b'SC\0\0' and ci==1 and types[structures[ti][0]]=='Scene' and nn==sizes[structures[ti][0]]
 def field(st_index,field_name,typ_expected):
  cursor=0;t0,f0=structures[st_index];ret=None
  for a,b in f0:
   nm=names[b];sz=math.prod(int(q)for q in re.findall(r'\[(\d+)\]',nm))*(8 if '*' in nm else sizes[a])
   if nm==field_name:assert types[a]==typ_expected and ret is None;ret=(cursor,sz,a)
   cursor+=sz
  assert cursor==sizes[t0] and ret is not None
  return ret
 sc_off,sc_size,render_type=field(ti,'r','RenderData');ri=next(i for i,z in enumerate(structures) if z[0]==render_type);render_off,render_size,_=field(ri,'pic[1024]','char')
 assert render_size==1024 and tmp_hit==lb+sc_off+render_off and raw[tmp_hit:tmp_hit+1024]==b'/tmp/'.ljust(1024,b'\0')
 assert new[tmp_hit:tmp_hit+1024]==raw[tmp_hit:tmp_hit+1024]
 for x in (b'/workspace/',b'/home/agent/',b'/root/',b'/usr/share/',b'/Users/',b'file:///'):
  assert x not in new, 'unresolved recognized local path marker'
 codec=zstandard.ZstdCompressor(level=5,threads=0,write_checksum=True,write_content_size=True)
 out=codec.compress(new);assert len(out)<32*1024**2
 with dst.open('xb') as f:f.write(out)
 # Independently reopen compressed derivative bytes, ensure byte-for-byte raw identity outside the one field.
 readback=decode(dst);assert readback==new and readback[start:end]==b'//'.ljust(1090,b'\0')
 assert src.read_bytes()==orig and dst.read_bytes()==out
 data=dict(operation='Metadata-only derivative; compressed bytes change, geometry and all other decoded bytes preserved.', source_file=src.name,source_bytes=len(orig),source_sha256=expected,source_decoded_bytes=len(raw),source_decoded_sha256=sha(raw),target_file=dst.name,target_bytes=len(out),target_sha256=sha(out),target_decoded_bytes=len(readback),target_decoded_sha256=sha(readback),sdna_verified=dict(block_code='DATA',struct='FileSelectParams',struct_bytes=n,field='dir[1090]',byte_offset_within_struct=96,decoded_file_byte_offset=start,field_bytes=1090,instances=1,prior_value='local per-process factory starting directory (withheld)',target_relative_value='//'),different_decoded_bytes=sum(a!=b for a,b in zip(raw[start:end],readback[start:end])),all_other_decoded_bytes_equal=True,decoded_compressed_roundtrip_equal=True,recognized_private_path_markers_remaining=0,unchanged_generic_blender_factory_render_path=dict(struct_field="Scene.r.pic[1024]",value="/tmp/",field_bytes=1024),original_verified_unchanged=True,native_reopen_of_sanitized_derivative='Not performed by this metadata-only workflow; separate earlier native readback verified the exact author file.',compression=dict(library='python-zstandard',version=zstandard.__version__,zstd_version=list(zstandard.ZSTD_VERSION),level=5,threads=0,content_size=True,frame_checksum=True))
 with receipt.open('x')as f:json.dump(data,f,indent=2);f.write('\n')
 print(json.dumps(data,indent=2))
if __name__=='__main__':
 src,dst,expected,receipt=sys.argv[1:];clean(Path(src),Path(dst),expected,Path(receipt))
