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
from primary_aerial_candidate import Candidate
import itertools
targets=['arm/01'];G=Candidate(a,L,F,targets)
for k in targets:
 old=G.metrics(k,x,282);print('OLD',k,old,flush=True)
 results=[]
 for alpha,extent,ca,cb,warp,bridge,shape in itertools.product((.45,.72,.91),(.04,.13),(.24,.38),(.32,),(.75,1.),(.32,),('cubic','two-ring')):
  arg=(alpha,extent,ca,cb,warp,bridge,shape);y,info=G.loft(k,x,282,*arg)
  if y is None:continue
  z=G.metrics(k,y,282);m=z['allLocalSharedEdgeDihedralDegrees'];rank=(m['over120'],m['over90'],m['mean'],m['max']);results.append((rank,arg,z,info))
 results.sort(key=lambda q:q[0]);print('CANDIDATES',len(results),flush=True)
 for rank,args,z,info in results[:8]:
  y,_=G.loft(k,x,282,*args);oc,nc=G.contacts_before_after(k,x,y,282);print('RESULT',json.dumps({'parameters':args,'newSurfaceMeasures':z,'actualOldLocalNonadjacentContacts':len(oc),'actualNewLocalNonadjacentContacts':len(nc),'actualNewUninheritedContacts':len(nc-oc),'details':info},sort_keys=True),flush=True)
