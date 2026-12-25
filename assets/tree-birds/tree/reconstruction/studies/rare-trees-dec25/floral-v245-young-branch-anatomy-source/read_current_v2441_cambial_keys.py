"""Bounded read-only actual local master mesh/shape-key SDNA extraction.
Exact source closure, no bpy/native process, writes or opaque transfer.
Only targeted connected cambial wood mesh, native one-level modifier,
face connectivity and sparse shape-key coordinates are exposed in memory.
"""
import hashlib,math,re,struct,zstandard as z
from array import array
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
SPECS={
'camellia-japonica':('native-v2441-limit-surface-clean','Camellia-Japonica-Winter-Rose-v2.4.4.1-Limit-Surface-Branch-Tissue-Floor.blend','ad8001168de181f2e68ed6227d50794c405507fcbe7731b4107169d3f517e6ee',28876126),
'rhododendron-arboreum':('native-v2441-limit-surface-clean','Rhododendron-Arboreum-Crimson-Corymb-v2.4.4.1-Limit-Surface-Branch-Tissue-Floor.blend','3077b198f732429fc1384a2e3819d81f65d1a3b7ecac8bd5f9282edf3a399bae',41403211)}
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(f,n):
 b=bytearray()
 while len(b)<n:
  q=f.read(n-len(b));need(q,'truncated source');b.extend(q)
 return bytes(b)
def skip(f,n):
 while n:
  q=f.read(min(n,1024*1024));need(q,'truncated source');n-=len(q)
