"""Non-native SDNA text extraction from the exact metadata-clean V1g1 Blender.
No Blender process, no model edits, no input writes. Compare the actual stored
Text graph to host-generated graph with an explicit floating rounding ledger.
"""
import argparse,json,math,sys,struct,hashlib,re,dataclasses
from pathlib import Path
import zstandard as z
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from plant_graph import graph
CLEAN_SHA='3e740cb754e7294efaa39e05876290d996555db73eef5b728b9bcc675407804a'
NATIVE_GRAPH_SHA='1d1a42103efcda68f8527848ed59aabf34f1073288ec991fc2ac864f1978b18c'

def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',required=True);p.add_argument('--output',required=True);a=p.parse_args();q=Path(a.input);o=Path(a.output)
assert q.name=='Rhododendron-Arboreum-Crimson-Corymb-v1g1.blend' and q.is_file() and not q.is_symlink() and sha(q.read_bytes())==CLEAN_SHA and not o.exists()
with q.open('rb') as f:
 with z.ZstdDecompressor().stream_reader(f) as r:
  chunks=[];total=0
  while True:
   b=r.read(1024*1024)
   if not b:break
   total+=len(b);assert total<=256*1024**2;chunks.append(b)
b=b''.join(chunks);assert b[:12]==b'BLENDER-v403';i=12;B={};T=[];dna=None
while i+24<=len(b):
 code,n,old,sd,c=struct.unpack_from('<4siQii',b,i);s=i+24;e=s+n;assert n>=0 and e<=len(b);x=(code,n,old,sd,c,s,e);i=e
 if old:B[old]=x
 if code[:2]==b'TX':T.append(x)
 if code==b'DNA1':assert dna is None;dna=b[s:e]
 if code==b'ENDB':break
assert len(T)==1 and i==len(b) and dna

def strlist(k,tag):
 assert dna[k:k+4]==tag;n=struct.unpack_from('<i',dna,k+4)[0];k+=8;v=[]
 for _ in range(n):e=dna.index(b'\x00',k);v.append(dna[k:e].decode('ascii'));k=e+1
 return v,(k+3)&~3
names,k=strlist(4,b'NAME');types,k=strlist(k,b'TYPE');assert dna[k:k+4]==b'TLEN';k+=4;ln=struct.unpack_from('<'+'H'*len(types),dna,k);k=(k+2*len(types)+3)&~3;assert dna[k:k+4]==b'STRC';num=struct.unpack_from('<i',dna,k+4)[0];k+=8;defs=[]
for _ in range(num):
 t,n=struct.unpack_from('<HH',dna,k);k+=4;fs=[];off=0
 for j in range(n):
  ty,na=struct.unpack_from('<HH',dna,k);k+=4;name=names[na];sz=(8 if '*' in name else ln[ty])*math.prod(int(x) for x in re.findall(r'\[(\d+)\]',name));fs.append((types[ty],name,off,sz));off+=sz
 defs.append((types[t],fs,ln[t]))
tx=T[0];code,n,old,sd,c,idx,ei=tx;typ,fields,size=defs[sd];assert typ=='Text' and size==n==280 and c==1 and b[idx:ei].count(b'Living tree axial graph.json')==1 and ('ListBase','lines',232,16) in fields
head,tail=struct.unpack_from('<QQ',b,idx+232);prev=0;lines=[];seen=set();ptr=head
while ptr:
 assert ptr not in seen;seen.add(ptr);code,n,old,sd,c,s,e=B[ptr];typ,fields,size=defs[sd];assert code==b'DATA' and n==size==40 and c==1 and typ=='TextLine' and ('TextLine','*next',0,8) in fields and ('TextLine','*prev',8,8) in fields and ('char','*line',16,8) in fields and ('int','len',32,4) in fields
 nxt,pr,line,fmt,len_=struct.unpack_from('<QQQQi',b,s);assert pr==prev and 0<=len_<=4096
 _,ln,_,_,_,ls,le=B[line];assert ln>len_ and b[ls+len_:ls+len_+1]==b'\0';lines.append(b[ls:ls+len_].decode('utf8'));prev=ptr;ptr=nxt
assert prev==tail;native=json.loads('\n'.join(lines));native_hash=sha(canonical(native));assert native_hash==NATIVE_GRAPH_SHA
cfg,axes,sites=graph('rhododendron-arboreum');host=json.loads(json.dumps(dict(config=cfg,axes=[dataclasses.asdict(x) for x in axes],sites=sites)))
float_n=0;maxerr=0.;other_n=0

def diff(a,b):
 global float_n,maxerr,other_n
 if a==b:return
 if isinstance(a,dict) and isinstance(b,dict) and a.keys()==b.keys():
  for k in a:diff(a[k],b[k])
 elif isinstance(a,list) and isinstance(b,list) and len(a)==len(b):
  for aa,bb in zip(a,b):diff(aa,bb)
 elif type(a) is float and type(b) is float:
  float_n+=1;maxerr=max(maxerr,abs(a-b))
 else:other_n+=1

diff(native,host);assert other_n==0 and maxerr<1e-10 and len(native['axes'])==3446 and len(native['sites'])==4618 and sha(q.read_bytes())==CLEAN_SHA
proof=dict(clean_native_sha256=CLEAN_SHA,source_graph_native_canonical_sha256=native_hash,source_graph_host_canonical_sha256=sha(canonical(host)),native_text_lines=len(lines),native_text_max_line_chars=max(map(len,lines)),parsed_axes=len(native['axes']),parsed_sites=len(native['sites']),floating_rounding_differences=float_n,maximum_absolute_numeric_delta=maxerr,discrete_or_structure_differences=other_n,scope='Independent exact clean native SDNA TextLine decode and host graph comparison; no native execution, geometry evaluation or render. Source unchanged.')
o.write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
