"""Distinct native f166 rooted physical source derivative from exact
independently stocked Redbud habitat parent. Author/stock only via root
wrapper. Existing 711 source organ actors, terrain, grass, bark/leaf
materials and camera/lighting remain untouched. Exactly 552 original root
points physically recede; 150 separately grounded closed soil aggregates.
No render, no native full life or artistic acceptance."""
import argparse,json,hashlib,sys
from mathutils import Matrix
from pathlib import Path
import numpy as np
import bpy
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
import native_redbud_f166_qualified_root_crown_habitat_dec29_v1 as hab
from cercis_fagus_f166_physical_root_soil_native_adapter_dec29_v1 import load,corrected_root_xyz,native_update_root,native_append_soil,soil_arrays
from cercis_fagus_f166_actual_new_rooted_crown_allocation_dec29_v2 import load_allocation,native_append
from cercis_fagus_f166_actual_new_rooted_crown_native_readback_dec29_v1 import verify as check_new
old=hab.old
CROWN='632d90e8ad0c72afe4531247740f960f396a72601ce7a078185d24649a58ea32'
ROSTER='3f50c6b504086bb90ba89a5d5cd032e121dc250c589834af9a37a028fcd5c1a2'
POSE='b3dc045f88a8b13e018ddfa2d7a9e6fb44f546726b700569d89777c8db97ccb8'
JN2='feacf55ad98cbd9ba41b653524a1ac7c142f1c4a17551d146bbd113127cfada7'
NEW_NAMES={'Actual f166 juvenile node leaf '+str(x) for x in (440,458,459,461,465)}
PARENT='15034abfc1f66fe442c32d713e090f62c7d7489bdb5e8e68bc77b30a1cdb2ffe'
PARENT_SEAL='8763a8d565db79a5ad2ba2119099d05d5e3514953f1f9ebd6a60db5428aef28c'
PARENT_REPORT='62fd430b03bdf3fc91c81c6d55c1bfb1acf7182d0cac8abed45de3ed2a4a4603'
ALLOC='1f220594119a93e651b5eed71510965f83b1ff3ab659d9c937749ef15ca40393'
NEW_WOOD='1cfccb091d81701a460e5b21e24ccda8bc78aba155186cdab3f6a02e82010b17'
SOIL='Actual f166 rooted mineral soil aggregates'
def inventory(s,exclude):
 objs=[o for o in s.objects if o.name not in exclude];rows=[]
 for o in sorted(objs,key=lambda x:x.name):
  x={'name':o.name,'type':o.type,'data':o.data.name if o.data else None,'matrix':np.asarray(o.matrix_world,dtype=float).tolist(),'collections':sorted(c.name for c in o.users_collection),'materialSlots':[v.material.name if v.material else None for v in o.material_slots],'hide_render':o.hide_render,'hide_viewport':o.hide_viewport}
  if o.type=='CAMERA':x.update(lens=float(o.data.lens),clip=[float(o.data.clip_start),float(o.data.clip_end)])
  if o.type=='LIGHT':x.update(energy=float(o.data.energy))
  rows.append(x)
 mats=sorted({v.material.name for o in objs for v in o.material_slots if v.material})
 q={'objects':rows,'materials':[hab.material_record(bpy.data.materials[k]) for k in mats],'sceneCamera':s.camera.name,'sceneWorld':s.world.name,'frame':s.frame_current,'frameStartEnd':[s.frame_start,s.frame_end],'resolution':[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage],'renderEngine':s.render.engine}
 return hashlib.sha256(json.dumps(q,sort_keys=True,separators=(',',':')).encode()).hexdigest(),len(objs),mats
