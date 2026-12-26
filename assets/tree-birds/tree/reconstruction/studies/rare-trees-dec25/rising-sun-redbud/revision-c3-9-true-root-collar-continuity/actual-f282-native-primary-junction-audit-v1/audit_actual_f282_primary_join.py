#!/usr/bin/env python3
"""Actual accepted C3.9 f282 rendered root plate source diagnosis. Exact
stored source mature wood plus actual matched camera. Native optical render
unchanged; no new bpy or geometry. Locate visible wood-only ray witnesses
and analyze actual parent/child seam and existing socket topology."""
from pathlib import Path
import hashlib,json,struct,mmap,sys,importlib.util
from collections import defaultdict,Counter
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent
sys.path.insert(0,str(D/'src'));import cambial_wood as C
from root_collar_fairing import normal,angle,stats
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def I(x):return hashlib.sha256(np.asarray(x,dtype='<i4').tobytes()).hexdigest()
E=D/'native-true-root-stock-v6/EXPECTED-TRUE-ROOT-NATIVE-STOCK.json';assert H(E)=='aaa3a02150fe6b404da1862f86c5458c4fd6dbecc6abcdc16242a08ee7618e48';e=J(E)
stock=D/'proof-native-true-root'/(e['nativeFileStem']+'.compact.inspect.json');assert H(stock)=='dce8ca3aa1c476b5b6b09c8357f3de723ab2bbc13cd7e283b42d4b5176c1d0f7'
path=D/'sanitized-v1'/(e['nativeFileStem']+'.portable.blend');assert H(path)=='4e6c928fae3ebedbfd0aca5444241862cd1de6ddb3037966ad0611a649ee7e73'
rp=D/'proof-native-matched-root-f282-pair-v2-rgb8-check/after';opt=next(rp.glob('*.json'));png=next(rp.glob('*.png'))
assert H(opt)=='029d11d3c89a215e3629f6887419d8a68437fc6d7ebdcd29d8ef053b579b75d2' and H(png)=='5861feffda28325d82e38c2b5bdf65a311e776b4c06c2df884d52c28a479f13b'
camera=J(opt)['actualCameraWitness'];M=np.array(camera['actualCameraWorldMatrix'],float);assert camera['actualLensMM']==39. and camera['actualSensorHeightMM']==24. and camera['actualSensorFit']=='VERTICAL'
src=D/'src/cambial_wood.py';p0=D/'actual-native-leaf-fall-mass-continuity-audit-v1/read_actual_redbud_native_leaf_soil_geometry.py'
assert H(p0)=='c30010132653935db35030ecd8b26462e5fe6490e11f8ef6b3b946cc56eef349';s=importlib.util.spec_from_file_location('sdna',p0);r=importlib.util.module_from_spec(s);s.loader.exec_module(r)
sp,a=C.grow_tree('rising-sun-redbud');faces,meta,L=C.wood_geom(a);n=e['expectedWoodVertices'];assert len(meta)==n and len(faces)==e['expectedWoodPolygons'] and len(L.sockets)==e['expectedOriginalSharedGrafts']
want=e['oldAndNewSourceWoodPoseHashes']['new']['282'];bas=e['oldAndNewSourceWoodPoseHashes']['new']['1'];pose={}
with path.open('rb') as h,mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as m:
 o=12;ptrs={};dupes=set();blocks=[]
 while o+24<=len(m):
  c,z,p,s,nr=struct.unpack_from('<4sIQii',m,o);i=o+24;j=i+z;assert j<=len(m)
  if p:
   if p in ptrs:dupes.add(p)
   else:ptrs[p]=(c,i,j,s,nr)
  blocks.append((c,i,j,s,nr,p))
  if c==b'DNA1':dna=bytes(m[i:j])
  if c==b'DATA' and z==n*12:
   sha=hashlib.sha256(m[i:j]).hexdigest()
   if sha in (want,bas):pose[sha]=np.frombuffer(m[i:j],dtype='<f4').reshape(n,3).copy()
  if c==b'ENDB':assert j==len(m);break
  o=j
 assert set(pose)=={want,bas};F0=r.forms(dna);by={z:(i,n,ls) for i,(z,n,ls) in enumerate(F0)};mid=by[b'Mesh'][0]
 def ptr(off):return struct.unpack_from('<Q',m,off)[0]
 def get(p,size=None):
  assert p in ptrs and p not in dupes
  c,u,v,s,n=ptrs[p]
  if size is not None:assert v-u==size
  return u,v
 for c,i,j,s,nr,p in blocks:
  if s!=mid or j-i!=1712:continue
  name=m[i+40:i+106].split(b'\0',1)[0][2:].decode('utf8')
  if not name.startswith('Rooted perennial cambium'):continue
  cnt,edg,polys,loops=struct.unpack_from('<4i',m,i+240);assert cnt==n and polys==len(faces)
  u,v=get(ptr(i+256),size=(polys+1)*4);actualOffset=np.frombuffer(m[u:v],dtype='<i4').copy();assert np.array_equal(actualOffset,np.r_[0,np.cumsum([len(q)-1 for q in faces])])
  u,v=get(ptr(i+1008));assert (v-u)%120==0
  for l in range(u,v,120):
   label=m[l+32:l+100].split(b'\0',1)[0]
   if label==b'.corner_vert':
    p0,q0=get(ptr(l+104),size=loops*4);actualCorner=np.frombuffer(m[p0:q0],dtype='<i4').copy();assert np.array_equal(actualCorner,np.asarray([z for q in faces for z in q[:-1]],dtype='<i4'))
  break
 else:raise AssertionError('original actual native wood mesh absent')
 assert len(actualCorner)==loops
