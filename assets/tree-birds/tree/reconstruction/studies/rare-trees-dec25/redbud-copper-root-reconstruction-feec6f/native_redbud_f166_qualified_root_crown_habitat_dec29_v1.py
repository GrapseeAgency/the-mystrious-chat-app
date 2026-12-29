"""Actual fixed f166 additive habitat on exact independently stocked
terminal-crown specimen. Existing original tree, terrain, all leaf actors,
camera, and source materials preserved. New rooted blade geometry from
exact source-only qualified static habitat. No optics or lifecycle claim.
"""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
import bpy
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import native_redbud_f166_qualified_terminal_crown_specimen_dec29_v1 as old
from cercis_fagus_f166_actual_root_crown_habitat_native_adapter_dec29_v1 import append,arrays
import botanical_primitives as bp
PARENT='8915b8b151d6f552f403ab859f591f249b9a97bb92c0ef8ef6daab64d2ed60e8'
PARENT_SEAL='86cb0a6b7f4b0b77ba1ddc07e6e5375e84cc48db140e2b646cb892ab14aa8e02'
HAB='e0734f6880129ebef306482d12cacff5386a0d1ae28dad6518e3a65f78079ce3'
HAB_RECEIPT='aef5525e7ff41aaafd1c2bf4b642c8ef5dd2f43dbeb5c63068292db0a4530efc'
ALLOC='850fc645a11d0ea3e9b1c76d6400619479ce54081774953809a53039734b1f7a'
NAME='Actual f166 source rooted near-field habitat'
def stable(v):
 if v is None or isinstance(v,(int,float,bool,str)):return v
 if hasattr(v,'name_full'):return {'ID':v.name_full}
 try:return [stable(x) for x in v]
 except TypeError:return str(type(v).__name__)
def material_record(m):
 if not m.use_nodes:return {'name':m.name,'use_nodes':False}
 t=m.node_tree
 return {'name':m.name,'nodes':[{'name':n.name,'type':n.bl_idname,'label':n.label,'inputs':[[s.identifier,stable(getattr(s,'default_value',None))] for s in n.inputs],'outputs':[[s.identifier,stable(getattr(s,'default_value',None))] for s in n.outputs]} for n in sorted(t.nodes,key=lambda q:q.name)],'links':sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in t.links)}
def old_inventory(s):
 old_objects=[o for o in s.objects if o.name!=NAME];objects=[]
 for o in sorted(old_objects,key=lambda o:o.name):
  q={'name':o.name,'type':o.type,'data':o.data.name if o.data else None,'matrix':np.asarray(o.matrix_world,dtype=float).tolist(),'collections':sorted(c.name for c in o.users_collection),'materialSlots':[x.material.name if x.material else None for x in o.material_slots],'hide_render':o.hide_render,'hide_viewport':o.hide_viewport}
  if o.type=='CAMERA':q.update(lens=float(o.data.lens),clip=[float(o.data.clip_start),float(o.data.clip_end)])
  if o.type=='LIGHT':q.update(energy=float(o.data.energy))
  objects.append(q)
 mats=sorted({x.material.name for o in old_objects for x in o.material_slots if x.material})
 q={'objects':objects,'materials':[material_record(bpy.data.materials[k]) for k in mats],'sceneCamera':s.camera.name,'sceneWorld':s.world.name,'frame':s.frame_current,'frameStartEnd':[s.frame_start,s.frame_end],'resolution':[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage],'renderEngine':s.render.engine}
 return hashlib.sha256(json.dumps(q,sort_keys=True,separators=(',',':')).encode()).hexdigest(),len(objects),mats
def original_check(s,r,v):
 ids=r['wood_original_ids'];I=np.searchsorted(ids,r['wood_poly_vertices']);old.need(np.array_equal(ids[I],r['wood_poly_vertices']),'actual original source wood ids');wf=[tuple(map(int,I[l:h])) for l,h in zip(r['wood_offsets'][:-1],r['wood_offsets'][1:])];tf=[tuple(map(int,r['terrain_vertices'][l:h])) for l,h in zip(r['terrain_offsets'][:-1],r['terrain_offsets'][1:])]
 wood=bpy.data.objects['Actual f166 original source wood plus qualified terminal'];terrain=bpy.data.objects['Actual original f166 Redbud terrain'];leaf=bpy.data.objects['Actual f166 age-fill leaf 98'].data.materials[0]
 W=old.mesh_check(wood,r['wood_xyz'],wf);T=old.mesh_check(terrain,r['terrain_xyz'],tf)
 for name,typ,domain,k in old.ATTR:
  want=np.asarray(r[k],dtype='<i4' if typ=='INT' else '<f4').reshape(-1);old.need(np.array_equal(old.read_attr(wood.data,name,typ,len(want)),want),'actual original bark/source attributes')
 m=np.empty(len(wf),dtype='<i4');wood.data.polygons.foreach_get('material_index',m);old.need(np.array_equal(m,r['wood_material']),'actual old wood material indices')
 shader=old.material_check(leaf);actor,nmesh=old.check_actors(r,v,s);old.need(len(actor)==711 and nmesh==233 and max(x['actualWorldVertexErrorM'] for x in actor)<4e-6 and len([o for o in s.objects if o.type=='MESH' and o.name!=NAME])==713 and len([o for o in s.objects if o.type=='CAMERA'])==3,'all exact stocked original tree actors preserved')
 return {'wood':W,'terrain':T,'actualOriginalActorCount':len(actor),'actualOriginalMeshCount':nmesh,'actualOriginalMaxWorldVertexErrorM':max(x['actualWorldVertexErrorM'] for x in actor),'actualOriginalShader':shader}
