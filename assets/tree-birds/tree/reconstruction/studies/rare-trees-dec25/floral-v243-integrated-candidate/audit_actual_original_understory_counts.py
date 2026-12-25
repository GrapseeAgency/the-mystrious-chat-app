"""Read-only local native V241 actual Mesh SDNA counts for exact unchanged
ground population. Stream only DNA and Mesh ID/header; no native Blender,
private UI values, native binary transfer or master writes. Every original
grass mesh was authored by the known prior 5-vertex/2-face old field blade
and 11-vertex/5-face curved local blade source. Independent exact actual
mesh header lets future V243 source retain the same population.
"""
import hashlib,json,math,re,struct,zstandard as z
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
S={'camellia-japonica':('Camellia-Japonica-Winter-Rose-v2.4.1-Surface-Laterals.blend','ceb30c1eee77948310964418723332765a5c57da427254c8296d7c6e9d8ab2ba','e07aba6f11db32bb0da5b23bde7c6593b77a6d55705fcd8fc1f24f3e9d2d1157','484536c8b0a70da4f80a3640c020f8509d33d4eb0c07eab71bb9638ad8c31c4a',255),
 'rhododendron-arboreum':('Rhododendron-Arboreum-Crimson-Corymb-v2.4.1-Surface-Laterals.blend','74ecce96b59e895ad0ac205b01dd74930c5b9a3bdc3a4d65c5b65b3d71349cbf','7dd6174e8c6ef22807c1759032bd173333f25ad680d517fbac0b8dd7a4ba4e4f','300d0c51c6cbd65e4a7e6ef888c7db605dea049c9629e8350a06f14873de4639',228)}
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(f,n):
 b=bytearray()
 while len(b)<n:
  q=f.read(n-len(b));need(q,'truncated native source');b.extend(q)
 return bytes(b)
def skip(f,n):
 while n:
  b=f.read(min(n,1024*1024));need(b,'truncated native block');n-=len(b)
def extract(p):
 dna=[];meshes=[]
 with p.open('rb')as h,z.ZstdDecompressor().stream_reader(h)as f:
  need(read(f,12)==b'BLENDER-v403','unexpected native source header');total=12
  while True:
   c,n,a,t,k=struct.unpack('<4siQii',read(f,24));total+=24+n
   need(0<=n<=256*1024**2 and total<=256*1024**2,'source raw scan exceeds bounds')
   if c==b'DNA1':need(n<1024*1024,'SDNA bound');dna.append(read(f,n))
   elif c==b'ME\0\0':
    need(n<8192,'Mesh ID size bound');b=read(f,n)
    if b[40:106].split(b'\0',1)[0]==b'MEUnderstory blade mesh':meshes.append((n,t,k,b))
   else:skip(f,n)
   if c==b'ENDB':need(f.read(1)==b'','trailing source data');break
 need(len(dna)==1 and len(meshes)==1,'exact native Mesh or SDNA missing');d=dna[0];mn,mt,mk,mesh=meshes[0]
 def align4(n):return (n+3)&~3
 def strings(p,tag):
  need(d[p:p+4]==tag,'bad SDNA');k=struct.unpack_from('<i',d,p+4)[0];p+=8;v=[]
  for _ in range(k):
   e=d.index(b'\0',p);v.append(d[p:e].decode('ascii'));p=e+1
  return v,align4(p)
 ns,pos=strings(4,b'NAME');ts,pos=strings(pos,b'TYPE');need(d[pos:pos+4]==b'TLEN','bad TLEN');pos+=4;lens=struct.unpack_from('<'+'H'*len(ts),d,pos);pos=align4(pos+2*len(ts));need(d[pos:pos+4]==b'STRC','bad STRC');count=struct.unpack_from('<i',d,pos+4)[0];pos+=8;fields={};id_field=None
 for i in range(count):
  t,nf=struct.unpack_from('<HH',d,pos);pos+=4;off=0
  for _ in range(nf):
   ti,ni=struct.unpack_from('<HH',d,pos);pos+=4;name=ns[ni];size=(8 if '*'in name else lens[ti])*math.prod(int(x)for x in re.findall(r'\[(\d+)\]',name))
   if ts[t]=='Mesh'and name in('totvert','totedge','totpoly','totloop'):
    need(i==mt and size==4 and ts[ti]=='int','native exact mesh count schema differs');fields[name]=struct.unpack_from('<i',mesh,off)[0]
   if ts[t]=='ID'and name=='name[66]':id_field=(off,size)
   off+=size
  if ts[t]=='Mesh':need(off==mn==lens[t] and mk==1,'Mesh block layout differs')
 need(id_field==(40,66)and set(fields)=={'totvert','totedge','totpoly','totloop'},'actual Mesh ID and counts not verified')
 return fields,total
proof=[]
for slug,(name,masterhash,sourcehash,guardhash,curved)in S.items():
 p=ROOT/slug/'native-v241-surface-laterals-author'/name;r=p.parent/'native-source-receipt.json';g=p.parent/'guard-receipt.json'
 need(sha(p)==masterhash and sha(r)==sourcehash and sha(g)==guardhash,'actual prior native source pin mismatch')
 rr=json.loads(r.read_bytes());gg=json.loads(g.read_bytes());need(rr['curved_local_grass_blades']==curved and rr['sha256']==masterhash and gg['guard_proof']['rc']==0,'actual prior native receipt differs')
 measured,total=extract(p)
 a,b=divmod(measured['totvert']-11*curved,5);c,d=divmod(measured['totpoly']-5*curved,2)
 need(b==d==0 and a==c and a>0,'actual prior native grass blade source population count differs')
 proof.append(dict(species=slug,actual_source_master_sha256=masterhash,actual_source_receipt_sha256=sourcehash,actual_guard_receipt_sha256=guardhash,raw_stream_bytes=total,actual_original_mesh_id='Understory blade mesh',actual_original_native_mesh_header_counts=measured,actual_prior_curved_local_native_blades=curved,actual_original_field_blade_count_from_exact_native_vertex_and_face_counts=a,unchanged_future_target_population=a+curved))
print(json.dumps(dict(scope='Read-only actual native V241 source Mesh header counts in exact SDNA for preserving existing blade population. No native process or opaque transfer, no future V243 native author claim.',species=proof),indent=2))
