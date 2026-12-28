"""Distinct material-only source: actual first nursery pre-drop age weights.
Copper fold remains old because strict geometry timed out; Redbud geometry
and its pending native recipe stay entirely unchanged. use each species'
existing nursery source artist swatch. This prospective shader adapter is
not native, no renderer/material graph has been executed here.
"""
import numpy as np

def weights(arrays,records):
 dry=arrays['actor_dry_tint'].copy();old=arrays['actor_fold'].copy();opening=arrays['actor_opening_tint'].copy();seen=[]
 for r in records:
  i=int(r['actualPayloadRowIndex']);assert str(arrays['actor_group'][i])==r['actualOriginalGroup'] and int(arrays['actor_original_group_index'][i])==r['actualOriginalGroupIndex'] and np.array_equal(arrays['actor_matrix'][i,:3,3],r['actualOriginalHostSeat']) and dry[i]==r['actualOldDryTint'] and old[i]==r['actualOldFold'] and opening[i]==r['actualOldOpeningTint'];dry[i]=r['actualNewDryTint'];seen.append(i)
 assert len(set(seen))==len(seen);return dry

def redbud_dry_phase_bridge(material,bp):
 """Use only after the existing prospective source opening bridge. Add
 actual original late nursery artist swatch to original pigment path. No
 native invocation and no modification to previous qualified source author.
 """
 t=material.node_tree;mix=[n for n in t.nodes if n.bl_idname=='ShaderNodeMixRGB' and n.label=='Original early nursery tissue → old phase, local opening'];info=[n for n in t.nodes if n.bl_idname=='ShaderNodeObjectInfo' and n.label=='Actual individual source leaf age weights R/G'];assert len(mix)==len(info)==1;mix=mix[0];info=info[0];assert len(info.outputs['Color'].links)==1;sep=info.outputs['Color'].links[0].to_node;assert sep.bl_idname=='ShaderNodeSeparateColor';links=list(mix.outputs[0].links);assert len(links)==1;dest=links[0].to_socket;t.links.remove(links[0]);n=bp.node(t,'ShaderNodeMixRGB',-390,-390);n.blend_type='MIX';n.label='Actual original Redbud first-cohort pre-drop material age';bp.link(t,sep.outputs['Green'],n.inputs[0]);bp.link(t,mix.outputs[0],n.inputs[1]);n.inputs[2].default_value=bp.lin('a1a35c');bp.link(t,n.outputs[0],dest);return {'sourceDryArtistSwatch':'a1a35c','originalPhaseAndBodyTintPreserved':True,'actorGreenDryWeightOnly':True}