def grass_check(d,allocation):
 V,F,M,C=hab.arrays(d,'rising-sun-redbud',hab.bp.lin);o=bpy.data.objects[hab.NAME];m=o.data
 old.need(np.array_equal(old.xyz(m),V) and [tuple(p.vertices) for p in m.polygons]==F and len(m.materials)==4,'literal original rooted grass geometry')
 mi=np.empty(len(F),dtype='<i4');m.polygons.foreach_get('material_index',mi);color=np.empty(C.size,dtype='<f4');m.color_attributes['Body tint'].data.foreach_get('color',color)
 old.need(np.array_equal(mi,M) and np.array_equal(color,C.reshape(-1)) and old.F(V,'<f4')==allocation['actualNativeReadyVerticesSHA256'] and old.F(M,'<i4')==allocation['actualNativeReadyMaterialIndexSHA256'] and old.F(C,'<f4')==allocation['actualNativeReadyTintSHA256'],'literal original rooted grass material allocation')
 return {'vertices':len(V),'faces':len(F),'actualGeometryAndMaterialExact':True}
def source_check(s,r,v,expected):
 ids=r['wood_original_ids'];I=np.searchsorted(ids,r['wood_poly_vertices']);old.need(np.array_equal(ids[I],r['wood_poly_vertices']),'literal original source face vertex IDs')
 wf=[tuple(map(int,I[l:h])) for l,h in zip(r['wood_offsets'][:-1],r['wood_offsets'][1:])];tf=[tuple(map(int,r['terrain_vertices'][l:h])) for l,h in zip(r['terrain_offsets'][:-1],r['terrain_offsets'][1:])]
 wood=bpy.data.objects['Actual f166 original source wood plus qualified terminal'];terrain=bpy.data.objects['Actual original f166 Redbud terrain'];leaf=bpy.data.objects['Actual f166 age-fill leaf 98'].data.materials[0]
 W=old.mesh_check(wood,expected,wf);T=old.mesh_check(terrain,r['terrain_xyz'],tf)
 for name,typ,domain,k in old.ATTR:
  want=np.asarray(r[k],dtype='<i4' if typ=='INT' else '<f4').reshape(-1);old.need(np.array_equal(old.read_attr(wood.data,name,typ,len(want)),want),'literal original bark/source attrs unchanged')
 m=np.empty(len(wf),dtype='<i4');wood.data.polygons.foreach_get('material_index',m);old.need(np.array_equal(m,r['wood_material']),'all original wood material faces unchanged')
 shader=old.material_check(leaf);actors,nmesh=old.check_actors(r,v,s);old.need(len(actors)==711 and nmesh==233 and max(x['actualWorldVertexErrorM'] for x in actors)<4e-6 and len([o for o in s.objects if o.type=='MESH' and o.name not in ({hab.NAME,SOIL}|NEW_NAMES)])==713 and len([o for o in s.objects if o.type=='CAMERA'])==3,'all original actual source actors, crown and camera preserved')
 return {'wood':W,'terrain':T,'actualOriginalActorCount':len(actors),'actualOriginalMeshCount':nmesh,'actualOriginalMaxWorldVertexErrorM':max(x['actualWorldVertexErrorM'] for x in actors),'actualOriginalShader':shader,'actualOriginalMaterialAttributesExact':True}
def soil_check(s,q,alloc):
 V,F,C=soil_arrays(q);o=bpy.data.objects[SOIL];m=o.data;old.need(np.array_equal(old.xyz(m),V) and [tuple(p.vertices) for p in m.polygons]==F and len(m.materials)==1,'literal actual new grounded soil source geometry')
 colors=np.empty(C.size,dtype='<f4');m.color_attributes['Body tint'].data.foreach_get('color',colors)
 old.need(np.array_equal(colors,C.reshape(-1)) and old.F(V,'<f4')==alloc['actualSoilXYZSHA256'] and old.F(C,'<f4')==alloc['actualSoilColorSHA256'] and old.F(np.concatenate([np.asarray(v,dtype='<i4') for v in F]),'<i4')==alloc['actualSoilFaceSHA256'],'actual rooted mineral soil source allocation readback')
 mat=m.materials[0];n=mat.node_tree.nodes;p=n.get('Principled BSDF');old.need(abs(p.inputs['Roughness'].default_value-.93)<1e-6 and abs(p.inputs['Specular IOR Level'].default_value-.20)<1e-6 and len(p.inputs['Base Color'].links)==1 and p.inputs['Base Color'].links[0].from_node.layer_name=='Body tint','actual matte soil material source readback')
 return {'vertices':len(V),'faces':len(F),'actualGeometryAndTintExact':True,'actualMatteSourceVerified':True}
