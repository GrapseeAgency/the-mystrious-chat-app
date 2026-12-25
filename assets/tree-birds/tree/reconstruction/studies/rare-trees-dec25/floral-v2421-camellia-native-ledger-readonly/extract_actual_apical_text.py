"""Independent read-only local Blender Text extraction, no native launch.
Exact existing Cam V2421 author master whose post-author pure digest gate
mismatched. Stream only SDNA, actual target Text and its linked TextLine
data. Do not output or inspect unrelated string fields, UI path, or master
binary. Preserve original; no native acceptance or opaque remote transfer.
"""
import hashlib,json,struct,re,math,zstandard as z,argparse
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parent
S=ROOT/'camellia-japonica/native-v2421-apical-author/Camellia-Japonica-Winter-Rose-v2.4.2.1-Apical-Emergence.blend'
R=S.parent/'native-source-receipt.json'
SOURCE_SHA='5b86ec4b292e51ab7af7f14e534107f0698183d7e742a1d3a19a514dc5d73359'
ACTUAL_LEDGER='1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644'
PURE_PATH=ROOT/'floral-v242-apical-emergence/source-apical-proof-readable-compact.json'
PURE_PROOF_SHA='95d4348ba4ecb8be0ed5f9fd292f70ee395de3f5d7164f065555a5e8f4485a41'
PURE_EXPECTED='2bd4857a528eb30819c54c6033de387b42cb5a2078d6bd1a089dfd4cca6ca978'
MAX_RAW=256*1024**2;MAX_BLOCKS=2_000_000
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(r,n):
 out=bytearray()
 while len(out)<n:
  b=r.read(n-len(out));need(b,'truncated source');out.extend(b)
 return bytes(out)
def skip(r,n):
 while n:
  b=r.read(min(n,1024*1024));need(b,'truncated source block');n-=len(b)
def walk(select,consume):
 with S.open('rb')as f,z.ZstdDecompressor().stream_reader(f)as r:
  need(read(r,12)==b'BLENDER-v403','not exact Blender 64bit little-endian format')
  total=12;nb=0
  while True:
   h=read(r,24);c,n,a,t,k=struct.unpack('<4siQii',h);total+=24+n;nb+=1
   need(0<=n<=MAX_RAW and total<=MAX_RAW and nb<=MAX_BLOCKS,'bounded raw source scan exceeded')
   if select(c,n,a,t,k):consume(c,n,a,t,k,read(r,n))
   else:skip(r,n)
   if c==b'ENDB':
    need(r.read(1)==b'','trailing raw source data');break
 return total
def parse_dna(dna):
 def align4(n):return (n+3)&~3
 def strings(ptr,tag):
  need(dna[ptr:ptr+4]==tag,'bad SDNA table');k=struct.unpack_from('<i',dna,ptr+4)[0];ptr+=8;v=[]
  for _ in range(k):
   end=dna.index(b'\0',ptr);v.append(dna[ptr:end].decode('ascii','strict'));ptr=end+1
  return v,align4(ptr)
 need(dna[:4]==b'SDNA','missing SDNA');names,ptr=strings(4,b'NAME');types,ptr=strings(ptr,b'TYPE');need(dna[ptr:ptr+4]==b'TLEN','bad TLEN');ptr+=4;lens=struct.unpack_from('<'+'H'*len(types),dna,ptr);ptr=align4(ptr+2*len(types));need(dna[ptr:ptr+4]==b'STRC','bad STRC');tot=struct.unpack_from('<i',dna,ptr+4)[0];ptr+=8;defs={}
 for i in range(tot):
  typ,nf=struct.unpack_from('<HH',dna,ptr);ptr+=4;fields=[];off=0
  for _ in range(nf):
   ti,ni=struct.unpack_from('<HH',dna,ptr);ptr+=4;name=names[ni];size=(8 if '*'in name else lens[ti])*math.prod(int(x) for x in re.findall(r'\[(\d+)\]',name));fields.append((name,types[ti],off,size));off+=size
  if types[typ] in ('Text','TextLine','ID','ListBase'):
   need(off==lens[typ],'SDNA known structure layout mismatch')
   defs[types[typ]]=dict(index=i,size=lens[typ],f={a:(b,c,d)for a,b,c,d in fields})
 return defs
p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();out=Path(a.output)
need(out.resolve()==(BASE/'actual-apical-native-ledger-comparison').resolve() and not out.exists(),'fresh exact readable-only output path required')
need(S.is_file() and not S.is_symlink() and S.stat().st_size==30384557 and sha(S)==SOURCE_SHA,'exact actual local original source mismatch')
r=json.loads(R.read_bytes());need(r['sha256']==SOURCE_SHA and r['v242_apical_node_ledger_sha256']==ACTUAL_LEDGER and r['v242_native_support_object_count']==r['v242_native_attached_leaf_object_count']==r['v242_native_fallen_leaf_object_count']==44,'actual source receipt mismatch')
need(sha(PURE_PATH)==PURE_PROOF_SHA,'prior exact pure proof changed')
dna=[];raw_bytes=walk(lambda c,n,a,t,k:c==b'DNA1',lambda c,n,a,t,k,d:(need(n<=1024*1024,'DNA bound'),dna.append(d)));need(len(dna)==1,'SDNA block count')
defs=parse_dna(dna[0]);tx=defs['Text'];tl=defs['TextLine'];ident=defs['ID'];lb=defs['ListBase']
need(tx['size']==280 and tl['size']==40 and ident['size']==208 and lb['size']==16 and tx['f']['id']==('ID',0,208) and ident['f']['name[66]']==('char',40,66) and tx['f']['lines']==('ListBase',232,16) and tl['f']['*line']==('char',16,8) and tl['f']['len']==('int',32,4),'exact expected Text linked-list SDNA layout changed')
text=[];lines={};target=b'TXV242 apical emergence node ledger.json'
def read_text(c,n,a,t,k,d):
 if t==tx['index']:
  need(c[:2]==b'TX' and n==tx['size'] and k==1,'unexpected actual Text block')
  name=d[40:106].split(b'\0',1)[0]
  if name==target:text.append(struct.unpack_from('<QQ',d,232))
 else:
  need(c==b'DATA' and n==tl['size'] and k==1 and a not in lines,'unexpected TextLine block')
  next_,prev,charptr=struct.unpack_from('<QQQ',d);length=struct.unpack_from('<i',d,32)[0]
  need(0<=length<4096 and charptr!=0,'native text line length bound');lines[a]=(next_,prev,charptr,length)
