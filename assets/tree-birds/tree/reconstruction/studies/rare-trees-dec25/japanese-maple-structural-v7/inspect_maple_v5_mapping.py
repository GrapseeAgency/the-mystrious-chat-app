"""Read-only Maple V5 ancestry and exact actual pose/source proof. Four explicit authorized input paths; no writes/native."""
from pathlib import Path
import runpy,hashlib,struct,math,re,json,collections,sys
sys.dont_write_bytecode=True
p,d,helper,src=map(Path,sys.argv[1:]);assert hashlib.sha256(helper.read_bytes()).hexdigest()=='b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d' and hashlib.sha256(src.read_bytes()).hexdigest()=='275e22fff5942cf7ed72a74814072051d5f52e370d8c1e2ed3ec433b66802ec2'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='fb6bb918c1dc1f1ceffcc068078d0830ee2fa83c31fea318b7ebc754a7d72012' and hashlib.sha256(d.read_bytes()).hexdigest()=='d736387b4351199787e559cde7b13ef6c6ee1ee411cbbf667b8545fa3ec5892b'
m=runpy.run_path(str(helper),run_name='maple_readonly_parser')
raw=m['decode'](p);bs=list(m['blocks'](raw));dna=next(q for q in bs if q[0]==b'DNA1');names,types,sizes,structs=m['sdna'](raw[dna[-2]:dna[-1]])
idx=collections.defaultdict(list)
for q in bs:
 if q[2]:idx[q[2]].append(q)
def ty(q):return types[structs[q[3]][0]]
def ptr(i):return struct.unpack_from('<Q',raw,i)[0]
def name(q):return raw[q[-2]+40:q[-2]+106].split(b'\0',1)[0].decode('utf8')
def one(p,expected=None):
 q=[z for z in idx[p]if expected is None or ty(z)==expected];assert len(q)>=1
 if len(q)>1:assert all(z[:2]==q[0][:2] and raw[z[-2]:z[-1]]==raw[q[0][-2]:q[0][-1]]for z in q)
 return q[0]
def extract(t):
 assert ty(t)=='Text' and t[1]==280
 q=ptr(t[-2]+232);end=ptr(t[-2]+240);prev=0;ls=[];seen=set()
 while q:
  assert q not in seen;seen.add(q);x=one(q,'TextLine');assert x[1]==40 and ptr(x[-2]+8)==prev
  lp=ptr(x[-2]+16);nn=struct.unpack_from('<i',raw,x[-2]+32)[0]
  assert nn>=0
  choices=[v for v in idx[lp]if v[1]>=nn+1 and raw[v[-2]+nn]==0 and v[0]==b'DATA'];assert choices
  line=choices[0];assert all(raw[q0[-2]:q0[-2]+nn]==raw[line[-2]:line[-2]+nn]for q0 in choices)
  ls.append(raw[line[-2]:line[-2]+nn]);prev=q;q=ptr(x[-2])
 assert prev==end
 return b'\n'.join(ls)

T=next(q for q in bs if q[0]==b'TX\0\0' and name(q).startswith('TXMAPLE • exact provenance'))
body=extract(T);assert hashlib.sha256(body).hexdigest()=='7ae70eeef73ff3965e8f4cff876325e63022702d96344625ad9bddd843ad4c06'
j=json.loads(body);actual=j['original_authored_organ_order'];donor=json.loads(d.read_bytes());A=donor['stems']
assert actual[:980]==[[a['id'],a['pa'],a['attach']]for a in A] and len(actual)==1040 and j['root']==donor['rootId']
assert len({a[0]for a in actual})==1040 and all(a[1]<i and a[0].startswith('new-maple-fan-')for i,a in enumerate(actual[980:],980))
actsha=hashlib.sha256(json.dumps(actual,separators=(',',':')).encode()).hexdigest()
ob=next(q for q in bs if q[0]==b'OB\0\0' and name(q).startswith('OBAuthored living maple x980')); mesh=one(ptr(ob[-2]+392),'Mesh')
v,e,f,l=struct.unpack_from('<4i',raw,mesh[-2]+240);assert (v,e,f,l)==(51512,98424,46912,187648)
def data(p,sz):
 z=[q for q in idx[p]if q[0]==b'DATA'and q[1]==sz];assert z
 assert all(raw[q[-2]:q[-1]]==raw[z[0][-2]:z[0][-1]]for q in z)
 return raw[z[0][-2]:z[0][-1]]
