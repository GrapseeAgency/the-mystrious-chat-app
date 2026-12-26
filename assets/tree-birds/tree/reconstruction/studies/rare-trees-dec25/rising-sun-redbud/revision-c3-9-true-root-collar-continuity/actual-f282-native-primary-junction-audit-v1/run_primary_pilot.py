from pathlib import Path
import hashlib,json,struct,mmap,sys
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;sys.path.insert(0,str(D/'src'));import cambial_wood as C
from primary_aerial_geometry import PrimaryAerialGeometry
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
E=D/'native-true-root-stock-v6/EXPECTED-TRUE-ROOT-NATIVE-STOCK.json';e=json.loads(E.read_text());n=e['expectedWoodVertices'];want=e['oldAndNewSourceWoodPoseHashes']['new']['282'];P=D/'sanitized-v1'/(e['nativeFileStem']+'.portable.blend');assert H(P)=='4e6c928fae3ebedbfd0aca5444241862cd1de6ddb3037966ad0611a649ee7e73'
with P.open('rb') as h,mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as m:
 o=12
 while o+24<=len(m):
  c,z,p,s,nr=struct.unpack_from('<4sIQii',m,o);i=o+24;j=i+z
  if c==b'DATA' and z==n*12 and hashlib.sha256(m[i:j]).hexdigest()==want:x=np.frombuffer(m[i:j],dtype='<f4').reshape(n,3).copy();break
  o=j
 else:raise AssertionError()
sp,a=C.grow_tree('rising-sun-redbud');F,M,L=C.wood_geom(a)
targets=[k for k,t in a.items() if t['host']=='stem' and not t['root']];G=PrimaryAerialGeometry(a,L,F,targets)
for k in targets:
 r=G.report(k,x,282);print(json.dumps(r,sort_keys=True),flush=True)