def main():
 p=argparse.ArgumentParser()
 for k in ('parent','parent-seal','parent-report','bundle','source-receipt','override','override-receipt','composition','habitat','habitat-receipt','allocation','root','strict0','strict1','soil','root-soil-allocation','crown','roster','pose','jn2','blend','report'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--operation',choices=('author','stock'),required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 old.need(bpy.app.version[:3]==(4,3,2) and old.H(a.parent)==PARENT and old.H(a.parent_seal)==PARENT_SEAL and old.H(a.parent_report)==PARENT_REPORT and old.H(a.composition)==old.COMPOSITION and old.H(a.habitat)==hab.HAB and old.H(a.habitat_receipt)==hab.HAB_RECEIPT and old.H(a.allocation)==hab.ALLOC and old.H(a.root_soil_allocation)==ALLOC and tuple(old.H(x) for x in (a.crown,a.roster,a.pose,a.jn2))==(CROWN,ROSTER,POSE,JN2) and not a.report.exists(),'exact independently stocked habitat and actual root soil source custody')
 pr=json.loads(a.parent_report.read_text());seal=json.loads(a.parent_seal.read_text());old.need(pr['actualIndependentReopen'] and seal['actualIndependentReopen'] and pr['nativeSceneSHA256']==seal['nativeSceneSHA256']==PARENT and seal['nativeReportSHA256']==PARENT_REPORT,'literal prior independent stock')
 r=old.load(a.bundle,a.source_receipt,old.SOURCE,old.SOURCE_RECEIPT);v=old.load(a.override,a.override_receipt,old.OVERRIDE,old.OVERRIDE_RECEIPT)
 with np.load(a.habitat,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 h=json.loads(a.habitat_receipt.read_text());al=json.loads(a.allocation.read_text());old.need(h['actualArraySHA256']=={k:old.F(v0,v0.dtype.str) for k,v0 in d.items()},'literal original grass source array custody')
 root,soil=load('rising-sun-redbud',a.root,a.strict0,a.strict1,a.soil);alloc=json.loads(a.root_soil_allocation.read_text());Y,J=corrected_root_xyz(r['wood_original_ids'],r['wood_xyz'],root);old.need(len(J)==552 and len(Y)==40325 and old.F(Y,'<f4')==NEW_WOOD,'exact new root native source positions, old terminal crown source preserved')
 crown=load_allocation('rising-sun-redbud',a.crown);roster=json.loads(a.roster.read_text())
 with np.load(a.pose,allow_pickle=False) as z:world={k:z[k] for k in z.files}
 jn2=json.loads(a.jn2.read_text());old.need(jn2['actualOriginalFruitActorGeometryAndClocksUnchanged'] and len(jn2['actualRows'])==4 and len(crown['actualAppendRows'])==5,'prior cultivar scope, five actual new rooted leaves')
 s=bpy.context.scene;old.need(s.frame_start==s.frame_end==s.frame_current==166 and s['source bundle sha256']==old.SOURCE and s['override bundle sha256']==old.OVERRIDE and s['composition sha256']==old.COMPOSITION and s['actual habitat source sha256']==hab.HAB,'literal old fixed native habitat source identity')
 prior=inventory(s,{hab.NAME,SOIL}|NEW_NAMES);old.need(prior[0]==pr['actualOriginalInventorySHA256'] and prior[1]==pr['actualOriginalObjectCount'] and prior[2]==pr['actualOriginalMaterialNames'],'all prior actor/crown/bark/terrain/camera material inventory exact')
 pre=inventory(s,{SOIL}|NEW_NAMES);g=grass_check(d,al)
 wood=bpy.data.objects['Actual f166 original source wood plus qualified terminal'];old.need(wood.data.shape_keys is None,'actual original static source wood')
 if a.operation=='author':
  old.need(Path(bpy.data.filepath).resolve()==a.parent.resolve() and not a.blend.exists() and SOIL not in bpy.data.objects and np.array_equal(old.xyz(wood.data),r['wood_xyz']),'exact prior stocked original native wood')
  change=native_update_root(wood.data,r['wood_original_ids'],root);old.need(change['actualChangedRootVertexCount']==552 and change['actualRootMeshXYZSHA256']==NEW_WOOD,'literal actual root geometry source change')
  c=bpy.data.collections['Actual f166 qualified terminal Redbud source specimen']
  native_append_soil(bpy,c,soil)
  new_objects=native_append(bpy,Matrix,c,r,bpy.data.objects['Actual f166 age-fill leaf 98'].data.materials[0],crown,hab.bp)
  old.need({o.name for o in new_objects}==NEW_NAMES,'exact five actual rooted new leaves')
  bpy.context.view_layer.update()
  old.need(inventory(s,{SOIL}|NEW_NAMES)==pre and inventory(s,{hab.NAME,SOIL}|NEW_NAMES)==prior,'all existing scene and material inventory preserved after root/soil')
  s['actual root soil original scene inventory sha256']=pre[0];s['actual root soil parent sha256']=PARENT;s['actual root soil allocation sha256']=ALLOC;s['actual physical root geometry sha256']=NEW_WOOD;s['actual new crown allocation sha256']=CROWN;s['actual cultivar evidence source sha256']=JN2
 else:
  old.need(Path(bpy.data.filepath).resolve()==a.blend.resolve() and s['actual root soil original scene inventory sha256']==pre[0] and s['actual root soil parent sha256']==PARENT and s['actual root soil allocation sha256']==ALLOC and s['actual physical root geometry sha256']==NEW_WOOD and s['actual new crown allocation sha256']==CROWN and s['actual cultivar evidence source sha256']==JN2,'literal independent native root/soil reopen and immutable older inventory')
 new=source_check(s,r,v,Y);g2=soil_check(s,soil,alloc);nc=check_new(bpy,r,world,roster,crown,hab.bp);old.need(nc['actualNewActorCount']==5 and len(s.objects)==pre[1]+6 and g2['vertices']==2700 and g2['faces']==3600 and not bpy.data.libraries and all(im.source=='GENERATED' for im in bpy.data.images),'one additive rooted mineral soil and five physically qualified crown actors, offline')
 if a.operation=='author':bpy.ops.wm.save_as_mainfile(filepath=str(a.blend),compress=True,check_existing=False)
 out={'kind':'Actual combined native Redbud f166 physically rooted crown soil and cultivar source '+a.operation,'actualStockedParentSHA256':PARENT,'actualStockedParentSealSHA256':PARENT_SEAL,'actualStockedParentReportSHA256':PARENT_REPORT,'actualOriginalSceneInventorySHA256':pre[0],'actualOriginalSceneObjectCount':pre[1],'actualOriginalSourcePreserved':new,'actualOriginalGrassPreserved':g,'actualNewRootGeometrySHA256':NEW_WOOD,'actualChangedRootVertices':552,'actualRootSoilAllocationSHA256':ALLOC,'actualNewSoil':g2,'actualNewCrown':nc,'actualNewCrownAllocationSHA256':CROWN,'actualCultivarEvidenceSHA256':JN2,'actualExistingOldPigmentPreserved':True,'actualAdultAdaxialIslandOpticsHeld':True,'actualFruitAbundanceObservationClaim':False,'actualNativeWorldSourceGeometryExact':True,'actualNativeAuthor':a.operation=='author','actualIndependentReopen':a.operation=='stock','actualSourceFrame':166,'nativeSceneSHA256':old.H(a.blend),'nativeSceneBytes':a.blend.stat().st_size,'blenderVersion':bpy.app.version_string,'wholeMaster':False,'executedBeautyFrames':0,'artAccepted':False}
 a.report.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('REDBUD_F166_PHYSICAL_ROOT_SOIL_NATIVE',a.operation,old.H(a.report),flush=True)
if __name__=='__main__':main()
