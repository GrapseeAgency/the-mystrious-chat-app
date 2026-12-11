"""Static evaluated lamina coplanar/near-coplanar contact supplement.
Not continuous clearance. Tolerances are explicit, not calibrated mechanics.
"""
import sys,json,math
from pathlib import Path
import bpy,numpy as np
from mathutils.kdtree import KDTree
TOL=1e-6;PARALLEL=1e-6

def coplanar_contact(a,b,tol=TOL):
 na=np.cross(a[1]-a[0],a[2]-a[0]);nb=np.cross(b[1]-b[0],b[2]-b[0]);la=np.linalg.norm(na);lb=np.linalg.norm(nb)
 if la<1e-14 or lb<1e-14:return False
 na/=la;nb/=lb
 if np.linalg.norm(np.cross(na,nb))>PARALLEL:return False
 if max(np.max(np.abs((b-a[0])@na)),np.max(np.abs((a-b[0])@nb)))>tol:return False
 drop=int(np.argmax(np.abs(na)));aa=np.delete(a,drop,axis=1);bb=np.delete(b,drop,axis=1)
 for poly in (aa,bb):
  for i in range(3):
   e=poly[(i+1)%3]-poly[i];axis=np.array([-e[1],e[0]]);length=np.linalg.norm(axis)
   if length<1e-14:continue
   axis/=length;x=aa@axis;y=bb@axis
   if x.max()<y.min()-tol or y.max()<x.min()-tol:return False
 return True

def self_check():
 a=np.array([[0.,0,0],[1.,0,0],[0,1.,0]])
 cases=[('coincident',a,True),('shifted-disjoint',a+[2,0,0],False),('separate-planes',a+[0,0,4*TOL],False),('partial',a+[.25,.25,0],True),('shared-edge',a+[1,0,0],True)]
 result={}
 for label,b,expected in cases:
  got=coplanar_contact(a,b);assert got==expected,(label,got,expected);result[label]=got
 result['tunneling']={str(t):coplanar_contact(a,a+[0,0,-1+4*t]) for t in [0,.25,.5,1]};assert list(result['tunneling'].values())==[False,True,False,False]
 return result

if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:];target=Path(args[0]);regression=self_check()
 if len(args)>1 and args[1]=='self-test':target.write_text(json.dumps(regression,indent=2));sys.exit()
 graph=bpy.context.evaluated_depsgraph_get();rows=[];degenerate=0
 for obj in bpy.context.scene.objects:
  if obj.get('kind')!='source-leaf':continue
  ev=obj.evaluated_get(graph);mesh=ev.data;coords=np.empty((len(mesh.vertices),3),np.float32);mesh.vertices.foreach_get('co',coords.ravel());mat=np.array(ev.matrix_world);v=coords[:526]@mat[:3,:3].T+mat[:3,3];mesh.calc_loop_triangles();indices=np.array([list(t.vertices) for t in mesh.loop_triangles]);indices=indices[np.all(indices<526,axis=1)];tri=v[indices];center=tri.mean(1);radii=np.linalg.norm(tri-center[:,None,:],axis=2).max(1);normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);norm=np.linalg.norm(normal,axis=1);valid=norm>=1e-14;degenerate+=int((~valid).sum());normal[valid]/=norm[valid,None]
  kd=KDTree(len(tri))
  for i,c in enumerate(center):kd.insert(c.tolist(),i)
  kd.balance();rows.append(dict(id=obj['source_organ_id'],lo=v.min(0),hi=v.max(0),tri=tri,center=center,radii=radii,maxRadius=float(radii.max()),normal=normal,valid=valid,kd=kd))
 rows.sort(key=lambda x:x['lo'][0]);hits=[];candidates=0;triangleCandidates=0
 for i,a in enumerate(rows):
  for b in rows[i+1:]:
   if b['lo'][0]>a['hi'][0]+TOL:break
   if np.any(a['lo']>b['hi']+TOL) or np.any(b['lo']>a['hi']+TOL):continue
   candidates+=1;count=0
   for j,ta in enumerate(a['tri']):
    if not a['valid'][j]:continue
    near=b['kd'].find_range(a['center'][j].tolist(),float(a['radii'][j]+b['maxRadius']+3*TOL))
    for _,k,distance in near:
     if not b['valid'][k] or distance>a['radii'][j]+b['radii'][k]+3*TOL:continue
     nb=b['normal'][k];na=a['normal'][j]
     if abs(float(np.dot(na,nb)))<1-PARALLEL*PARALLEL/2:continue
     tb=b['tri'][k]
     if abs(float(np.dot(tb[0]-ta[0],na)))>TOL:continue
     triangleCandidates+=1
     if coplanar_contact(ta,tb):count+=1
   if count:hits.append([a['id'],b['id'],count])
 out=dict(day=bpy.context.scene.get('source_day'),leafCount=len(rows),leafBoundsCandidates=candidates,triangleCandidates=triangleCandidates,detectedCoplanarOrNearContactPairs=hits,toleranceM=TOL,parallelNormalTolerance=PARALLEL,degenerateTriangleCount=degenerate,primitiveRegression=regression,scope='static coplanar/near-coplanar lamina supplement only; excludes continuous motion, clearance margins, petiole/bark/bird contacts')
 target.write_text(json.dumps(out,indent=2));print('coplanar/near pairs',len(hits),'triangle candidates',triangleCandidates,'degenerate',degenerate,flush=True)