lay=one(ptr(mesh[-2]+1008),'CustomDataLayer');assert lay[4]==2 and raw[lay[-2]+32:lay[-2]+100].split(b'\0',1)[0]==b'.corner_vert'
corner=data(ptr(lay[-2]+104),4*l);off=data(ptr(mesh[-2]+256),4*(f+1))
corn=struct.unpack('<'+'I'*l,corner);offset=struct.unpack('<'+'I'*(f+1),off);assert offset==tuple(4*i for i in range(f+1))
pol=[tuple(corn[offset[i]:offset[i+1]])for i in range(f)]
api=runpy.run_path(str(src),run_name='maple_source_math_only');L=api['layout'](pol,v,actual)
assert len(L)==1040
old_v=L[980][0];old_f=sum(s*(n-1)for _,n,s in L[:980]);layout_sha=hashlib.sha256(json.dumps(L,separators=(',',':')).encode()).hexdigest()
old_diff=[i for i,(off,n,s)in enumerate(L[:980])if n!=len(A[i]['ring']) or s!=(8 if A[i].get('leader')else 6 if A[i]['size']>.006 else 4)]
assert actsha==api['FULL_ORDER_SHA'] and hashlib.sha256(corner).hexdigest()==api['CORNER_SHA'] and hashlib.sha256(off).hexdigest()==api['FACE_OFFSET_SHA'] and layout_sha==api['ACTUAL_LAYOUT_SHA'] and old_v==49412 and old_f==45112 and not old_diff

key=one(ptr(mesh[-2]+224),'Key');q=ptr(key[-2]+264);last=ptr(key[-2]+272);pr=0;extra=hashlib.sha256();full=hashlib.sha256();stats=[]
import numpy as np
D=api['directions'](donor)
while q:
 k=one(q,'KeyBlock');assert ptr(k[-2]+8)==pr and k[1]==184
 nam=raw[k[-2]+48:k[-2]+112].split(b'\0',1)[0].decode('utf8');elems=struct.unpack_from('<i',raw,k[-2]+32)[0];assert elems==v
 b=data(ptr(k[-2]+40),v*12);extra.update(nam.encode());extra.update(b[old_v*12:]);full.update(nam.encode());full.update(b)
 V=np.frombuffer(b,dtype='<f4').reshape(-1,3).astype('f8');frame=1 if nam=='Basis'else int(nam.split()[-1])
 Z,info=api['refine'](V,L[:980],A,D,frame)
 assert Z.shape==V.shape and Z[old_v:].astype('<f4').tobytes()==b[old_v*12:]
 info['changed_original_native_float32_vertices']=int(np.count_nonzero(np.any(Z[:old_v].astype('<f4')!=V[:old_v].astype('<f4'),axis=1)));stats.append(info)
 pr=q;q=ptr(k[-2])
assert pr==last and len(stats)==15
assert full.hexdigest()==api['OLD_POSE_COORD_SHA'] and extra.hexdigest()==api['V4_APPEND_POSE_SHA']
print(json.dumps(dict(scope='Read-only exact V5 SDNA ancestry, face ring runs and actual saved pose math; no Blender or writes',master_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),decoded_native_sha256=hashlib.sha256(raw).hexdigest(),provenance_text_sha256=hashlib.sha256(body).hexdigest(),full_ancestry_sha256=actsha,authoritative_original_axes=980,actual_appended_fan_axes=60,exact_corner_index_sha256=hashlib.sha256(corner).hexdigest(),exact_face_offset_sha256=hashlib.sha256(off).hexdigest(),actual_ring_run_sha256=layout_sha,original_wood_vertices=old_v,original_wood_faces=old_f,appended_fan_vertices=v-old_v,appended_fan_faces=f-old_f,exact_original_pose_coordinates_sha256=full.hexdigest(),exact_unchanged_appended_pose_sha256=extra.hexdigest(),actual_per_pose_source_arithmetic=stats,source_root_compass=D),indent=2))
