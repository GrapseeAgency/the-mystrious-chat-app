"""Minimal linear tunneling regression, NOT a continuous tree-motion certificate."""
import json,hashlib,sys,math
from pathlib import Path
import numpy as np
from mathutils import Quaternion,Euler
from mathutils.bvhtree import BVHTree
P=Path(sys.argv[sys.argv.index('--')+1]);out=Path(sys.argv[sys.argv.index('--')+2])
fixed=np.array([[0.,0.,0.],[1.,0.,0.],[0.,1.,0.]])
def moving(t):return fixed+np.array([0.,0.,-1.+4.*t])
def overlap(a,b):return bool(BVHTree.FromPolygons(a.tolist(),[[0,1,2]],all_triangles=True).overlap(BVHTree.FromPolygons(b.tolist(),[[0,1,2]],all_triangles=True)))
# Identical nondegenerate XY triangle footprints: contact iff their plane offset is zero.
observations=[dict(t=t,z=float(moving(t)[0,2]),analyticContact=bool(moving(t)[0,2]==0),bvhContact=overlap(fixed,moving(t))) for t in [0.,.25,.5,1.]]
assert [o['analyticContact'] for o in observations]==[False,True,False,False]
assert abs(np.cross(fixed[1]-fixed[0],fixed[2]-fixed[0])[2])==1
policy=json.loads((P/'shared-policy.json').read_text())['policy'];old=json.loads((P/'baseline-v10-policy.json').read_text())['corrections']
contacts=json.loads((P/'day-1079/contact-baseline.json').read_text());x,y,_=contacts['detected_lamina_crossings'][0]
with np.load(P/'day-1079/state.npz') as z:a={k:z[k] for k in z.files}
ids=a['ids'].tolist();tri=a['tri'].tolist()
def rot(p):return Euler(tuple(math.radians(v) for v in p[:3]),'XYZ').to_quaternion()
def surface(k,corrected):
 i=ids.index(k);c=old.get(k);prior=c['rotationDegrees']+[c['midribWeight'],c['edgeWeight']] if c else [0,0,0,0,0];p=policy.get(k,prior) if corrected else prior
 q=Quaternion(a['quats'][i])@rot(prior).inverted()@rot(p)
 local=a['xyz'][i]+(p[3]-prior[3])*a['mid'][i]+(p[4]-prior[4])*a['edge'][i]
 return local@np.array(q.to_matrix()).T+a['roots'][i]
def pair_hit(corrected):
 aa,bb=surface(x,corrected),surface(y,corrected)
 return len(BVHTree.FromPolygons(aa.tolist(),tri,all_triangles=True,epsilon=0).overlap(BVHTree.FromPolygons(bb.tolist(),tri,all_triangles=True,epsilon=0)))
receipt=dict(status='REGRESSION_ONLY_NOT_CONTINUOUS_CLEARANCE',synthetic=dict(interval=[0,1],motion='moving triangle z=-1+4t; linear vertex motion, identical XY footprints',fixed=fixed.tolist(),observations=observations,exactContactTime=.25,endpointsAndMidpointMiss=True),actualPair=dict(day=1079,ids=[x,y],beforeTriangleContacts=pair_hit(False),afterTriangleContacts=pair_hit(True)),hashes={n:hashlib.sha256((P/n).read_bytes()).hexdigest() for n in ['shared-policy.json','baseline-v10-policy.json','day-1079/state.npz','day-1079/contact-baseline.json']},limits=['No swept verification of all actual leaves','Actual tree poses are date-regenerated; linear vertex interpolation is not certified runtime quaternion, growth, flex or gust motion','Seasonal cohort clearance remains separate and failing','No native Profile acceptance'])
assert receipt['actualPair']['beforeTriangleContacts']>0
out.write_text(json.dumps(receipt,indent=2));print(receipt['actualPair'],observations)
