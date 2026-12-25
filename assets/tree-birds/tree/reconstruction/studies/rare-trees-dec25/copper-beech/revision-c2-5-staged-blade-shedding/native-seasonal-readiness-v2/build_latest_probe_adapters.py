#!/usr/bin/env python3
"""Read exact prior guarded stock adapter, append the new actual continuity probes."""
from pathlib import Path
import hashlib,json,ast,re
Q=Path(__file__).resolve().parent;D=Q.parent;bee=D.parent.name=='copper-beech';P=D.parent/('revision-c2-4-seasonal-handoff' if bee else 'revision-c3-4-spring-handoff')/'native-seasonal-readiness-v1'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected={'prepare_local_seasonal.py':'02ed786ece3900a58e61d50d4d483747fc326c79f568f776d998f8a249b187ca','run_seasonal_stock.py':'9a579b90655c4e5d3f40efe2a70e51054ee09361c1fd462c0eb3c0d7617b4d95','probe_seasonal_stock.py':'87a0f3134561430fb77321607560892fdf6d7ab61ac5c1592616e4e424def65b'}
def one(s,a,b):
 if s.count(a)!=1:raise ValueError((a,s.count(a)))
 return s.replace(a,b,1)
def save(n,s):
 ast.parse(s,filename=n)
 with (Q/n).open('x') as h:h.write(s)
def pin(s):
 p,n=re.subn(r"(?m)^(EXPECT(?:ED)?=)\{[^\n]+\}$",lambda m:m[1]+repr({D.name:H(Q/'EXPECTED-STOCK-SEASONAL-READBACK.json')}),s)
 if n!=1:raise ValueError('pinned expectation map')
 return p
for n,h in expected.items():
 if H(P/n)!=h:raise ValueError('original exact stock wrapper altered: '+n)
