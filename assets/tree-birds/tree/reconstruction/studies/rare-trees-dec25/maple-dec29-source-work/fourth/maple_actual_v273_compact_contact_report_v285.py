"""Exact compact strict physical leaf contact reports using typed triangle
pair arrays, not arbitrary file splitting; rebuild old/new full canonical rows."""
import argparse,base64,hashlib,json,zlib
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def enc(x):return base64.b64encode(zlib.compress(x.tobytes(),9)).decode('ascii')
def dec(x,h,n):
 b=zlib.decompress(base64.b64decode(x));assert H(b)==h;return np.frombuffer(b,'<i4').reshape(-1,n)
def rebuild(q):
 A=dec(q['actual_actor_fan_i32_zlib'],q['actual_actor_fan_i32_sha256'],5);B=dec(q['actual_triangle_pair_i32_zlib'],q['actual_triangle_pair_i32_sha256'],2);rows=[];last=None
 for i,j,d,n,k in A.tolist():
  if last!=(i,j):rows.append(dict(actor_i=i,actor_j=j,hits=[]));last=(i,j)
  rows[-1]['hits'].append(dict(fan=d,actual_pairs=n,actual_triangle_rows=B[k:k+n].tolist()))
 r=dict(q['actual_report_metadata'],actual_held_rows=rows);b=raw(r);assert H(b)==q['actual_exact_original_report_sha256'];return b
def main(mode,inp,out):
 if mode=='pack':
  b=inp.read_bytes();r=json.loads(b);A=[];B=[]
  for row in r['actual_held_rows']:
   for z in row['hits']:
    k=len(B);B+=z['actual_triangle_rows'];A.append([row['actor_i'],row['actor_j'],z['fan'],z['actual_pairs'],k])
  A=np.asarray(A,'<i4');B=np.asarray(B,'<i4');q=dict(actual_exact_original_report_sha256=H(b),actual_report_metadata={k:v for k,v in r.items()if k!='actual_held_rows'},actual_actor_fan_i32_sha256=H(A.tobytes()),actual_actor_fan_i32_zlib=enc(A),actual_triangle_pair_i32_sha256=H(B.tobytes()),actual_triangle_pair_i32_zlib=enc(B));assert rebuild(q)==b;out.write_bytes(raw(q));print(H(out.read_bytes()),len(out.read_bytes()))
 else:
  b=rebuild(json.loads(inp.read_bytes()));out.write_bytes(b);print(H(b),len(b))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('pack','replay'));p.add_argument('inp',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.mode,a.inp,a.out)
