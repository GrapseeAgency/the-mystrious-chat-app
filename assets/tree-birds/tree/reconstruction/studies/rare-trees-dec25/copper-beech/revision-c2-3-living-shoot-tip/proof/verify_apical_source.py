#!/usr/bin/env python3
"""Independent paired exact source comparison. No bpy, no rendered claims."""
import ast,hashlib,importlib.util,json,math,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parents[1];slug=D.parent.name;bee=slug=='copper-beech'
SPEC={
 'rising-sun-redbud':('revision-c3-2-living-shoot-tip','revision-c3-1-2-seated-growth','SOURCE-CHECKPOINT-C3-1-2.json','221027dcecb1b61b9c55dfdb9f4d3aa94764434727017d7df6a525b37c83f20b','Rising-Sun-Redbud-Cambial-Rootplate-C3-1-2-Seated-Growth','688c58eac89d6958be11d6120c4382e54a48b461f68dcbb6a3942ea41c8a12e2','bb51228ee9d4ec6f7e5e588b37cce7c3bcdded5dfe2cc8a34e6782111d59cdad'),
 'copper-beech':('revision-c2-3-living-shoot-tip','revision-c2-2-1-exact-fast-author','SOURCE-CHECKPOINT-C2-2-1.json','3c20d340fc9a62b29328328fdc7a1df3def5b2b184d285a7e188902d4c529a6d','Copper-Beech-Cambial-Rootplate-C2-2-1-Exact-Fast-Author','2349ca18e032178119f288de26fa26b1ca1ef5beb3cb33e61eabc4eba73b573d','84beb6d01624487f5237752bbe6db1a79995f80aa659fd38dce532f9169b2b10')}
def need(ok,m):
 if not ok:raise RuntimeError(m)