native_functions=r"""
def stored_blade_faces(o):
 # Compare actual stored native vertex coordinates, alt tissue, tint and
 # exact indexed polygon face loops (not author labels or face count only).
 m=o.data;need(m.shape_keys and len(m.shape_keys.key_blocks)==2,'actual retained donor fold deck')
 n=len(m.vertices);v=np.empty(n*3,dtype='<f4');alt=np.empty_like(v)
 m.shape_keys.key_blocks[0].data.foreach_get('co',v);m.shape_keys.key_blocks[1].data.foreach_get('co',alt)
 c=np.empty(n*4,dtype='<f4');a=m.color_attributes['Body tint'];need(a.domain=='POINT' and a.data_type=='FLOAT_COLOR','actual exact donor point tint');a.data.foreach_get('color',c)
 z=np.concatenate((v.reshape(-1,3),alt.reshape(-1,3),c.reshape(-1,4)),axis=1);need(np.isfinite(z).all(),'actual finite stored donor geometry')
 f=Counter(tuple(z[i].tobytes() for i in p.vertices)+(int(p.material_index),bool(p.use_smooth)) for p in m.polygons)
 ad=m.shape_keys.animation_data;need(ad and ad.action,'actual same existing fold animation')
 anim=[[(float(k.co.x),float(k.co.y),k.interpolation) for k in fc.keyframe_points] for fc in ad.action.fcurves]
 return f,anim
def retained_donors(e,author):
 info={v['group']:v for v in author['organAssets']};result={}
 for c in e['expectedActualRetainedSprayDonors']:
  name='adult spray '+str(c['cohort']);v=info[name];vs=v['retainedBladeVariants'];wanted=c['subsets']
  need(len(vs)==len(wanted)==6 and vs[0]['object']==v['prototype'],'actual original and five nested native donor objects')
  previous=None;keys=None;mats=None;items=[]
  for row,q in zip(vs,wanted):
   ob=bpy.data.objects[row['object']];m=ob.data
   need(row['count']==q['count'] and row['faces']==q['faces'] and len(m.polygons)==q['faces'] and len(m.vertices)==q['points'],'actual stored native donor topology and count')
   f,anim=stored_blade_faces(ob);matset=tuple(x.name for x in m.materials)
   if previous is not None:need(not (f-previous) and keys==anim and mats==matset,'actual exact original retained blade subset and fold/material')
   previous=f;keys=anim;mats=matset
   items.append({'count':q['count'],'points':len(m.vertices),'faces':len(m.polygons),'actualOriginalNestedFaceCoordinatesAltTintExact':True})
  result[name]=items
 return result
def native_cloud_xyz(ob):
 a=np.empty(len(ob.data.vertices)*3,dtype='<f4');ob.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
def mature_expected_wind_position(xyz,f,H):
 # Same existing native wind formulas at mature seasonal dates. There
 # is zero young-tip additive term after f91. Static raw seats are actual
 # saved native float32 inputs, not recreated from point labels.
 p=np.asarray(xyz,dtype=float);x,y,z=p.T;t=float(f)/24.
 lift=np.clip(z/H,0.,1.)**1.52
 a=np.sin(t*1.79+x*.73-z*.38);b=np.sin(t*3.73+y*1.12)
 if H>10.:dx=.157;dy=.047;ex=.058
 else:dx=.071;dy=.022;ex=.029
 return p+np.column_stack((lift*(a*dx+b*dy),lift*(a*ex+b*.014),lift*b*.008))
def retention_native_expectations(fields,f,e):
 q={};tol=.00030
 for name,v in fields.items():
  if not name.startswith('adult spray '):continue
  ob=bpy.data.objects['Attachment cloud • '+name];need(np.allclose(np.asarray(ob.matrix_world),np.eye(4),rtol=0,atol=1e-7),'actual pre-existing local point-cloud transform')
  b=v['Start frame'];ex=v['Exit frame'];sz=v['Specimen scale'];on=ease((f-b)/v['Open span']);dm=ease((ex-f)/v['Senescence span'])
  visible=(f>b-.01)&(f<ex);area=dm*dm;stage=np.select((area>.9,area>.7,area>.5,area>.3,area>.15),(10,8,6,4,2),default=1)
  xyz=mature_expected_wind_position(native_cloud_xyz(ob),f,e['retainedSprayWindHeightM']);grid=defaultdict(list)
  for i in np.flatnonzero(visible & (on*sz>1e-5)):
   cell=tuple(np.floor(xyz[i]/tol).astype(int));grid[cell].append(int(i))
  q[name]={'xyz':xyz,'stage':stage,'scale':on*sz,'grid':grid,'used':set(),'counts':Counter(),'expectedCounts':Counter(int(stage[i]) for i in np.flatnonzero(visible & (on*sz>1e-5))),'maxPositionErrorM':0.}
 return q
def retention_match_actual(inst,name,proof):
 v=proof[name];ob=inst.object;need(ob.type=='MESH','actual real instance mesh required, no labels-only waiver')
 count={612:10,492:8,372:6,252:4,132:2,72:1}.get(len(ob.data.polygons));need(count is not None and len(ob.data.vertices)==15+78*count,'actual evaluated instance real retained donor topology')
 p=np.asarray(inst.matrix_world.translation,dtype=float);sc=np.abs(np.asarray(inst.matrix_world.to_scale(),dtype=float));scale=float(sc.max());need(float(np.ptp(sc))<2e-5,'actual full-size uniform native scale')
 tol=.00030;cell=np.floor(p/tol).astype(int);candidates=[]
 for dx in (-1,0,1):
  for dy in (-1,0,1):
   for dz in (-1,0,1):
    for i in v['grid'].get((int(cell[0])+dx,int(cell[1])+dy,int(cell[2])+dz),()):
     if i in v['used'] or v['stage'][i]!=count or abs(float(v['scale'][i])-scale)>2e-5:continue
     dis=float(np.linalg.norm(v['xyz'][i]-p))
     if dis<tol:candidates.append((dis,i))
 need(candidates,'actual native variant/scale/wind-shifted point not matched to a unique original mature source station')
 dis,i=min(candidates);v['used'].add(i);v['counts'][count]+=1;v['maxPositionErrorM']=max(v['maxPositionErrorM'],dis)
def retention_finish(p):
 result={}
 for k,v in p.items():
  need(v['counts']==v['expectedCounts'] and len(v['used'])==sum(v['expectedCounts'].values()),'actual every live mature source station retains exactly one native donor')
  result[k]={'actualRetainedBladeCounts':dict(v['counts']),'actualMatchedLiveOriginalPoints':len(v['used']),'actualWorldTranslationMaxErrorM':v['maxPositionErrorM'],'actualUniqueCorrectScaleAndDonor':True}
 return result
def native_fruit_nodes(e):
 q=e['expectedActualFruitNodeContinuity'];ob=bpy.data.objects['Attachment cloud • flat pods'];m=ob.data
 p=native_cloud_xyz(ob);groups=point_attr(m,'Fruit source flower cohort','FLOAT');rows=point_attr(m,'Fruit source flower row','FLOAT');owners=point_attr(m,'Support axis ordinal','FLOAT');angs=point_attr(m,'Station attitude','FLOAT_VECTOR')
 need(len(p)==99 and F(p)==q['newFruitDeckSHA256'] and F(groups)==q['nativeCohortOrdinalSHA256'] and F(rows)==q['nativeFascicleRowSHA256'] and F(owners)==q['ownerOrdinalSHA256'],'actual complete new fruit point and node id fields')
 want=np.asarray([tuple(Vector(v).normalized().to_track_quat('Z','Y').to_euler('XYZ')) for v in q['nativeAxesForEuler']],dtype='<f4');need(np.allclose(angs,want,rtol=0,atol=2e-6),'actual hanging fruit orientation')
 start=point_attr(m,'Start frame','FLOAT');op=point_attr(m,'Open span','FLOAT');need(np.allclose(start+op,q['originalFullSizeDates'],rtol=0,atol=1e-4),'actual exact earlier full-size fruit dates')
 flower={}
 for k in range(3):
  o=bpy.data.objects['Attachment cloud • flower cluster '+str(k)];m0=o.data
  flower[k]=(native_cloud_xyz(o),point_attr(m0,'Support axis ordinal','FLOAT'),point_attr(m0,'Exit frame','FLOAT'),point_attr(m0,'Station attitude','FLOAT_VECTOR'))
 seen=set();target=[];attitudes=[]
 for i,(g,r) in enumerate(zip(groups,rows)):
  k,j=int(g),int(r);need(g==k and r==j and k in flower and 0<=j<len(flower[k][0]) and (k,j) not in seen,'actual unique original native blossom row')
  seen.add((k,j));xy,oo,ee,aa=flower[k]
  need(owners[i]==oo[j] and -1.251<=float(start[i]-ee[j])<=.251,'actual flower owner and late blossom/fruit start')
  target.append(xy[j]);attitudes.append(aa[j])
 need(np.array_equal(p,np.asarray(target,dtype='<f4')),'actual saved fruit node coordinates byte-identical to actual native blossom bases')
 i=q['nodeWitnessRow'];need((int(groups[i]),int(rows[i]))==(q['witnessExpectedSourceGroup'],q['witnessExpectedSourceRow']),'exact physical future visual witness row')
 return {'actualUniqueOriginalFlowerNodes':len(seen),'actualAllNativeFruitAndFlowerPointBasesExact':True,'actualNativePointSHA256':F(p),'actualSelectedFlowerPointSHA256':F(target),'actualCurrentHangingFruitSourceEulerExact':True,'actualSameLocalClosingAndMaturity':True,'witnessFruitRow':i,'witnessActualNativeFlowerNodeLocationM':p[i].tolist(),'witnessActualNativeFlowerStationEuler':attitudes[i].tolist(),'noIndividualMappedOvaryClaim':True}
"""
s=pin((P/'prepare_local_seasonal.py').read_text())
s=one(s," need('seasonalHandoffScope' in model,'actual saved new seasonal source scope')"," need('seasonalHandoffScope' in model,'actual saved new seasonal source scope')\n if bee:\n  a0=model['selectiveAutumnSprayVariants'];need(set(a0)=={'adult spray '+str(x['cohort']) for x in e['expectedActualRetainedSprayDonors']},'actual four native selective donor groups')\n  for x in e['expectedActualRetainedSprayDonors']:\n   t=a0['adult spray '+str(x['cohort'])];need([(z['count'],z['faces']) for z in t]==[(z['count'],z['faces']) for z in x['subsets']],'actual native author expected twelve-to-full selected donor face counts')")
save('prepare_local_seasonal.py',s)
s=pin((P/'probe_seasonal_stock.py').read_text())
s=one(s,'from collections import Counter','from collections import Counter,defaultdict')
s=one(s,'from mathutils import Vector','from mathutils import Vector,Euler')
s=one(s,"def season_evaluation(scene,f,e,fields0,fold):",native_functions+"\ndef season_evaluation(scene,f,e,fields0,fold):")
s=one(s," sums={k:0. for k in ('leaf','flower','fruit')};native={**sums};normal={**sums};counts={k:0 for k in sums}"," sums={k:0. for k in ('leaf','flower','fruit')};native={**sums};normal={**sums};counts={k:0 for k in sums}\n retain=retention_native_expectations(fields0,f,e) if 'expectedActualRetainedSprayDonors' in e and f>=470 else {}")
s=one(s,"  k=category(q);native[k]+=scale*scale;counts[k]+=1","  k=category(q);native[k]+=scale*scale;counts[k]+=1\n  if q in retain:retention_match_actual(inst,q,retain)")
s=one(s,"'actualNativeCorollaFoldValues':folds,'matureGeometryPreviouslyVerifiedAndNoRepeatedTopologyAllocation':True","'actualNativeCorollaFoldValues':folds,'actualExactRetainedSprayInstances':retention_finish(retain),'matureGeometryPreviouslyVerifiedAndNoRepeatedTopologyAllocation':True")
s=one(s,"choices=('whole','young-apex','anatomy','late-root')","choices=('whole','young-apex','anatomy','late-root','fruit-node')")
s=one(s,"  seasonattrs,late,seasonproof=current_season_fields(e,aj);r['actualCurrentNativeSeasonalFields']=seasonproof","  seasonattrs,late,seasonproof=current_season_fields(e,aj);r['actualCurrentNativeSeasonalFields']=seasonproof\n  if 'expectedActualRetainedSprayDonors' in e:r['actualRetainedSprayNativeDonors']=retained_donors(e,aj)\n  if 'expectedActualFruitNodeContinuity' in e:r['actualFruitNodeContinuity']=native_fruit_nodes(e)")
s=one(s,"  if a.shot=='late-root':scene.camera=cam","  if a.shot=='fruit-node':\n   need(e['species']=='rising-sun-redbud' and ij['actualFruitNodeContinuity']['actualAllNativeFruitAndFlowerPointBasesExact'],'actual physical fruit witness proof')\n   q=ij['actualFruitNodeContinuity'];base=Vector(q['witnessActualNativeFlowerNodeLocationM']);direction=Euler(q['witnessActualNativeFlowerStationEuler'],'XYZ').to_quaternion()@Vector((0.,0.,1.));radial=Vector((direction.x,direction.y,0.));need(radial.length>.1,'actual outward source floral normal');radial.normalize();side=radial.cross(Vector((0.,0.,1.))).normalized();aim=base+Vector((0.,0.,-.045));eye=aim+radial*.38+side*.16+Vector((0.,0.,.065))\n   d=cam.data.copy();d.name='Temporary proof same fruit node lens';o=bpy.data.objects.new('Temporary exact old blossom and fruit source node',d);scene.collection.objects.link(o);o.location=eye;o.rotation_euler=(aim-eye).to_track_quat('-Z','Y').to_euler();d.lens=45.;d.sensor_fit='VERTICAL';d.sensor_height=24.;d.clip_start=.005;d.dof.use_dof=True;d.dof.aperture_fstop=9.;d.dof.focus_distance=(aim-eye).length;scene.camera=o\n   r['temporaryCameraOnlyNotSaved']={'eyeM':list(eye),'aimM':list(aim),'lensMM':d.lens,'sameActualNativeFruitAndFlowerBaseM':list(base),'distinctMatchedSourceNodeMacro':True}\n  if a.shot=='late-root':scene.camera=cam")
save('probe_seasonal_stock.py',s)
s=pin((P/'run_seasonal_stock.py').read_text())
s=one(s,"choices=('whole','young-apex','anatomy','late-root')","choices=('whole','young-apex','anatomy','late-root','fruit-node')")
s=one(s,"  stem=n+f'.compact.f{a.frame:04}.{a.shot}';budget=150;img=out/(stem+'.png')","  if e['species']=='copper-beech':need(len(v['actualRetainedSprayNativeDonors'])==4 and all(len(q['actualExactRetainedSprayInstances'])==4 for q in v['actualSeasonalNativeInstanceFrames'] if q['frame']>=470),'actual fully independently validated new retained spray native output')\n  else:need(v['actualFruitNodeContinuity']['actualUniqueOriginalFlowerNodes']==99 and v['actualFruitNodeContinuity']['actualAllNativeFruitAndFlowerPointBasesExact'],'actual exact previous flower and current fruit native point fields')\n  stem=n+f'.compact.f{a.frame:04}.{a.shot}';budget=150;img=out/(stem+'.png')")
s=one(s,"  return rc\nif __name__=='__main__':sys.exit(main())","  if rc==0 and not img:\n   if e['species']=='copper-beech':need(len(z['actualRetainedSprayNativeDonors'])==4 and all(len(q['actualExactRetainedSprayInstances'])==4 for q in z['actualSeasonalNativeInstanceFrames'] if q['frame']>=470),'actual native every selected retained donor and mature instance match')\n   else:need(z['actualFruitNodeContinuity']['actualUniqueOriginalFlowerNodes']==99 and z['actualFruitNodeContinuity']['actualAllNativeFruitAndFlowerPointBasesExact'],'actual 99 physical paired fruit/bloom native base equality')\n  return rc\nif __name__=='__main__':sys.exit(main())")
save('run_seasonal_stock.py',s)
print(json.dumps({k:H(Q/k) for k in expected},sort_keys=True))