base=pose[bas];x=pose[want];assert F(x)==want
# Actual exact source shape math and native source wood wind for f282.
srcworld=lambda b: (b[0]+(b[1]-b[0])).astype('<f4')
x0=srcworld((base,x));fx,fy,fz=x0.T;f=np.float32
phase=f(282/24.);lift=np.power(np.clip(fz/f(4.65),f(0),f(1)),f(1.52));w1=np.sin(f(phase*f(1.79))+(fx*f(.73)+fz*f(-.38)));w2=np.sin(f(phase*f(3.73))+fy*f(1.12));offset=np.stack((lift*(w1*f(.071)+w2*f(.022)),lift*(w1*f(.029)+w2*f(.014)),lift*w2*f(.008)),1);v=(x0+offset).astype('<f4')
active=(np.asarray(L.face_start)<=282)&(282<np.asarray(L.face_end));edges=defaultdict(list);T=[];TF=[]
for fi,p in enumerate(faces):
 if not active[fi]:continue
 p=p[:-1]
 for ii,jj in zip(p,np.roll(p,-1)):edges[tuple(sorted((int(ii),int(jj))))].append(fi)
 # Fan of the original polygon used as conservative source triangulation;
 # quads are split 0-2. Exact rendered native ngon tessellation not assumed.
 for j in range(1,len(p)-1):T.append((p[0],p[j],p[j+1]));TF.append(fi)
T=np.asarray(T,int);TF=np.asarray(TF,int)
def ray(px,py):
 origin=M[:3,3];sx=((px+.5)/360*2-1)*24/78*360/640;sy=(1-(py+.5)/640*2)*24/78;dir=M[:3,0]*sx+M[:3,1]*sy-M[:3,2];dir/=np.linalg.norm(dir)
 A=v[T[:,0]].astype(float);B=v[T[:,1]].astype(float);C1=v[T[:,2]].astype(float);edge1=B-A;edge2=C1-A;h=np.cross(dir,edge2);det=np.einsum('ij,ij->i',edge1,h);valid=np.abs(det)>1e-10;idx=np.flatnonzero(valid);d=det[idx]
 s=origin-A[idx];u=np.einsum('ij,ij->i',s,h[idx])/d;ok=(u>=-1e-8)&(u<=1+1e-8);idx=idx[ok];d=d[ok];s=s[ok];u=u[ok];q=np.cross(s,edge1[idx]);vv=np.dot(q,dir)/d;tt=np.einsum('ij,ij->i',edge2[idx],q)/d;ok=(vv>=-1e-8)&(u+vv<=1+1e-8)&(tt>0)
 idx=idx[ok];tt=tt[ok]
 if not len(idx):return {'pixelXY':[px,py],'sourceWoodRayMiss':True}
 k=int(np.argmin(tt));tri=T[idx[k]];face=faces[TF[idx[k]]][:-1];owners=Counter(meta[i][0] for i in face)
 return {'pixelXY':[px,py],'sourceWoodRayDistanceM':float(tt[k]),'pointM':(origin+tt[k]*dir).tolist(),'faceOrdinal':int(TF[idx[k]]),'facePointOwnerOrdinals':dict(owners),'actualOriginalRingStations':sorted(set((str(meta[i][0]),float(meta[i][1])) for i in face))}
samples=[(227,328),(214,327),(203,332),(234,320),(221,308),(147,245),(161,244),(173,250),(182,249),(175,219),(223,183),(216,176),(235,161),(205,201),(171,395),(173,381),(184,366),(152,353),(190,362),(160,312)]
rays=[ray(px,py) for px,py in samples]
norms={}
def vn(fi):
 if fi not in norms:norms[fi]=normal(v[np.asarray(faces[fi][:-1],int)].astype(float))
 return norms[fi]
def edge_angle(ed):
 ix=edges[tuple(sorted(map(int,ed)))];assert len(ix)==2
 return angle(vn(ix[0]),vn(ix[1]))
