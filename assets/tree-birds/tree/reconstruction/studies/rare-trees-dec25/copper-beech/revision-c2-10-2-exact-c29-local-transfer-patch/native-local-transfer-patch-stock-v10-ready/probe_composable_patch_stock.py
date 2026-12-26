#!/usr/bin/env python3
"""One independent actual source-native leaf loss/grounding inspection.
Actual original source stored fields, new paired actor/material geometry,
complementary native real blade visibility and real terrain mesh rays.
No rendering, no save, no changed camera/habitat or actual source data.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,json,math,resource,sys,time
import numpy as np
import bpy
from mathutils import Vector
Q=Path(__file__).resolve().parent;D=Q.parent;PARENT=D.parent/'revision-c2-9-persistent-spray-wood-node-leaves';OLD=D.parent/'revision-c2-8-1-true-host-wind-agefill-lineage-fix';STEM='Copper-Beech-Cambial-Rootplate-C2-10-2-Exact-C29-Local-Transfer-Patch';TOKEN='BOUNDED_EXACT_C2102_EXACT_C29_LOCAL_TRANSFER_STOCK_INSPECT_ONLY';SOURCE='9088ede9235e960a7db3213023223ea2ccdc4fcadc360c85cd712b4b60384618';TRANSFER='fb7aebb8572c75c4141ab8b999b81ff33d01643865e987ba05d3457feebb4483'
def need(q,s):
 if not q:raise RuntimeError(s)
def H(p):
 need(p.is_file() and not p.is_symlink(),'exact regular source')
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def U(p,h):
 need(H(p)==h,'exact previous stock helper source');s=importlib.util.spec_from_file_location('exact_'+p.stem,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
sys.path.insert(0,str(D/'src'))
import detached_petiole_transfer as T
from persistent_spray_wood import h32,ease,BIRTH,SPAN
from spray_shedding import COUNTS,LOWERS,live_blades
import host_wind_routes as wind

def f32(x):return np.asarray(x,dtype='<f4')
def arr(o):
 p=np.empty(len(o.data.vertices)*3,dtype='<f4');o.data.vertices.foreach_get('co',p);need(np.isfinite(p).all(),'actual finite evaluated native donor geometry');return p.reshape(-1,3)
def F(m,k,typ='FLOAT'):
 a=m.attributes[k];need(a.domain=='POINT' and a.data_type==typ and len(a.data)==len(m.vertices),'actual native point field '+k);v=np.empty((len(a.data),3) if typ=='FLOAT_VECTOR' else len(a.data),dtype='<f4');a.data.foreach_get('vector' if typ=='FLOAT_VECTOR' else 'value',v.ravel());return v

def exact_graph(actor,spray,original):
 need(len(actor.modifiers)==2 and not actor.modifiers[0].show_viewport and not actor.modifiers[0].show_render and actor.modifiers[1].show_viewport and actor.modifiers[1].show_render,'actual original old detached graph remains editable disabled, one new active physical graph');tree=actor.modifiers[1].node_group;nodes=tree.nodes;infos=[x for x in nodes if x.bl_idname=='GeometryNodeObjectInfo'];need(len(infos)==10 and set(x.inputs['Object'].default_value.name for x in infos)=={d['object'] for d in spray['individualBlades']} and all(x.transform_space=='ORIGINAL' and not x.inputs['As Instance'].default_value for x in infos),'actual current detached uses exactly same original attached individual blades, no old separate falling donor')
 need(all(x.inputs['Object'].default_value.name!=original for x in infos),'old approximate separate leaf native object not instantiated')
 for x in infos:
  inst=[n for n in nodes if n.bl_idname=='GeometryNodeInstanceOnPoints' and n.inputs['Instance'].is_linked and n.inputs['Instance'].links[0].from_node==x];need(len(inst)==1 and all(inst[0].inputs[k].is_linked for k in ('Selection','Points','Rotation','Scale')),'actual new one-of-ten original lamina instance graph')
 required=(T.BLADE,T.DROP,T.LOSS,T.ATTACHED_EXIT,T.ATTACHED_CLOSE,T.SIZE,T.EXIT,T.DECAY,T.ANCHOR,T.EULER,T.GROUND,T.GROUND_SAFETY,*T.GROUND_SAMPLES)
 got=[n.inputs['Name'].default_value for n in nodes if n.bl_idname=='GeometryNodeInputNamedAttribute'];need(all(k in got for k in required) and wind.ROUTE_ATTR not in got,'frozen routed petiole source drives real detached shape; does not move with live route after release')
 value=[x for x in nodes if x.bl_idname=='ShaderNodeValue' and x.label.startswith('Exact original relative leaf curl')];need(len(value)==1,'actual new exact curling/terrain source input')
 fc=[x for x in tree.animation_data.action.fcurves if x.data_path==value[0].outputs[0].path_from_id('default_value')];need(len(fc)==1,'actual native fold curve on real contact envelope')
 obj=bpy.data.objects[spray['individualBlades'][0]['object']];k=obj.data.shape_keys.key_blocks[1];cur=[x for x in k.id_data.animation_data.action.fcurves if x.data_path==k.path_from_id('value')];need(len(cur)==1,'actual exact original native blade fold clock')
 def handles(c):return np.asarray([[p.handle_left[:],p.co[:],p.handle_right[:]] for p in c.keyframe_points],dtype='<f4')
 need(np.array_equal(handles(fc[0]),handles(cur[0])) and all(p.interpolation=='BEZIER' and p.handle_left_type=='AUTO_CLAMPED' and p.handle_right_type=='AUTO_CLAMPED' for p in fc[0].keyframe_points),'actual identical old donor shape curl key and terrain guide handles')
 return fc[0],{'actualExactOriginalTenIndividualDonorBindings':True,'actualNoOldIndependentSeparateLeafInstantiated':True,'actualShapeCurlAndSoilEnvelopeCurveHandlesExact':True,'actualNoLiveRouteAfterFrozenRelease':True}

def pose(scene,reference,E,checks,frame):
 base=int(math.floor(float(frame)));scene.frame_set(base,subframe=float(frame)-base);bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();f=float(scene.frame_current_final)
 need(abs(f-float(frame))<.00012,'actual native source fractional date unchanged');ref=reference.evaluated_get(dep);actual=arr(ref);expected=np.asarray(checks.interpolated(reference,E['expectedWoodDates'],f),dtype='<f4');need(float(np.max(np.linalg.norm(actual.astype('f8')-expected.astype('f8'),axis=1)))<4e-6,'actual native routed control at fractional loss time');return dep,f,actual

def expected_attached(src,ob,row,j,spray,f,control,E,checks):
 m=ob.data;b=F(m,'Start frame')[row];e=F(m,'Exit frame')[row];op=F(m,'Open span')[row];close=F(m,'Senescence span')[row];sc=F(m,'Specimen scale')[row];on=float(ease(f32((f-b)/op)));tw=float(sc*ease(f32((f-F(m,BIRTH)[row])/F(m,SPAN)[row])));sz=float(sc*on);area=float(ease(f32((e-f)/close))**2);stage=next((i for i,lo in enumerate(LOWERS[:-1]) if area>lo),5);live=live_blades(1 if src=='young spray' else int(src[-1]))[stage];active=f<e and f>b-.01 and j in live and sz>1e-5
 dates=sorted(map(int,E['actualExpectedSourceMeasuredStationPoseHashes'][src]));raw=np.asarray(checks.interpolated(ob,dates,f),dtype='<f4')[row:row+1];route=F(m,wind.ROUTE_ATTR)[row:row+1] if wind.ROUTE_ATTR in m.attributes else np.zeros(1,dtype='<f4');p=wind.deformed(raw,route,control,f)[0].astype('f8');angle=T.euler_at_release(F(m,'Station attitude','FLOAT_VECTOR')[row:row+1],F(m,'Wind and phyllotaxis phase')[row:row+1],np.asarray([f],dtype='<f4'));R=T.rotations(angle)[0];pivot=np.asarray(spray['originalBladePivots'][j],dtype='f8');node=p+R@(pivot*tw)
 # For a fully opened original retained cohort, the target leaf geometrical
 # indices are a real subset of the actual combined native donor.
 if on>=1.:
  p0=spray['leafOnlyRetainedDonors'][stage];oldidx=spray['individualBlades'][j]['originalVertexIndices'];look={i:k for k,i in enumerate(p0['originalVertexIndices'])};mapped=[look[x] for x in oldidx] if j in live else []
  need((len(mapped)==78)==(j in live),'actual original retained cohort contains exactly named blade')
  return {'active':bool(active),'base':p,'translation':p,'size':sz,'faces':int(COUNTS[stage])*60,'donor':p0['object'],'mapped':mapped,'actualLiveBladeIDs':list(live),'mode':'combined','physicalNode':node,'stage':stage,'R':R,'originalVisibleAtStation':bool(f<e and f>b-.01 and sz>1e-5)}
 return {'active':bool(active),'base':p,'translation':node,'size':sz,'faces':60,'donor':spray['individualBlades'][j]['object'],'mapped':list(range(78)),'actualLiveBladeIDs':list(live),'mode':'individual','physicalNode':node,'stage':stage,'R':R,'originalVisibleAtStation':bool(f<e and f>b-.01 and sz>1e-5)}

def expected_detached(actor,row,f,curve):
 m=actor.data;rel=float(F(m,T.DROP)[row]);ex=float(F(m,T.EXIT)[row]);decay_start=float(F(m,T.DECAY)[row]);flight=float(F(m,'Flight length')[row]);d=float(ease(f32((ex-f)/(ex-decay_start))));q=float(np.clip((f-rel)/flight,0,1));q2=q**1.63;ph=float(F(m,'Wind and phyllotaxis phase')[row]);flutter=math.sin(f/24.*5.16+ph);roll=math.sin(f/24.*7.22+ph*2.64);mod=q*(1-q)*.42
 anchor=F(m,T.ANCHOR,'FLOAT_VECTOR')[row].astype('f8');dx,dy,g0=F(m,T.GROUND,'FLOAT_VECTOR')[row];fold=float(np.clip(curve.evaluate(f),0,1));t=fold*T.GROUND_N;i=min(T.GROUND_N-1,int(t));a=t-i;s=(1-a)*float(F(m,T.GROUND_SAMPLES[i])[row])+a*float(F(m,T.GROUND_SAMPLES[i+1])[row]);ground=float(g0)+d*s+float(F(m,T.GROUND_SAFETY)[row]);xyz=anchor+np.array((dx*q+flutter*mod,dy*q,(ground-anchor[2])*q2));rx,ry,rz=F(m,T.EULER,'FLOAT_VECTOR')[row]
 ang=np.array((((rx+roll*mod*6.1)*(1-q2)+.04*q2,(ry+flutter*mod*5.7)*(1-q2)+.06*q2,rz+q*ph*2.),),dtype='<f4');R=T.rotations(ang)[0]
 return {'translation':xyz,'size':float(F(m,T.SIZE)[row])*d,'faces':60,'R':R,'airborneProgress':q,'actualFold':fold,'actualGroundTarget':ground}

def find(dep,parent,want,absent=False):
 out=[]
 for x in dep.object_instances:
  if not x.is_instance or x.parent is None or x.parent.original.name!=parent or x.object.type!='MESH':continue
  if len(x.object.data.polygons)!=want['faces']:continue
  M=x.matrix_world.copy();sc=np.abs(np.asarray(M.to_scale(),dtype='f8'));v=np.asarray(M.translation,dtype='f8')
  if sc.min()<=1e-5 or float(np.ptp(sc))>2e-5 or abs(float(sc.max())-want['size'])>2e-5 or np.linalg.norm(v-want['translation'])>=.00030:continue
  raw=np.asarray(M.to_3x3(),dtype='f8');orient=float(np.max(np.abs(raw/float(sc.max())-want['R'])));need(orient<2e-4,'actual real same Euler native rotation at matched leaf');out.append((M,x.object.data,orient))
 if absent:need(not out,'actual detached appears before its original blade leaves, or original blade persists after release');return None
 need(len(out)==1,'actual unique native source matched leaf/retained spray instance '+parent);M,data,R=out[0];v=np.empty(len(data.vertices)*3,dtype='<f4');data.vertices.foreach_get('co',v);return M,v.reshape(-1,3),R

def world(M,coords0):
 R=np.asarray(M.to_3x3(),dtype='f8');x=np.asarray(M.translation,dtype='f8');return np.asarray(coords0,dtype='f8')@R.T+x

def actual_named_donor(dep,name,coords0):
 o=bpy.data.objects[name].evaluated_get(dep);p=arr(o);need(p.shape==coords0.shape and float(np.max(np.abs(p-coords0)))<1e-6,'actual GeometryNodes instance vertices are same real evaluated donor, not another simplified shape')

def inspect_pair(scene,reference,E,checks,terrain,fall,src,A,curve,row):
 actor=bpy.data.objects['Attachment cloud • '+fall];annual=bpy.data.objects['Attachment cloud • '+src];m=actor.data;i=int(F(m,T.ROW)[row]);j=int(F(m,T.BLADE)[row]);spray=A['model']['actualPersistentAnnualSprayWood'][src];t=float(F(m,T.DROP)[row]);flight=float(F(m,'Flight length')[row]);epsilon=.001
 dep,b,c=pose(scene,reference,E,checks,t-epsilon);want=expected_attached(src,annual,i,j,spray,b,c,E,checks);need(want['active'],'actual original selected lamina present prior to its true event');before,v,rot0=find(dep,annual.name,want);actual_named_donor(dep,want['donor'],v);pb=world(before,v[want['mapped']]);none=expected_detached(actor,row,b,curve);find(dep,actor.name,none,absent=True)
 dep,a,c=pose(scene,reference,E,checks,t+epsilon);after=expected_attached(src,annual,i,j,spray,a,c,E,checks);need(not after['active'],'actual source selected lamina is removed at this same event')
 if after['mode']=='individual':find(dep,annual.name,after,absent=True)
 elif after['originalVisibleAtStation']:
  M,v2,_=find(dep,annual.name,after);need(j not in after['actualLiveBladeIDs'] and not after['mapped'],'actual native new retained cohort excludes the detached real blade');actual_named_donor(dep,after['donor'],v2)
 else:need(j not in after['actualLiveBladeIDs'] or not after['originalVisibleAtStation'],'actual last attached blade absent from entire source spray')
 # At the source last-blade exit every leaf-only cohort must be absent at
 # that physical station, while actual permanent woody support persists.
 if not after['originalVisibleAtStation']:
  for nface in (60,120,240,360,480,600):find(dep,annual.name,{**after,'faces':nface,'translation':after['base']},absent=True)
 expected=expected_detached(actor,row,a,curve);Ma,v3,rot1=find(dep,actor.name,expected);actual_named_donor(dep,spray['individualBlades'][j]['object'],v3);pa=world(Ma,v3);maximum=float(np.max(np.linalg.norm(pa-pb,axis=1)));need(maximum<.0012,'actual near-boundary whole original leaf vertex motion exceeds tiny physical flight interval')
 dep,l,c=pose(scene,reference,E,checks,float(np.float32(t+flight))+.003);land=expected_detached(actor,row,l,curve);need(land['airborneProgress']==1.,'actual complete original duration flight finished before ground proof');Ml,v4,rot2=find(dep,actor.name,land);actual_named_donor(dep,spray['individualBlades'][j]['object'],v4);wp=world(Ml,v4);ground=terrain.evaluated_get(dep);need(np.allclose(np.asarray(ground.matrix_world),np.eye(4),atol=1e-7,rtol=0),'actual same untouched terrain at identity world transform');clear=[]
 for x,y,z in wp:
  hit,point,normal,idx=ground.ray_cast(Vector((float(x),float(y),40.)),Vector((0.,0.,-1.)),distance=80.);need(hit and idx>=0,'actual native terrain mesh ray hit at actual blade vertex');clear.append(float(z-point.z))
 low=min(clear);need(low>=-.00035 and low<.0015,'actual whole landed blade min vertex within real native soil tolerance')
 return {'actualOriginalDetachedGroup':fall,'actualOriginalDetachedRow':row,'actualCorrespondingOriginalSprayRow':i,'actualOriginalBladeOrdinal':j,'actualSourceLossFrame':t,'actualBeforeAndAfterNativeFrame':[b,a],'actualNativeAfterOriginalAttachedLeafAbsent':True,'actualNativeBeforeDetachedLeafAbsent':True,'actualSourceSameOriginalEvaluatedDonorActualWholeBladeVertices':78,'actualNearBoundaryWholeBladeVertexWorldMotionMaxM':maximum,'actualDetachedNativePoseSourceTranslationErrorM':float(np.linalg.norm(np.asarray(Ma.translation)-expected['translation'])),'actualLandedFrame':l,'actualAllOriginalFlightFramesPreserved':flight,'actualCompleteOriginalLandedNativeWorldVertexRays':len(clear),'actualRealNativeSoilMinimumLeafVertexClearanceM':low,'actualNativeVertexClearanceMaxM':max(clear)}

def main():
 start=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--pins-sha256',required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--execution',choices=(TOKEN,),required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);b0=Q/'NATIVE-LOCAL-TRANSFER-PATCH-PINS.json';need(H(b0)==a.pins_sha256,'actual exact new neutral compact binding');b=J(b0);file=Path(bpy.data.filepath);need(file==D/'compressed-portable-v1'/(STEM+'.portable.blend') and H(file)==b['compactSHA256'] and bpy.app.version[:3]==(4,3,2) and not a.report.exists() and a.report.parent==D/'proof-native-local-transfer-patch-v10','exact current actual native source and fresh proof path')
 xp=D/'src/ACTUAL-DETACHED-TRANSFER-EXPECTATIONS.json';need(H(xp)==TRANSFER,'exact actual new transfer source expectations');X=J(xp);oldE=OLD/'native-true-host-wind-stock-v6-1/EXPECTED-TRUE-HOST-WIND-NATIVE-STOCK.json';need(H(oldE)=='5096d5fce6cb99441269d18db431e93bb185570ac4b1b9c5e6fc1ec2da0c7041','exact prior native physical source');E=J(oldE)
 old=U(OLD/'native-true-host-wind-stock-v6-1-timing-readback-v2/probe_timing_readback_v2.py','d47928de2b8982f1dffa9feae7bfdb6b03eb9edd5a6177d608b2d0e57638f7e5');checks=U(D.parents[1]/'rising-sun-redbud'/'revision-c3-7-cultivar-lamina-pigment/native-juvenile-stock-v4-serialization-readback-v2/juvenile_native_checks_scalar_v2.py','9567db14cd5b75b2ede52d7d76e9a556a7f81177db6a0b047a87ac8f83436393')
 aq=PARENT/'native-persistent-spray-stock-v7/probe_persistent_spray_stock.py';annual_probe=U(aq,'83ecff4161a95972a68addbdee5b2f272b21f31163464c2e1ccaf1261da8f906');annual_probe.FIELD=old.field
 au=D/'deliver'/(STEM+'.author.json');need(H(au)==b['actualAuthorReceiptSHA256'],'exact actual current source author');A=J(au);cp=A['model']['actualComposableExactParentSceneNativePatch'];need(cp['actualOriginalSourceInventorySHA256']==b['actualLocalComposableParentSourceInventorySHA256'] and cp['actualCompleteCurrentTransferFixturesSHA256']==b['actualCompleteCurrentTransferFixturesSHA256']==H(D/'src/ACTUAL-C29-LOCAL-DETACHED-FIELD-FIXTURES.json'),'exact native before/after original inventory source binding and complete fixture');scene=bpy.context.scene;need(scene.camera.name=='Main lifecycle portrait' and scene.frame_start==1 and scene.frame_end==672 and scene.render.fps==24 and not bpy.data.libraries and not any(i.source=='FILE' for i in bpy.data.images),'source original scene and camera unchanged')
 soil=bpy.data.objects['Continuous garden valley to horizon; dense rooted foreground'];m=soil.data;q=X['actualOriginalTrueNativeTerrainMeshSource'];need(h32(arr(soil))==q['actualNativeOriginalTerrainVerticesSHA256'] and hashlib.sha256(np.asarray([i for f in m.polygons for i in f.vertices],dtype='<i4').tobytes()).hexdigest()==q['actualNativeOriginalTerrainCornerVerticesSHA256'],'actual same entire old native terrain vertex and corner source')
 need(hashlib.sha256(np.asarray(np.r_[0,np.cumsum([len(f.vertices) for f in m.polygons])],dtype='<i4').tobytes()).hexdigest()==q['actualNativeOriginalTerrainFaceOffsetsSHA256'],'actual original terrain face offsets');m.calc_loop_triangles();found={}
 for tr in m.loop_triangles:found.setdefault(tr.polygon_index,[]).append(tuple(sorted(int(x) for x in tr.vertices)))
 for f in m.polygons:
  v=tuple(f.vertices);target=[tuple(sorted((v[0],v[1],v[2])))]+([tuple(sorted((v[0],v[2],v[3])))] if len(v)==4 else []);need(sorted(found[f.index])==sorted(target),'actual native terrain default 0-2 triangles exact, failure not waiver')
 r={'kind':'Actual independently native exact original leaf transfer and true native terrain rays, no optical render','sourceSHA256':H(file),'actualBindingSHA256':a.pins_sha256,'nativeLoaded':True,'nativeRendered':False,'actualOriginalFullNativeTerrainStoredVerticesAndAllLoopTrianglesExact':True,'actualExistingDetachedRepresentativeSourceGroups':{},'actualSelectedNativeFractionalReleaseAndGroundedEvidence':[]}
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];r['actualOldOriginalWoodStoredDeck']=old.deck(wood,E['oldAndNewSourceWoodPoseHashes']['new']);reference=bpy.data.objects[wind.REFERENCE_NAME];r['actualOldPhysicalWindReferenceStoredDeck']=old.deck(reference,E['newExactWindReferencePoseHashes'])
 original=A['organAssets'];oldinfo={v['group']:v for v in original};annual=J(PARENT/'src/PERSISTENT-ANNUAL-SPRAY-EXPECTATIONS.json');folds={}
 for fall,src in T.PAIR.items():
  for g in (fall,src):
   o=bpy.data.objects['Attachment cloud • '+g];mm=o.data;need(len(mm.vertices)==E['expectedOrgansByGroup'][g] and all(h32(F(mm,k))==v for k,v in E['sourceScalarAttributeHashes'][g].items()),'actual all original historical physical source row scalars unchanged '+g);old.deck(o,E['actualExpectedSourceMeasuredStationPoseHashes'][g])
   if g in E['sourceAllDetachedGroupReleaseAndGradeHashes']:
    e=E['sourceAllDetachedGroupReleaseAndGradeHashes'][g];need(h32(F(mm,'Actual leader release attachment','FLOAT_VECTOR'))==e['correctedFrozenSourceAnchorFloat32SHA256'] and h32(F(mm,'Drift and true grade','FLOAT_VECTOR'))==e['correctedLandingGradeFloat32SHA256'],'actual original historic release fields still present unchanged')
  need(h32(F(bpy.data.objects['Attachment cloud • '+src].data,'Station attitude','FLOAT_VECTOR'))==X['actualSourceAndRealExistingBladeReleaseFields'][fall]['originalSourceFloat32StationAttitudeSHA256'],'actual native original parent Euler field exact')
  donor=annual_probe.stored_new(src,A,bpy.data.objects['Attachment cloud • '+src],annual);actor=bpy.data.objects['Attachment cloud • '+fall];mm=actor.data;ex=X['actualSourceAndRealExistingBladeReleaseFields'][fall]
  need(all(h32(F(mm,k,'FLOAT_VECTOR' if k in (T.ANCHOR,T.EULER,T.GROUND) else 'FLOAT'))==v for k,v in ex['actualExactNativeSourceClockFieldHashes'].items()),'actual every new true blade node/clock/terrain source field exact')
  ap=A['model']['actualPersistentAnnualSprayWood'][src];need(h32(np.asarray(ap['originalBladePivots'],dtype='<f4'))==ex['actualOriginalNodePivotSourceSHA256'],'actual exact stored prior native C2.9 graph pivot source binding')
  for q,v0 in zip(ap['individualBlades'],ex['actualOriginalNodeBladeLocalGeometrySHA256s']):
   ob0=bpy.data.objects[q['object']];ks=ob0.data.shape_keys.key_blocks;need(len(ks)==2 and len(ob0.data.vertices)==78,'actual old node single native donor geometry')
   B0=np.empty(234,dtype='<f4');A0=np.empty_like(B0);ks[0].data.foreach_get('co',B0);ks[1].data.foreach_get('co',A0);need(h32(B0)==v0['basis'] and h32(A0)==v0['alternate'],'actual independently reopened exact old C2.9 native donor local coordinates')
  curve,g=exact_graph(actor,ap,oldinfo[fall]['prototype']);folds[fall]=curve;r['actualExistingDetachedRepresentativeSourceGroups'][fall]={'actualOriginalExistingRows':len(mm.vertices),'actualNativeAllNewTransferFieldsExact':True,'actualOriginalHistoricalFieldsAndSourceDeckExact':True,'actualRealAttachedLeafGeometryAndGraph':donor,'actualDetachedGraph':g}
 need(sum(q['actualOriginalExistingRows'] for q in r['actualExistingDetachedRepresentativeSourceGroups'].values())==11988,'actual original count unchanged')
 # Two concrete largest prior mismatches: juvenile shortest old grounded
 # lifetime and adult group with largest median real old petiole baseline gap.
 for fall in ('young detached leaf','falling leaf 2'):
  src=T.PAIR[fall];m=bpy.data.objects['Attachment cloud • '+fall].data
  if fall.startswith('young'):row=int(np.argmin(F(m,'Exit frame')-F(m,'Release frame')-F(m,'Flight length')))
  else:
   # A real member of the 646 source adult-group-2 representatives
   # whose exact C2.9 native donor-parent binding changed, at its
   # largest actual measured old-to-new real petiole displacement.
   mask=np.isin(F(m,T.BLADE).astype(int),[0,2]);need(np.count_nonzero(mask)==646,'actual exact re-bound original adult source rows')
   gap=np.linalg.norm(F(m,T.ANCHOR,'FLOAT_VECTOR').astype('f8')-F(m,'Actual leader release attachment','FLOAT_VECTOR').astype('f8'),axis=1);row=int(np.argmax(np.where(mask,gap,-np.inf)))
  r['actualSelectedNativeFractionalReleaseAndGroundedEvidence'].append(inspect_pair(scene,reference,E,checks,soil,fall,src,A,folds[fall],row))
 need(H(file)==b['compactSHA256'],'actual source file not saved/altered');r.update({'sourceUnchanged':True,'actualLocalSourceInventoryBindingVerified':True,'actualAllFiveLegacyGraphsPreservedDisabledAndOnlyOneNewActive':True,'actualAllNewSourceTransferClockFieldsAndExactRealNativeDonorGraphs':True,'processRSSPeakKiB':int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),'wallSeconds':round(time.monotonic()-start,3)})
 with a.report.open('x') as q:json.dump(r,q,indent=2,sort_keys=True);q.write('\n')
if __name__=='__main__':main()