walk(lambda c,n,a,t,k:t in (tx['index'],tl['index']),read_text);need(len(text)==1,'exact target native Text id absent or duplicate')
first,last=text[0];order=[];seen=set();q=first;prev=0
while q:
 need(q in lines and q not in seen and len(order)<100000,'actual TextLine chain corrupted')
 nx,pr,ch,n=lines[q];need(pr==prev,'actual TextLine previous pointer mismatch')
 seen.add(q);order.append((ch,n));prev=q;q=nx
need(prev==last and order,'actual TextLine final pointer mismatch')
wanted={q:n for q,n in order};need(len(wanted)==len(order),'unexpected repeated actual line buffer')
char={}
def read_char(c,n,a,t,k,d):
 need(c==b'DATA' and n<=4096+8 and len(d)>=wanted[a]+1 and a not in char,'unexpected native TextLine char block')
 need(d[wanted[a]:wanted[a]+1]==b'\0' and b'\0' not in d[:wanted[a]] and 1<=len(d)-wanted[a]<=8,'native TextLine explicit NUL length or alignment bound mismatch')
 char[a]=d[:wanted[a]].decode('utf8','strict')
walk(lambda c,n,a,t,k:a in wanted,read_char);need(set(char)==set(wanted),'actual native TextLine payload missing')
actual=json.loads('\n'.join(char[q]for q,n in order));canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'))
canon=canonical(actual);need(hashlib.sha256(canon.encode()).hexdigest()==ACTUAL_LEDGER,'native stored ledger does not match authored actual digest')
pure_raw=json.loads(PURE_PATH.read_bytes());pure=next(v for v in pure_raw['species'] if v['species']=='camellia-japonica')
expected=dict(species=pure['species'],old_main_leader_pioneer_sites=sorted(pure['old_main_leader_pioneer_source_sites']),active_nodes=[{k:v for k,v in n.items()if k!='pure_source_surface_seats'}for n in pure['source_nodes']],omitted_collar_nodes=pure['omitted_phyllotactic_collar_nodes'])
need(hashlib.sha256(canonical(expected).encode()).hexdigest()==PURE_EXPECTED,'pure author canonical comparison SHA changed')
stats=dict(float_count=0,float_values_with_nonzero_difference=0,maximum_absolute_float_difference=0.,exact_discrete_scalar_count=0,changed_discrete_values=0);largest=[]
def compare(a,b,key):
 if isinstance(a,dict):
  need(type(b)is dict and set(a)==set(b),'actual ledger field set differs '+key)
  for k in sorted(a):compare(a[k],b[k],key+'.'+k)
 elif isinstance(a,list):
  need(type(b)is list and len(a)==len(b),'actual ledger list length differs '+key)
  for i,(x,y)in enumerate(zip(a,b)):compare(x,y,key+'[%d]'%i)
 elif isinstance(a,float):
  need(type(b)is float and math.isfinite(a)and math.isfinite(b),'native float type changed '+key)
  d=abs(a-b);stats['float_count']+=1;stats['float_values_with_nonzero_difference']+=d>0
  stats['maximum_absolute_float_difference']=max(stats['maximum_absolute_float_difference'],d)
  if d:largest.append((d,key,a,b))
  need(d<=1e-10,'native ledger meaningful source coordinate difference '+key)
 else:
  stats['exact_discrete_scalar_count']+=1;need(type(a)==type(b)and a==b,'native discrete source field changed '+key)
compare(expected,actual,'ledger')
need(sha(S)==SOURCE_SHA,'actual original native source mutated')
out.mkdir(mode=0o700);(out/'actual-native-apical-ledger-canonical.json').write_text(canon)
report=dict(scope='Independent pure read-only actual stored native Blender Text SDNA extraction and semantic numeric comparison from local original author output. No stock native reopen, no guard-success claim, no binary transfer or remote verification claim. Previous post-author exact cross-runtime digest failure remains.',source_master_sha256=SOURCE_SHA,source_author_receipt_sha256=sha(R),raw_decoded_scan_bytes=raw_bytes,actual_native_ledger_canonical_sha256=ACTUAL_LEDGER,pure_exact_previous_native_ledger_expected_sha256=PURE_EXPECTED,extracted_actual_native_text_lines=len(order),actual_source_node_count=len(actual['active_nodes']),actual_omitted_nodes=len(actual['omitted_collar_nodes']),actual_legacy_site_count=len(actual['old_main_leader_pioneer_sites']),discrete_and_numeric_values=stats,largest_numeric_differences=[dict(path=k,difference=d,pure=x,actual_native=y)for d,k,x,y in sorted(largest,reverse=True)[:12]],original_untouched=True,native_launch=False)
(out/'actual-native-apical-ledger-comparison.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
