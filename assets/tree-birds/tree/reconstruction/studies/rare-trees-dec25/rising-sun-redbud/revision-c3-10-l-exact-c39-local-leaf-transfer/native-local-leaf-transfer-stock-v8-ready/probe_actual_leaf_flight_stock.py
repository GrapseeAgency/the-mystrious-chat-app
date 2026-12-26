#!/usr/bin/env python3
"""Native independent same direct living/airborne/grounded leaf source.
No render, save, camera/habitat change, or mutation of an original actor.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,json,math,resource,sys,time
import numpy as np
import bpy
from mathutils import Vector
Q=Path(__file__).resolve().parent;D=Q.parent;P=D.parent/'revision-c3-9-true-root-collar-continuity';STEM='Rising-Sun-Redbud-Cambial-Rootplate-C3-10-L-Exact-C39-Local-Leaf-Transfer';TOKEN='BOUNDED_EXACT_REDBUD_C310L_LOCAL_LEAF_STOCK_INSPECT_ONLY'
def need(c,m):
 if not c:raise RuntimeError(m)
def H(p):
 need(p.is_file() and not p.is_symlink(),'exact regular input')
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def U(p,h):
 need(H(p)==h,'exact old source stock helper');s=importlib.util.spec_from_file_location('exact_'+p.stem,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
sys.path.insert(0,str(D/'src'));import leaf_mass_contact as T

def f32(x):return np.asarray(x,dtype='<f4')
def xyhash(x):return T.h32(x)
def F(m,name,ty='FLOAT'):
 x=m.attributes[name];need(x.domain=='POINT' and x.data_type==ty and len(x.data)==len(m.vertices),'actual native direct source point field '+name);a=np.empty((len(x.data),3) if ty=='FLOAT_VECTOR' else len(x.data),dtype='<f4');x.data.foreach_get('vector' if ty=='FLOAT_VECTOR' else 'value',a.ravel());return a

def graph(o,donor):
 need(len(o.modifiers)==2 and not o.modifiers[0].show_viewport and not o.modifiers[0].show_render and o.modifiers[1].show_viewport and o.modifiers[1].show_render,'actual original legacy preserved disabled and one new active graph');n=o.modifiers[1].node_group.nodes;info=[x for x in n if x.bl_idname=='GeometryNodeObjectInfo'];inst=[x for x in n if x.bl_idname=='GeometryNodeInstanceOnPoints'];need(len(info)==len(inst)==1 and info[0].inputs['Object'].default_value.name==donor and info[0].transform_space=='ORIGINAL' and not info[0].inputs['As Instance'].default_value and all(inst[0].inputs[x].is_linked for x in ('Selection','Points','Scale','Rotation','Instance')) and inst[0].inputs['Instance'].links[0].from_node==info[0],'one actual same editable original direct leaf donor instanced, not duplicate or proxy')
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

def main():
 start=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--pins-sha256',required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--execution',choices=(TOKEN,),required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);bind=Q/'NATIVE-ACTUAL-LEAF-FLIGHT-PINS.json';need(H(bind)==a.pins_sha256,'actual exact native compact binding');b=J(bind);file=Path(bpy.data.filepath);need(file==D/'compressed-portable-v1'/(STEM+'.portable.blend') and H(file)==b['compactSHA256'] and bpy.app.version[:3]==(4,3,2) and not a.report.exists() and a.report.parent==D/'proof-native-local-leaf-transfer-v8','exact current stock source and fresh proof output')
 xp=D/'src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json';need(H(xp)==b['newActualLeafFlightExpectationSHA256'],'exact source proof actual frozen leaf contact');X=J(xp);ep=P/'native-true-root-stock-v6/EXPECTED-TRUE-ROOT-NATIVE-STOCK.json';need(H(ep)=='aaa3a02150fe6b404da1862f86c5458c4fd6dbecc6abcdc16242a08ee7618e48','exact prior actual native source expectations');E=J(ep);old=U(P/'native-true-root-stock-v6/probe_true_root_stock.py','ec2042d387c97ed0364bae49fa82fdcb2d32fc03da20e25dabc07b2db5645cbd');checks=U(D.parent/'revision-c3-7-cultivar-lamina-pigment/native-juvenile-stock-v4-serialization-readback-v2/juvenile_native_checks_scalar_v2.py','9567db14cd5b75b2ede52d7d76e9a556a7f81177db6a0b047a87ac8f83436393')
 au=D/'deliver'/(STEM+'.author.json');need(H(au)==b['actualAuthorReceiptSHA256'],'actual current author receipt');A=J(au);info={x['group']:x for x in A['organAssets']};scene=bpy.context.scene;need(scene.camera.name=='Main lifecycle portrait' and scene.frame_start==1 and scene.frame_end==672 and scene.render.fps==24 and not bpy.data.libraries and not any(im.source=='FILE' for im in bpy.data.images),'same exact old native clock and camera')
 # Independently reconstruct every original parent source inventory item from
 # this *reopened* scene, logically excluding only ten disabled graph flags and
 # the actual allowed new fields/graphs. No source mutation or second scene load.
 import parent_scene_source_inventory as I
 inv=A['model']['actualComposableExactParentSceneNativePatch'];orig=I.snapshot();newnames=set()
 for g,v in X['actualAllOriginalDirectLeafSourceActorTransfers'].items():
  ob=bpy.data.objects['Attachment cloud • '+g];mesh=ob.data;name=ob.name_full
  need(len(ob.modifiers)==2 and not ob.modifiers[0].show_viewport and not ob.modifiers[0].show_render and ob.modifiers[1].show_viewport and ob.modifiers[1].show_render,'actual exactly one active current editable leaf graph')
  newnames.add(ob.modifiers[1].node_group.name_full)
  actual=A['model']['actualDirectLeafReleaseMassAndSoilContinuity'][g];need(ob.modifiers[1].node_group.name_full==actual['actualNativeNewPhysicalGraph'],'actual native current graph authored identity')
  for k in v['actualSourceFieldsSHA256']:need(k in orig['meshes'][mesh.name_full]['attributes'],'actual exact new field exists');del orig['meshes'][mesh.name_full]['attributes'][k]
  old=orig['objects'][name]['modifiers'];need(len(old)==2 and not old[0]['render'] and not old[0]['viewport'] and old[1]['render'] and old[1]['viewport'],'actual original disabled flags only')
  old.pop();old[0]['render']=True;old[0]['viewport']=True
 need(len(newnames)==10,'actual ten distinct new editable graph groups')
 for name in newnames:need(name in orig['nodes'],'actual original graph group inventory');del orig['nodes'][name]
 origsha=I.jhash(orig);need(origsha==inv['actualOriginalSourceInventorySHA256']==b['actualOriginalSourceInventorySHA256'],'entire actual reopened old parent geometry/point source/old graph/material/camera/scene source independent inventory exact');del orig
 terrain=bpy.data.objects['Continuous garden valley to horizon; dense rooted foreground'];m=terrain.data;q=X['actualOriginalTrueNativeTerrainSource'];need(xyhash(positions(m))==q['actualOriginalNativeSoilPositionsSHA256'] and hashlib.sha256(np.asarray([i for p in m.polygons for i in p.vertices],dtype='<i4').tobytes()).hexdigest()==q['actualOriginalNativeSoilCornerVertexSHA256'] and hashlib.sha256(np.r_[0,np.cumsum([len(p.vertices) for p in m.polygons])].astype('<i4').tobytes()).hexdigest()==q['actualOriginalNativeSoilFaceOffsetSHA256'],'actual original entire native terrain mesh exact');m.calc_loop_triangles();tri={}
 for t in m.loop_triangles:tri.setdefault(t.polygon_index,[]).append(tuple(sorted(int(j) for j in t.vertices)))
 for p in m.polygons:
  v=tuple(p.vertices);wanted=[tuple(sorted((v[0],v[1],v[2])))]+([tuple(sorted((v[0],v[2],v[3])))] if len(v)==4 else []);need(sorted(tri[p.index])==sorted(wanted),'actual unchanged native soil convex quad source triangle planes')
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];r={'kind':'Actual independent native original direct leaf live/air/ground source and native vertex triangle rays; no optics','sourceSHA256':H(file),'actualBindingSHA256':a.pins_sha256,'nativeLoaded':True,'nativeRendered':False,'actualAllOriginalNativeSourceInventoryIndependentlyReconstructedSHA256':origsha,'actualOldRootWoodStoredDeck':old.deck(wood,E['oldAndNewSourceWoodPoseHashes']['new']),'actualOldExactNativeSoilAllTriangleGeometry':True,'actualNativeOriginalActors':{},'actualSelectedSameLeafNativeFlightGroundEvidence':[]}
 for g,x in X['actualAllOriginalDirectLeafSourceActorTransfers'].items():
  o=bpy.data.objects['Attachment cloud • '+g];m=o.data;need(len(m.vertices)==x['actualOriginalSameDirectLeafActorRows'] and all(xyhash(F(m,k))==h for k,h in E['sourceScalarAttributeHashes'][g].items()),'actual original historical native leaf source row clocks preserved');old.deck(o,E['actualExpectedSourceMeasuredStationPoseHashes'][g]);oldfields=E['sourceAllDetachedGroupReleaseAndGradeHashes'][g];need(xyhash(F(m,'Actual release attachment','FLOAT_VECTOR'))==oldfields['correctedFrozenSourceAnchorFloat32SHA256'] and xyhash(F(m,'Drift and true grade','FLOAT_VECTOR'))==oldfields['correctedLandingGradeFloat32SHA256'] and xyhash(F(m,'Natural ground resting attitude','FLOAT_VECTOR'))==x['actualOldNativeGroundRestEulerSHA256'] and xyhash(F(m,'Station attitude','FLOAT_VECTOR'))==x['actualOldNativeStationAttitudeSHA256'],'actual original historic release/soil/rest/attitude fields retained')
  need(all(xyhash(F(m,k,'FLOAT_VECTOR' if k in (T.ANCHOR,T.EULER,T.GROUND) else 'FLOAT'))==h for k,h in x['actualSourceFieldsSHA256'].items()),'actual exact new physical source field values')
  o0=bpy.data.objects[info[g]['prototype']];ks=o0.data.shape_keys;need(len(ks.key_blocks)==2,'actual original exact editable donor relative shape');a0=np.empty(290*3,dtype='<f4');a1=np.empty_like(a0);ks.key_blocks[0].data.foreach_get('co',a0);ks.key_blocks[1].data.foreach_get('co',a1);need(xyhash(a0)==x['actualOldExactOriginalDonorBasisSHA256'] and xyhash(a1)==x['actualOldExactOriginalDonorFoldedSHA256'],'actual unchanged original detailed leaf geometry stored')
  fc=[c for c in ks.animation_data.action.fcurves if c.data_path==ks.key_blocks[1].path_from_id('value')];need(len(fc)==1,'actual old donor fold curve');a2=np.asarray([[k.handle_left[:],k.co[:],k.handle_right[:]] for k in fc[0].keyframe_points],dtype='<f4');need(np.array_equal(a2,np.asarray(x['actualParentNativeFoldBezierCoords'],dtype='<f4')[:,:,:2]),'actual original shape fold native handle coordinates preserved')
  r['actualNativeOriginalActors'][g]={'actualRows':len(m.vertices),'actualOldFieldsAllStoredExact':True,'actualNewFieldsStoredExact':True,'actualSameOriginalDetailedLeafGeometryAndOneInstanceGraph':graph(o,info[g]['prototype'])}
 need(sum(x['actualRows'] for x in r['actualNativeOriginalActors'].values())==14870,'actual all original leaf row identities/counts retained')
 for g in ('young heart','adult leaf 2'):
  o=bpy.data.objects['Attachment cloud • '+g];m=o.data;drop=F(m,'Release frame');flight=F(m,'Flight length');end=F(m,'Exit frame');b0=F(m,'Start frame');op=F(m,'Open span');close=F(m,'Senescence span')
  if g=='young heart':i=int(np.argmin(end-drop-flight))
  else:
   s0=T.ease((drop-b0)/op)*T.ease((end-drop)/close);s1=T.ease((drop+flight-b0)/op)*T.ease((end-drop-flight)/close);i=int(np.argmin(s1/np.maximum(s0,1e-6)))
  t=float(drop[i]);fl=float(flight[i]);donor=info[g]['prototype'];eps=.001;height=X['sourceActualOriginalSpeciesHeightM'];v0,q0,_=actual(scene,o,i,t-eps,E,checks,height,donor);v1,q1,_=actual(scene,o,i,t+eps,E,checks,height,donor);gap=float(np.max(np.linalg.norm(v1-v0,axis=1)));need(gap<.0012,'actual near-boundary original leaf world vertices motion smooth at actual launch');_,qm,_=actual(scene,o,i,t+fl*.5,E,checks,height,donor);need(np.max(np.abs(np.asarray(qm['actualNativeLeafScale'])-qm['actualSourceFrozenVisibleReleaseSize']))<2e-5,'actual same original visible direct leaf release size during free flight')
  vg,qg,dep=actual(scene,o,i,t+fl+.003,E,checks,height,donor);ground=terrain.evaluated_get(dep);need(np.allclose(np.asarray(ground.matrix_world),np.eye(4),rtol=0,atol=1e-7),'actual original terrain world coordinates');clear=[]
  for x,y,z in vg:
   hit,p,_,idx=ground.ray_cast(Vector((float(x),float(y),40.)),Vector((0.,0.,-1.)),distance=80.);need(hit and idx>=0,'actual true original native soil ray');clear.append(float(z-p.z))
  low=min(clear);need(low>=-.00035 and low<.0015,'actual real native whole original leaf at soil contact, no all-vertex floating')
  r['actualSelectedSameLeafNativeFlightGroundEvidence'].append({'actualGroup':g,'actualOriginalSourceRow':i,'actualOriginalLaunchFrame':t,'actualOriginalUnchangedFlightFrames':fl,'actualBeforeAndAfterNativeSameLeafNearBoundaryMotionM':gap,'actualSameLeafBefore':q0,'actualSameLeafAfter':q1,'actualSameLeafUnchangedSizeMidFlight':qm,'actualGroundedSameLeaf':qg,'actualNativeOriginalTerrainVertexRays':len(clear),'actualNativeMinimumVertexSoilClearanceM':low})
 need(H(file)==b['compactSHA256'],'actual native scene unchanged');r.update({'sourceUnchanged':True,'actualSourceNativeLeafContinuityVerified':True,'processRSSPeakKiB':int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),'wallSeconds':round(time.monotonic()-start,3)})
 with a.report.open('x') as q:json.dump(r,q,indent=2,sort_keys=True);q.write('\n')
if __name__=='__main__':main()
