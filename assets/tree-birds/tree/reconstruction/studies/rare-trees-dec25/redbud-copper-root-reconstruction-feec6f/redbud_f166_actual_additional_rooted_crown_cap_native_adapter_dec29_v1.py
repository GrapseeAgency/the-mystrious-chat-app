"""Prospective root-only additive current f166 native adapter for exact 26
new source actors; execute only in new root-coordinated copy of independently
stocked combined f166 parent. Existing original711/previous5/soil/root/grass,
scene and materials untouched. Editable source-local fold and cap geometry,
actual individual source age, blade-only cultivar/two-sided material.
No native launch by module."""
import json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_actual_lamina_two_sided_source_material_dec29_v1 import assign_lamina_material,build_lamina_material,facet_slots
from cercis_fagus_actual_new_leaf_local_pigment_lifecycle_dec29_v2 import jn2_juvenile_copy
P=('eb559887cf083f82b5b9131b0ef7202791711df398cfc73e6e2138fb5913fe32','3f50c6b504086bb90ba89a5d5cd032e121dc250c589834af9a37a028fcd5c1a2','b3dc045f88a8b13e018ddfa2d7a9e6fb44f546726b700569d89777c8db97ccb8','259d3aabf272efe36ef15faa1c399257f07cbc8953d26694e3b0f6d7ecaec655','6aca4610641a1e9c34a8da2e63bbd5964e5ea4c2e12e9c74bcb537bc40a1a3c6')
def load(source,roster,world,candidate,allocation):
 need(tuple(H(Path(x)) for x in (source,roster,world,candidate,allocation))==P,'literal complete current source and local physical allocation')
 with np.load(source,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 with np.load(world,allow_pickle=False) as z:w=z['new_source_world_xyz']
 R=json.loads(Path(roster).read_text());lookup={x['actualSourceRow']['newAppendGroupIndex']:j for j,x in enumerate(R['actualAppendCandidates'])};q=json.loads(Path(allocation).read_text());C={x['index']:x for x in json.loads(Path(candidate).read_text())['actualRows'] if not x['held']}
 rows={}
 for r in q['actualNewRows']:
  i=r['index'];Y=w[lookup[i]].copy();Y[662:667]=C[i]['actualNewRootFirstFiveWorldXYZ'];need(F(Y,'<f8')==r['actualCorrectedWorldPoseSHA256'],'exact actual current body source')
  rows[i]=(r,Y)
 need(len(rows)==26 and q['actualCombinedSourceActorCount']==742,'literal current prior original+five+26')
 return d,rows
def original_faces(d):
 return [tuple(map(int,d['donor_faces'][l:h])) for l,h in zip(d['donor_offsets'][:-1],d['donor_offsets'][1:])]
def keys(d,r):
 A=d['donor_open'].copy();B=d['donor_fold'].copy();A[662:667]=r['actualNewLocalOpenRootFiveXYZ'];B[662:667]=r['actualNewLocalFoldRootFiveXYZ'];need(F(A,'<f4')==r['actualOpenDonorFloat32SHA256'] and F(B,'<f4')==r['actualFoldDonorFloat32SHA256'],'exact source editable key geometry')
 return A,B
def native_append(bpy,Matrix,collection,d,rows,oldleaf,bp):
 need(len(rows)==26 and all('Actual f166 juvenile node leaf '+str(i) not in bpy.data.objects for i in rows),'distinct additive original actor identity')
 # Clone only the newly added living blade. Old petiole/vein material
 # remains old source; original old five and all prior material slots untouched.
 leaf=jn2_juvenile_copy(oldleaf,bp,True);leaf.name='Actual additional f166 JN2 independent live blade material'
 blade=build_lamina_material(leaf,bp);blade.name='Actual additional f166 JN2 true two-sided lamina'
 faces=original_faces(d)
 for i,(r,Y) in rows.items():
  name='Actual f166 juvenile node leaf '+str(i);A,B=keys(d,r);me=bpy.data.meshes.new(name+' physical cap and exact fold');me.from_pydata(A.tolist(),[],faces);me.update();me.materials.append(oldleaf)
  for p in me.polygons:p.use_smooth=True
  o=bpy.data.objects.new(name,me);collection.objects.link(o);o.shape_key_add(name='Basis',from_mix=False);k=o.shape_key_add(name='Actual source relative fold',from_mix=False);k.data.foreach_set('co',B.reshape(-1));k.value=r['actualRelativeFold']
  tint=me.color_attributes.new('Body tint',type='FLOAT_COLOR',domain='POINT');tint.data.foreach_set('color',d['donor_body_tint'].reshape(-1));assign_lamina_material(me,oldleaf,blade,d['donor_material_tissue'])
  o.matrix_world=Matrix(r['actualOriginalSourcePoseMatrix']);v=r['actualOriginalAgePigmentWeightsAt166'];o.color=(v['opening'],v['dry'],v['matureLime'],1.)
  o['sourceOriginalGroup']='juvenile node leaf';o['sourceOriginalRowIndex']=i;o['actualNewSourceBuriedRootMeasuredSeam']=True;o['actualExactSourceBodyStrictBothFans']=True;o['actualNewFiveCapSourceAllocationSHA256']=P[-1]
  for t,v in r['actualOriginalGrowthClockFields'].items():o[t]=float(v)
 bpy.context.view_layer.update();return stock(bpy,d,rows,oldleaf)
def stock(bpy,d,rows,oldleaf):
 faces=original_faces(d);slots=facet_slots(d['donor_material_tissue']);dep=bpy.context.evaluated_depsgraph_get();results=[]
 for i,(r,Y) in rows.items():
  o=bpy.data.objects['Actual f166 juvenile node leaf '+str(i)];me=o.data;A,B=keys(d,r);v=r['actualOriginalAgePigmentWeightsAt166'];need(o['sourceOriginalGroup']=='juvenile node leaf' and o['sourceOriginalRowIndex']==i and o['actualNewFiveCapSourceAllocationSHA256']==P[-1] and all(o[k]==float(z) for k,z in r['actualOriginalGrowthClockFields'].items()),'exact original source actor identity and original clock readback')
  K=me.shape_keys.key_blocks;need(len(K)==2 and abs(K[1].value-r['actualRelativeFold'])<1e-6 and np.allclose(o.color,(v['opening'],v['dry'],v['matureLime'],1),atol=1e-7,rtol=0),'exact actor source fold and individual age')
  for k,V in zip(K,(A,B)):
   x=np.empty(V.size,dtype='<f4');k.data.foreach_get('co',x);need(np.array_equal(x,V.reshape(-1)),'editable actual source key geometry')
  need([tuple(p.vertices) for p in me.polygons]==faces and len(me.materials)==2 and me.materials[0]==oldleaf,'exact actual original body source topology and separate new blade material')
  mi=np.empty(len(faces),dtype='<i4');me.polygons.foreach_get('material_index',mi);need(np.array_equal(mi,slots),'true actual lamina-only material role');cv=np.empty(d['donor_body_tint'].size,dtype='<f4');me.color_attributes['Body tint'].data.foreach_get('color',cv);need(np.array_equal(cv,d['donor_body_tint'].reshape(-1)),'exact original tissue color input')
  ev=o.evaluated_get(dep);em=ev.to_mesh()
  try:
   x=np.empty(len(em.vertices)*3,dtype='<f4');em.vertices.foreach_get('co',x);m=np.asarray(o.matrix_world,float);V=x.reshape(-1,3).astype(float)@m[:3,:3].T+m[:3,3]
  finally:ev.to_mesh_clear()
  err=float(np.max(np.linalg.norm(V-Y,axis=1)));need(err<4e-6,'same actual prior source world fidelity threshold');results.append({'actualOriginalActorIndex':i,'actualWorldErrorM':err,'actualSourceWorldPoseSHA256':r['actualCorrectedWorldPoseSHA256']})
 return {'actualAdditionalPhysicallyRootedActorCount':len(results),'actualWorldMaxErrorM':max(x['actualWorldErrorM'] for x in results),'actualNewSourceAllocationSHA256':P[-1],'actualRows':results,'nativeLaunchByAdapter':False}
