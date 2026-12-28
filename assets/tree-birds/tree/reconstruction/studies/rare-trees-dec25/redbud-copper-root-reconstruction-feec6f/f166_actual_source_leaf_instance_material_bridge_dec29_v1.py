"""Prospective actual f166 native adapter: one mesh per exact local morph
weight, shared fully-open donor, all original per-object identities and
matrices unaltered. Material Object Info Color R/G carries exact opening
and dry weights; original nursery phase animation remains source authority.
No import-time bpy or execution; qualified local narrow source only.
"""
import numpy as np
def material_phase_bridge(material,bee,bp):
 """Blender native helper, use original leaf_shader material, then attach
 the exact age-weight blend to existing phase input. No new illustrator
 palette; no existing old phase or Body tint replacement."""
 t=material.node_tree
 phase=[n for n in t.nodes if n.bl_idname=='ShaderNodeRGB' and n.label=='Independent seasonal pigment curve per leaf-age cohort']
 if len(phase)!=1:raise RuntimeError('actual original nursery phase node required')
 phase=phase[0];links=list(phase.outputs[0].links)
 if len(links)!=1 or links[0].to_node.bl_idname!='ShaderNodeMixRGB' or links[0].to_socket!=links[0].to_node.inputs[1]:raise RuntimeError('exact original pigment input path')
 dest=links[0].to_socket;t.links.remove(links[0])
 info=bp.node(t,'ShaderNodeObjectInfo',-1080,-370);info.label='Actual individual source leaf age weights R/G'
 sep=bp.node(t,'ShaderNodeSeparateColor',-880,-370);sep.mode='RGB';bp.link(t,info.outputs['Color'],sep.inputs['Color'])
 def mix(f,a,b,label):
  n=bp.node(t,'ShaderNodeMixRGB',-580,-320);n.blend_type='MIX';n.label=label;bp.link(t,f,n.inputs[0]);bp.link(t,a,n.inputs[1]);n.inputs[2].default_value=b;return n.outputs[0]
 out=mix(sep.outputs['Red'],phase.outputs[0],bp.lin('a37a62' if bee else 'a99954'),'Original early nursery tissue → old phase, local opening')
 if bee:out=mix(sep.outputs['Green'],out,bp.lin('986e4c'),'Original dry nursery tissue, local senescence')
 bp.link(t,out,dest)
 return {'phaseNode':phase.name,'objectInfoNode':info.name,'ageWeightSockets':['Red','Green'],'originalBodyTintPathUnchanged':True}
def leaf_meshes_and_objects(bpy,Matrix,collection,material,arrays):
 O=arrays['donor_open'];C=arrays['donor_fold'];col=arrays['donor_body_tint'];off=arrays['donor_offsets'];flat=arrays['donor_faces'];faces=[tuple(map(int,flat[l:r])) for l,r in zip(off[:-1],off[1:])]
 weights=arrays['exact_unique_morph_weights'];mi=arrays['actor_exact_morph_mesh_index'];matrix=arrays['actor_matrix'];clocks=arrays['actor_clocks_birth_open_exit_drop_end_scale_reach_seat'];mesh_by={};rows=[]
 if not np.array_equal(weights[mi],arrays['actor_fold']):raise RuntimeError('exact actor local morph allocation')
 for i,k in enumerate(mi):
  k=int(k);group=str(arrays['actor_group'][i]);j=int(arrays['actor_original_group_index'][i]);name='Actual f166 '+group+' '+str(j)
  if k not in mesh_by:
   me=bpy.data.meshes.new('Exact f166 relative leaf morph '+str(k));me.from_pydata(O.tolist(),[],faces);me.update();me.materials.append(material)
   for p in me.polygons:p.use_smooth=True
   tint=me.color_attributes.new('Body tint',type='FLOAT_COLOR',domain='POINT');tint.data.foreach_set('color',col.reshape(-1))
   o=bpy.data.objects.new(name,me);collection.objects.link(o)
   o.shape_key_add(name='Basis',from_mix=False);key=o.shape_key_add(name='Actual source relative fold',from_mix=False);key.data.foreach_set('co',C.reshape(-1));key.value=float(weights[k]);mesh_by[k]=me
  else:
   o=bpy.data.objects.new(name,mesh_by[k]);collection.objects.link(o)
  o.matrix_world=Matrix(matrix[i].tolist());o.color=(*map(float,(arrays['actor_opening_tint'][i],arrays['actor_dry_tint'][i],0.)),1.)
  o['sourceOriginalGroup']=group;o['sourceOriginalRowIndex']=j;o['sourceReceiptRowIndex']=int(arrays['actor_receipt_index'][i]);o['sourceMorphIndex']=k
  for tag,v in zip(('sourceBirth','sourceOpeningSpan','sourceExitSpan','sourceDrop','sourceEnd','sourceScale','sourceHostReach','sourceHostSeat'),clocks[i]):o[tag]=float(v)
  rows.append(o)
 if len(mesh_by)!=len(weights):raise RuntimeError('all exact source morph meshes required')
 return rows,mesh_by
