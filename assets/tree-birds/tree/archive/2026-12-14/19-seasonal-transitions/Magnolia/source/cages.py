"""Compare raw shape-key bytes in the known Blender 4.3 little-endian
zstd pair. This independent proof neither opens nor executes Blender.
It does not compare Actions, drivers, materials, modifiers or rendered poses.
"""
import hashlib,json,sys
import struct, zstandard as zstd, re
from pathlib import Path
folder=Path(__file__).resolve().parents[1]
file=folder/'Magnolia-Unfurl.blend'
src=Path(sys.argv[1]).resolve()
def digest(name):
 with name.open('rb') as f:
  return hashlib.file_digest(f,'sha256').hexdigest()
assert digest(src)=='3b5242b57f40bccc33481a0ace0a8bf016d6ad92dc4c1cdfb28e8954bbfc2a7f'
U=lambda s,o=0:struct.unpack_from('<I',s,o)[0]
I=lambda s,o=0:struct.unpack_from('<i',s,o)[0]
Q=lambda s,o=0:struct.unpack_from('<Q',s,o)[0]
H=lambda s,o=0:struct.unpack_from('<H',s,o)[0]
def blocks(test):
 with file.open('rb') as fp,zstd.ZstdDecompressor().stream_reader(fp,read_across_frames=True)as f:
  assert f.read(12)==b'BLENDER-v403'
  while h:=f.read(24):
   code,l,addr,t,num=struct.unpack('<4sIQII',h)
   if test(code,addr,t,num,l):yield code,addr,t,num,f.read(l)
   elif l:f.seek(l,1)
   if code==b'ENDB':break
raw=next(blocks(lambda c,*args:c==b'DNA1'))[4];o=4
def strs(mark):
 global o
 assert raw[o:o+4]==mark,(o,raw[o:o+4])
 n=U(raw,o+4);o+=8;a=[]
 for i in range(n):
  e=raw.index(b'\0',o);a.append(raw[o:e].decode());o=e+1
 o=(o+3)&~3;return a
names=strs(b'NAME');types=strs(b'TYPE')
assert raw[o:o+4]==b'TLEN';o+=4
lens=struct.unpack_from('<%dH'%len(types),raw,o);o=(o+len(types)*2+3)&~3
assert raw[o:o+4]==b'STRC';n=U(raw,o+4);o+=8
tdefs={};ids=[]
for i in range(n):
 ti,l=struct.unpack_from('<HH',raw,o);o+=4
 tn=types[ti];ids.append(tn)
 m=0;a={}
 for j in range(l):
  t,f=struct.unpack_from('<HH',raw,o);o+=4
  name=names[f];size=8 if '*' in name else lens[t]
  for d in re.findall(r'\[(\d+)\]',name):size*=int(d)
  a[name.split('[')[0].strip('*')]=(m,size,types[t]);m+=size
 tdefs[tn]=a
offset=lambda type,key:tdefs[type][key][0]
def string(x,y=0):return x[y:].split(b'\0',1)[0].decode(errors='ignore')
idname=lambda buf:string(buf,offset('ID','name'))[2:]

def check(path):
 global file
 file=path
 assert file.stat().st_size>70_000_000
 meshes={};objects={};blocks0={};keys={};storage={};line={}
 end=False
 for c,a,t,m,b in blocks(lambda c,a,t,n,l:ids[t] in ('Object','Key','Mesh','KeyBlock') or c==b'ENDB'):
  typ=ids[t]
  if c==b'ENDB':end=True;break
  if typ=='Object':
    objects[idname(b)]=Q(b,offset(typ,'data'))
  if typ=='Mesh':meshes[a]=Q(b,offset(typ,'key'))
  if typ=='Key':keys[a]=(Q(b,offset(typ,'block')),I(b,offset(typ,'totkey')),I(b,offset(typ,'elemsize')))
  if typ=='KeyBlock':blocks0[a]=(Q(b,offset(typ,'next')),Q(b,offset(typ,'data')),string(b,offset(typ,'name')),I(b,offset(typ,'totelem')))
 assert end
 lookup={}
 for name,m in sorted(objects.items()):
  k=meshes.get(m,0)
  if not k:continue
  block,count,size=keys[k]
  data=[]
  while block:
   block,addr,bname,n=blocks0[block]
   lookup[addr]=size*n
   data.append((bname,addr,n))
  assert len(data)==count
  line[name]=data
 for c,a,t,n,b in blocks(lambda c,a,t,n,l:a in lookup):
  assert len(b)==lookup[a]
  storage[a]=hashlib.sha256(b).hexdigest()
 return {obj:[(tag,storage[addr],n) for tag,addr,n in y] for obj,y in line.items()}
dest=file

ref=check(src)
current=check(dest)
links={'Axil / 01 / linked pre-contact stem':'trunk','Axil / 04 / linked pre-contact stem':'P / trunk'}
assert set(current)==set(ref)
for newname,source in links.items():
 assert current[newname]==ref[source]
 del current[newname],ref[newname]
assert current==ref
summary=dict(input_SHA256=digest(src),output_SHA256=digest(dest),matched=current==ref,linked_input_stems=links,
  keyed_mesh_objects=len(current),key_blocks=sum(len(x)for x in current.values()),keyed_elements=sum(t[2]for x in current.values()for t in x),
  pair_register_SHA256=hashlib.sha256(json.dumps(current).encode()).hexdigest(),
  scope='Each mesh-object name in lexical order; for each, in native key order, the block name, SHA-256 over its raw control bytes and number of elements. Counts all preexisting uses of shared mesh data. The two shared linked trunk references are checked separately against the original blocks and not counted again. This measures stored control cages only, not material or modifier changes.')
(folder/'key-blocks.json').write_text(json.dumps(summary,indent=2)+'\n')
print(summary)



