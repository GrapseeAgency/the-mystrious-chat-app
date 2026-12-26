#!/usr/bin/env python3
"""Actual independent stock Blender readback of physically corrected wood and organs.
No scene save or rendering. Native contacts plus exact stored source identities.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,json,math,resource,sys,time
from collections import Counter,defaultdict
import numpy as np
import bpy
from mathutils import Vector
Q=Path(__file__).resolve().parent;D=Q.parent;slug=D.parent.name;bee=slug=='copper-beech';P=D.parent/('revision-c2-6-juvenile-node-coverage' if bee else 'revision-c3-7-cultivar-lamina-pigment')
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
EXPECTED={'rising-sun-redbud':'aaa3a02150fe6b404da1862f86c5458c4fd6dbecc6abcdc16242a08ee7618e48'}
TOKEN='BOUNDED_EXACT_TRUE_ROOT_STOCK_INSPECT_ONLY'
def need(c,m):
 if not c:raise RuntimeError(m)
def H(p):
 need(p.is_file() and not p.is_symlink(),'actual exact regular file')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def F(v):return hashlib.sha256(np.asarray(v,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def mod(file,h):
 need(H(file)==h,'exact prior stock helper')
 spec=importlib.util.spec_from_file_location('exact_native_'+file.stem,file);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def coords(data,n):
 a=np.empty(n*3,dtype='<f4');data.foreach_get('co',a);need(np.isfinite(a).all(),'actual finite native vertex source');return a.reshape(-1,3)
def field(m,k,t):
 x=m.attributes[k];need(x.domain=='POINT' and x.data_type==t and len(x.data)==len(m.vertices),'actual stored native attr '+k)
 a=np.empty((len(x.data),3) if t=='FLOAT_VECTOR' else len(x.data),dtype='<f4');x.data.foreach_get('vector' if t=='FLOAT_VECTOR' else 'value',a.ravel());need(np.isfinite(a).all(),'actual finite native point field '+k);return a
def deck(o,hashes):
 m=o.data;v={int(k):x for k,x in hashes.items()};dates=sorted(v);n=len(m.vertices)
 if len(set(v.values()))==1:
  need(m.shape_keys is None and F(coords(m.vertices,n))==v[dates[0]],'actual stored fixed physical organ point source '+o.name)
  return {'object':o.name,'points':n,'actualStoredCoordinateHashesExact':True,'actualStatic':True,'poseCount':len(dates)}
 k=m.shape_keys;need(k is not None and len(k.key_blocks)==len(dates) and k.animation_data and k.animation_data.action,'actual complete native relative keyed geometry deck '+o.name)
 for j,(f,q) in enumerate(zip(dates,k.key_blocks)):
  need(F(coords(q.data,n))==v[f] and (j==0 or q.name.startswith(f'{f:04} ')),'exact actual native saved corrected coordinate pose '+o.name+' '+str(f))
  if j:
   curves=[c for c in k.animation_data.action.fcurves if c.data_path==q.path_from_id('value')]
   need(len(curves)==1,'actual exact native single linear growth curve')
   target=[(dates[j-1],0.),(f,1.)]+([(dates[j+1],0.)] if j+1<len(dates) else [])
   got=[(float(k0.co.x),float(k0.co.y)) for k0 in curves[0].keyframe_points]
   need(got==target and all(k0.interpolation=='LINEAR' for k0 in curves[0].keyframe_points),'actual exact smooth native chronological shape pose interpolation')
 return {'object':o.name,'points':n,'actualStoredCoordinateHashesExact':True,'actualNativeLinearShapeClockExact':True,'poseCount':len(dates)}
def axes_source(E,policy):
 # Source owner/azimuth rows derived independently, no native geometry
 # allocation or original .blend reopening. All actual native orientation
 # fields then read and compared rather than inferred from source labels.
 sys.path.insert(0,str(D/'src'));import cambial_wood as C
 from true_host_seats import TrueHostSeats
 sp,a=C.grow_tree(slug);rows=C.org(slug,sp,a);keys=tuple(a);ix={k:i for i,k in enumerate(keys)};rot=np.repeat(np.eye(3)[None,:,:],len(keys),axis=0);chosen=set(policy['selectedStrictDetachedAxes']);rp=policy['collisionDeflectionPolicy']
 for i,k in enumerate(keys):
  p=a[k]['host']
  if p is None or a[k]['root']:continue
  rr=np.eye(3)
  if k in chosen and k in rp:rr=TrueHostSeats.rigid_rotation(rp[k][:3],rp[k][3])
  rot[i]=rot[ix[p]]@rr
 need({k:len(v) for k,v in rows.items()}==E['expectedOrgansByGroup'],'actual source expected unchanged botanical group IDs')
 result={}
 for k,rr in rows.items():
  v=np.array([rot[ix[q['owner']]]@np.asarray(q['axis'],float) for q in rr]);need(F(v)==E['sourceRotatedAxisFloat32Hashes'][k],'exact source rotated real host organ direction')
  up='Y' if 'leaf' in k or 'spray' in k or k=='young heart' else 'Z'
  want=np.asarray([tuple(Vector(x).normalized().to_track_quat(up,'Z' if up!='Z' else 'Y').to_euler('XYZ')) for x in v],dtype='<f4')
  result[k]=want
 return result
def inside(point,poly):
 p=np.asarray(point,float);v=np.asarray(poly,float);n=np.roll(v,-1,axis=0);den=n[:,1]-v[:,1];ok=(v[:,1]>p[1])!=(n[:,1]>p[1])
 cross=v[:,0]+np.divide((p[1]-v[:,1])*(n[:,0]-v[:,0]),den,out=np.zeros(len(v)),where=np.abs(den)>1e-20)
 return np.count_nonzero(ok&(p[0]<cross))%2==1
def native_physical_wood(scene,wood,E,f,old,checks):
 need(scene.frame_current==f,'actual source witness date')
 dep=bpy.context.evaluated_depsgraph_get();obj=wood.evaluated_get(dep);m=obj.to_mesh(preserve_all_data_layers=True,depsgraph=dep)
 try:
  need(m and len(m.vertices)==E['expectedWoodVertices'],'actual native wood vertex roster')
  raw=wood.data
  B=np.empty(len(raw.polygons),dtype='<f4');A=np.empty_like(B)
  raw.attributes['Cambial face start'].data.foreach_get('value',B);raw.attributes['Cambial face end'].data.foreach_get('value',A)
  need(len(m.polygons)==int(np.count_nonzero((B<=f)&(f<A))),'actual exact complementary active source graft face count')
  actual=coords(m.vertices,len(m.vertices)).astype(float)
  # Actual indexed closed source topology, not merely source labels.
  c=Counter();orient=Counter();zero=0
  for p in m.polygons:
   vv=list(p.vertices);need(len(vv)>=3 and len(set(vv))==len(vv),'actual distinct polygon vertices');zero+=int(float(p.area)<=1e-17)
   for a,b in zip(vv,vv[1:]+vv[:1]):
    k=(min(a,b),max(a,b));c[k]+=1;orient[k]+=1 if a<b else -1
  need(not zero and all(v==2 for v in c.values()) and all(v==0 for v in orient.values()),'actual native closed, nondegenerate, orientable wood topology')
  witnesses=E['actualSelectedTargetNativeSampleWitnesses'][str(f)];maxplane=0.;minmargin=1e6;bad=0
  for q in witnesses:
   b,n=q['parentBase'],q['parentSide'];t=q['parentSectionFraction'];r=(1.-t)*actual[b:b+n]+t*actual[b+n:b+2*n];C=r.mean(0);v=r-C;A=np.cross(v[0],v[max(1,n//4)]);A/=max(np.linalg.norm(A),1e-20);X=v[0]-A*np.dot(v[0],A);X/=max(np.linalg.norm(X),1e-20);Y=np.cross(A,X)
   cap=actual[q['childBase']:q['childBase']+q['childSide']];p0=cap.mean(0)-C;point=np.array((np.dot(p0,X),np.dot(p0,Y)));poly=np.column_stack((v@X,v@Y));plane=float(abs(np.dot(p0,A)));maxplane=max(maxplane,plane)
   v1=poly;v2=np.roll(poly,-1,axis=0);vv=v2-v1;u=np.clip(np.sum((point-v1)*vv,axis=1)/np.maximum(np.sum(vv*vv,axis=1),1e-30),0.,1.);dis=float(np.min(np.linalg.norm(point-v1-vv*u[:,None],axis=1)))
   if not inside(point,poly) and dis>4e-6:bad+=1
   minmargin=min(minmargin,dis if inside(point,poly) else -dis)
  need(bad==0,'actual native deformed selected cap point outside assigned physical parent ring')
  r={'frame':f,'actualNativeVertices':len(m.vertices),'actualNativeFaces':len(m.polygons),'actualClosedOrientationAndNoZeroFaces':True,'actualSelectedCapCentresInsideMeasuredAssignedNativeHostRing':len(witnesses),'actualMaximumSelectedCapCentrePlaneDeviationM':maxplane,'actualMinimumSelectedCapCentreProjectedEdgeMarginM':None if not witnesses else minmargin,'actualSelectedCapOutsideBeyondFloat32Tolerance':bad}
  if f==282:
   r['actualPreservedRootAndFineSharedCollarWitnesses']=checks.evaluated_surface_witness(m,{'species':slug,'actualCambialContactSourceWitnesses':E['actualExistingRootAndFineGraftSourceWitnesses']})
   r['actualAllFourNativeRootCollarSurfaceWitnesses']=actual_native_root_surface(m,E,checks)
  return r
 finally:obj.to_mesh_clear()
def actual_native_root_surface(mesh,E,checks):
 # Actual evaluated mesh normals and current native geometry triangles,
 # not source labels or a smoothing/material substitute. Matching exact
 # original shared edge index roster is retained.
 sys.path.insert(0,str(D/'src'));from root_collar_fairing import exact_sat
 q=E['actualNativeAllFourRootProximalSurfaceWitnesses'];v=coords(mesh.vertices,len(mesh.vertices)).astype(float)
 edges={tuple(x) for r in q for x in r['actualSourceHostSharedEdges']+r['actualSourceShaftSharedEdges']};near=defaultdict(list);T=[]
 for p in mesh.polygons:
  a=list(map(int,p.vertices));norm=np.asarray(p.normal,float)
  for i,j in zip(a,a[1:]+a[:1]):
   k=(min(i,j),max(i,j))
   if k in edges:near[k].append(norm)
  for j in range(1,len(a)-1):T.append([a[0],a[j],a[j+1]])
 T=np.asarray(T,int);allv=v[T];lo=allv.min(1);hi=allv.max(1)
 def angles(ee):
  a=[]
  for e in ee:
   n=near[tuple(e)];need(len(n)==2,'actual native exactly shared, closed root seam edge')
   a.append(float(np.degrees(np.arccos(np.clip(n[0]@n[1],-1.,1.)))))
  return {'median':float(np.median(a)),'max':float(max(a)),'mean':float(np.mean(a)),'actualSharedEdges':len(a),'over120':int(np.count_nonzero(np.asarray(a)>120.))}
 out=[]
 for r in q:
  cur=angles(r['actualSourceHostSharedEdges']);shaft=angles(r['actualSourceShaftSharedEdges']);want=r['expectedCurrentMatureRootHostSeamDegrees']
  need(abs(cur['median']-want['median'])<1. and abs(cur['max']-want['max'])<1. and cur['median']<r['previousMatureRootHostSeamDegrees']['median'],'actual native mature local root seam substantially improved, source-consistent')
  loc=np.flatnonzero(np.isin(T,np.asarray(r['actualSourceMovedVertexIndices'],int)).any(1));A=T[loc];vertices=v[A];a0=vertices.min(axis=(0,1));a1=vertices.max(axis=(0,1));u=np.flatnonzero(((lo<=a1+1e-9)&(hi>=a0-1e-9)).all(1));B=T[u];lo0=vertices.min(1);hi0=vertices.max(1);bb=allv[u];lb=lo[u];hb=hi[u];cross=set()
  for c in range(0,len(A),64):
   ii,jj=np.nonzero(((lo0[c:c+64,None]<=hb[None]+1e-9)&(hi0[c:c+64,None]>=lb[None]-1e-9)).all(2));ii+=c
   valid=~np.any(A[ii,:,None]==B[jj,None,:],axis=(1,2));ii=ii[valid];jj=jj[valid]
   yes=exact_sat(vertices[ii],bb[jj])
   for x,y in zip(A[ii[yes]],B[jj[yes]]):cross.add(tuple(sorted((tuple(map(int,x)),tuple(map(int,y))))))
  need(len(cross)==0,'actual native mature nonadjacent root surface intersection remains '+r['axis'])
  tip=v[np.asarray(r['actualRootTerminalIndices'],int)];top=max(float(p[2])-checks.grade(False,float(p[0]),float(p[1])) for p in tip);need(top<0.,'actual original terminal root beneath true terrain')
  out.append({'axis':r['axis'],'actualNativeHostSeamDihedralDegrees':cur,'actualNativeShaftSeamDihedralDegrees':shaft,'previousExactSourceHostSeamDihedralDegrees':r['previousMatureRootHostSeamDegrees'],'expectedNewActualSourceHostSeamDihedralDegrees':want,'actualNativeProximalRootIndexedVertices':len(r['actualSourceMovedVertexIndices']),'actualNativeLocalFanTrianglesChecked':len(A),'actualNativeNeighboringFanTrianglesChecked':len(B),'actualUnintendedNativeLocalNonadjacentTriangleIntersections':len(cross),'actualOriginalTerminalRootTopRelativeGroundM':top})
 return out

def main():
 p=argparse.ArgumentParser();p.add_argument('--pins-sha256',required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--execution',choices=(TOKEN,),required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);t0=time.monotonic()
 ep=Q/'EXPECTED-TRUE-ROOT-NATIVE-STOCK.json';need(H(ep)==EXPECTED[slug],'exact current source native stock expectation');E=J(ep);bp=Q/'NATIVE-TRUE-ROOT-PINS.json';need(H(bp)==a.pins_sha256,'exact actual new source binding');b=J(bp)
 stem=E['nativeFileStem'];file=Path(bpy.data.filepath);need(file==D/'compressed-portable-v1'/(stem+'.portable.blend') and H(file)==b['compactSHA256'] and file.stat().st_size==b['compactBytes'] and bpy.app.version[:3]==(4,3,2),'exact current actual native source')
 need(a.report.parent==D/'proof-native-true-root' and not a.report.exists() and not a.report.is_symlink(),'fresh native stock receipt, no overwrite')
 policy=J(D/'src/DISTAL-HOST-SEAT-POLICY.json');need(H(D/'src/DISTAL-HOST-SEAT-POLICY.json')==E['policySHA256'],'exact final source policy')
 scene=bpy.context.scene;need(scene.camera.name=='Main lifecycle portrait' and scene.frame_start==1 and scene.frame_end==672 and scene.render.fps==24 and scene.render.fps_base==1. and not bpy.data.libraries and not any(i.source=='FILE' for i in bpy.data.images),'actual original standalone native clock/camera/source')
 need(scene['taxon']==("Fagus sylvatica 'Purpurea' (Purple-leaved Group)" if bee else "Cercis canadensis 'JN2'"),'exact tree taxon')
 au=D/'deliver'/(stem+'.author.json');need(H(au)==b['actualAuthorReceiptSHA256'],'actual prior exact author');aj=J(au);info={x['group']:x for x in aj['organAssets']}
 oldP=P/'native-juvenile-stock-v4';old=mod(oldP/'probe_seasonal_stock.py','b5b6927d8a67c6cb2eae0d888c86a47c9fa9af44903991e99e812ad51a753daf' if bee else 'a2708fb672042a81b63f42ede36d8db149645375f4bb666c3377ab981a67761f')
 oldE=J(oldP/'EXPECTED-STOCK-SEASONAL-READBACK.json');need(H(oldP/'EXPECTED-STOCK-SEASONAL-READBACK.json')==('09946f3cac5da84a960c95a156aadee4c2a2a9429fa9ff00bcc23fdcdd26181c' if bee else 'c63ececc36658ec33e50eb0f09d2f6c1766c8c98c48505473485613b97a8b066'),'exact old unchanged leaf fold/source expectation')
 # Proven prior native helper scalar-safe variant (generic both species),
 # unchanged material/juvenile/native actual instance matching semantics.
 helper=D.parents[1]/'rising-sun-redbud'/'revision-c3-7-cultivar-lamina-pigment'/'native-juvenile-stock-v4-serialization-readback-v2'/'juvenile_native_checks_scalar_v2.py'
 checks=mod(helper,'9567db14cd5b75b2ede52d7d76e9a556a7f81177db6a0b047a87ac8f83436393')
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];m=wood.data;need(len(m.vertices)==E['expectedWoodVertices'] and len(m.polygons)==E['expectedWoodPolygons'],'exact original native indexed wood roster')
 r={'kind':'actual independent corrected deformed-host native stock readback, not optics','nativeLoaded':True,'sourceSHA256':b['compactSHA256'],'actualBindingSHA256':a.pins_sha256,'actualWoodStoredDeck':deck(wood,E['oldAndNewSourceWoodPoseHashes']['new']),'actualOldBarkFields':old.fields(m,E['oldExpectedBarkFieldHashes']),'actualSelectedNativeContactFrames':[],'actualNewJuvenileInstanceFrames':[],'actualNativeLeafFoldFrameWitnesses':[]}
 bark=E['newActualBarkAxisField']
 if bark:
  v=field(m,bark['attribute'],'FLOAT_VECTOR');need(F(v)==bark['sha256'] and len(v)==bark['count'],'actual corrected distal local axial bark field exact')
  r['actualCorrectedLocalAxialBarkFieldSHA256']=F(v)
 old.materials(wood,E['oldExpectedBarkFieldHashes'])
 cam=bpy.data.objects['C2 root plate close'];rp=E['previousExactRootCameraWitness'];need(max(abs(x-y) for x,y in zip(cam.location,rp['eye']))<1e-5 and abs(cam.data.lens-rp['lensMM'])<1e-5,'actual original root camera preserved')
 need(set(info)==set(E['expectedOrgansByGroup']),'actual native authored old group identities')
 axes=axes_source(E,policy);r['actualAllCorrectedNativeOrganDecks']=[]
 for g,n in E['expectedOrgansByGroup'].items():
  o=bpy.data.objects['Attachment cloud • '+g];m=o.data;need(len(m.vertices)==n and len(m.polygons)==0,'actual physical native point roster')
  z=deck(o,E['actualExpectedSourceMeasuredStationPoseHashes'][g])
  for k,h in E['sourceScalarAttributeHashes'][g].items():need(F(field(m,k,'FLOAT'))==h,'exact actual original owner/phenology/size/phase '+g+' '+k)
  want=axes[g];actual=field(m,'Station attitude','FLOAT_VECTOR');need(np.allclose(actual,want,rtol=0,atol=2e-6),'actual host-rotated physical source organ orientation '+g)
  z['actualAllOriginalScalarAndOwnerFieldsExact']=True;z['actualRealRotatedStationAttitudeExact']=True
  if g in E['sourceAllDetachedGroupReleaseAndGradeHashes']:
   s=E['sourceAllDetachedGroupReleaseAndGradeHashes'][g];lab='Actual leader release attachment' if bee else 'Actual release attachment';need(F(field(m,lab,'FLOAT_VECTOR'))==s['correctedFrozenSourceAnchorFloat32SHA256'] and F(field(m,'Drift and true grade','FLOAT_VECTOR'))==s['correctedLandingGradeFloat32SHA256'],'actual exact corrected fixed release anchor and true grade '+g)
   z['actualFrozenReleaseAndGradeExact']=True
  r['actualAllCorrectedNativeOrganDecks'].append(z)
 S=E['juvenileNativeSupplement'];st,jstate=checks.juvenile_stored(scene,S,aj);r['actualNewJuvenileStoredProof']=st
 r['actualStoredLocalCambialWitnesses']=checks.stored_surface_witness(wood.data,S)
 oldfold=old.native_leaf_key_clocks(oldE,aj);r['actualAllOriginalLeafRelativeFoldClockSourcesExact']=True
 if bee:
  r['actualJuvenileRetainedDonors']=checks.young_retained_donors(S,aj,old.__dict__)
  r['actualAdultRetainedDonors']=old.retained_donors(oldE,aj);r['actualAdultRetainedNativeDates']=[]
 else:
  # Same real old individual paired blossom/fruit source IDs and newly
  # co-seated measured corrected attachment points; no color-only change.
  pods=bpy.data.objects['Attachment cloud • flat pods'];mm=pods.data;grp=field(mm,'Fruit source flower cohort','FLOAT');idx=field(mm,'Fruit source flower row','FLOAT')
  pd=coords(mm.shape_keys.key_blocks[-1].data if mm.shape_keys else mm.vertices,len(mm.vertices));others={}
  for k in range(3):
   ob=bpy.data.objects['Attachment cloud • flower cluster '+str(k)];other=ob.data;others[k]=coords(other.shape_keys.key_blocks[-1].data if other.shape_keys else other.vertices,len(other.vertices))
  need(len(grp)==99 and len(set(zip(grp,idx)))==99 and all(np.array_equal(pd[i],others[int(g)][int(j)]) for i,(g,j) in enumerate(zip(grp,idx))),'actual 99 unique paired corrected native source fruit/flower nodes exact')
  r['actualCorrectedPairedFruitFlowerNodes']=99
 wanted=sorted(set([51,132,161,190,193,225,267,282,470,583,651]))
 for f in wanted:
  scene.frame_set(f);bpy.context.view_layer.update()
  if str(f) in E['actualSelectedTargetNativeSampleWitnesses']:r['actualSelectedNativeContactFrames'].append(native_physical_wood(scene,wood,E,f,old,checks))
  if f in S['nativeJuvenileInspectFrames']:r['actualNewJuvenileInstanceFrames'].append(checks.juvenile_current(scene,f,S,jstate))
  q=old.native_leaf_fold_frame(scene,f,oldE,oldfold)
  if q is not None:r['actualNativeLeafFoldFrameWitnesses'].append(q)
  if bee and f==267:r['actualSelectiveJuvenileNativeInstanceProof']=checks.young_retained_evaluation(scene,f,S,old.__dict__)
  if bee and f in (470,583,651):
   fields0={}
   for g in info:
    if g.startswith('adult spray '):
     mm=bpy.data.objects['Attachment cloud • '+g].data;fields0[g]={x:field(mm,x,'FLOAT') for x in ('Start frame','Exit frame','Open span','Senescence span','Specimen scale')}
   exp=old.retention_native_expectations(fields0,f,oldE)
   for i in bpy.context.evaluated_depsgraph_get().object_instances:
    if not i.is_instance or i.parent is None:continue
    n=i.parent.original.name
    if n.startswith('Attachment cloud • ') and n.split(' • ',1)[1] in exp and np.min(np.abs(np.asarray(i.matrix_world.to_scale())))>1e-5:old.retention_match_actual(i,n.split(' • ',1)[1],exp)
   r['actualAdultRetainedNativeDates'].append({'frame':f,'actualExactNativeOldDonorScaleAndCorrectedPositionMatches':old.retention_finish(exp)})
  if not bee and f==470:r['actualCultivarMatureNativeMaterial']=checks.cultivar_material(scene,S,aj)
 need([q['frame'] for q in r['actualSelectedNativeContactFrames']]==[132,161,193,282] and r['actualSelectedNativeContactFrames'][-1]['actualSelectedCapCentresInsideMeasuredAssignedNativeHostRing']==(490 if bee else 265) and [q['frame'] for q in r['actualNewJuvenileInstanceFrames']]==S['nativeJuvenileInspectFrames'] and {q['frame'] for q in r['actualNativeLeafFoldFrameWitnesses']}=={51,282,470,651},'actual all exact new contact/juvenile/season source proof')
 need(H(file)==b['compactSHA256'],'unchanged original actual source native file')
 r.update({'nativeRendered':False,'sourceUnchanged':True,'actualAllCorrectedNativeSourceDecksExact':True,'actualIndependentSourceDateCollisionProofSHA256':E['sourceProofSHA256'],'actualIndependentRootCollarSourceProofSHA256':E['actualRootContinuitySourceProofSHA256'],'wallSeconds':round(time.monotonic()-t0,3),'processRSSPeakKiB':int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)})
 with a.report.open('x') as h:json.dump(r,h,indent=2,sort_keys=True);h.write('\n')
if __name__=='__main__':main()