def pointer(b,p):return struct.unpack_from('<Q',b,p)[0]
def integer(b,p):return struct.unpack_from('<i',b,p)[0]
def name(b,p,n):return b[p:p+n].split(b'\0',1)[0].decode('utf8','strict')
class CambialKeys:
 def __init__(self,slug):
  sub,basename,digest,size=SPECS[slug];self.path=ROOT/slug/sub/basename;self.digest=digest
  need(self.path.is_file()and not self.path.is_symlink()and self.path.stat().st_size==size and sha(self.path)==digest,'exact actual source changed')
  a=[];self.raw_bytes=self.walk(lambda c,n,p,t,k:c==b'DNA1',lambda c,n,p,t,k,b:(need(n<1024*1024,'DNA bound'),a.append(b)));need(len(a)==1,'exact source DNA count')
  d=a[0]
  def align(n):return(n+3)&~3
  def strings(p,tag):
   need(d[p:p+4]==tag,'bad DNA table');cnt=integer(d,p+4);p+=8;rs=[]
   for _ in range(cnt):
    q=d.index(b'\0',p);rs.append(d[p:q].decode('ascii'));p=q+1
   return rs,align(p)
  need(d[:4]==b'SDNA','missing SDNA');ns,p=strings(4,b'NAME');ts,p=strings(p,b'TYPE');need(d[p:p+4]==b'TLEN','bad TLEN');p+=4;ls=struct.unpack_from('<'+'H'*len(ts),d,p);p=align(p+2*len(ts));need(d[p:p+4]==b'STRC','missing STRC');count=integer(d,p+4);p+=8;self.defs={}
  wanted={'ID','Mesh','Object','Key','KeyBlock','CustomData','CustomDataLayer','SubsurfModifierData'}
  for i in range(count):
   t,nf=struct.unpack_from('<HH',d,p);p+=4;off=0;fs={}
   for _ in range(nf):
    ti,ni=struct.unpack_from('<HH',d,p);p+=4;n=ns[ni];s=(8 if '*' in n else ls[ti])*math.prod(int(k)for k in re.findall(r'\[(\d+)\]',n));fs[n]=(ts[ti],off,s);off+=s
   if ts[t]in wanted:need(off==ls[t],'known DNA layout mismatch');self.defs[ts[t]]=(i,off,fs)
  need(set(self.defs)==wanted,'known native DNA structures absent')
  for k,f,o,s in (('ID','name[66]',40,66),('Object','*data',392,8),('Object','modifiers',520,16),('Mesh','*key',224,8),('Mesh','totvert',240,4),('Mesh','*poly_offset_indices',256,8),('Mesh','ldata',1008,248),('CustomData','*layers',0,8),('CustomData','totlayer',220,4),('CustomDataLayer','name[68]',32,68),('CustomDataLayer','*data',104,8),('Key','block',264,16),('Key','elemsize',256,4),('KeyBlock','*data',40,8),('KeyBlock','name[64]',48,64),('KeyBlock','totelem',32,4),('SubsurfModifierData','levels',122,2)):
   need(self.defs[k][2][f][1:]==(o,s),'native SDNA required field changed')
  names={self.defs[k][0]:k for k in ('Mesh','Object','Key','KeyBlock','SubsurfModifierData')};objs={n:{}for n in names.values()}
  def collect(c,n,p,t,k,b):
   ty=names[t];need(k==1 and n==self.defs[ty][1],'native known SDNA block mismatch')
   if ty=='Mesh'and name(b,40,66)!='MEWelded cambial tissue | root to scaffold':return
   if ty=='Object'and name(b,40,66)!='OBConnected cambial wood | roots and scaffold':return
   need(p not in objs[ty],'duplicate native pointer');objs[ty][p]=b
  self.walk(lambda c,n,p,t,k:t in names,collect)
  need(len(objs['Mesh'])==len(objs['Object'])==1,'exact native connected cambial body not unique')
  mp,m=next(iter(objs['Mesh'].items()));o=next(iter(objs['Object'].values()))
  need(pointer(o,392)==mp and pointer(o,320)==0 and struct.unpack_from('<3f',o,600)==(0.,0.,0.) and struct.unpack_from('<3f',o,624)==(1.,1.,1.),'actual body transform identity changed')
  mod=pointer(o,520);need(mod==pointer(o,528) and mod in objs['SubsurfModifierData'],'actual body one exact modifier required')
  mb=objs['SubsurfModifierData'][mod];need(name(mb,40,64)=='Continuous bark and collar surface refinement'and struct.unpack_from('<4h',mb,120)==(0,1,1,16),'exact one-level nonrecursive limit Catmull Clark native mode differs')
  self.vertex_count,self.edge_count,self.face_count,self.corner_count=struct.unpack_from('<4i',m,240);need(30000<self.vertex_count<40000 and 30000<self.face_count<40000,'native exact tissue count outside expected bound')
  K=objs['Key'][pointer(m,224)];need(integer(K,256)==12,'native shape key xyz element size changed')
  q=pointer(K,264);last=pointer(K,272);prev=0;self.coords={}
  while q:
   b=objs['KeyBlock'][q];need(pointer(b,8)==prev and integer(b,32)==self.vertex_count,'actual shape key chain or vector count changed')
   s=name(b,48,64);f=1 if s=='Basis | human-visible rooted seedling'else int(s.removeprefix('Cambial tissue growth frame '));need(f not in self.coords,'duplicate actual frame')
   self.coords[f]=pointer(b,40);prev=q;q=pointer(b,0)
  need(prev==last and len(self.coords)==integer(K,296),'actual shape key chain count')
  # Flag16 authorizes crease support, but the actual mesh has no crease attributes.
  # All actual stencils in this stored closed body therefore use smooth masks. The two additional exact named V243 chronological tissue attributes are genuine source shader fields already verified by actual full V244.1 stock, not crease geometry.
  for base,expected in ((264,{'source_axis_id','position','.select_vert','V243 actual cambial source reach frame','V243 actual nonroot living stem mask'}),(512,{'.edge_verts','.select_edge'})):
   ptr=pointer(m,base);n=integer(m,base+220);bl=[]
   self.walk(lambda c,n,p,t,k:p==ptr,lambda c,n,p,t,k,b:bl.append(b))
   need(len(bl)==1 and len(bl[0])==n*120 and {name(bl[0],i*120+32,68)for i in range(n)}==expected,'actual body unexpected crease or vertex/edge layer')
  layer_ptr=pointer(m,1008);layer_count=integer(m,1008+220);offptr=pointer(m,256);ls=[]
  self.walk(lambda c,n,p,t,k:p==layer_ptr,lambda c,n,p,t,k,b:ls.append(b))
  need(len(ls)==1 and len(ls[0])==layer_count*120,'actual mesh corner layers')
  layers={name(ls[0],i*120+32,68):pointer(ls[0],i*120+104)for i in range(layer_count)}
  corner_ptr=layers['.corner_vert'];fdata={}
  self.walk(lambda c,n,p,t,k:p in (offptr,corner_ptr),lambda c,n,p,t,k,b:fdata.update({p:b}))
  need(len(fdata[offptr])==(self.face_count+1)*4 and len(fdata[corner_ptr])==self.corner_count*4,'actual native offset/loop data bounds')
  offsets=struct.unpack('<'+'i'*(self.face_count+1),fdata[offptr]);corners=struct.unpack('<'+'i'*self.corner_count,fdata[corner_ptr]);need(offsets[0]==0 and offsets[-1]==len(corners)and max(corners)<self.vertex_count,'native face-index extent')
  self.faces=tuple(corners[a:b]for a,b in zip(offsets,offsets[1:]));need(all(len(x)>=3 and len(x)==len(set(x)) for x in self.faces),'actual native tessellation source degenerate topology')
 def walk(self,select,consume):
  with self.path.open('rb')as h,z.ZstdDecompressor().stream_reader(h)as f:
   need(read(f,12)==b'BLENDER-v403','exact Blender binary format changed');total=12;blocks=0
   while True:
    c,n,p,t,k=struct.unpack('<4siQii',read(f,24));total+=24+n;blocks+=1
    need(0<=n<=256*1024**2 and total<=256*1024**2 and blocks<2_000_000,'actual source stream bounds')
    if select(c,n,p,t,k):consume(c,n,p,t,k,read(f,n))
    else:skip(f,n)
    if c==b'ENDB':need(f.read(1)==b'','unexpected source trailer');break
  return total
 def subset(self,indices):
  # Only actual requested coordinates are retained; native whole file is
  # never copied, written, or materialized in the returned payload.
  need(min(indices)>=0 and max(indices)<self.vertex_count,'requested source index out of bounds')
  lookup={v:k for k,v in self.coords.items()};points={}
  def collect(c,n,p,t,k,b):
   need(n==self.vertex_count*12 and p not in points,'native actual key data bounds')
   points[lookup[p]]={i:struct.unpack_from('<3f',b,i*12)for i in indices}
  self.walk(lambda c,n,p,t,k:p in lookup,collect)
  need(set(points)==set(self.coords)and sha(self.path)==self.digest,'actual native source not unchanged')
  return points
