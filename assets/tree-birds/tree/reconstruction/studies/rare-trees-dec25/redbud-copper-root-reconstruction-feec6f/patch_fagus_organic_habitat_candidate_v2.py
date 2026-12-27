#!/usr/bin/env python3
"""Root-native-stage helper only; no execution on import or native save.
Add Fagus actual-grade organic soil pigment / packed atlas, proportionate
existing grass shading, and thin certified grade-clipped litter. All earlier
root/branch/leaf/clock/terrain geometry and source materials stay exact.
"""
import hashlib,json,sys
from pathlib import Path
import numpy as np
from fagus_organic_soil_and_grass_material_v2 import add_soil_material,add_grass_material
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def values(seq,key,n):
 q=np.empty(len(seq)*n,dtype='<f4');seq.foreach_get(key,q);return q.reshape(-1,n) if n>1 else q
def apply_candidate(root,master_sha,stock,stock_sha,atlas_proof,atlas_sha,litter_proof,litter_sha):
 import bpy
 need(bpy.app.version[:3]==(4,3,2) and H(Path(bpy.data.filepath))==master_sha and H(stock)==stock_sha and H(atlas_proof)==atlas_sha and H(litter_proof)==litter_sha,'exact current native stock and source habitat custody')
 st=J(stock);need(st.get('actualSceneSHA256',st.get('scene_sha256'))==master_sha and st.get('actualNativeLoaded') and not st.get('nativeRendered') and st.get('sourceUnchanged') is True,'actual exact current independent source stock')
 A=J(atlas_proof);L=J(litter_proof);need(atlas_sha=='d796b648745c6b6f54643257ea7e9fcdff33d451c66d4ffbe54fd95b37f23b1c' and litter_sha=='36881beb2d3f4f7a79b18c1d1af6c95bba2e6f632a3c680aa9d816c5ff93ef75','actual exact source habitat proofs')
 need(A['actualOnlySubtleSurfacePigmentNoRaisedMesh'] and L['actualAllNewTrianglesActualSourceGradePlaneClipped'] and L['actualAllNewFragmentXYInsideAgreedClearCells'] and L['actualNewFragmentMaximumProjectionHeightM']<L['actualOldLeafMinimumVertexClearanceM'],'actual original detached surface geometry and source-grade low layer')
 need(A['actualOriginalNativeTerrainFloat32SHA256']==L['actualOldTerrainFloat32SHA256']=='3845335b016dd01e0aeef48670ff278ca9a95146629a506d7fc66cee6abadfc2','actual identical terrain grade source')
 # This proof is tied to actual V9 source geometry, not unproven juvenile
 # aperture geometry. A later different source stage needs its own exact
 # grass compatibility stock, not an assumption based just on mature keys.
 need(st.get('wood',{}).get('coordinates',{}).get('282')=='995b8cfb7e1e76b5d06566004301c692204fbf98ec2b09e31c0ee820f88c2d27','actual V9 physical source mature coordinate stock exact; independent later full-age compatibility gate required')
 src=root/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src';iv=root/'copper-beech/revision-c2-10-2-exact-c29-local-transfer-patch/src';need(H(src/'botanical_primitives.py')=='aa90b63b0c5043659802658f07b4a1944a42bce4daabec548bbc709c244232b6' and H(iv/'parent_scene_source_inventory.py')=='4fb6183c7fe59e0df0b807e2cb5a118b403a9003cc41dd0a3c1d81f4a5aa3650','actual prior source primitive/inventory')
 sys.path.insert(0,str(src));sys.path.insert(0,str(iv));from botanical_primitives import lin;from parent_scene_source_inventory import snapshot,jhash
 before=snapshot();oldimages={q.name_full for q in bpy.data.images};need(not any(q.source=='FILE' and not q.packed_file for q in bpy.data.images),'no original external texture dependencies')
 terrain=bpy.data.objects['Continuous garden valley to horizon; dense rooted foreground'];soil=terrain.data;need(F(values(soil.vertices,'co',3))==A['actualOriginalNativeTerrainFloat32SHA256'] and len(soil.materials)==1,'actual native terrain geometry and material exact')
 old=soil.materials[0];nm=old.copy();nm.name='Fagus organic forest floor | same grade source';atlas=atlas_proof.parent/'fagus-compressed-litter-humus-rgba.png';need(H(atlas)==A['actualAtlasFileSHA256'] and atlas.stat().st_size==A['actualAtlasFileBytes'],'actual exact generated texture source')
 img=bpy.data.images.load(str(atlas),check_existing=False);img.name='Fagus actual-grade compressed organic soil atlas';img.pack();need(img.packed_file and hashlib.sha256(bytes(img.packed_file.data)).hexdigest()==A['actualAtlasFileSHA256'],'actual original atlas bytes packed in native, no external dependency');img.filepath='//fagus-compressed-litter-humus-rgba.png'
 add_soil_material(nm,img,float(A['actualLocalExtentM']),lin);soil.materials[0]=nm
 changes={soil.name_full:[nm.name_full]};newmats={nm.name_full};grass=[]
 for name in ('C2 fine curved meadow blades • rooted gradients','D27 root-clear curved near-field understory'):
  o=bpy.data.objects.get(name);need(o and o.type=='MESH' and len(o.data.materials)==4,'actual original physical and independently proven near-field grass sources')
  m=o.data
  if name.startswith('D27'):
   sg=root/'copper-beech/root-clear-groundcover-seasonal-source-dec27-v1/SPECIES-GROUNDCOVER-SEASONAL-SOURCE.json';need(H(sg)=='b8371750c48e82b6a4704c133aba07e4fd56aa1d0184f2d457ce6b029b25d7d2','actual original independent seasonal grass source proof')
   need(len(m.vertices)==7400*7 and F(values(m.vertices,'co',3))==J(sg)['actualOriginalGrassGeometrySHA256'],'actual exact original individual grass geometry source')
  for i,om in enumerate(list(m.materials)):
   mm=om.copy();mm.name='Fagus organic shaded blade | '+om.name_full
   if mm.node_tree.animation_data and mm.node_tree.animation_data.action:mm.node_tree.animation_data.action=mm.node_tree.animation_data.action.copy()
   add_grass_material(mm,lin);m.materials[i]=mm;newmats.add(mm.name_full)
  changes[m.name_full]=[x.name_full for x in m.materials];grass.append({'object':name,'actualPreservedOriginalVertexCount':len(m.vertices),'actualPreservedOriginalCoordinatesSHA256':F(values(m.vertices,'co',3))})
 # All actual new tiny litter vertices are on exact prior grade triangles,
 # original clear cells. This is a separate static compressed habitat
 # object, distinct from all original fruit/leaf release/landing actors.
 for k,r in L['actualSourceCacheFiles'].items():need(H(litter_proof.parent/k)==r['sha256'] and (litter_proof.parent/k).stat().st_size==r['bytes'],'actual new source geometry/tint fixture')
 v=np.load(litter_proof.parent/'micro-litter-triangles.npy',allow_pickle=False);c=np.load(litter_proof.parent/'micro-litter-tint.npy',allow_pickle=False)
 need(F(v)==L['actualNewTriangleCoordinatesSHA256'] and F(c)==L['actualNewTintFloat32SHA256'] and v.shape==(3*L['actualNewTriangleCount'],3) and c.shape==(len(v),4),'actual exact certified grade fragment numeric arrays')
 name='Fagus compressed previous-season micro litter';need(name not in bpy.data.objects and name not in bpy.data.meshes,'fresh only habitat geometry')
 m=bpy.data.meshes.new(name);m.from_pydata(v.tolist(),[],[tuple(range(i,i+3)) for i in range(0,len(v),3)]);m.update();at=m.color_attributes.new(name='Body tint',type='FLOAT_COLOR',domain='POINT');at.data.foreach_set('color',c.ravel());need(F(values(m.vertices,'co',3))==F(v) and F(values(at.data,'color',4))==F(c),'actual native micro-litter array readback')
 mat=bpy.data.materials.new('Fagus compressed old litter, dry matte');mat.use_nodes=True;p=next(x for x in mat.node_tree.nodes if x.bl_idname=='ShaderNodeBsdfPrincipled');p.inputs['Roughness'].default_value=.94;attr=mat.node_tree.nodes.new('ShaderNodeVertexColor');attr.layer_name='Body tint';mat.node_tree.links.new(attr.outputs['Color'],p.inputs['Base Color']);m.materials.append(mat);newmats.add(mat.name_full)
 o=bpy.data.objects.new(name,m);terrain.users_collection[0].objects.link(o)
 # Original inventory source unchanged except three original material slot
 # references; all original physical terrain/root/leaf actor coordinates,
 # shapes, clocks, existing meshes and graphs remain byte exact.
 after=snapshot()
 for n,r in before['meshes'].items():
  want=dict(r)
  if n in changes:want['material_slots']=changes[n]
  need(after['meshes'][n]==want,'all original native terrain/root/actor/grass geometry exact '+n)
 for field in ('objects','nodes','materials'):
  for n,v0 in before[field].items():need(after[field][n]==v0,'all earlier native original editable source exact '+field+' '+n)
 need(after['scene']==before['scene'] and set(after['meshes'])-set(before['meshes'])=={m.name_full} and set(after['objects'])-set(before['objects'])=={o.name_full} and set(after['materials'])-set(before['materials'])==newmats,'declared additive ground habitat only')
 need({q.name_full for q in bpy.data.images}-oldimages=={img.name_full} and img.packed_file and not any(q.source=='FILE' and not q.packed_file for q in bpy.data.images),'only new self-contained packed source image')
 return {'actualOriginalCompleteInventorySHA256':jhash(before),'actualNewInventorySHA256':jhash(after),'actualAllOriginalGeometryRootCrotchActorClocksExact':True,'actualOriginalSoilAndGrassMaterialSourcesPreserved':True,'actualTerrainGradeUnchanged':True,'actualOriginalGrassGeometryAndSeasonKeysExact':grass,'actualPackedOriginalSourceAtlasBytesSHA256':A['actualAtlasFileSHA256'],'actualNewCertifiedMicroLitterTriangles':L['actualNewTriangleCount'],'actualNewSourceMicroLitterPositionSHA256':F(v),'actualFullNativeOpticalAndStockPending':True}