def measured(k):
 sock=L.sockets[k];bn=sock['boundary'];shaft0,side,t=L[k];shaft=list(range(shaft0,shaft0+side));cs=[v[np.arange(shaft0+i*side,shaft0+(i+1)*side)].mean(0).astype(float) for i in range(len(t))]
 rings=[]
 for ii in range(min(8,len(t))):
  q=v[shaft0+ii*side:shaft0+(ii+1)*side].astype(float);r=np.linalg.norm(q-q.mean(0),axis=1)
  rings.append({'sourceRingParameter':float(t[ii]),'centerM':q.mean(0).tolist(),'meanRadiusM':float(r.mean()),'minRadiusM':float(r.min()),'maxRadiusM':float(r.max())})
 ys=[edge_angle(ed) for ed in zip(bn,np.roll(bn,-1))];zs=[edge_angle(ed) for ed in zip(shaft,np.roll(shaft,-1))]
 return {'axis':k,'sharedParentSocket':True,'hostAxis':sock['host'],'hostSeatParameter':float(sock['seat']),'actualSocketAngularCells':int(sock['angularCells']),'actualSocketAxialCells':int(sock['axialCells']),'actualNativeSourceWindEmulatedSharedHostDihedralDegrees':stats(ys),'actualNativeSourceWindEmulatedShaftDihedralDegrees':stats(zs),'actualNativeSourceBranchCrossSections':rings,'actualProximalCenterlineTurnDegrees':angle((cs[1]-cs[0])/np.linalg.norm(cs[1]-cs[0]),(cs[2]-cs[1])/np.linalg.norm(cs[2]-cs[1]))}
direct=[k for k,x0 in a.items() if x0['host']=='stem' and not x0['root']]
reports=[]
for k in direct:
 if k in L.sockets:reports.append(measured(k))
 else:
  b,side,t=L[k];q=v[b:b+side].astype(float);reports.append({'axis':k,'sharedParentSocket':False,'actualSourceReason':next((reason for axis,reason in L.skipped if axis==k),'not candidate'),'actualRootBaseM':q.mean(0).tolist(),'actualBaseMeanRadiusM':float(np.linalg.norm(q-q.mean(0),axis=1).mean()),'actualOwnerSeatParameter':float(a[k]['seat'])})
# Root exposed ridge vertical/radial detail at the same native source age.
root=[]
for k in (q for q in a if a[q].get('c1_root_class')=='primary'):
 b,n0,t=L[k];tube=v[b:b+n0*len(t)].reshape(-1,n0,3).astype(float);cent=tube.mean(1);top=np.array([(q[:,2]-np.array([C.ground_grade('rising-sun-redbud',u[0],u[1]) for u in q])).max() for q in tube]);width=np.linalg.norm(tube-cent[:,None,:],axis=2).mean(1);root.append({'axis':k,'actualRootCenterlineM':cent.tolist(),'actualMeanRootRadiiM':width.tolist(),'sourceApproxTopAboveAuthoredAnalyticGradeM':top.tolist()})
out={'kind':'Actual C3.9 saved mature source+actual matched f282 optical camera, source diagnosis only; exact source face/corner order and stored mature/initial shape key bytes; source wind arithmetic and own wood-only ray intersections, no native launch','actualNativeNeutralRawSHA256':H(path),'actualNativePriorStockSHA256':H(stock),'actualOriginalNativeOpticReceiptSHA256':H(opt),'actualMatchedAfterPNG256':H(png),'actualOriginalSourceWoodPoseSHA256':want,'actualOriginalSourceWoodBasisSHA256':bas,'actualOriginalNativeFaceOffsetSHA256':I(actualOffset),'actualOriginalNativeFaceCornerSHA256':I(actualCorner),'actualSourceWoodLayoutSHA256':H(src),'actualDirectPrimaryAerialBranches':reports,'actualOriginalVisibleCameraWoodOnlyRaySamples':rays,'actualPrimaryRootSourceGradeWitnesses':root,'nativeStarted':False,'limit':'Actual saved indexed wood/current f282 camera and source wind; no lighting/grass/leaf/optical ray tracing and not exact Blender native evaluated tessellation. Rays identify wood surface owners under selected visible image coordinates; the image is an existing native proof. Root grade here is source analytic near-root grade, not native terrain loop triangles; contact redesign must check the exact actual original soil source. All original wood topology/geometry immutable.'}
with (Q/'ACTUAL-C39-F282-NATIVE-PRIMARY-JUNCTION-AUDIT.json').open('x') as f:json.dump(out,f,indent=2,sort_keys=True);f.write('\n')
print('REPORT',H(Q/'ACTUAL-C39-F282-NATIVE-PRIMARY-JUNCTION-AUDIT.json'))
for q in reports:print(q['axis'],q['sharedParentSocket'],q.get('actualNativeSourceWindEmulatedSharedHostDihedralDegrees'),q.get('actualNativeSourceWindEmulatedShaftDihedralDegrees'))
for q in rays:print(q['pixelXY'],q.get('facePointOwnerOrdinals'))
