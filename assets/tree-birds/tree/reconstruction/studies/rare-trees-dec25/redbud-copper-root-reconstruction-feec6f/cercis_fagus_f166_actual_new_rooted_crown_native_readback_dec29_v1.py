"""Prospective independent native readback for exactly source-qualified
new f166 rooted juvenile actors. Existing actor/crown/soil scene custody
must be separately verified by root. This helper has no native launch."""
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import F,need
def xyz(data):
 a=np.empty(len(data)*3,dtype='<f4');data.foreach_get('co',a);return a.reshape(-1,3)
def verify(bpy,original,world,roster,allocation,bp):
 O=original['donor_open'];C=original['donor_fold'];off=original['donor_offsets'];flat=original['donor_faces'];tint=original['donor_body_tint'];faces=[tuple(map(int,flat[l:h])) for l,h in zip(off[:-1],off[1:])]
 lookup={r['actualSourceRow']['newAppendGroupIndex']:i for i,r in enumerate(roster['actualAppendCandidates'])};rows=[];bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get()
 for r in allocation['actualAppendRows']:
  i=r['index'];o=bpy.data.objects['Actual f166 juvenile node leaf '+str(i)];need(o['sourceOriginalGroup']=='juvenile node leaf' and o['sourceOriginalRowIndex']==i and o['actualNewSourceBuriedRootMeasuredSeam'] and o['actualExactSourceBodyStrictBothFans'],'literal actual native new actor identity')
  for k,v in r['actualOriginalGrowthClockFields'].items():need(o[k]==float(v),'actual original new actor growth clock')
  w=float(r['actualRelativeFold']);need(np.allclose(np.asarray(o.color),[w,0.,0.,1.],atol=1e-7,rtol=0),'literal original local age material tint')
  m=o.data;need([tuple(p.vertices) for p in m.polygons]==faces,'actual original donor material topology')
  keys=m.shape_keys.key_blocks;need(len(keys)==2 and np.array_equal(xyz(keys[0].data),O) and np.array_equal(xyz(keys[1].data),C) and abs(keys[1].value-w)<1e-6,'actual original editable leaf fold source geometry')
  color=np.empty(tint.size,dtype='<f4');m.color_attributes['Body tint'].data.foreach_get('color',color);need(np.array_equal(color,tint.reshape(-1)),'actual original donor body tint source unchanged')
  if allocation['species']=='rising-sun-redbud':
   n=[n for n in m.materials[0].node_tree.nodes if n.label=='Original early nursery tissue → old phase, local opening'];need(len(n)==1 and np.allclose(np.asarray(n[0].inputs[2].default_value),np.asarray(bp.lin('d48547')),atol=1e-7,rtol=0),'actual source young-only apricot cultivar material')
  # Exact frozen source world hash in original numeric runtime. Native
  # geometry is float32; use original accepted source stock tolerance.
  want=world['new_source_world_xyz'][lookup[i]];need(F(want,'<f8')==r['actualWorldPoseSHA256'],'exact prior full source world pose hash')
  expected=(1-w)*O.astype(float)+w*C.astype(float);ev=o.evaluated_get(dep);me=ev.to_mesh()
  try:local=xyz(me.vertices).astype(float)
  finally:ev.to_mesh_clear()
  need(local.shape==expected.shape and np.max(np.linalg.norm(local-expected,axis=1))<1e-6,'actual native editable local donor morph tolerance')
  M=np.asarray(o.matrix_world,dtype=float);Y=local@M[:3,:3].T+M[:3,3];err=float(np.max(np.linalg.norm(Y-want,axis=1)));need(err<4e-6,'actual native new actor source world geometry readback')
  rows.append({'index':i,'actualNativeEditableDonorMesh':m.name,'actualWorldVertexErrorM':err,'actualOriginalWorldPoseSHA256':r['actualWorldPoseSHA256']})
 return {'actualNewActorCount':len(rows),'actualOriginalSourceWorldGeometryMaxErrorM':max(x['actualWorldVertexErrorM'] for x in rows),'actualRows':rows,'actualYoungApricotMaterialOnlyOnNewRedbudActors':allocation['species']=='rising-sun-redbud'}
