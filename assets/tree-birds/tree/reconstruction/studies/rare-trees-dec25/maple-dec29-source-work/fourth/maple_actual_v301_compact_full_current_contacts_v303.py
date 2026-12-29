"""Typed exact source contact row preservation, no recomputation or claim of
physical clearance; reconstruct original canonical diagnostic rows."""
import base64,hashlib,json,zlib,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def encode(x):return dict(sha256=H(x.tobytes()),zlib_base64=base64.b64encode(zlib.compress(x.tobytes(),9)).decode(),shape=list(x.shape))
def decode(x):
 b=zlib.decompress(base64.b64decode(x['zlib_base64']));assert H(b)==x['sha256'];return np.frombuffer(b,'<i4').reshape(x['shape'])
def reconstruct(q):
 A=decode(q['headers']);B=decode(q['pairs']);rows=[]
 if q['kind']=='peer':
  last=None
  for i,j,d,n,k in A.tolist():
   if last!=(i,j):rows.append(dict(actor_i=i,actor_j=j,hits=[]));last=(i,j)
   rows[-1]['hits'].append(dict(fan=d,actual_pairs=n,actual_triangle_rows=B[k:k+n].tolist()))
 else:
  for i,j,n,k in A.tolist():rows.append(dict(leaf_actor=i,actual_host=j,actual_nonseat_triangle_pairs=n,actual_leaf_and_wood_triangle_rows=B[k:k+n].tolist()))
 b=raw(rows);assert H(b)==q['actual_original_source_sha256'] and len(b)==q['actual_original_source_bytes'];return b
def main(mode,inp,out):
 if mode=='pack':
  names=['actual-full-current-peer-holds.json','actual-full-current-wood-fan0-holds.json','actual-full-current-wood-fan1-holds.json'];Q=[]
  for index,name in enumerate(names):
   b=(inp/name).read_bytes();A=[];B=[]
   for r in json.loads(b):
    if index==0:
     for z in r['hits']:k=len(B);B+=z['actual_triangle_rows'];A.append([r['actor_i'],r['actor_j'],z['fan'],z['actual_pairs'],k])
    else:k=len(B);B+=r['actual_leaf_and_wood_triangle_rows'];A.append([r['leaf_actor'],r['actual_host'],r['actual_nonseat_triangle_pairs'],k])
   q=dict(name=name,kind='peer'if index==0 else'wood',headers=encode(np.asarray(A,'<i4')),pairs=encode(np.asarray(B,'<i4')),actual_original_source_sha256=H(b),actual_original_source_bytes=len(b));assert reconstruct(q)==b;Q.append(q)
  out.write_bytes(raw(Q));print(H(out.read_bytes()),len(out.read_bytes()))
 else:
  out.mkdir(exist_ok=False);Q=json.loads(inp.read_bytes());R={}
  for q in Q:b=reconstruct(q);(out/q['name']).write_bytes(b);assert H((out/q['name']).read_bytes())==H(b);R[q['name']]=H(b)
  (out/'proof.json').write_bytes(raw(R));print(R)
if __name__=='__main__':main(sys.argv[1],Path(sys.argv[2]),Path(sys.argv[3]))
