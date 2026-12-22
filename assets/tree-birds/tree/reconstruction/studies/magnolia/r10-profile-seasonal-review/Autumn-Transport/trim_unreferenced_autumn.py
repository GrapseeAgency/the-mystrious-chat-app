"""Remove only globally unreferenced packed vertices without changing any submitted draw."""
import gzip,hashlib,json,struct,sys
from pathlib import Path
import numpy as np
src,dst=map(Path,sys.argv[1:])
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=gzip.decompress(src.read_bytes())
assert len(raw)==21981762 and sha(raw)=='9986b88a5836444e660a15fee53bf393aca69b3b526bbea6c78c02cc2a68a6ba'
def decode(raw):
 h,k=struct.unpack_from('<II',raw,8);assert raw[:8]==b'ANXMGPU1' and 16+h+k==len(raw)
 return json.loads(raw[16:16+h]),memoryview(raw)[16+h:]
m,old=decode(raw);p=bytearray();removed=0
print('decoded',len(m['meshes']),flush=True)
assert m['source']['frame']==9825 and m['source']['exact_actors']==29177 and m['triangle_instances']==5879031
def append(b):
 o=len(p);p.extend(b);return o
def extract(b,o,k):
 assert 0<=o<=len(b)-k and k>0
 return b[o:o+k]
def index(b,m):
 return np.frombuffer(extract(b,m['i'],m['k']*m['width']),dtype={2:'<u2',4:'<u4'}[m['width']]).copy()
out=json.loads(json.dumps(m))
for k,(a,b) in enumerate(zip(m['meshes'],out['meshes'])):
 st=a.get('stride',24);n=a['n'];ids=index(old,a)
 assert int(ids.max())<n and len(ids)%3==0 and st in (24,32)
 active=np.flatnonzero(np.bincount(ids,minlength=n))
 if len(active)==n:
  b['v']=append(extract(old,a['v'],n*st));b['i']=append(extract(old,a['i'],a['k']*a['width']));continue
 lookup=np.empty(n,dtype=ids.dtype);lookup[active]=np.arange(len(active),dtype=ids.dtype)
 remap=lookup[ids]
 removed+=n-len(active)
 v=np.frombuffer(extract(old,a['v'],n*st),dtype=np.uint8).reshape(n,st)
 vv=v[active].copy()
 b['n']=len(active);b['v']=append(vv.tobytes())
 b['i']=append(remap.astype(ids.dtype).tobytes())
 nd=index(p,b)
 assert np.array_equal(active[nd],ids)
 assert np.array_equal(vv[nd],v[ids])

for a,b in zip(m['draws'],out['draws']):
 if a.get('batched'):continue
 b['t']=append(extract(old,a['t'],64*a['n']))
 assert p[b['t']:b['t']+64*a['n']]==extract(old,a['t'],64*a['n'])
for name,w in (('matrix',64),('palette',16)):
 a=m['batch_tables']; o=a[name+'_offset']; k=a[name+'_rows']*w
 q=append(extract(old,o,k)); out['batch_tables'][name+'_offset']=q
 assert p[q:q+k]==extract(old,o,k)
assert removed and out['source']==m['source'] and out['fixed_view']==m['fixed_view'] and out['triangle_instances']==m['triangle_instances']
h=json.dumps(out,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()
decoded=b'ANXMGPU1'+struct.pack('<II',len(h),len(p))+h+p
print('proof-complete pre-zip',removed,len(decoded),flush=True)
meta,body=decode(decoded);assert meta==out and body==p
z=gzip.compress(decoded,compresslevel=6,mtime=0)
print('compressed',len(z),flush=True)
assert gzip.decompress(z)==decoded and len(decoded)<=27000000 and len(z)<=16000000,'transport remained over cap'
with dst.open('xb') as f:f.write(z)
report={'unreferenced_vertices_removed':removed,'gzip_bytes':len(z),'gzip_sha256':sha(z),'decoded_bytes':len(decoded),'decoded_sha256':sha(decoded),'gpu_bytes':len(p),'frame':9825,'draws':len(m['draws']),'triangles':m['triangle_instances'],'actors':m['source']['exact_actors'],'fixed_view':m['fixed_view']}
out=dst.with_suffix('.receipt.json')
with out.open('x') as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(report),flush=True)
