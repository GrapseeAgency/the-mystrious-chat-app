"""Root-native-stage helper only; no import-time Blender, no native save.
Redbud actual current independently stock-passed physical bark/root source.
Copy exact original wood materials, keep all geometry, local axis, original
age FCurves/season/lifecycle/actor/camera and old material graphs intact.
"""
import hashlib,json,sys
from pathlib import Path
import numpy as np
from bark_redbud_torn_plate_lenticel_finish_v3 import apply_torn_plate_lenticel
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def values(s,prop,n):
 a=np.empty(len(s)*n,dtype='<f4');s.foreach_get(prop,a);return a.reshape(-1,n)
def apply_candidate(root,master_sha,stock,stock_sha,policy_proof,policy_sha):
 import bpy
 need(bpy.app.version[:3]==(4,3,2) and H(Path(bpy.data.filepath))==master_sha and H(stock)==stock_sha and H(policy_proof)==policy_sha,'exact current actual saved physical native stock and source policy')
 st=J(stock);need(st['actualSceneSHA256']==master_sha and st['species']=='rising-sun-redbud' and st['actualNativeLoaded'] and st['sourceUnchanged'] and not st['nativeRendered'] and st['stage'] in ('redbud-physical-bark-relief','redbud-root03-crest-taper','redbud-root03-natural-crest-burial'),'actual stock-passed physical Redbud derivative only; no historical art claim')
 p=J(policy_proof);D=Path(__file__).resolve().parent;need(p['actualPriorMeasuredV2PolicyProofSHA256']=='5aa5d0701496053976eeac7c2236a2768f1a4fe269fd2d655c4ce9461f52604a' and p['actualSourceMaterialOnlyNoWoodGeometryChange'] and H(D/'bark_redbud_torn_plate_lenticel_finish_v3.py')==p['actualSourcePolicySHA256'],'actual exact source material refinement policy')
 inv=root/'rising-sun-redbud/revision-c3-10-l-exact-c39-local-leaf-transfer/src';need(H(inv/'parent_scene_source_inventory.py')=='f6eacf7376d53a4f5ad75788098d00aa57c1f36f6c1ce244ae698fc11debc804','actual original inventory witness')
 sys.path.insert(0,str(inv));from parent_scene_source_inventory import snapshot,jhash,node_graph
 before=snapshot();need(jhash(before)==st['actualInventorySHA256'],'actual complete saved source inventory before material change')
 wood=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];m=wood.data;n=len(m.vertices);key=m.shape_keys.key_blocks[-1];need(F(values(key.data,'co',3))==st['wood']['coordinates']['282'],'exact current physical mature source geometry')
 attr=m.attributes['Bark local axial grain coordinates'];need(attr.domain=='POINT' and attr.data_type=='FLOAT_VECTOR' and len(attr.data)==n and F(values(attr.data,'vector',3))==st['actualMatureLocalAxisSHA256'],'complete actual source material axis including root/collar')
 original=list(m.materials);need(len(original)==2 and all(q.name_full.startswith('Cercis') for q in original),'exact two current existing Redbud wood source materials')
 records=[];copies=[]
 for i,mat in enumerate(original):
  oldgraph=node_graph(mat.node_tree);new=mat.copy();new.name='Cercis torn bark exterior | '+mat.name_full
  if new.node_tree.animation_data and new.node_tree.animation_data.action:new.node_tree.animation_data.action=new.node_tree.animation_data.action.copy()
  z=apply_torn_plate_lenticel(new);fresh=node_graph(new.node_tree);old=oldgraph['animation'];cl=fresh['animation'];need(old is not None and cl is not None and old['curves']==cl['curves'],'all exact original age/season material curves and key times unchanged')
  m.materials[i]=new;copies.append(new.name_full);records.append({'originalMaterial':mat.name_full,'copiedMaterial':new.name_full,'actualOriginalSourceGraphSHA256':jhash(oldgraph),'actualNewGraphSHA256':jhash(fresh),'actualOriginalAgeCurveSourceExact':True,'sourceDetails':z})
 after=snapshot();need(after['scene']==before['scene'] and after['objects']==before['objects'] and after['nodes']==before['nodes'],'actual all original camera, animation, actor and existing geometry node graphs unchanged')
 for name,r in before['meshes'].items():
  want=dict(r)
  if name==m.name_full:want['material_slots']=copies
  need(after['meshes'][name]==want,'actual all original physical geometry, root/crotch, leaf source and clock unchanged '+name)
 need(set(after['materials'])-set(before['materials'])==set(copies) and all(after['materials'][name]==r for name,r in before['materials'].items()),'original material graphs/age curves preserved, only two new editable copies')
 return {'actualOriginalInventorySHA256':jhash(before),'actualNewInventorySHA256':jhash(after),'actualOriginalAllWoodRootCrotchLeafPositionsAndSourceClocksExact':True,'actualOriginalCompleteMaterialAxisExact':True,'actualNewMaterialCopies':records,'actualNoPhysicalDisplacement':True,'actualIndependentNativeStockAndMatchedOpticsPending':True}