def H(p):
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
ed,old,mf,ph,stem,authorSHA,actualNativeSHA=SPEC[slug];P=D.parent/old;parent=P/mf
need(D.name==ed and H(parent)==ph,'exact preserved parent source manifest')
need(all(H(P/n)==v['sha256'] for n,v in J(parent)['files'].items()),'exact original source closure')
auth=P/'deliver'/(stem+'.author.json');need(H(auth)==authorSHA,'actual earlier native parent author receipt')
original=P/'deliver'/(stem+'.blend');need(H(original)==actualNativeSHA,'earlier actual native master unchanged')
actual=J(auth);need(actual['nativeSceneSHA256']==actualNativeSHA,'exact native author binding')
sys.path.insert(0,str(D/'src'));import cambial_wood as C
from fast_exact_author import AttachmentBatch
from apical_growth import new_leader_tissues,apex_mesh,LEADER_LEAF,ACTIVE_TIP,REST_TIP,LATERAL
def funcs(p):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(p.read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
oldf=funcs(P/'src/cambial_wood.py');newf=funcs(D/'src/cambial_wood.py')
need(set(oldf)==set(newf) and {n for n in oldf if oldf[n]!=newf[n]}=={'org','phenology_spans'},'only old tissue roster additions and new tissue spans may change')
need(all(H(P/'src'/n)==H(D/'src'/n) for n in ('plant_model.py','bark_age_fields.py','fast_exact_author.py','botanical_primitives.py','offline_blender_child.py')),'unchanged source geometry/bark and attachment primitives')
a0,a=C.grow_tree(slug);faces,meta,L=C.wood_geom(a);dates=C.wood_frames(a);need(actual['model']['woodKeyFrames']==list(dates),'exact existing authored parent growth pose dates')
m0=(len(a),len(meta),len(faces),len(L.sockets))
need(m0==(actual['model']['axisCount'],actual['model']['woodVertices'],actual['model']['woodPolygons'],actual['model']['cambialSharedVertexGraftCount']),'original modeled native geometry roster')
spec=importlib.util.spec_from_file_location('old_exact',P/'src/cambial_wood.py');O=importlib.util.module_from_spec(spec);spec.loader.exec_module(O)
g0=O.org(slug,a0,a);cameraBirths=dict(getattr(a,'original_camera_births',{}));g=C.org(slug,a0,a);need(dict(getattr(a,'original_camera_births',{}))==cameraBirths,'original conservative camera guide identity')
need(list(g)[:len(g0)]==list(g0) and all(g[n]==rr for n,rr in g0.items()),'all original organ rows and order unchanged')
need(sum(map(len,g0.values()))==actual['model']['organStationCount'],'exact previous actual station count')
for n,rows in g0.items():
 need(all(C.phenology_spans(n,row)==O.phenology_spans(n,row) for row in rows),'original expansion or senescence changed')
new={k:g[k] for k in g if k not in g0};need(set(new)==({LEADER_LEAF,ACTIVE_TIP,REST_TIP} if bee else {LEADER_LEAF,ACTIVE_TIP,LATERAL}),'species-specific rest organ type')
need(len(g0.get('dormant bud',[]))>=1 and not any('bud' in k and r['owner']=='stem' for k,rr in g0.items() for r in rr),'actual original model has no living stem apex bud')
print(slug,'OLD_ROWS_EXACT',sum(map(len,g0.values())),flush=True)
cache={};states={f:C.roots_at(a,f,cache) for f in dates};del cache
row_report=[];batch_max=0.
for name,rr in new.items():
 q=AttachmentBatch(a,rr)
 for f in dates:
  v=q.coords(states[f]);s=np.asarray([C.organ_point_cached(a,states[f],row,f) for row in rr])
  need(np.array_equal(v,s) and F(v)==F(s),'new actual batched scalar source attachment differ')
  for i,row in enumerate(rr):
   alive=row['birth']<f<row['end']
   if not alive:continue
   need(np.isfinite(v[i]).all(),'active new source tissue nonfinite')
   if name==LEADER_LEAF or name==LATERAL:
    need(C.reach(a['stem'],f)+1e-10>=row['seat'],'fixed new node premature visibility')
   else:
    base=C.absolute_point(a,'stem',1,f);delta=float(np.linalg.norm(base-v[i]));batch_max=max(batch_max,delta)
    need(delta<1e-12 and row['normal']==[0.,0.,0.],'true apex must be seated at actual cap centre')
 for i,row in enumerate(rr):
  r0=row['birth'];seat=row['seat']
  if name==LEADER_LEAF:
   need(r0 in dates and C.reach(a['stem'],r0)>=seat-1e-10 and row['drop']>r0+6 and row['end']>row['drop'] and row['end']<295,'young blade physically fixed, short real lifetime')
  if name==LATERAL:need(seat<1 and row['scale']*.0072<=.003,'Cercis small lateral buds, never terminal winter bud')
  row_report.append({'group':name,'station':i,'fixedSeatFraction':seat,'birth':r0,'end':row['end'],'drop':row['drop'],'scale':row['scale'],'actualClosedCapCentreSeat':name in (ACTIVE_TIP,REST_TIP)})
# Pure native donor geometry data (actual Blender author consumes these arrays).
p,q,polys,colors=apex_mesh(bee)
for arr in (p,q):
 need(np.isfinite(arr).all() and arr[:,2].min()<0< arr[:,2].max(),'apical native geometry must straddle actual cap')
 for face in polys:
  v=arr[np.asarray(face)];area=.5*float(np.linalg.norm(np.cross(v[1:-1]-v[0],v[2:]-v[0]),axis=1).sum())
  need(area>1e-20,'degenerate authored apex face')
axis=np.asarray(new[ACTIVE_TIP][0]['axis']);angles=[math.degrees(math.acos(float(np.clip(np.dot(axis,C.tangents(a['stem']['path'],C.reach(a['stem'],f))),-1.,1.)))) for f in range(1,283)]
need(max(angles)<26,'active apex orientation too far from actual local stem tangent')
def unit(v):return np.asarray(v,float)/max(1e-12,np.linalg.norm(v))
def cam(c):
 f=c['frame'];dist=c['distanceM'];h=c['eyeHeightM'];z=c['targetHeightM']
 if bee:
  xr=-.15*min(1.,f/282.);yaw=math.radians(-8.)*(f/282.)**.5;eye=np.array((xr+dist*math.sin(yaw),-dist*math.cos(yaw),h));aim=np.array((xr,.055 if f<42 else 0.,z))
 else:
  yaw=math.radians(c['viewYawDegrees']);rr=np.array((math.cos(yaw),math.sin(yaw),0.));rad=np.array((math.sin(yaw),-math.cos(yaw),0.));eye=rr*c['screenCenterOffsetM']+rad*dist+np.array((0.,0.,h));aim=rr*c['screenCenterOffsetM']+np.array((0.,0.,z))
 fw=unit(aim-eye);rt=unit(np.cross(fw,(0.,0.,1.)));up=np.cross(rt,fw);return eye,fw,rt,up
def projection(pts,c):
 eye,fw,rt,up=cam(c);v=pts-eye;depth=v@fw;need(depth.min()>0,'new tissue behind existing source camera')
 x=.5+(v@rt)*51./(13.5*depth);y=.5+(v@up)*51./(24.*depth)
 return [float(x.min()),float(x.max()),float(y.min()),float(y.max())]
# Conservative, orientation-independent physical envelope at exact native
# earlier author camera keys. Actual donor leaf L and petiole dimensions
# are inherited; bounds intentionally overestimate tip/leaf geometry.
corners=np.asarray([(x,y,z) for x in (-1,1) for y in (-1,1) for z in (-1,1)],float)
optics=[];outside=[]
for cc in actual['cameraWitness']:
 f=cc['frame'];pts=[]
 for name,rr in new.items():
  for row in rr:
   if row['birth']>=f or row['end']<=f or row['drop']<=f:continue
   onset,decay=C.phenology_spans(name,row);fac=float(C.smooth((f-row['birth'])/onset)*C.smooth((row['end']-f)/decay));pos=C.organ_point_cached(a,states[f],row,f)
   radius=(.14 if bee else .19)*row['scale'] if name==LEADER_LEAF else .034 if name==REST_TIP else .006 if name==LATERAL else .024
   pts.extend(pos+corners*radius*fac)
 if not pts:continue
 b=projection(np.array(pts),cc);optics.append({'frame':f,'oldActualAuthorCameraNDCConservativeNewTissues':b})
 if min(b[0],b[2])<0 or max(b[1],b[3])>1:outside.append(f)
need(not outside,'new conservative source tissue envelope may clip earlier authored camera '+str(outside))
imgs=[]
for index in ((8,25) if bee else (8,65)):
 r=D.parent/'revision-b2/film-21s-b2/frames'/f'native-{index:04}.json';j=J(r);need(H(r.with_suffix('.png'))==j['sanitizedPNG_SHA256'] and j['actualNativeRender'],'prior actual imagery exact')
 imgs.append({'sourceEdition':'revision-b2','sourceFrame':j['sourceFrame'],'sourceNativeSHA256':j['sourceSHA256'],'pngSHA256':j['sanitizedPNG_SHA256'],'nativeReceiptSHA256':H(r),'observation':'Actual earlier flat-cut sparsely foliated growing leader; latest parent native tapered/age-aware source, no current apical candidate pixels.'})
result={'schema':'Actual paired immutable source apical growth refinement','species':slug,'parentSourceManifestSHA256':ph,'parentActualNativeSHA256':actualNativeSHA,'parentActualAuthorReceiptSHA256':authorSHA,'priorActualOpticalEvidence':imgs,'sourceOnly':True,'nativeExecuted':False,'oldOrganRowsByteValuesAndOrderExact':sum(map(len,g0.values())),'oldSourceOrganSpansExact':True,'sameCompleteOriginalWoodFunctionsAndTopology':True,'sameWoodCounts':dict(zip(('axes','vertices','faces','sharedGrafts'),m0)),'sameWoodKeyDates':list(dates),'originalCameraGuideBirthsExact':True,'newNativeSourceStationCount':{k:len(v) for k,v in new.items()},'newActualModeledStationRows':row_report,'newExactScalarAndBatchFloat32SeatDecks':True,'maxActiveApexCentrelineDistanceM':batch_max,'maxActiveApexTangentDeviationDegrees':max(angles),'apexDonorVertices':len(p),'apexDonorFaces':len(polys),'apexYoungMinMaxM':[p.min(axis=0).tolist(),p.max(axis=0).tolist()],'apexEstablishedMinMaxM':[q.min(axis=0).tolist(),q.max(axis=0).tolist()],'apexYoungCoordinateSHA256':F(p),'apexEstablishedCoordinateSHA256':F(q),'allSourceApicalFaceAreasPositive':True,'cercisNoTrueRestTerminalBud':not bee,'fagusTrueRestTerminalBudOnly':bee,'allOriginalAdultAndSeasonalRowsExact':True,'newEarlyLeafStationsAllExpiredBefore295':True,'actualEarlierCameraConservativeSourceFitWitnesses':optics,'noCameraChangesOrNativePixelsClaim':True,'limits':'The parent native saved/reopened topology and old actual pictures are evidence. New modeled anatomy/point positions and conservative parent camera projection are source-only. Physical growth apex is not a claim of histological or specimen/scan realism. It does not certify actual rendered optical occlusion, movement or final film.'}
dst=D/'proof/APICAL-GROWTH-SOURCE-CHECK.json'
with dst.open('x') as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
print(slug,'PASS',H(dst),result['newNativeSourceStationCount'],'projection',[(x['frame'],[round(v,3) for v in x['oldActualAuthorCameraNDCConservativeNewTissues']]) for x in optics],flush=True)
