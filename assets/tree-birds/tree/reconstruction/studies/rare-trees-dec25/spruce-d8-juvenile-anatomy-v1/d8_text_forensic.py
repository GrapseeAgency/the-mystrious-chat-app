"""Exact D8 saved-native Text ID and payload forensic; read-only."""
from pathlib import Path
import sys,runpy,hashlib,struct,collections,json,math,re
sys.dont_write_bytecode=True
base=Path(sys.argv[1]);d=base/'colorado-blue-spruce/native-author-guarded-d8';p=d/'Colorado-Blue-Spruce-Native-D8.blend';a=d/'author-proof.json';failed=d/'reopen-base.log';h=lambda x:hashlib.sha256(x).hexdigest()
assert h(p.read_bytes())=='75f98ee20ca77059cf927524cdb1fe6c7e065d4104df4fcb3895260a5b9443af' and p.stat().st_size==27757062
assert h(a.read_bytes())=='f0a6347ceb19788a177f59cca25416e78d63b9c61b0116f025fe3778e7421ef6' and h(failed.read_bytes())=='447ea41726410266d0b49d8b48365897df9c25f87203c71adf52a7b3e31271be'
helper=base/'maple-metadata-proof/clean_native_fileselect_metadata.py';assert h(helper.read_bytes())=='b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d'
m=runpy.run_path(str(helper),run_name='spruce_readonly_parser');raw=m['decode'](p);blocks=list(m['blocks'](raw))
dna=next(q for q in blocks if q[0]==b'DNA1');N,T,S,ST=m['sdna'](raw[dna[-2]:dna[-1]])
def struct_fields(t):
 i=next(i for i,z in enumerate(ST)if T[z[0]]==t);typ,fields=ST[i];cur=0;r={}
 for a,b in fields:
  n=N[b];size=math.prod(int(q)for q in re.findall(r'\[(\d+)\]',n))*(8 if '*'in n else S[a]);r[n]=(cur,size,T[a]);cur+=size
 assert cur==S[typ];return r
id=struct_fields('ID');tx=struct_fields('Text');line=struct_fields('TextLine')
assert id['name[66]']==(40,66,'char') and tx['lines']==(232,16,'ListBase')and line['*next'][0]==0 and line['*prev'][0]==8 and line['*line'][0]==16 and line['len'][0]==32
idx=collections.defaultdict(list)
for q in blocks:
 if q[2]:idx[q[2]].append(q)
def ty(q):return T[ST[q[3]][0]]
def ptr(i):return struct.unpack_from('<Q',raw,i)[0]
def name(q):return raw[q[-2]+40:q[-2]+106].split(b'\0',1)[0].decode('utf8')
def one(p,t):
 q=[z for z in idx[p]if ty(z)==t];assert q and all(raw[z[-2]:z[-1]]==raw[q[0][-2]:q[0][-1]]for z in q);return q[0]
matches=[z for z in blocks if z[0]==b'TX\0\0'and name(z).startswith('TXD8 · living juvenile cambium,')]
assert len(matches)==1
text=matches[0];assert ty(text)=='Text' and text[1]==280
full=name(text)[2:];authored='D8 · living juvenile cambium, needles and mature source continuity'
assert full!=authored and authored.startswith(full)
q=ptr(text[-2]+232);end=ptr(text[-2]+240);prev=0;ls=[];seen=set()
while q:
 assert q not in seen;seen.add(q);x=one(q,'TextLine');assert x[1]==40 and ptr(x[-2]+8)==prev
 lp=ptr(x[-2]+16);nn=struct.unpack_from('<i',raw,x[-2]+32)[0];assert nn>=0
 vs=[v for v in idx[lp]if v[1]>=nn+1 and raw[v[-2]+nn]==0 and v[0]==b'DATA'];assert vs
 y=vs[0];assert all(raw[z[-2]:z[-2]+nn]==raw[y[-2]:y[-2]+nn]for z in vs)
 ls.append(raw[y[-2]:y[-2]+nn]);prev=q;q=ptr(x[-2])
assert prev==end
body=b'\n'.join(ls);az=json.loads(a.read_bytes());expected={k:v for k,v in az.items()if k not in ('native_sha256','native_bytes')}
assert json.loads(body)==expected and body==json.dumps(expected,sort_keys=True).encode()
assert az['native_sha256']==h(p.read_bytes()) and az['native_bytes']==p.stat().st_size
print(json.dumps(dict(scope='Read-only actual saved D8 Text ID truncation and exact embedded payload proof',native_sha256=az['native_sha256'],native_bytes=az['native_bytes'],author_sha256=h(a.read_bytes()),failed_native_readback_log_sha256=h(failed.read_bytes()),decoded_native_sha256=h(raw),decoded_native_bytes=len(raw),actual_SDna_ID_name_field_bytes=66,actual_unique_Text_ID=full,actual_saved_ID_utf8_bytes=len(full.encode()),actual_authored_long_Text_ID=authored,actual_long_Text_ID_utf8_bytes=len(authored.encode()),actual_Text_line_count=len(ls),actual_Text_payload_bytes=len(body),actual_Text_payload_sha256=h(body),actual_Text_payload_exact_original_author_receipt_except_output_identity=True,actual_no_native_or_source_mutation=True),ensure_ascii=False,sort_keys=True,indent=2))
