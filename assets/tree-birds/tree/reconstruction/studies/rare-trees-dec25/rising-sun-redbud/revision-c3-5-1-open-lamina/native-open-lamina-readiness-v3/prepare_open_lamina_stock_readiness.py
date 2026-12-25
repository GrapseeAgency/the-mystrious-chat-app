#!/usr/bin/env python3
"""Extend exact earlier guarded native current standby proof by leaf relative key+mesh readback."""
from pathlib import Path
import hashlib,json,ast,re,sys
Q=Path(__file__).resolve().parent;D=Q.parent;bee=D.parent.name=='copper-beech'
P=D.parent/('revision-c2-5-staged-blade-shedding' if bee else 'revision-c3-5-fruit-node-continuity')/'native-seasonal-readiness-v2'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
J=lambda p:json.loads(p.read_text())
def need(b,m):
 if not b:raise ValueError(m)
def one(s,a,b):
 need(s.count(a)==1,repr((a,s.count(a))));return s.replace(a,b,1)
def write(p,j):
 with p.open('x') as h:json.dump(j,h,indent=2,sort_keys=True);h.write('\n')
def save(n,s):
 ast.parse(s,filename=n)
 with (Q/n).open('x') as h:h.write(s)
prior={'EXPECTED-STOCK-SEASONAL-READBACK.json':('68c5365cbca022ef9f16c46e1aa959b4818c6c4556f4250844d70b109412a588' if bee else 'b7e52bf74e79fc78be530f6c217c93b5f75144bf3b94f2b37ad5594ddfe1a2cd'),'prepare_local_seasonal.py':('98633fd2b5177efc2c864fa02a805b5cdfbf278c82d4be55743f7220cb5c4ea6' if bee else '4a75495c6b35dee993e1935d74dd0eefd9a3d0ea45ccf5882eb2a323132b5ada'),'probe_seasonal_stock.py':('49db2c0ec7cf6227143c5367687e3628a51f156482a6e0fe05bf36b684a4cbad' if bee else '6b5fa3984ffb37bb5dea76f402add2a433c4bab95049d6d5c38e759ad48b5f96'),'run_seasonal_stock.py':('0c939e94bbe8618a1d9a07d57c073df9bc0a3dd0252ae95a603c83ced8e826b8' if bee else '5a718dc2f9db8fda18072fd1b28d6285772b0451612f2f012711378091063acc')}
need(all(H(P/k)==v for k,v in prior.items()),'exact current earlier independent stock proof source')
e=J(P/'EXPECTED-STOCK-SEASONAL-READBACK.json')
m=D/('SOURCE-CHECKPOINT-C2-5-1.json' if bee else 'SOURCE-CHECKPOINT-C3-5-1.json');v=J(m);need(H(P.parent/e['sourceManifestName'])==v['parentSourceManifestSHA256'],'exact new source lineage')
need(all(H(D/n)==x['sha256'] for n,x in v['files'].items()),'exact new source closure members')
e.update(edition=D.name,sourceManifestName=m.name,sourceManifestSHA256=H(m),executionClosureSHA256=v['executionClosureSHA256'],guardSHA256=v['nativeGuardSHA256'],previousExactCurrentStockReadinessSHA256=prior['EXPECTED-STOCK-SEASONAL-READBACK.json'],openLaminaSourceProofSHA256=v['sourceProofSHA256'],nativeFileStem=('Copper-Beech-Cambial-Rootplate-C2-5-1-Open-Lamina' if bee else 'Rising-Sun-Redbud-Cambial-Rootplate-C3-5-1-Open-Lamina'))
sys.path.insert(0,str(D/'src'));from leaf_fold_clock import leaf_fold_keys
schedules={}
for n in list(e['expectedSavedOlderOrganDecks'])+list(e['expectedSavedNewLeaderDecks']):
 if n.startswith(('adult spray ','adult leaf ','falling leaf ')):
  i=int(n[-1]);kind='spray' if n.startswith('adult spray ') else 'single'
 elif n in ('nursery leaf','juvenile leaf','age-fill leaf','young heart','young detached leaf','leader juvenile leaf','young spray'):
  i=1;kind='nursery spray' if n=='young spray' else 'nursery'
 else:continue
 schedules[n]={'kind':kind,'keys':leaf_fold_keys(bee,i,kind),'sourceChordBasisAndAlternateRatio':.51,'expectedAfterSpringValue':0.}
e['expectedActualNativeLeafRelativeFoldByGroup']=schedules;e['actualLeafFoldNativeWitnessFrames']={'51':{'nursery':0.},'282':{'nursery':1.},'470':{'adult':0.},'651':{'adult':.65}}
e['schema']='Additive open-lamina stock verification, prior point/wood/fruit/shed expectations exact plus actual leaf shape state.'
E=Q/'EXPECTED-STOCK-SEASONAL-READBACK.json';write(E,e);need(E.stat().st_size<1024*1024,'same prior exact source expectation cap')
def pin(s):
 p,n=re.subn(r"(?m)^(EXPECT(?:ED)?=)\{[^\n]+\}$",lambda m:m[1]+repr({D.name:H(E)}),s)
 need(n==1,'exact expectation map updated');return p
