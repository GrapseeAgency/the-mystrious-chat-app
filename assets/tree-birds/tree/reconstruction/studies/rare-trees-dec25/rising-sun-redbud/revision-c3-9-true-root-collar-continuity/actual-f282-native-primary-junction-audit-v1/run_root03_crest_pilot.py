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
targets=[]
from root_plate_crest_candidate import RootCrestCandidate
newsource=D.parent/'revision-c3-10-actual-leaf-flight-and-soil/src';sys.path.insert(0,str(newsource));from leaf_mass_contact import exact_terrain_grid,ActualPolarGround,h32
p,e0,radii=exact_terrain_grid();assert len(p)==14743
# Bind directly to actual old stored terrain raw hash independently verified
# in the current previous native source soil audit.
oldexpect=json.loads((newsource/'ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json').read_text())['actualOriginalTrueNativeTerrainSource'];assert h32(p)==oldexpect['actualOriginalNativeSoilPositionsSHA256'];grade=ActualPolarGround(p,e0,radii);G=RootCrestCandidate(a,L,F);k='root/03'
old=G.metrics(k,x,282);print('OLD',old,flush=True)
import itertools
out=[]
for amp,flat in itertools.product((.18,.35,.50),(.05,.15,.24)):
 y,detail=G.solve(k,x,282,grade,amp,flat)
 if y is None:print('held',detail,flush=True);break
 oldc,newc=G.contacts_before_after(k,x,y,282);me=G.metrics(k,y,282)
 q={'parameters':[amp,flat],'actualOldContacts':len(oldc),'actualNewContacts':len(newc),'actualNewUninheritedContacts':len(newc-oldc),'actualOldSurfaceMeasures':old,'actualNewSurfaceMeasures':me,'details':detail}
 out.append(q);print('RESULT',json.dumps(q,sort_keys=True),flush=True)
path=Q/'ACTUAL-ROOT03-EXPOSED-CREST-MATURE-PILOT.json'
with path.open('x') as h:json.dump({'kind':'Actual original root03 mature source shape/real soil numerical pilot, no native or art claim','actualCurrentNativeSourceSHA256':H(P),'actualRootSourceMatureWoodPoseSHA256':want,'actualExactOldStoredTerrainPositionSHA256':h32(p),'actualTrials':out,'nativeStarted':False},h,indent=2,sort_keys=True);h.write('\n')
print('OUTPUT',H(path),flush=True)
