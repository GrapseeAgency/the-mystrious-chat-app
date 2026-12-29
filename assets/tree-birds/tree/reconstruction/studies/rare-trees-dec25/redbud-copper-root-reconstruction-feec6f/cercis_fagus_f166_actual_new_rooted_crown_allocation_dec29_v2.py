"""Actual f166 append-only canopy source allocation from two-fan closed
buried-petiole emergence and whole donor body strict proof. Native-ready
helper preserves original donor geometry/shape keys, original matrices and
growth clocks; no native/root guard launched. Static actual date only."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_actual_f166_new_leaf_root_seat_compact_strict_dec29_v4 import P,C
from cercis_fagus_f166_physical_root_soil_native_adapter_dec29_v1 import P as ROOTP
D=Path(__file__).resolve().parent
B={'rising-sun-redbud':{0:[('REDBUD-ACTUAL-F166-NEW-LEAF-BURIED-ROOT-BODY-V1-FAN0-DEC29.json','5f5520f84436e5f58a23c5b0e679ca10bde8dca16526de06056c6ea2f9c4811d')],1:[('REDBUD-ACTUAL-F166-NEW-LEAF-BURIED-ROOT-BODY-V1-FAN1-DEC29.json','0fb27719c49ef929034560ff400d45dac6602650c3bd51ea920f131b35e7483f')]},
'copper-beech':{0:[('COPPER-ACTUAL-F166-NEW-LEAF-BURIED-ROOT-BODY-V1-FAN0-BATCH0-30-DEC29.json','c5674d7740feaf587a1ada0066ab445cf12091f4417ee9db92f783ba9e6d3b48'),('COPPER-ACTUAL-F166-NEW-LEAF-BURIED-ROOT-BODY-V1-FAN0-BATCH30-60-DEC29.json','91c6a0299c33b62df6f300c8bb4a9e74c18bc19716adbb0693427440a3359fdc'),('COPPER-ACTUAL-F166-NEW-LEAF-BURIED-ROOT-BODY-V1-FAN0-BATCH60-91-DEC29.json','070f1e96e38281fc05ee2247976ac2b95606e02b8c8103bd47ccf6548f3762e8')],
1:[('COPPER-ACTUAL-F166-NEW-LEAF-BURIED-ROOT-BODY-V1-FAN1-BATCH0-30-DEC29.json','31ec5bc0bba6b02d69c55eff0f169b5adb21027656622fce901ca90bcaba27be'),('COPPER-ACTUAL-F166-NEW-LEAF-BURIED-ROOT-BODY-V1-FAN1-BATCH30-60-DEC29.json','7d06ae3f7ab38cab98b57f4c0c161334953805c8b8b6de4604e387b54b8aef13'),('COPPER-ACTUAL-F166-NEW-LEAF-BURIED-ROOT-BODY-V1-FAN1-BATCH60-75-DEC29.json','328ce1c41b30ed7bba709ff73ddfce7899472d7c7e572b89b0d0b95042d540ae'),('COPPER-ACTUAL-F166-NEW-LEAF-BURIED-ROOT-BODY-V1-FAN1-BATCH75-91-DEC29.json','bff688f86159684c0a729ac51ee1a50f501e7a173cb27bd7093237d0d874957e')]}}
GRASS={'rising-sun-redbud':'e0734f6880129ebef306482d12cacff5386a0d1ae28dad6518e3a65f78079ce3','copper-beech':'06982532de899a8d4dc52727c5dce1b214aa7b0ee076dab917879c2adee7773a'}
def proofs(species):
 maps=[]
 for fan in (0,1):
  rows={};expected=None;last=0
  for n,h in B[species][fan]:
   p=D/n;need(H(p)==h,'literal new leaf body strict receipt '+n);q=json.loads(p.read_text());need(q['fan']==fan and q['actualBatch'][0]==last,'exact contiguous actual qualified source subset');last=q['actualBatch'][1]
   if expected is None:expected=q['actualSelectedBothSeamActorIDs']
   else:need(expected==q['actualSelectedBothSeamActorIDs'],'same original actual source subset')
   for r in q['actualRows']:
    need(r['index'] not in rows,'unique actual source candidate per fan')
    rows[r['index']]=r
  need(last==len(expected) and sorted(rows)==expected,'actual all both-seam source subset rows checked')
  maps.append(rows)
 need(set(maps[0])==set(maps[1]),'same actual original both fan candidate identities')
 return maps
def load_allocation(species,a):
 m=proofs(species);q=json.loads(Path(a).read_text());need(q['species']==species and q['actualBodyProofPins']=={str(k):[list(x) for x in v] for k,v in B[species].items()},'exact original two fan source allocation')
 need(q['actualOriginalActorCount']+(len(q['actualAppendRows']))==q['actualProposedActorCount'],'literal source new count')
 for r in q['actualAppendRows']:
  i=r['index'];a0,b=m[0][i],m[1][i];need(not a0['held'] and not b['held'] and a0['actualWorldPoseSHA256']==b['actualWorldPoseSHA256']==r['actualWorldPoseSHA256'],'actual current source candidate both fans strict passes')
 return q
def native_append(bpy,Matrix,collection,original_arrays,original_material,allocation,bp):
 """Prospective native stage only after actual stocked f166 parent; source
 caller preserves old scene actors and material, verifies separately."""
 O=original_arrays['donor_open'];C=original_arrays['donor_fold'];col=original_arrays['donor_body_tint'];off=original_arrays['donor_offsets'];flat=original_arrays['donor_faces'];faces=[tuple(map(int,flat[l:h])) for l,h in zip(off[:-1],off[1:])]
 material=original_material
 if allocation['species']=='rising-sun-redbud':
  # Newly emerged candidate leaves only: natural JN2 young apricot/gold
  # artist swatch from existing cultivar original keyed source. No old
  # leaf/whole-crown pigment, fruit, or age action alteration.
  material=original_material.copy();need(material.node_tree is not original_material.node_tree,'distinct new actor-only Redbud pigment')
  n=[x for x in material.node_tree.nodes if x.label=='Original early nursery tissue → old phase, local opening'];need(len(n)==1,'literal original individual leaf age bridge')
  n[0].inputs[2].default_value=bp.lin('d48547')
 cache={};objects=[]
 for r in allocation['actualAppendRows']:
  w=float(r['actualRelativeFold']);name='Actual f166 juvenile node leaf '+str(r['index']);need(name not in bpy.data.objects,'actual append-only new source actor identity')
  if w not in cache:
   me=bpy.data.meshes.new(name+' Exact editable original fold');me.from_pydata(O.tolist(),[],faces);me.update();me.materials.append(material)
   for p in me.polygons:p.use_smooth=True
   tint=me.color_attributes.new('Body tint',type='FLOAT_COLOR',domain='POINT');tint.data.foreach_set('color',col.reshape(-1))
   o=bpy.data.objects.new(name,me);collection.objects.link(o);o.shape_key_add(name='Basis',from_mix=False);key=o.shape_key_add(name='Actual source relative fold',from_mix=False);key.data.foreach_set('co',C.reshape(-1));key.value=w;cache[w]=me
  else:o=bpy.data.objects.new(name,cache[w]);collection.objects.link(o)
  o.matrix_world=Matrix(r['actualSourcePoseMatrix']);o.color=(w,0.,0.,1.)
  o['sourceOriginalGroup']='juvenile node leaf';o['sourceOriginalRowIndex']=r['index'];o['actualNewSourceBuriedRootMeasuredSeam']=True;o['actualExactSourceBodyStrictBothFans']=True
  for k,v in r['actualOriginalGrowthClockFields'].items():o[k]=float(v)
  objects.append(o)
 return objects
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=P)
 for k in ('roster','source','preflight','pose_bundle','root','soil','grass','out'):p.add_argument(k,type=Path)
 a=p.parse_args();sp=a.species;rh,bh,_=P[sp];need(not a.out.exists() and tuple(H(v) for v in (a.roster,a.source,a.preflight,a.pose_bundle,a.root,a.soil,a.grass))==(rh,bh,*C[sp],ROOTP[sp][0],ROOTP[sp][3],GRASS[sp]),'literal exact original and physical root soil source custody')
 need(H(D/'CERCIS-FAGUS-F166-ACTUAL-NEW-ROOTED-CROWN-ALLOCATION-V1-HOLD-DEC29.json')=='abaef4d41fb7013c1d3a2175af5bd025f6fa97c05166eae88b78605dcf69a003','prior source field spelling hold retained');m=proofs(sp);q=json.loads(a.roster.read_text());pf=json.loads(a.preflight.read_text());r={z['actualSourceRow']['newAppendGroupIndex']:i for i,z in enumerate(q['actualAppendCandidates'])}
 with np.load(a.source,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 with np.load(a.pose_bundle,allow_pickle=False) as z:w={k:z[k] for k in z.files}
 need(pf['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in w.items()},'literal original runtime actor geometry')
 with np.load(a.grass,allow_pickle=False) as z:grass=z['blade_xyz']
 root=json.loads(a.root.read_text());soil=json.loads(a.soil.read_text());rootz=[]
 for z in root['actualRows']:
  I=np.asarray(z['actualOriginalRingIDs']);J=np.searchsorted(d['wood_original_ids'],I);X=d['wood_xyz'][J];Y=np.asarray(z['actualCorrectedRootXYZ'],dtype='<f4');sel=z['actualMovedRings'];need(F(X,'<f4')==z['actualOriginalRootXYZSHA256'],'same original source root before changes');rootz.extend([X[sel,:,2].max(),Y[sel,:,2].max()])
 zmax=max(max(rootz),np.asarray(soil['actualClodVertexXYZ'])[:,:,2].max(),grass[:,:,2].max());old={(str(g),int(i)) for g,i in zip(d['actor_group'],d['actor_original_group_index'])};rows=[]
 for i in sorted(m[0]):
  x,y=m[0][i],m[1][i]
  if x['held'] or y['held']:continue
  need(x['actualOriginalSourceRow']==y['actualOriginalSourceRow'] and x['actualWorldPoseSHA256']==y['actualWorldPoseSHA256'] and x['actualOriginalSourcePoseMatrix']==y['actualOriginalSourcePoseMatrix'] and x['actualRelativeFold']==y['actualRelativeFold'],'literal same source actor both independent fan proofs')
  j=r[i];z=q['actualAppendCandidates'][j];W=w['new_source_world_xyz'][j];need(F(W,'<f8')==x['actualWorldPoseSHA256']==z['actualWorldXYZSHA256'] and ('juvenile node leaf',i) not in old,'actual original new source actor identity not duplicated')
  need(W[:,2].min()>zmax+1e-9,'actual new source crown vertically clear of old/new root and rooted grass/soil source geometry')
  rr=x['actualOriginalSourceRow'];a0=rr['actualNewFixedSourceRow'];fold=x['actualRelativeFold'];u=rr['actualSourceOpeningFractionF166'];need(fold==1-u*u*(3-2*u) and a0['birth']<166<a0['drop'],'literal source individual opening and birth/drop clocks')
  clock={'sourceBirth':a0['birth'],'sourceOpeningSpan':rr['actualSourceOpenSpan'],'sourceExitSpan':rr['actualSourceExitSpan'],'sourceDrop':a0['drop'],'sourceEnd':a0['end'],'sourceScale':rr['actualSourceSceneScaleF166'],'sourceHostReach':rr['actualOwnerReachF166'],'sourceHostSeat':a0['seat']}
  rows.append({'index':i,'actualOwner':a0['owner'],'actualOriginalNewFixedSourceRow':a0,'actualWorldPoseSHA256':x['actualWorldPoseSHA256'],'actualSourcePoseMatrix':x['actualOriginalSourcePoseMatrix'],'actualRelativeFold':fold,'actualOriginalGrowthClockFields':clock,'actualOriginalOpeningMaterialTintWeight':fold,'actualOriginalDryMaterialTintWeight':0.,'actualWorldBoundsM':x['actualWorldBoundsM'],'actualBothFanWoodNarrowPairs':[x['actualWoodNarrowPairs'],y['actualWoodNarrowPairs']],'actualBothFanOldPeerNarrowPairs':[x['actualExistingPeerNarrowPairs'],y['actualExistingPeerNarrowPairs']]})
 n=len(rows);need(n==(5 if sp=='rising-sun-redbud' else 91),'actual expected joint static actor subset, no fabricated added actors')
 out={'kind':'Actual exact source rooted f166 append-only juvenile canopy, true closed buried petiole material emergence and full current donor body/peer strict both fans. Original old actors and clocks unchanged; source-only, later age/wind/native still held.','species':sp,'actualBodyProofPins':B[sp],'actualOriginalSourceBundleSHA256':bh,'actualOriginalPoseBundleSHA256':C[sp][1],'actualOriginalActorCount':len(old),'actualProposedActorCount':len(old)+n,'actualAppendRows':rows,'actualOriginalCandidateCount':len(r),'actualHeldOriginalCandidateIDs':sorted(set(r)-{z['index'] for z in rows}),'actualNewActorMinimumZM':min(z['actualWorldBoundsM'][0][2] for z in rows),'actualOldNewChangedRootAndGrassSoilMaximumZM':float(zmax),'actualNewSourceBodyAndOldRootSoilGeometryClear':True,'actualOriginalFruitGeometryAndModeledClocksUnchanged':True,'actualYoungRedbudApricotGoldArtistSourceOnly':sp=='rising-sun-redbud','nativeStarted':False}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),len(old),n,len(old)+n)
if __name__=='__main__':main()