s=pin((P/'prepare_local_seasonal.py').read_text());save('prepare_local_seasonal.py',s)
newprobe=r"""
def native_leaf_key_clocks(e,author):
 # Author names identify the stored actual editable mesh, never stand in
 # for validation of the genuine F-Curve or actual native mesh coordinates.
 info={x['group']:x for x in author['organAssets']};donors={}
 for n,q in e['expectedActualNativeLeafRelativeFoldByGroup'].items():
  a=info[n];objects=[a['prototype']]+[x['object'] for x in a.get('retainedBladeVariants',[])]
  for name in set(objects):
   if name in donors:need(donors[name]['kind']==q['kind'] and donors[name]['keys']==q['keys'],'same shared existing donor schedule')
   else:donors[name]=q
 result={}
 for name,q in donors.items():
  o=bpy.data.objects[name];m=o.data;k=m.shape_keys
  need(k and k.use_relative and len(k.key_blocks)==2 and k.key_blocks[0].name=='Basis' and k.key_blocks[1].name=='Living lamina release / attached base' and k.key_blocks[1].relative_key==k.key_blocks[0],'actual relative open basis and folded alternate native key')
  key=k.key_blocks[1];ad=k.animation_data;need(ad and ad.action,'actual native leaf fold animation')
  fc=[f for f in ad.action.fcurves if f.data_path==key.path_from_id('value')];need(len(fc)==1,'actual unique leaf relative FCurve')
  vals=[(float(x.co.x),float(x.co.y)) for x in fc[0].keyframe_points]
  need(len(vals)==len(q['keys']) and all(a==float(c) and abs(b-d)<1e-6 for (a,b),(c,d) in zip(vals,q['keys'])),'actual exact current leaf fold clock keys')
  need(all(x.interpolation=='BEZIER' and x.handle_left_type=='AUTO_CLAMPED' and x.handle_right_type=='AUTO_CLAMPED' for x in fc[0].keyframe_points),'actual documented smoothly clamped leaf fold handles')
  a=np.empty(len(m.vertices)*3,dtype='<f4');b=np.empty_like(a);k.key_blocks[0].data.foreach_get('co',a);key.data.foreach_get('co',b);a=a.reshape(-1,3);b=b.reshape(-1,3)
  # Actual source lamina grids: alternate beech spray has 15 preceding
  # twig vertices, then first 9*7 blade; single is first 16*11 grid.
  ix0,ix1=((15+4*7),(15+4*7+6)) if 'spray' in q['kind'] else (8*11,8*11+10)
  basis=float(np.linalg.norm(a[ix1]-a[ix0]));fold=float(np.linalg.norm(b[ix1]-b[ix0]))
  need(basis>.001 and abs(fold/basis-.51)<3e-5,'actual native alternate is contracted and stored basis really open')
  result[name]={'kind':q['kind'],'exactActualKeyPoints':vals,'actualClampedHandles':True,'actualNativeOpenBasisMiddleChordM':basis,'actualNativeFoldedAlternateMiddleChordM':fold,'actualOriginalFoldWidthRatio':fold/basis,'actualBasisSHA256':F(a),'actualAltSHA256':F(b),'chordIndices':[ix0,ix1]}
 return result
def native_leaf_fold_frame(scene,f,e,clocks):
 wanted=e['actualLeafFoldNativeWitnessFrames'].get(str(f))
 if wanted is None:return None
 dg=bpy.context.evaluated_depsgraph_get();need(scene.frame_current==f,'same already independently inspected source date')
 result=[]
 for name,q in clocks.items():
  label='nursery' if q['kind'].startswith('nursery') else 'adult'
  if label not in wanted:continue
  value=wanted[label];o=bpy.data.objects[name];m=o.data;key=m.shape_keys.key_blocks[1];fc=next(x for x in m.shape_keys.animation_data.action.fcurves if x.data_path==key.path_from_id('value'))
  need(abs(float(fc.evaluate(f))-value)<1e-6 and abs(float(key.value)-value)<1e-6,'actual native relative leaf value at current life stage')
  a=np.empty(len(m.vertices)*3,dtype='<f4');b=np.empty_like(a);m.shape_keys.key_blocks[0].data.foreach_get('co',a);key.data.foreach_get('co',b)
  a=a.reshape(-1,3);b=b.reshape(-1,3);ev=o.evaluated_get(dg)
  # Only the small actual donor (not the instanced canopy) is evaluated
  # and copied. This is not a second dense tree topology allocation.
  me=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
  try:
   need(me and len(me.vertices)==len(m.vertices) and len(me.polygons)==len(m.polygons),'actual same evaluated small donor mesh topology')
   z=np.empty(len(me.vertices)*3,dtype='<f4');me.vertices.foreach_get('co',z);z=z.reshape(-1,3);pred=a+np.float32(value)*(b-a)
   err=float(np.max(np.abs(z-pred)));need(np.isfinite(z).all() and err<4e-7,'actual native evaluated leaf geometry reflects source basis/alternate')
   i,j=q['chordIndices'];w=float(np.linalg.norm(z[j]-z[i]));want=q['actualNativeOpenBasisMiddleChordM']*(1.-.49*value);need(abs(w-want)<3e-6,'actual evaluated physical leaf middle chord matches genuine intended shape')
   result.append({'nativeDonor':name,'actualRelativeValue':float(key.value),'actualMiddleChordM':w,'actualEvaluatedGeometryMaxErrorM':err,'actualEvaluatedDonorMeshChecked':True})
  finally:ev.to_mesh_clear()
 need(result,'actual requested source life-stage donor subset exists')
 return {'frame':f,'actualNativeEvaluatedSmallDonors':result,'actualCorrectOpenOrPreservedCurl':True}
"""
s=pin((P/'probe_seasonal_stock.py').read_text())
s=one(s,"def main():",newprobe+"\ndef main():")
s=one(s,"  seasonattrs,late,seasonproof=current_season_fields(e,aj);r['actualCurrentNativeSeasonalFields']=seasonproof","  seasonattrs,late,seasonproof=current_season_fields(e,aj);r['actualCurrentNativeSeasonalFields']=seasonproof\n  leaf_clocks=native_leaf_key_clocks(e,aj);r['actualNativeLeafFoldKeyClocks']=leaf_clocks;r['actualNativeLeafFoldFrameWitnesses']=[]")
s=one(s,"  r['actualEvaluatedNativeFrames']=[verify_evaluated(scene,wood,f,birth,end,hashes,mats,e,attrs) for f in frames]","  r['actualEvaluatedNativeFrames']=[]\n  for f in frames:\n   r['actualEvaluatedNativeFrames'].append(verify_evaluated(scene,wood,f,birth,end,hashes,mats,e,attrs));leaf_witness=native_leaf_fold_frame(scene,f,e,leaf_clocks)\n   if leaf_witness is not None:r['actualNativeLeafFoldFrameWitnesses'].append(leaf_witness)")
s=one(s,"  r['actualSeasonalNativeInstanceFrames']=[season_evaluation(scene,f,e,seasonattrs,seasonproof['actualFlowerFoldNativeDonors']) for f in seasonframes]","  r['actualSeasonalNativeInstanceFrames']=[]\n  for f in seasonframes:\n   r['actualSeasonalNativeInstanceFrames'].append(season_evaluation(scene,f,e,seasonattrs,seasonproof['actualFlowerFoldNativeDonors']));leaf_witness=native_leaf_fold_frame(scene,f,e,leaf_clocks)\n   if leaf_witness is not None:r['actualNativeLeafFoldFrameWitnesses'].append(leaf_witness)\n  need({q['frame'] for q in r['actualNativeLeafFoldFrameWitnesses']}=={51,282,470,651},'actual all corrected/preserved lifecycle lamina geometry witnesses')")
s=one(s,"  matches=[x for x in ij['actualEvaluatedNativeFrames']","  need({q['frame'] for q in ij['actualNativeLeafFoldFrameWitnesses']}=={51,282,470,651} and all(q['actualCorrectOpenOrPreservedCurl'] for q in ij['actualNativeLeafFoldFrameWitnesses']),'actual native independent open/held donor proof')\n  matches=[x for x in ij['actualEvaluatedNativeFrames']")
save('probe_seasonal_stock.py',s)
s=pin((P/'run_seasonal_stock.py').read_text())
s=one(s,"  stem=n+f'.compact.f{a.frame:04}.{a.shot}';budget=150;img=out/(stem+'.png')","  need({q['frame'] for q in v['actualNativeLeafFoldFrameWitnesses']}=={51,282,470,651} and all(q['actualCorrectOpenOrPreservedCurl'] for q in v['actualNativeLeafFoldFrameWitnesses']),'actual prior independent leaf fold geometry across source phases')\n  stem=n+f'.compact.f{a.frame:04}.{a.shot}';budget=150;img=out/(stem+'.png')")
s=one(s,"  if rc==0 and not img:\n","  if rc==0 and not img:\n   need({q['frame'] for q in z['actualNativeLeafFoldFrameWitnesses']}=={51,282,470,651} and all(q['actualCorrectOpenOrPreservedCurl'] for q in z['actualNativeLeafFoldFrameWitnesses']),'actual independently evaluated all leaf fold stage donor meshes')\n")
save('run_seasonal_stock.py',s)
print(json.dumps({'candidate':D.name,'expected':H(E),'wrapper':H(Q/'run_seasonal_stock.py'),'probe':H(Q/'probe_seasonal_stock.py'),'helper':H(Q/'prepare_local_seasonal.py'),'nativeStarted':False},sort_keys=True))