def main():
 p=argparse.ArgumentParser()
 for x in ('parent','parent-seal','bundle','source-receipt','override','override-receipt','composition','habitat','habitat-receipt','allocation','blend','report'):p.add_argument('--'+x,type=Path,required=True)
 p.add_argument('--operation',choices=('author','stock'),required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 old.need(bpy.app.version[:3]==(4,3,2) and old.H(a.parent)==PARENT and old.H(a.parent_seal)==PARENT_SEAL and old.H(a.composition)==old.COMPOSITION and old.H(a.habitat)==HAB and old.H(a.habitat_receipt)==HAB_RECEIPT and old.H(a.allocation)==ALLOC and not a.report.exists(),'exact stocked parent and source habitat custody')
 r=old.load(a.bundle,a.source_receipt,old.SOURCE,old.SOURCE_RECEIPT);v=old.load(a.override,a.override_receipt,old.OVERRIDE,old.OVERRIDE_RECEIPT)
 with np.load(a.habitat,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 h=json.loads(a.habitat_receipt.read_text());al=json.loads(a.allocation.read_text());old.need(h['actualAllBladeStaticWoodFoliageFootprintsClear'] and h['actualArraySHA256']=={k:old.F(v0,v0.dtype.str) for k,v0 in d.items()},'actual habitat source array readback')
 s=bpy.context.scene;old.need(s.frame_start==s.frame_end==s.frame_current==166 and s['source bundle sha256']==old.SOURCE and s['override bundle sha256']==old.OVERRIDE and s['composition sha256']==old.COMPOSITION,'actual stocked original fixed source scene')
 original=original_check(s,r,v);finger,nobj,mats=old_inventory(s)
 if a.operation=='author':
  old.need(Path(bpy.data.filepath).resolve()==a.parent.resolve() and not a.blend.exists() and NAME not in bpy.data.objects,'actual independently stocked exact input and new output')
  c=bpy.data.collections['Actual f166 qualified terminal Redbud source specimen'];o=append(bpy,c,d,'rising-sun-redbud',bp)
  bpy.context.view_layer.update();f2,nn,mm=old_inventory(s);old.need(f2==finger and nn==nobj and mm==mats,'actual original scene/material inventory unchanged after habitat append');s['actual habitat original inventory sha256']=finger;s['actual habitat source sha256']=HAB;s['actual habitat parent sha256']=PARENT
 else:
  old.need(Path(bpy.data.filepath).resolve()==a.blend.resolve() and s['actual habitat original inventory sha256']==finger and s['actual habitat source sha256']==HAB and s['actual habitat parent sha256']==PARENT,'actual independent reopened habitat original inventory');o=bpy.data.objects[NAME]
 V,F,M,C=arrays(d,'rising-sun-redbud',bp.lin);m=o.data;old.need(np.array_equal(old.xyz(m),V) and [tuple(p.vertices) for p in m.polygons]==F and len(m.materials)==4 and len(s.objects)==nobj+1,'actual exact additive habitat topology')
 mi=np.empty(len(F),dtype='<i4');m.polygons.foreach_get('material_index',mi);color=np.empty(C.size,dtype='<f4');m.color_attributes['Body tint'].data.foreach_get('color',color);old.need(np.array_equal(mi,M) and np.array_equal(color,C.reshape(-1)) and old.F(V,'<f4')==al['actualNativeReadyVerticesSHA256'] and old.F(M,'<i4')==al['actualNativeReadyMaterialIndexSHA256'] and old.F(C,'<f4')==al['actualNativeReadyTintSHA256'],'actual exact original rooted habitat source allocation')
 old.need(not bpy.data.libraries and all(im.source=='GENERATED' for im in bpy.data.images),'offline habitat source')
 if a.operation=='author':bpy.ops.wm.save_as_mainfile(filepath=str(a.blend),compress=True,check_existing=False)
 report={'kind':'Actual qualified f166 terminal crown and additive fixed habitat '+a.operation,'actualStockedParentSHA256':PARENT,'actualStockedParentSealSHA256':PARENT_SEAL,'actualOriginalInventorySHA256':finger,'actualOriginalObjectCount':nobj,'actualOriginalMaterialNames':mats,'actualOriginalSourcePreserved':original,'actualHabitatBundleSHA256':HAB,'actualHabitatReceiptSHA256':HAB_RECEIPT,'actualHabitatAllocationSHA256':ALLOC,'actualHabitatVertices':len(V),'actualHabitatPolygons':len(F),'actualNativeWorldSourceGeometryExact':True,'actualNativeAuthor':a.operation=='author','actualIndependentReopen':a.operation=='stock','actualSourceFrame':166,'nativeSceneSHA256':old.H(a.blend),'nativeSceneBytes':a.blend.stat().st_size,'blenderVersion':bpy.app.version_string,'wholeMaster':False,'executedBeautyFrames':0,'artAccepted':False};a.report.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('REDBUD_F166_HABITAT_NATIVE',a.operation,old.H(a.report),flush=True)
if __name__=='__main__':main()
