#!/usr/bin/env python3
"""Exact native independent annual wood/donor/station readback, never render/save.
Previous authored wood, complete original station clocks and physical route
are preserved by exact native stored source comparisons; new split graph,
actual leaf geometry, actual instanced physical nodes and winter are checked.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,json,resource,sys,time
from collections import Counter,defaultdict
import numpy as np
import bpy
Q=Path(__file__).resolve().parent;D=Q.parent;PARENT=D.parent/'revision-c2-8-1-true-host-wind-agefill-lineage-fix'
STEM='Copper-Beech-Cambial-Rootplate-C2-9-Persistent-Spray-Wood-Node-Leaves';TOKEN='BOUNDED_EXACT_C29_PERSISTENT_SPRAY_STOCK_INSPECT_ONLY';ANNUAL='4edf538a988769b04c262354229cf0e379ea8ee3f96c7a7f131d8febe2f8a5a5'
def need(x,m):
 if not x:raise RuntimeError(m)
def H(p):
 need(p.is_file() and not p.is_symlink(),'exact regular source file')
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def mod(p,h):
 need(H(p)==h,'exact prior readback helper '+p.name);s=importlib.util.spec_from_file_location('prior_'+p.stem,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
sys.path.insert(0,str(D/'src'))
from persistent_spray_wood import ANNUAL_GROUPS,BIRTH,SPAN,h32,ease,inner_margin,solid_contains
from spray_shedding import COUNTS,LOWERS,live_blades
import host_wind_routes as wind

def coords(v,n):
 a=np.empty(n*3,dtype='<f4');v.foreach_get('co',a);need(np.isfinite(a).all(),'actual native finite donor/source coordinates');return a.reshape(n,3)
def donor_coords(o):
 m=o.data;n=len(m.vertices);k=m.shape_keys
 if k is None:return coords(m.vertices,n),None,None
 need(len(k.key_blocks)==2 and k.animation_data and k.animation_data.action,'actual editable two-pose original blade donor');a,b=k.key_blocks
 curves=[x for x in k.animation_data.action.fcurves if x.data_path==b.path_from_id('value')];need(len(curves)==1,'actual native relative blade clock')
 clock=[(float(v.co.x),float(v.co.y),v.interpolation,v.handle_left_type,v.handle_right_type) for v in curves[0].keyframe_points]
 return coords(a.data,n),coords(b.data,n),clock
def colors(m):
 c=m.color_attributes['Body tint'];need(c.domain=='POINT' and c.data_type=='FLOAT_COLOR','actual original point tints');a=np.empty(len(m.vertices)*4,dtype='<f4');c.data.foreach_get('color',a);return a.reshape(-1,4)
def origin_faces(m,ids,fs):
 need(len(m.polygons)==len(fs),'exact retained face count')
 origin=[tuple(int(ids[i]) for i in p.vertices) for p in m.polygons];return origin

def graph(c,p):
 nodes=c.modifiers[0].node_group.nodes;expected=[p['support']]+p['individualBlades']+p['leafOnlyRetainedDonors'];out=[];rotation=None
 for j,q in enumerate(expected):
  o=bpy.data.objects[q['object']];info=[n for n in nodes if n.bl_idname=='GeometryNodeObjectInfo' and n.inputs['Object'].default_value==o]
  need(len(info)==1 and info[0].transform_space=='ORIGINAL' and not info[0].inputs['As Instance'].default_value,'true native source donor is uniquely and directly bound '+o.name)
  inst=[x for x in nodes if x.bl_idname=='GeometryNodeInstanceOnPoints' and x.inputs['Instance'].is_linked and x.inputs['Instance'].links[0].from_node==info[0]]
  need(len(inst)==1 and all(inst[0].inputs[k].is_linked for k in ('Points','Selection','Rotation','Scale')),'actual linked distinct source instances, source selection and size '+o.name)
  n=inst[0];rot=n.inputs['Rotation'].links[0].from_node;need(rot.bl_idname=='FunctionNodeEulerToRotation','same original Euler native rotation')
  if rotation is None:rotation=rot
  need(rotation==rot,'same owner station native rotation drives every component')
  if 1<=j<=10:
   at=n.inputs['Points'].links[0].from_node;need(at.bl_idname=='GeometryNodeSetPosition' and at.inputs['Offset'].is_linked,'actual individual node offset drives its own blade point')
   rv=at.inputs['Offset'].links[0].from_node;need(rv.bl_idname=='ShaderNodeVectorRotate' and rv.rotation_type=='EULER_XYZ' and rv.inputs['Vector'].is_linked and rv.inputs['Rotation'].is_linked and rv.inputs['Rotation'].links[0].from_node==rot.inputs[0].links[0].from_node,'native same Euler rotation for source exact node and blade')
   mul=rv.inputs['Vector'].links[0].from_node;need(mul.bl_idname=='ShaderNodeVectorMath' and mul.operation=='SCALE' and not mul.inputs[0].is_linked and mul.inputs['Scale'].is_linked and h32(mul.inputs[0].default_value)==h32(q['localPivot']),'exact original petiole pivot actual native vector and persistent twig scale')
  out.append(o.name)
 need(sum(n.bl_idname=='GeometryNodeInstanceOnPoints' for n in nodes)==17,'no duplicate old whole spray geometry or hidden extra blade instance node')
 for lab in (BIRTH,SPAN):need(sum(n.bl_idname=='GeometryNodeInputNamedAttribute' and n.inputs['Name'].default_value==lab for n in nodes)==1,'actual persistent annual growth field linked')
 return {'actualNative17DistinctDonorInstanceBindings':out,'actualEveryOriginalSingleBladePivotRotationAndScaleLink':True,'noOldCombinedSprayInstanceNode':True}

def stored_new(g,author,org,E):
 p=author['model']['actualPersistentAnnualSprayWood'][g];oldinfo=next(x for x in author['organAssets'] if x['group']==g);old=bpy.data.objects[oldinfo['prototype']];b,a,clock=donor_coords(old);m=old.data;c=colors(m)
 idx='1' if g=='young spray' else g[-1];w=E['actualOriginalFourDonors'][idx];need(h32(b)==w['originalActualNativeFullBasisSHA256'] and h32(a)==w['originalActualNativeFoldedSHA256'],'actual original full editable open/folded donor preserved')
 oldfaces=[tuple(int(j) for j in q.vertices) for q in m.polygons];oldmat=m.materials[0]
 root=bpy.data.objects[p['support']['object']];v,v2,clock2=donor_coords(root);need(v2 is None and len(root.data.vertices)==15 and len(root.data.polygons)==12 and h32(v)==w['correctedTwigSHA256'] and np.array_equal(v[:5],b[:5]) and np.array_equal(v[10:],b[10:15]),'actual precise corrected wood geometry only middle ring changed')
 need(np.array_equal(colors(root.data),c[:15]) and len(root.data.materials)==1 and root.data.materials[0]!=oldmat and root.data.materials[0].name.startswith('Fagus enduring current-year twig') and [tuple(int(j) for j in z.vertices) for z in root.data.polygons]==oldfaces[:12],'actual old twig geometry topology, colors and independent wood surface')
 piv=np.array(p['originalBladePivots'],dtype='<f4');margin=inner_margin(v,piv);need(float(margin.min())>=.00035 and np.all(solid_contains(v,piv)) and np.all(solid_contains(v,piv,True)),'actual corrected native donor exact original petiole roots physically inside both wood triangulations')
 blades=[]
 for kind,rows in (('opening',p['individualBlades']),('full_or_retained',p['leafOnlyRetainedDonors'])):
  for j,q in enumerate(rows):
   o=bpy.data.objects[q['object']];d=o.data;x,y,k=donor_coords(o);ids=q['originalVertexIndices'];fs=q['originalFaceIndices'];piv0=np.asarray(q['localPivot'],dtype='<f4')
   need(h32(x)==q['actualLocalBasisSHA256'] and h32(y)==q['actualLocalAltSHA256'] and h32(b[ids])==q['sourceBasisSHA256'] and h32(a[ids])==q['sourceAltSHA256'],'actual exact local donor coordinates and real original subset')
   dx=float(np.max(np.abs((x+piv0).astype('f8')-b[ids].astype('f8'))));dy=float(np.max(np.abs((y+piv0).astype('f8')-a[ids].astype('f8'))));need(max(dx,dy)<1e-7 and (kind=='opening' or (np.array_equal(x,b[ids]) and np.array_equal(y,a[ids]))),'actual full mature leaf position byte exact and unfolding source reconstruction tolerance')
   need(all(i>=15 for i in ids) and all(i>=12 for i in fs) and origin_faces(d,ids,fs)==[oldfaces[i] for i in fs] and np.array_equal(colors(d),c[ids]) and tuple(d.materials)==(oldmat,) and k==clock,'actual original lamina topology, color, material and exact fold key clock without old woody faces')
   blades.append({'kind':kind,'actualDonor':o.name,'faces':len(fs),'vertices':len(ids),'maxOriginalBasisAndFoldedPositionErrorM':max(dx,dy),'originalFacesTintsMaterialAndFoldClockExact':True})
 f=E['groupActualFields'][g];m=org.data
 for lab,key in ((BIRTH,'twigBirthFloat32SHA256'),(SPAN,'twigSpanFloat32SHA256')):need(h32(FIELD(m,lab,'FLOAT'))==f[key],'actual exact annual growth field '+g)
 return {'actualSupport':root.name,'actualOriginalFullEditableDonorStoredGeometryExact':True,'actualMinimumClosedTwigDonorNodeInteriorMarginM':float(margin.min()),'actualAllOriginalBladeDonorSubsets':blades,'actualNativeNewGraph':graph(org,p)}

# Actual native world translation checks use same original physically corrected
# owner route and source timeline. One spatial grid per real group, no geometry
# realization, no large copied meshes. Prior 0.3 mm physical match tolerance
# and 20 micron uniform source instance scale predicate retained.
def rotation_rows(angles,f,phase):
 v=np.array(angles,dtype='f8');t=f/24.;v[:,0]+=.086*np.sin(t*5.16+phase);v[:,2]+=.041*np.sin(t*7.22+phase*2.64)
 x,y,z=v.T;cx,cy,cz=np.cos(x),np.cos(y),np.cos(z);sx,sy,sz=np.sin(x),np.sin(y),np.sin(z)
 R=np.empty((len(x),3,3),dtype='f8');R[:,0,0]=cz*cy;R[:,0,1]=cz*sy*sx-sz*cx;R[:,0,2]=cz*sy*cx+sz*sx;R[:,1,0]=sz*cy;R[:,1,1]=sz*sy*sx+cz*cx;R[:,1,2]=sz*sy*cx-cz*sx;R[:,2,0]=-sy;R[:,2,1]=cy*sx;R[:,2,2]=cy*cx
 return R

def expected_frame(g,ob,p,f,control,oldE,checks):
 m=ob.data;n=len(m.vertices);b=FIELD(m,'Start frame','FLOAT');e=FIELD(m,'Exit frame','FLOAT');sc=FIELD(m,'Specimen scale','FLOAT');span=FIELD(m,'Open span','FLOAT');close=FIELD(m,'Senescence span','FLOAT');tb=FIELD(m,BIRTH,'FLOAT');ts=FIELD(m,SPAN,'FLOAT')
 route=FIELD(m,wind.ROUTE_ATTR,'FLOAT') if wind.ROUTE_ATTR in m.attributes else np.zeros(n,dtype='<f4')
 dates=sorted(map(int,oldE['actualExpectedSourceMeasuredStationPoseHashes'][g]));raw=np.asarray(checks.interpolated(ob,dates,f),dtype='<f4');P=wind.deformed(raw,route,control,f).astype('f8')
 stage=ease((f-tb)/ts);ws=sc*stage;on=ease((f-b)/span);ls=sc*on;area=ease((e-f)/close)**2;ct=np.select((area>.9,area>.7,area>.5,area>.3,area>.15),(10,8,6,4,2),default=1)
 active=(f>b-.01)&(f<e)&(ls>1e-5);full=on>=1.;R=rotation_rows(FIELD(m,'Station attitude','FLOAT_VECTOR'),f,FIELD(m,'Wind and phyllotaxis phase','FLOAT').astype('f8'))
 entries=[]
 for i in np.flatnonzero(ws>1e-5):entries.append((int(i),'wood',12,float(ws[i]),P[i]))
 for i in np.flatnonzero(active&full):entries.append((int(i),'full',int(ct[i])*60,float(ls[i]),P[i]))
 sub=live_blades(1 if g=='young spray' else int(g[-1]));count_index={x:j for j,x in enumerate(COUNTS)};piv=np.asarray(p['originalBladePivots'],dtype='f8')
 for i in np.flatnonzero(active&~full):
  for j in sub[count_index[int(ct[i])]]:entries.append((int(i),'opening:'+str(j),60,float(ls[i]),P[i]+R[i]@(piv[j]*ws[i])))
 grid=defaultdict(list);cnt=Counter();tol=.00030
 for k,(i,role,faces,size,xyz) in enumerate(entries):
  grid[tuple(np.floor(xyz/tol).astype('i8'))].append(k);cnt['wood' if role=='wood' else 'opening' if role.startswith('opening') else 'full']+=1
  if role!='wood':cnt['leafBlades']+=faces//60
 return {'entries':entries,'grid':grid,'expected':cnt,'actual':Counter(),'used':set(),'maxErrorM':0.,'maxScaleError':0.,'matrixSampleCount':0,'maxSampledRotationComponentError':0.,'tinyActual':0,'R':R}

def match_instance(q,inst):
 mat=inst.matrix_world;s=np.abs(np.asarray(mat.to_scale(),dtype='f8'));sc=float(s.max())
 if float(s.min())<=1e-5:q['tinyActual']+=1;return
 need(float(np.ptp(s))<2e-5,'actual native uniformly scaled real source donor');o=inst.object;need(o.type=='MESH','actual mesh instance, not proxy');faces=len(o.data.polygons);need(faces in (12,60,120,240,360,480,600) and len(o.data.vertices)==(15 if faces==12 else faces//60*78),'actual separate wood/lamina donor topology')
 P=np.asarray(mat.translation,dtype='f8');cell=tuple(np.floor(P/.00030).astype('i8'))
 def candidates(indices):
  r=[]
  for k in indices:
   if k in q['used']:continue
   _,_,f,s,p=q['entries'][k]
   if f!=faces or abs(s-sc)>2e-5:continue
   err=float(np.linalg.norm(P-p))
   if err<.00030:r.append((err,k))
  return r
 c=candidates(q['grid'].get(cell,()))
 if not c:
  c=candidates(k for dx in (-1,0,1) for dy in (-1,0,1) for dz in (-1,0,1) if dx or dy or dz for k in q['grid'].get((cell[0]+dx,cell[1]+dy,cell[2]+dz),()))
 need(bool(c),'actual new native instance does not match any unique corrected original support/individual blade node/scale')
 err,k=min(c);i,role,_,size,_=q['entries'][k];q['used'].add(k);q['maxErrorM']=max(q['maxErrorM'],err);q['maxScaleError']=max(q['maxScaleError'],abs(size-sc));q['actual']['wood' if role=='wood' else 'opening' if role.startswith('opening') else 'full']+=1
 if role!='wood':q['actual']['leafBlades']+=faces//60
 # Actual same local axis/Euler rotation on representative matched actors,
 # source graph already binds every instance to this one rotation field.
 if q['matrixSampleCount']<30 or len(q['used'])%997==0:
  raw=np.asarray(mat.to_3x3(),dtype='f8');v=float(np.max(np.abs(raw/sc-q['R'][i])));need(v<2e-4,'actual same source Euler rotation at correct physical node');q['maxSampledRotationComponentError']=max(q['maxSampledRotationComponentError'],v);q['matrixSampleCount']+=1

def main():
 global FIELD
 p=argparse.ArgumentParser();p.add_argument('--pins-sha256',required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--execution',choices=(TOKEN,),required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);started=time.monotonic()
 b0=Q/'NATIVE-PERSISTENT-SPRAY-PINS.json';need(H(b0)==a.pins_sha256,'actual exact compact native binding');b=J(b0);file=Path(bpy.data.filepath);need(file==D/'compressed-portable-v1'/(STEM+'.portable.blend') and H(file)==b['compactSHA256'] and bpy.app.version[:3]==(4,3,2),'exact stock actual native candidate')
 need(a.report.parent==D/'proof-native-persistent-spray-v7' and not a.report.exists() and not a.report.is_symlink(),'fresh exact proof output only')
 ep=D/'src/PERSISTENT-ANNUAL-SPRAY-EXPECTATIONS.json';need(H(ep)==ANNUAL,'current exact donor and physical annual growth source expectation');E=J(ep)
 prior=PARENT/'native-true-host-wind-stock-v6-1/EXPECTED-TRUE-HOST-WIND-NATIVE-STOCK.json';need(H(prior)=='5096d5fce6cb99441269d18db431e93bb185570ac4b1b9c5e6fc1ec2da0c7041','exact earlier native source expectations');oldE=J(prior)
 old=mod(PARENT/'native-true-host-wind-stock-v6-1-timing-readback-v2/probe_timing_readback_v2.py','d47928de2b8982f1dffa9feae7bfdb6b03eb9edd5a6177d608b2d0e57638f7e5');FIELD=old.field
 checks=mod(D.parents[1]/'rising-sun-redbud'/'revision-c3-7-cultivar-lamina-pigment'/'native-juvenile-stock-v4-serialization-readback-v2/juvenile_native_checks_scalar_v2.py','9567db14cd5b75b2ede52d7d76e9a556a7f81177db6a0b047a87ac8f83436393')
 oldp=D.parent/'revision-c2-6-juvenile-node-coverage/native-juvenile-stock-v4';season=mod(oldp/'probe_seasonal_stock.py','b5b6927d8a67c6cb2eae0d888c86a47c9fa9af44903991e99e812ad51a753daf');eold=J(oldp/'EXPECTED-STOCK-SEASONAL-READBACK.json');need(H(oldp/'EXPECTED-STOCK-SEASONAL-READBACK.json')=='09946f3cac5da84a960c95a156aadee4c2a2a9429fa9ff00bcc23fdcdd26181c','exact original leaf fold source')
 au=D/'deliver'/(STEM+'.author.json');need(H(au)==b['actualAuthorReceiptSHA256'],'exact new native author');A=J(au);scene=bpy.context.scene
 need(scene.frame_start==1 and scene.frame_end==672 and scene.render.fps==24 and scene.camera.name=='Main lifecycle portrait' and not bpy.data.libraries and not any(i.source=='FILE' for i in bpy.data.images),'actual identical old standalone native habitat clock and portrait')
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];need(len(wood.data.vertices)==oldE['expectedWoodVertices'] and len(wood.data.polygons)==oldE['expectedWoodPolygons'],'actual original wood indexed roster')
 r={'kind':'Actual independent native persistent annual wood and original blade-node/clock readback, no rendering','sourceSHA256':H(file),'actualBindingSHA256':a.pins_sha256,'nativeLoaded':True,'nativeRendered':False,'actualOldWoodStoredDeck':old.deck(wood,oldE['oldAndNewSourceWoodPoseHashes']['new']),'actualOldBarkFields':season.fields(wood.data,oldE['oldExpectedBarkFieldHashes']),'actualOriginalOrgans':{},'actualNewAnnualDonors':{},'actualNativeDateInstanceEvidence':[]}
 need(h32(FIELD(wood.data,wind.ROUTE_ATTR,'FLOAT'))==oldE['newExactWoodRouteFieldSHA256'],'actual original real host wind ownership')
 reference=bpy.data.objects[wind.REFERENCE_NAME];r['actualOldWindSourceDeck']=old.deck(reference,oldE['newExactWindReferencePoseHashes']);old.verify_route_graph(wood,reference,'wood')
 policy=J(D/'src/DISTAL-HOST-SEAT-POLICY.json');angles=old.axes_source(oldE,policy)
 for g,n in oldE['expectedOrgansByGroup'].items():
  o=bpy.data.objects['Attachment cloud • '+g];need(len(o.data.vertices)==n and len(o.data.polygons)==0,'actual original source point roster unchanged')
  q=old.deck(o,oldE['actualExpectedSourceMeasuredStationPoseHashes'][g]);need(all(h32(FIELD(o.data,lab,'FLOAT'))==v for lab,v in oldE['sourceScalarAttributeHashes'][g].items()) and np.allclose(FIELD(o.data,'Station attitude','FLOAT_VECTOR'),angles[g],rtol=0,atol=2e-6),'every original physical owner/scale/growth/fall clock and actual rotation field')
  if g in oldE['sourceAllDetachedGroupReleaseAndGradeHashes']:
   u=oldE['sourceAllDetachedGroupReleaseAndGradeHashes'][g];need(h32(FIELD(o.data,'Actual leader release attachment','FLOAT_VECTOR'))==u['correctedFrozenSourceAnchorFloat32SHA256'] and h32(FIELD(o.data,'Drift and true grade','FLOAT_VECTOR'))==u['correctedLandingGradeFloat32SHA256'],'actual earlier detached source fields preserved')
  if g in oldE['actualWindAffectedOrganRouteHashes']:
   need(h32(FIELD(o.data,wind.ROUTE_ATTR,'FLOAT'))==oldE['actualWindAffectedOrganRouteHashes'][g],'actual original source wind route field');old.verify_route_graph(o,reference,g)
  else:need(wind.ROUTE_ATTR not in o.data.attributes,'no new unrelated route')
  r['actualOriginalOrgans'][g]=q
  if g in ANNUAL_GROUPS:r['actualNewAnnualDonors'][g]=stored_new(g,A,o,E)
 season.native_leaf_key_clocks(eold,A)
 r['actualOriginalAllDonorFoldClockSourcesExact']=True
 # Exact prior measured cap and earlier actual native interkey leaf witness
 # on this revised loaded scene, plus true annual-specific dates.
 for f in (169,267,282,347,470,651):
  scene.frame_set(f);bpy.context.view_layer.update();control,error=old.actual_control(scene,reference,oldE,checks,f)
  if f==169:
   q=next(v for v in oldE['actualIndividuallyCorrectedAgeFillNativeTargets'] if v['frame']==f);r['actualPreservedAgeFillNativeSeat']=old.agefill_native(scene,wood,oldE,q,wind);continue
  if f==282:r['actualPreservedNativeWoodContactAtF282']=old.native_physical_wood(scene,wood,oldE,f,season,checks)
  state={g:expected_frame(g,bpy.data.objects['Attachment cloud • '+g],A['model']['actualPersistentAnnualSprayWood'][g],f,control,oldE,checks) for g in ANNUAL_GROUPS}
  for inst in bpy.context.evaluated_depsgraph_get().object_instances:
   if not inst.is_instance or inst.parent is None:continue
   name=inst.parent.original.name
   if name.startswith('Attachment cloud • '):
    g=name.split(' • ',1)[1]
    if g in state:match_instance(state[g],inst)
  date={}
  for g,q in state.items():
   need(q['actual']==q['expected'] and len(q['used'])==len(q['entries']),'actual all visible wood and live original blade instances exactly matched group '+g+' frame '+str(f))
   date[g]={'actualExactNativeVisibleInstanceRoleCounts':dict(q['actual']),'actualSourceExpectedCounts':dict(q['expected']),'actualMatchedExpectedNativeInstances':len(q['used']),'actualOldToleranceExcludedTinyOrZeroInstances':q['tinyActual'],'actualMaximumWorldNodeTranslationErrorM':q['maxErrorM'],'actualMaxScaleError':q['maxScaleError'],'actualSampledEulerRotationCount':q['matrixSampleCount'],'actualMaximumSampledEulerMatrixComponentError':q['maxSampledRotationComponentError']}
  r['actualNativeDateInstanceEvidence'].append({'frame':f,'actualAllGroups':date,'actualSourceWindInterpolationErrorM':error})
  print('PERSISTENT_ANNUAL_STOCK_DATE',f,sum(x['actualMatchedExpectedNativeInstances'] for x in date.values()),flush=True)
 evidence={row['frame']:row['actualAllGroups'] for row in r['actualNativeDateInstanceEvidence']}
 def total(f,k):return sum(x['actualExactNativeVisibleInstanceRoleCounts'].get(k,0) for x in evidence[f].values())
 need(total(282,'wood')==9201 and total(282,'leafBlades')==0 and total(470,'wood')==36156 and total(470,'leafBlades')==269550 and total(651,'wood')==36156 and total(651,'leafBlades')==2010,'actual native unchanged young/final foliage and physically persistent annual wood at maturity/winter')
 need(H(file)==b['compactSHA256'],'actual native original source unchanged')
 r.update({'sourceUnchanged':True,'actualAllNewAnnualSourceFieldsAndNativeGraphVerified':True,'previousParentNativeStockSHA256':E['actualParentNativeStockReceiptSHA256'],'wallSeconds':round(time.monotonic()-started,3),'processRSSPeakKiB':int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)})
 with a.report.open('x') as q:json.dump(r,q,sort_keys=True,indent=2);q.write('\n')
if __name__=='__main__':main()
