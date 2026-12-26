#!/usr/bin/env python3
"""Native independent same direct living/airborne/grounded leaf source.
No render, save, camera/habitat change, or mutation of an original actor.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,json,math,resource,sys,time
import numpy as np
import bpy
from mathutils import Vector
Q=Path(__file__).resolve().parent;D=Q.parent;P=D.parent/'revision-c3-9-true-root-collar-continuity';STEM='Rising-Sun-Redbud-Cambial-Primary-C311-L2-Exact-Stock-Parent';TOKEN='BOUNDED_EXACT_REDBUD_C311L2_PRIMARY_MATERIAL_STOCK_INSPECT_ONLY'
HIST=D.parent/'revision-c3-11-primary-cambial-material-continuity';PARENTROOT=D.parent/'revision-c3-10-1-l-2-exact-l2-material-retained-root-crest'
def need(c,m):
 if not c:raise RuntimeError(m)
def H(p):
 need(p.is_file() and not p.is_symlink(),'exact regular input')
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def U(p,h):
 need(H(p)==h,'exact old source stock helper');s=importlib.util.spec_from_file_location('exact_'+p.stem,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
sys.path.insert(0,str(HIST/'src'));sys.path.insert(0,str(D/'src'));import leaf_mass_contact as T

def f32(x):return np.asarray(x,dtype='<f4')
def xyhash(x):return T.h32(x)
def F(m,name,ty='FLOAT'):
 x=m.attributes[name];need(x.domain=='POINT' and x.data_type==ty and len(x.data)==len(m.vertices),'actual native direct source point field '+name);a=np.empty((len(x.data),3) if ty=='FLOAT_VECTOR' else len(x.data),dtype='<f4');x.data.foreach_get('vector' if ty=='FLOAT_VECTOR' else 'value',a.ravel());return a

def graph(o,donor):
 need(len(o.modifiers)==2 and not o.modifiers[0].show_viewport and not o.modifiers[0].show_render and o.modifiers[1].show_viewport and o.modifiers[1].show_render,'exact original legacy preserved disabled; one current active graph');n=o.modifiers[1].node_group.nodes;info=[x for x in n if x.bl_idname=='GeometryNodeObjectInfo'];inst=[x for x in n if x.bl_idname=='GeometryNodeInstanceOnPoints'];need(len(info)==len(inst)==1 and info[0].inputs['Object'].default_value.name==donor and info[0].transform_space=='ORIGINAL' and not info[0].inputs['As Instance'].default_value and all(inst[0].inputs[x].is_linked for x in ('Selection','Points','Scale','Rotation','Instance')) and inst[0].inputs['Instance'].links[0].from_node==info[0],'one actual same editable original direct leaf donor instanced, not duplicate or proxy')
 orig=(T.ANCHOR,T.EULER,T.SIZE,T.END,T.DECAY,T.PHASE1,T.PHASE2,T.GROUND,T.SAFETY,*T.SAMPLES);labs={x.inputs['Name'].default_value for x in n if x.bl_idname=='GeometryNodeInputNamedAttribute'};need(all(k in labs for k in orig) and 'Start frame' in labs and 'Release frame' in labs and 'Flight length' in labs,'actual old living and new physical source fields bound')
 return True

def query_expected(o,i,f,E,checks,H0):
 m=o.data;b,exit0,drop,flight,span,close,sc,phase=[float(F(m,x)[i]) for x in ('Start frame','Exit frame','Release frame','Flight length','Open span','Senescence span','Specimen scale','Wind and phyllotaxis phase')]
 if f<drop:
  size=sc*float(T.ease((f-b)/span))*float(T.ease((exit0-f)/close));raw=np.asarray(checks.interpolated(o,sorted(map(int,E['actualExpectedSourceMeasuredStationPoseHashes'][o.name.split(' • ',1)[1]])),f),dtype='<f4')[i:i+1];p=(raw+T.redbud_wind_offsets(raw,np.asarray([f],dtype='<f4'),H0))[0];angle=T.euler_at_release(F(m,'Station attitude','FLOAT_VECTOR')[i:i+1],np.asarray([phase],dtype='<f4'),np.asarray([f],dtype='<f4'))[0];return {'p':p.astype('f8'),'size':np.full(3,size),'R':T.rotations(np.array([angle]))[0],'airFraction':0.,'oldAttached':True}
 end=float(F(m,T.END)[i]);decay=float(F(m,T.DECAY)[i]);t1=float(F(m,T.PHASE1)[i]);t2=float(F(m,T.PHASE2)[i]);release_size=float(F(m,T.SIZE)[i]);land=float(np.float32(drop+flight));q=float(np.clip((f-drop)/flight,0,1));q2=q**1.63;fade=float(T.ease((end-f)/(end-decay)));dry=float(T.ease((f-land)/16.));settle=float(T.ease((f-land)/(.28*flight)));sz=release_size*fade;h=sz*(1-(.18+.04*math.sin(phase))*dry);z=sz*(1-.74*settle)
 fp=0.
 for n,lo,hi in ((T.N0,land,t1),(T.N1,t1,t2),(T.N2,t2,end)):fp+=n*float(np.clip((f-lo)/max(.00001,hi-lo),0,1))
 j=min(len(T.SAMPLES)-2,int(fp));u=fp-j;contact=(1-u)*float(F(m,T.SAMPLES[j])[i])+u*float(F(m,T.SAMPLES[j+1])[i]);dx,dy,grade=F(m,T.GROUND,'FLOAT_VECTOR')[i];gz=float(grade)+contact+float(F(m,T.SAFETY)[i]);base=F(m,T.ANCHOR,'FLOAT_VECTOR')[i].astype('f8');flutter=math.sin(f/24.*5.16+phase);roll=math.sin(f/24.*7.22+phase*2.64);mod=q*(1-q)*.42
 p=base+np.array((dx*q+flutter*mod,dy*q,(gz-base[2])*q2));rx,ry,rz=F(m,T.EULER,'FLOAT_VECTOR')[i];lx,ly,lz=F(m,'Natural ground resting attitude','FLOAT_VECTOR')[i];angle=np.array(((rx+roll*mod*6.1)*(1-q2)+lx*q2,(ry+flutter*mod*5.7)*(1-q2)+ly*q2,(rz+q*phase*2.)*(1-q2)+lz*q2),dtype='<f4')
 return {'p':p,'size':np.array((h,h,z)),'R':T.rotations(np.array([angle]))[0],'airFraction':q,'oldAttached':False,'exactSourceActualReleaseSize':release_size,'actualSourceRealGroundTargetM':gz}

def positions(mesh):
 v=np.empty(len(mesh.vertices)*3,dtype='<f4');mesh.vertices.foreach_get('co',v);return v.reshape(-1,3)
def actual(scene,o,row,frame,E,checks,height,donor):
 start=int(math.floor(frame));scene.frame_set(start,subframe=float(frame-start));bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();f=float(scene.frame_current_final);need(abs(f-frame)<.00012,'actual requested source fractional time');q=query_expected(o,row,f,E,checks,height);found=[]
 for x in dep.object_instances:
  if not x.is_instance or x.parent is None or x.parent.original.name!=o.name or x.object.type!='MESH' or len(x.object.data.vertices)!=290 or len(x.object.data.polygons)!=254:continue
  M=x.matrix_world.copy();p=np.asarray(M.translation,dtype='f8');sz=np.abs(np.asarray(M.to_scale(),dtype='f8'))
  if sz.min()<=1e-5 or float(np.max(np.abs(sz-q['size'])))>2e-5 or np.linalg.norm(p-q['p'])>=.00030:continue
  R=np.asarray(M.to_3x3(),dtype='f8')/sz[None,:];err=float(np.max(np.abs(R-q['R'])));need(err<2e-4,'actual same original direct leaf native Euler at matched source row');found.append((M,x.object.data,err))
 need(len(found)==1,'actual unique visible same original leaf actor at expected source point/size')
 M,m,rot=found[0];a=positions(m);named=positions(bpy.data.objects[donor].evaluated_get(dep).data);need(a.shape==named.shape and float(np.max(np.abs(a-named)))<1e-6,'actual original native detailed same 290-vertex matched donor geometry, not new proxy')
 world=np.asarray(a,dtype='f8')@np.asarray(M.to_3x3(),dtype='f8').T+np.asarray(M.translation,dtype='f8');result={'nativeFrame':f,'actualWorldPositionErrorM':float(np.linalg.norm(np.asarray(M.translation)-q['p'])),'actualNativeLeafScale':[float(v) for v in M.to_scale()],'actualOriginalSourceMode':'attached' if q['oldAttached'] else 'air_or_ground','actualNativeSourceAirborneProgress':q['airFraction'],'actualNativeSameOriginal290LeafVertices':len(world),'actualExactSourcePredictedScale':[float(v) for v in q['size']]}
 if 'exactSourceActualReleaseSize' in q:result['actualSourceFrozenVisibleReleaseSize']=q['exactSourceActualReleaseSize']
 return world,result,dep

def root_crest_native(scene,wood,terrain,expect,crest,f,source_width):
 from root_collar_fairing import exact_sat
 scene.frame_set(f);bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();wo=wood.evaluated_get(dep);mesh=wo.to_mesh(preserve_all_data_layers=True,depsgraph=dep)
 try:
  v=positions(mesh).astype('f8');need(len(v)==expect['expectedWoodVertices'],'actual original wood vertices and exact scope')
  raw=wood.data;start=np.empty(len(raw.polygons),dtype='<f4');end=np.empty_like(start);raw.attributes['Cambial face start'].data.foreach_get('value',start);raw.attributes['Cambial face end'].data.foreach_get('value',end);need(len(mesh.polygons)==int(np.count_nonzero((start<=f)&(f<end))),'actual unchanged complementary source faces')
  ids=np.asarray(crest['actualCrestChangedSourceVertexIndices'],int);need(len(ids)==260,'actual same original root03 vertex scope')
  rr=next(x for x in expect['actualNativeAllFourRootProximalSurfaceWitnesses'] if x['axis']=='root/03');shaft=sorted(set(int(i) for p in rr['actualSourceShaftSharedEdges'] for i in p));need(len(shaft)==24 and shaft==list(range(shaft[0],shaft[0]+24)),'actual exact original root03 first cross section indices')
  n=len(shaft);ix=np.asarray(shaft,int);q=v[ix];nextq=v[ix+n];d=nextq.mean(0)-q.mean(0);d[2]=0;d/=np.linalg.norm(d);side=np.asarray((-d[1],d[0],0.));ground=terrain.evaluated_get(dep);need(np.allclose(np.asarray(ground.matrix_world),np.eye(4),rtol=0,atol=1e-7),'actual exact original terrain world coordinates')
  def clearance(v):
   c=[]
   for x,y,z in v:
    hit,p,_,idx=ground.ray_cast(Vector((float(x),float(y),40.)),Vector((0.,0.,-1.)),distance=80.);need(hit and idx>=0,'real native root terrain ray');c.append(float(z-p.z))
   return np.asarray(c)
  h=clearance(q);need(h.max()>0 and h.min()<0,'actual original root ridge exposed and materially embedded in soil');above=h>=0;width=float(np.ptp(q[above]@side));need(abs(width-source_width)<.0005,'actual measured native exposed first root width agrees with exact source terrain/aerial wind witness')
  tip=v[np.asarray(rr['actualRootTerminalIndices'],int)];terminal=clearance(tip);need(terminal.max()<0,'original root endpoint still entirely below actual native terrain')
  mesh.calc_loop_triangles();triangles=np.asarray([list(t.vertices) for t in mesh.loop_triangles],int);W=v[triangles];lo=W.min(1);hi=W.max(1);loc=np.flatnonzero(np.isin(triangles,ids).any(1));A=triangles[loc];X=v[A];a0=X.min((0,1));a1=X.max((0,1));near=np.flatnonzero(((lo<=a1+1e-9)&(hi>=a0-1e-9)).all(1));B=triangles[near];Y=W[near];lb=lo[near];hb=hi[near];la=X.min(1);ha=X.max(1);cross=set()
  for i in range(0,len(A),48):
   u,w=np.nonzero(((la[i:i+48,None]<=hb[None]+1e-9)&(ha[i:i+48,None]>=lb[None]-1e-9)).all(2));u+=i;ok=~np.any(A[u,:,None]==B[w,None,:],axis=(1,2));u=u[ok];w=w[ok];yes=exact_sat(X[u],Y[w]);cross.update(tuple(sorted((int(loc[r]),int(near[t])))) for r,t in zip(u[yes],w[yes]))
  need(not cross,'actual native root03 no nonadjacent local triangulated contacts')
  edges={tuple(e) for e in rr['actualSourceHostSharedEdges']};normals={e:[] for e in edges}
  for p in mesh.polygons:
   a=list(map(int,p.vertices))
   for i,j in zip(a,a[1:]+a[:1]):
    e=(min(i,j),max(i,j))
    if e in normals:normals[e].append(np.asarray(p.normal,float))
  angles=[]
  for e,ns in normals.items():
   need(len(ns)==2,'each actual root seam edge retains two active native faces');angles.append(float(np.degrees(np.arccos(np.clip(ns[0]@ns[1],-1,1)))))
  if f==282:need(max(angles)<100,'actual mature native root seam no very steep former crease')
  return {'frame':f,'actualNativeExposedRootWidthM':width,'actualExpectedSourceExposedWidthM':source_width,'actualNativeFirstPhysicalRootGradeRays':len(h),'actualNativeAboveGradeVertices':int(above.sum()),'actualMinimumRootBelowGradeM':float(h.min()),'actualExposedRootCrestHeightM':float(h.max()),'actualNativeOriginalBuriedTerminalRays':len(terminal),'actualNativeTerminalMaximumGradeM':float(terminal.max()),'actualLocalNonadjacentNativeContacts':len(cross),'actualNativeLocalTriangulatedMovingFaces':len(A),'actualNativeNeighborTriangles':len(B),'actualNativeHostSeamMedianDegrees':float(np.median(angles)),'actualNativeHostSeamMaxDegrees':max(angles)}
 finally:wo.to_mesh_clear()


def material_deck(o,hashes,C):
 n=len(o.data.vertices);dates=sorted(map(int,hashes));ks=o.data.shape_keys;times=C['actualCorrectionSourceFrameTimes'];need(ks and len(ks.key_blocks)==len(dates)+len(times),'all original and additional actual juvenile native relative keys')
 def array(k):
  a=np.empty(n*3,dtype='<f4');k.data.foreach_get('co',a);return a.reshape(n,3)
 def curve(k,expected):
  fc=[c for c in ks.animation_data.action.fcurves if c.data_path==k.path_from_id('value')];need(len(fc)==1 and [(float(x.co.x),float(x.co.y)) for x in fc[0].keyframe_points]==expected and all(x.interpolation=='LINEAR' for x in fc[0].keyframe_points),'actual exact native relative shape key interpolation')
 for j,f in enumerate(dates):
  k=ks.key_blocks[j];need(xyhash(array(k))==hashes[str(f)],'exact original native juvenile point source key')
  if j:curve(k,[(dates[j-1],0.),(f,1.)]+([(dates[j+1],0.)] if j+1<len(dates) else []))
 b=array(ks.key_blocks[0]);outside=np.ones(n,bool);outside[C['actualCorrectedOriginalJuvenileNodeRows']]=False
 for j,f in enumerate(times):
  k=ks.key_blocks[len(dates)+j];a=array(k);need(k.relative_key==ks.key_blocks[0] and xyhash(a)==C['actualFullRelativeCorrectionKeyCoordinateSHA256'][j] and np.array_equal(a[outside],b[outside]),'actual saved material-relative source full coordinates with all 418 other rows exact');curve(k,([(times[j-1],0.)] if j else [])+[(f,1.)]+([(times[j+1],0.)] if j+1<len(times) else []))
 return {'actualOriginalNativeKeyCount':len(dates),'actualAdditionalNativeRelativeKeyCount':len(times),'actualAllSourceCoordinateHashesExact':True,'actualOriginalUntouchedRows':int(outside.sum())}
class RelativeChecks:
 def __init__(self,C,previous):self.C=C;self.previous=previous
 def interpolated(self,o,dates,f):
  if o.name!='Attachment cloud • juvenile node leaf':return self.previous.interpolated(o,dates,f)
  n=len(o.data.vertices);k=o.data.shape_keys.key_blocks;times=self.C['actualCorrectionSourceFrameTimes']
  def a(q):
   x=np.empty(n*3,dtype='<f4');q.data.foreach_get('co',x);return x.reshape(n,3)
  base=a(k[0])
  def blend(t,offset,origin):
   i=max(0,min(len(t)-1,int(np.searchsorted(t,f,side='right')-1)));j=min(i+1,len(t)-1);w=0. if i==j else float((f-t[i])/(t[j]-t[i]));return (origin+(a(k[offset+i])-base)*np.float32(1-w)+(a(k[offset+j])-base)*np.float32(w)).astype('<f4')
  return blend(times,len(dates),blend(dates,0,base))
def physical_native_material(scene,wood,o,row,f,E,checks,height,donor,C):
 v,q,dep=actual(scene,o,row,f,E,checks,height,donor);pc=C['actualFixedOriginalJuvenileMaterialMetadataByRow'][str(row)]
 wo=wood.evaluated_get(dep);mesh=wo.to_mesh()
 try:
  p=positions(mesh).astype(float);ids=np.asarray(pc['actualOriginalNativeRingVertexIndices'],int)
  need(len(p)==len(wood.data.vertices),'actual physical wood source vertex index topology preserved by native wind');V=p[ids];n=len(V)//2;t=pc['actualFixedOriginalSourceAxialRingFraction'];ring=(1-t)*V[:n]+t*V[n:];center=ring.mean(0);expected=np.asarray(pc['actualConstantMaterialBarycentricWeights'])@V
  point=np.asarray(q['actualNativeWorldPositionM'],float) if 'actualNativeWorldPositionM' in q else np.asarray(query_expected(o,row,float(scene.frame_current_final),E,checks,height)['p'],float)
  # query_expected alone would be insufficient: verify actual evaluated
  # native instance origin directly, uniquely by same source row scale.
  want=query_expected(o,row,float(scene.frame_current_final),E,checks,height);found=[]
  for x in dep.object_instances:
   if not x.is_instance or x.parent is None or x.parent.original.name!=o.name or x.object.type!='MESH' or len(x.object.data.vertices)!=290:continue
   pp=np.asarray(x.matrix_world.translation,float);sz=np.abs(np.asarray(x.matrix_world.to_scale(),float))
   if np.linalg.norm(pp-want['p'])<.00030 and np.max(np.abs(sz-want['size']))<2e-5:found.append(pp)
  need(len(found)==1,'actual unique same living native original leaf instance origin');point=found[0];err=float(np.linalg.norm(point-expected));need(err<.00030,'actual living original native leaf follows actual cambial material patch plus real wind')
  R=ring-center;A=np.cross(R[0],R[n//4]);A/=np.linalg.norm(A);N=point-center;N=N-A*(N@A);N/=np.linalg.norm(N);V=np.cross(A,N);xx=R@N;yy=R@V;xx1=np.roll(xx,-1);yy1=np.roll(yy,-1);den=yy1-yy;h=np.divide(-yy,den,out=np.full_like(yy,-1.),where=np.abs(den)>1e-18);ray=xx+h*(xx1-xx);valid=(h>=-1e-7)&(h<=1+1e-7)&(ray>1e-12)
  need(valid.any(),'actual physical native winding material ring');margin=float(np.min(ray[valid])-(point-center)@N);need(margin>1e-6,'actual living original native leaf base inside actual deformed parent material ring, not a floating proxy')
  return {'frame':float(scene.frame_current_final),'actualOriginalSourceRow':row,'actualNativePhysicalMaterialWeightedOriginDifferenceM':err,'actualPhysicalRadialInsideNativeMarginM':margin,'actualNativeRealParentSourceRingVertexCount':int(n),'actualNativeSameLeaf':q}
 finally:wo.to_mesh_clear()

def main():
 start=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--pins-sha256',required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--execution',choices=(TOKEN,),required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);bind=Q/'NATIVE-PRIMARY-MATERIAL-PINS.json';need(H(bind)==a.pins_sha256,'actual exact native compact binding');b=J(bind);file=Path(bpy.data.filepath);need(file==D/'compressed-portable-v1'/(STEM+'.portable.blend') and H(file)==b['compactSHA256'] and bpy.app.version[:3]==(4,3,2) and not a.report.exists() and a.report.parent==D/'proof-native-actual-primary-material-v10','exact current stock source and fresh proof output')
 xp=HIST/'src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json';need(H(xp)==b['newActualLeafFlightExpectationSHA256'],'exact source proof actual frozen leaf contact');X=J(xp);ep=P/'native-true-root-stock-v6/EXPECTED-TRUE-ROOT-NATIVE-STOCK.json';need(H(ep)=='aaa3a02150fe6b404da1862f86c5458c4fd6dbecc6abcdc16242a08ee7618e48','exact prior actual native source expectations');E=J(ep);old=U(P/'native-true-root-stock-v6/probe_true_root_stock.py','ec2042d387c97ed0364bae49fa82fdcb2d32fc03da20e25dabc07b2db5645cbd');checks=U(D.parent/'revision-c3-7-cultivar-lamina-pigment/native-juvenile-stock-v4-serialization-readback-v2/juvenile_native_checks_scalar_v2.py','9567db14cd5b75b2ede52d7d76e9a556a7f81177db6a0b047a87ac8f83436393')
 au=D/'deliver'/(STEM+'.author.json');need(H(au)==b['actualAuthorReceiptSHA256'],'actual current author receipt');A=J(au);info={x['group']:x for x in A['organAssets']};scene=bpy.context.scene;need(scene.camera.name=='Main lifecycle portrait' and scene.frame_start==1 and scene.frame_end==672 and scene.render.fps==24 and not bpy.data.libraries and not any(im.source=='FILE' for im in bpy.data.images),'same exact old native clock and camera')
 import parent_scene_source_inventory as I
 W=J(D/'src/ACTUAL-C311-LOCAL-COMPACT-PER-DATE-FIXTURES.json');L=J(D/'src/ACTUAL-C311-LOCAL-JUVENILE-TRANSFER-RELATIVE-KEY-FIXTURES.json');C0=J(HIST/'src/PRIMARY-CAMBIAL-MATERIAL-POLICY.json')
 model=A['model']['actualComposablePrimaryCambialMaterialCurrentNative'];orig=I.snapshot();whole=I.jhash(orig);need(whole==b['actualCurrentExpectedNativeInventorySHA256']==model['actualExpectedCurrentNativeInventorySHA256'],'actual entire current original native source stored inventory')
 mat=bpy.data.materials.get('Material');need(mat is not None and mat.library is None and mat.use_fake_user and I.jhash(orig['materials']['Material'])=='6aab1f34d3b57d89a05038ad016b14d4d8f46e2fdb21a3882db7079a822b9596','actual original Material source exact and fake-user retained')
 # Logical old full inventory reconstruction of original old geometry
 # and all existing leaf/flower material without mutating actual source.
 wood0=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];rec=orig['meshes'][wood0.data.name_full];keys=rec['shape_keys']['blocks'];dates=W['actualOriginalSourceDates'];need(len(keys)==len(dates)==35,'actual source original 35 keys')
 for i,f in enumerate(dates):
  k=keys[i];need(k['coordinates']==W['actualNewWoodSourceHashes'][str(f)],'actual exact current primary wood shape');k['coordinates']=W['actualOldWoodSourceHashes'][str(f)]
 v=rec['attributes']['Bark local axial grain coordinates'];need(v['sha256']==W['actualNewBarkSHA256'],'actual exact current bark source');v['sha256']=W['actualOldBarkSHA256']
 for g,v in W['actualMatureFascicleGroups'].items():
  ob=bpy.data.objects['Attachment cloud • '+g];rec=orig['meshes'][ob.data.name_full];dates=sorted(map(int,v['actualOldPoseSHA256ByDate']));a0=v['actualOldPoseSHA256ByDate'][str(dates[0])];a1=v['actualNewPoseSHA256ByDate'][str(dates[0])]
  need(rec['positions']==rec['attributes']['position']['sha256']==a1,'actual changed mature physical source point basis');rec['positions']=a0;rec['attributes']['position']['sha256']=a0
  if rec['shape_keys']:
   for i,f in enumerate(dates):
    k=rec['shape_keys']['blocks'][i];need(k['coordinates']==v['actualNewPoseSHA256ByDate'][str(f)],'actual current mature fascicle source key');k['coordinates']=v['actualOldPoseSHA256ByDate'][str(f)]
  at=rec['attributes']['Station attitude'];need(at['sha256']==v['actualNewNativeStationAttitudeSHA256'],'actual current mature fascicle Euler');at['sha256']=v['actualOldNativeStationAttitudeSHA256']
 ob=bpy.data.objects['Attachment cloud • juvenile node leaf'];rec=orig['meshes'][ob.data.name_full];at=rec['attributes']['Station attitude'];need(at['sha256']==L['actualNewNativeStationAttitudeSHA256'],'actual juvenile current precise native Station attitude');at['sha256']=L['actualPriorNativeOldStationAttitudeSHA256']
 for f in L['actualChangedFields']:
  at=rec['attributes'][f['actualField']];need(at['sha256']==f['actualNewFieldSHA256'],'actual current exact physical leaf field');at['sha256']=f['actualOldFieldSHA256']
 k=rec['shape_keys'];oldn=len(k['blocks'])-73;need(oldn>1 and len(k['blocks'][oldn:])==73,'actual exactly 73 new physical material keys');paths=set()
 for i,v in enumerate(k['blocks'][oldn:]):
  need(v['name']==f'Primary material station {i:03d}' and v['coordinates']==L['actualFullRelativeCorrectionKeyCoordinateSHA256'][i],'actual precise new source relative key stored');paths.add(ob.data.shape_keys.key_blocks[oldn+i].path_from_id('value'))
 k['blocks']=k['blocks'][:oldn];oldcur=k['animation']['curves'];need(len([v for v in oldcur if v['path'] in paths])==73,'exact current relative material source action curves');k['animation']['curves']=[v for v in oldcur if v['path'] not in paths]
 recovered=I.jhash(orig);need(recovered==b['actualExactParentNativeInventorySHA256']==model['actualExactParentNativeInventorySHA256'],'actual whole exact previously rooted stock parent native source independently reconstructed; no unrelated data changes')
 terrain=bpy.data.objects['Continuous garden valley to horizon; dense rooted foreground'];m=terrain.data;q=X['actualOriginalTrueNativeTerrainSource'];need(xyhash(positions(m))==q['actualOriginalNativeSoilPositionsSHA256'] and hashlib.sha256(np.asarray([i for p in m.polygons for i in p.vertices],dtype='<i4').tobytes()).hexdigest()==q['actualOriginalNativeSoilCornerVertexSHA256'] and hashlib.sha256(np.r_[0,np.cumsum([len(p.vertices) for p in m.polygons])].astype('<i4').tobytes()).hexdigest()==q['actualOriginalNativeSoilFaceOffsetSHA256'],'actual original entire native terrain mesh exact');m.calc_loop_triangles();tri={}
 for t in m.loop_triangles:tri.setdefault(t.polygon_index,[]).append(tuple(sorted(int(j) for j in t.vertices)))
 for p in m.polygons:
  v=tuple(p.vertices);wanted=[tuple(sorted((v[0],v[1],v[2])))]+([tuple(sorted((v[0],v[2],v[3])))] if len(v)==4 else []);need(sorted(tri[p.index])==sorted(wanted),'actual unchanged native soil convex quad source triangle planes')
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];cp=D.parent/'revision-c3-10-1-aperture-root-crest/src/ROOT03-EXPOSED-CREST-POLICY.json';need(H(cp)==b['actualRootCrestPolicySHA256']=='c3ee32fe930ec1a58ebaaf418dcc3bfaeff1be41041ac293e4049f39e06604d5','exact current physical root crest expectation');C=J(cp);pp=HIST/'src/PRIMARY-CAMBIAL-MATERIAL-POLICY.json';need(H(pp)==b['actualPrimaryMaterialPolicySHA256'],'exact source primary policy');M=J(pp);K=HIST/'native-primary-material-stock-v1-ready/ACTUAL-C311-BUNDLED-HELPER-CONTRACT.json';need(H(K)==b['actualBundledPrimaryHelperContractSHA256'],'exact independent bundled contract');K=J(K);E['oldAndNewSourceWoodPoseHashes']['new']=M['actualNewSourceWoodPoseSHA256'];need(xyhash(F(wood.data,'Bark local axial grain coordinates','FLOAT_VECTOR'))==M['actualNewSourceBarkAxisSHA256'],'actual new root axial bark material coordinates');r={'kind':'Actual independent original primary native material, exact same original direct leaf and true soil, no optics','sourceSHA256':H(file),'actualBindingSHA256':a.pins_sha256,'nativeLoaded':True,'nativeRendered':False,'actualCurrentWholeNativeSourceInventorySHA256':whole,'actualWholeAcceptedParentNativeSourceInventoryReconstructedSHA256':recovered,'actualOriginalMaterialFakeUserPreserved':True,'actualOldRootWoodStoredDeck':old.deck(wood,E['oldAndNewSourceWoodPoseHashes']['new']),'actualOldExactNativeSoilAllTriangleGeometry':True,'actualNativeOriginalActors':{},'actualSelectedSameLeafNativeFlightGroundEvidence':[]}
 for g,x in X['actualAllOriginalDirectLeafSourceActorTransfers'].items():
  o=bpy.data.objects['Attachment cloud • '+g];m=o.data;need(len(m.vertices)==x['actualOriginalSameDirectLeafActorRows'] and all(xyhash(F(m,k))==h for k,h in E['sourceScalarAttributeHashes'][g].items()),'actual original historical native leaf source row clocks preserved');stored=material_deck(o,E['actualExpectedSourceMeasuredStationPoseHashes'][g],M) if g=='juvenile node leaf' else old.deck(o,E['actualExpectedSourceMeasuredStationPoseHashes'][g]);oldfields=E['sourceAllDetachedGroupReleaseAndGradeHashes'][g];need(xyhash(F(m,'Actual release attachment','FLOAT_VECTOR'))==oldfields['correctedFrozenSourceAnchorFloat32SHA256'] and xyhash(F(m,'Drift and true grade','FLOAT_VECTOR'))==oldfields['correctedLandingGradeFloat32SHA256'] and xyhash(F(m,'Natural ground resting attitude','FLOAT_VECTOR'))==x['actualOldNativeGroundRestEulerSHA256'] and xyhash(F(m,'Station attitude','FLOAT_VECTOR'))==x['actualOldNativeStationAttitudeSHA256'],'actual original historic release/soil/rest/attitude fields retained')
  need(all(xyhash(F(m,k,'FLOAT_VECTOR' if k in (T.ANCHOR,T.EULER,T.GROUND) else 'FLOAT'))==h for k,h in x['actualSourceFieldsSHA256'].items()),'actual exact new physical source field values')
  o0=bpy.data.objects[info[g]['prototype']];ks=o0.data.shape_keys;need(len(ks.key_blocks)==2,'actual original exact editable donor relative shape');a0=np.empty(290*3,dtype='<f4');a1=np.empty_like(a0);ks.key_blocks[0].data.foreach_get('co',a0);ks.key_blocks[1].data.foreach_get('co',a1);need(xyhash(a0)==x['actualOldExactOriginalDonorBasisSHA256'] and xyhash(a1)==x['actualOldExactOriginalDonorFoldedSHA256'],'actual unchanged original detailed leaf geometry stored')
  fc=[c for c in ks.animation_data.action.fcurves if c.data_path==ks.key_blocks[1].path_from_id('value')];need(len(fc)==1,'actual old donor fold curve');a2=np.asarray([[k.handle_left[:],k.co[:],k.handle_right[:]] for k in fc[0].keyframe_points],dtype='<f4');need(np.array_equal(a2,np.asarray(x['actualParentNativeFoldBezierCoords'],dtype='<f4')[:,:,:2]),'actual original shape fold native handle coordinates preserved')
  r['actualNativeOriginalActors'][g]={'actualRows':len(m.vertices),'actualOldFieldsAllStoredExact':True,'actualNewFieldsStoredExact':True,'actualSameOriginalDetailedLeafGeometryAndOneInstanceGraph':graph(o,info[g]['prototype']),'actualSourceStoredDeck':stored}
 need(sum(x['actualRows'] for x in r['actualNativeOriginalActors'].values())==14870,'actual all original leaf row identities/counts retained')
 cam=bpy.data.objects['C2 root plate close'];w0=E['previousExactRootCameraWitness'];need(max(abs(float(v)-float(t)) for v,t in zip(cam.location,w0['eye']))<1e-5 and abs(float(cam.data.lens)-float(w0['lensMM']))<1e-5,'actual original rooted portrait camera held')
 r['actualOtherOriginalAerialOrganDecksExact']=[]
 for g in sorted(set(E['expectedOrgansByGroup'])-set(X['actualAllOriginalDirectLeafSourceActorTransfers'])):
  o=bpy.data.objects['Attachment cloud • '+g];m=o.data;need(len(m.vertices)==E['expectedOrgansByGroup'][g] and all(xyhash(F(m,k))==h for k,h in E['sourceScalarAttributeHashes'][g].items()),'actual old spring/bud/fruit owner and season scalars exact')
  z=K['actualMatureOriginalFascicleReadbackByGroup'].get(g);h=E['actualExpectedSourceMeasuredStationPoseHashes'][g] if z is None else {f:z['actualNewExactFullPoseSHA256'] for f in E['actualExpectedSourceMeasuredStationPoseHashes'][g]};z0=old.deck(o,h);
  if z:need(xyhash(F(m,'Station attitude','FLOAT_VECTOR'))==z['actualNewExactFullCurrentStationAttitudeSHA256'],'actual original same mature fascicle material transported native orientation')
  r['actualOtherOriginalAerialOrganDecksExact'].append(z0)
 checks=RelativeChecks(M,checks);g='juvenile node leaf';o=bpy.data.objects['Attachment cloud • '+g];height=X['sourceActualOriginalSpeciesHeightM'];r['actualNativeLivingPhysicalMaterialSamples']=[]
 for row,f in ((7,48.75),(51,109.25),(51,109.5),(51,109.75)):
  r['actualNativeLivingPhysicalMaterialSamples'].append(physical_native_material(scene,wood,o,row,f,E,checks,height,info[g]['prototype'],M))
 for g in ('juvenile node leaf',):
  o=bpy.data.objects['Attachment cloud • '+g];m=o.data;drop=F(m,'Release frame');flight=F(m,'Flight length');end=F(m,'Exit frame');b0=F(m,'Start frame');op=F(m,'Open span');close=F(m,'Senescence span')
  i=51;need(i in M['actualCorrectedOriginalJuvenileNodeRows'],'actual original measured worst between-key primary material target')
  t=float(drop[i]);fl=float(flight[i]);donor=info[g]['prototype'];eps=.001;height=X['sourceActualOriginalSpeciesHeightM'];v0,q0,_=actual(scene,o,i,t-eps,E,checks,height,donor);v1,q1,_=actual(scene,o,i,t+eps,E,checks,height,donor);gap=float(np.max(np.linalg.norm(v1-v0,axis=1)));need(gap<.0012,'actual near-boundary original leaf world vertices motion smooth at actual launch');_,qm,_=actual(scene,o,i,t+fl*.5,E,checks,height,donor);need(np.max(np.abs(np.asarray(qm['actualNativeLeafScale'])-qm['actualSourceFrozenVisibleReleaseSize']))<2e-5,'actual same original visible direct leaf release size during free flight')
  vg,qg,dep=actual(scene,o,i,t+fl+.003,E,checks,height,donor);ground=terrain.evaluated_get(dep);need(np.allclose(np.asarray(ground.matrix_world),np.eye(4),rtol=0,atol=1e-7),'actual original terrain world coordinates');clear=[]
  for x,y,z in vg:
   hit,p,_,idx=ground.ray_cast(Vector((float(x),float(y),40.)),Vector((0.,0.,-1.)),distance=80.);need(hit and idx>=0,'actual true original native soil ray');clear.append(float(z-p.z))
  low=min(clear);need(low>=-.00035 and low<.0015,'actual real native whole original leaf at soil contact, no all-vertex floating')
  r['actualSelectedSameLeafNativeFlightGroundEvidence'].append({'actualGroup':g,'actualOriginalSourceRow':i,'actualOriginalLaunchFrame':t,'actualOriginalUnchangedFlightFrames':fl,'actualBeforeAndAfterNativeSameLeafNearBoundaryMotionM':gap,'actualSameLeafBefore':q0,'actualSameLeafAfter':q1,'actualSameLeafUnchangedSizeMidFlight':qm,'actualGroundedSameLeaf':qg,'actualNativeOriginalTerrainVertexRays':len(clear),'actualNativeMinimumVertexSoilClearanceM':low})
 r['actualNativePrimaryMaterialStoredDeckVerified']=True;r['actualNativeOriginalRootSourceInheritedParentStock']=True
 need(H(file)==b['compactSHA256'],'actual native scene unchanged');r.update({'sourceUnchanged':True,'actualSourceNativeLeafContinuityVerified':True,'processRSSPeakKiB':int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),'wallSeconds':round(time.monotonic()-start,3)})
 with a.report.open('x') as q:json.dump(r,q,indent=2,sort_keys=True);q.write('\n')
if __name__=='__main__':main()
