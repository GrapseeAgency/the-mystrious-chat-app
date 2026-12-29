"""Fresh fixed actual Copper f166 author/independent stock from exact
compound source. No f18 parent reuse, no held tip or deeper-petiole actor,
no animation/world acceptance. Root guard only."""
from pathlib import Path
import argparse,ast,hashlib,json,math,sys
import numpy as np
import bpy
from mathutils import Matrix,Vector
D=Path(__file__).resolve().parent;B=D.parent/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src';sys.path[:0]=[str(D),str(B)]
import species_anatomy as SA
import botanical_primitives as bp
from f166_actual_source_leaf_instance_material_bridge_dec29_v1 import material_phase_bridge,leaf_meshes_and_objects
from cercis_fagus_actual_lamina_two_sided_source_material_dec29_v1 import assign_lamina_material,build_lamina_material
from cercis_fagus_f166_actual_root_crown_habitat_native_adapter_dec29_v1 import append as grass_append,arrays as grass_arrays
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_f166_actual_new_rooted_crown_native_readback_dec29_v1 import xyz
SOURCE='777f8cdefe77e7d2d39a1d741cb30ec55a008261adfedbef771dce8075f06e86'
RECEIPT='f23dd2b228c8452b3dc9e63e76c1abbf61fea12c492d26bb986051035cfc49ea'
A=(('Original source vertex ID','INT','POINT','wood_original_ids'),('Original source face ID','INT','FACE','wood_face_ids'),('Original face birth frame','INT','FACE','wood_original_face_start'),('Original face exit frame','INT','FACE','wood_original_face_end'),('Bark maturation starts at','FLOAT','POINT','bark_start'),('Bark maturation span','FLOAT','POINT','bark_span'),('Bark root tissue weight','FLOAT','POINT','bark_root'))
def faces(o,v):return [tuple(map(int,v[l:h])) for l,h in zip(o[:-1],o[1:])]
def make(c,n,v,f,mats):
 me=bpy.data.meshes.new(n+' Mesh');me.from_pydata(v.tolist(),[],f);me.update();o=bpy.data.objects.new(n,me);c.objects.link(o)
 for m in mats:me.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 return o
def ground():
 p=B/'build_species.py';need(H(p)=='5cd10de6f4a7028f0d0068aba9465d69ed3b14199291c0caaf8c2e7c1b13ae85','exact old grade material')
 nodes=[q for q in ast.parse(p.read_text()).body if 453<=q.lineno<=466];need(nodes[0].lineno==453 and nodes[-1].lineno==466,'exact original grade material source')
 ns={'bpy':bpy,'math':math,'np':np,'bee':True,**{k:getattr(bp,k) for k in ('lin','material','node','link','ramp','texture_noise','shader_detail')}};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),ns);return ns['mat']
def camera(c,n,eye,target,lens):
 m=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,m);c.objects.link(o);o.location=eye;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();m.lens=lens;m.clip_start=.001;m.clip_end=1000.;return o
def tint(me,v):
 a=me.color_attributes.new('Body tint',type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color',v.reshape(-1))
def mesh_read(o,v,f):
 need(np.array_equal(xyz(o.data.vertices),v) and [tuple(p.vertices) for p in o.data.polygons]==f,'exact native source mesh '+o.name);return {'vertices':len(v),'faces':len(f),'actualSourceGeometryExact':True,'xyzSHA256':F(v,'<f4')}
def main():
 p=argparse.ArgumentParser()
 for k in ('bundle','source-receipt','blend','report'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--operation',choices=('author','stock'),required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(bpy.app.version[:3]==(4,3,2) and H(a.bundle)==SOURCE and H(a.source_receipt)==RECEIPT and not a.report.exists(),'literal source compound custody')
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 q=json.loads(a.source_receipt.read_text());need({**q['actualOriginalAllArraysSHA256'],**{'actual_tip_compound_'+k:v for k,v in q['actualDerivedTipWoodArraySHA256'].items()}}=={k:F(v,v.dtype.str) for k,v in d.items()},'all source arrays exact')
 # Exact separately stored five qualified tips. Original raw and root-only
 # wood/growth/terrain/actor arrays are preserved in the input bundle.
 need(q['actualSourceTotalWoodVertexCount']==31021 and q['actualSourceTotalWoodFaceCount']==30882 and q['actualNewVertexCount']==65 and q['actualOldTerminalPointCount']==30 and q['actualNewCapFaceCount']==90,'actual closed five tip source')
 for k in q['actualDerivedTipWoodArraySHA256']:
  d[k]=d['actual_tip_compound_'+k]
 d['actual_root_corrected_wood_xyz']=d['actual_tip_compound_wood_xyz']
 ids=d['wood_original_ids'];ix=np.searchsorted(ids,d['wood_poly_vertices']);need(np.array_equal(ids[ix],d['wood_poly_vertices']),'original wood IDs')
 wf=faces(d['wood_offsets'],ix);tf=faces(d['terrain_offsets'],d['terrain_vertices']);sf=faces(d['actual_soil_offsets'],d['actual_soil_faces']);lf=faces(d['donor_offsets'],d['donor_faces']);g={k[len('actual_original_habitat_'):]:v for k,v in d.items() if k.startswith('actual_original_habitat_')};GV,GF,GM,GC=grass_arrays(g,'copper-beech',bp.lin)
 s=bpy.context.scene;orig=d['actor_group'];oldids=d['actor_original_group_index'];newids=d['actual_new_actor_original_group_index'];O=d['donor_open'];C=d['donor_fold'];rowkeys=('sourceBirth','sourceOpeningSpan','sourceExitSpan','sourceDrop','sourceEnd','sourceScale','sourceHostReach','sourceHostSeat')
 if a.operation=='author':
  need(not a.blend.exists(),'fresh distinct native output');bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;c=bpy.data.collections.new('Actual Copper f166 source specimen');s.collection.children.link(c);leaf=SA.leaf_shader(True,1,True);material_phase_bridge(leaf,True,bp);lam=build_lamina_material(leaf,bp)
  wood=make(c,'Actual Copper f166 physical roots and qualified original branch tips',d['actual_root_corrected_wood_xyz'],wf,[SA.age_aware_bark('copper-beech',i) for i in (0,1)]);wood.data.polygons.foreach_set('material_index',d['wood_material'])
  for n,t,dom,k in A:
   z=wood.data.attributes.new(n,t,dom);z.data.foreach_set('value',np.asarray(d[k],dtype='<i4' if t=='INT' else '<f4'))
  terrain=make(c,'Actual Copper f166 original grade',d['terrain_xyz'],tf,[ground()])
  soilmat=bpy.data.materials.new('Actual rooted mineral soil matte earth');soilmat.use_nodes=True;nt=soilmat.node_tree;bs=nt.nodes.get('Principled BSDF');co=nt.nodes.new('ShaderNodeVertexColor');co.layer_name='Body tint';nt.links.new(co.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.93;bs.inputs['Specular IOR Level'].default_value=.20
  so=make(c,'Actual Copper f166 aggregate soil',d['actual_soil_xyz'],sf,[soilmat]);tint(so.data,d['actual_soil_tint']);grass_append(bpy,c,g,'copper-beech',bp)
  oo,mm=leaf_meshes_and_objects(bpy,Matrix,c,leaf,d);need(len(oo)==623,'original exact old actor roster')
  for me in mm.values():assign_lamina_material(me,leaf,lam,d['donor_material_tissue'])
  cache={}
  for j,i in enumerate(newids):
   n='Actual f166 juvenile node leaf '+str(i);need(n not in bpy.data.objects,'new fixed-node identity must not duplicate original');w=float(d['actual_new_actor_fold'][j])
   if w not in cache:
    o=make(c,n,O,lf,[leaf]);tint(o.data,d['donor_body_tint']);o.shape_key_add(name='Basis');k=o.shape_key_add(name='Actual source relative fold');k.data.foreach_set('co',C.reshape(-1));k.value=w;assign_lamina_material(o.data,leaf,lam,d['donor_material_tissue']);cache[w]=o.data
   else:o=bpy.data.objects.new(n,cache[w]);c.objects.link(o)
   o.matrix_world=Matrix(d['actual_new_actor_matrix'][j].tolist());o.color=(w,0.,0.,1.);o['sourceOriginalGroup']='juvenile node leaf';o['sourceOriginalRowIndex']=int(i)
   for k,v in zip(rowkeys,d['actual_new_actor_growth_clocks'][j]):o[k]=float(v)
  active=d['actual_root_corrected_wood_xyz'][np.unique(ix)];lo=active.min(0);hi=active.max(0);target=(lo+hi)/2;e=float(np.linalg.norm(hi-lo));s.camera=camera(c,'Actual Copper f166 whole portrait',target+np.array([.66,-1.,.36])*e*1.35,target,48)
  p0=d['actual_new_actor_matrix'][44,:3,3];camera(c,'Actual Copper f166 new physical node close',p0+np.array([.26,-.35,.18]),p0,65)
  obj=bpy.data.lights.new('Neutral daylight Sun','SUN');o=bpy.data.objects.new(obj.name,obj);c.objects.link(o);o.rotation_euler=(.62,-.4,-.55);obj.energy=2.2;obj.angle=.18;s.world=bpy.data.worlds.new('Neutral daylight');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.63,.72,.82,1.);s.world.node_tree.nodes['Background'].inputs[1].default_value=.55
  s.frame_start=s.frame_end=166;s.frame_set(166);s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=32;s.render.resolution_x=640;s.render.resolution_y=900;s.render.resolution_percentage=100;s['source bundle sha256']=SOURCE
 else:need(Path(bpy.data.filepath).resolve()==a.blend.resolve(),'independent exact stock native reopen')
 need(s['source bundle sha256']==SOURCE and s.frame_current==s.frame_start==s.frame_end==166,'exact fixed source date')
 wood=bpy.data.objects['Actual Copper f166 physical roots and qualified original branch tips'];terrain=bpy.data.objects['Actual Copper f166 original grade'];so=bpy.data.objects['Actual Copper f166 aggregate soil'];grass=bpy.data.objects['Actual f166 source rooted near-field habitat']
 w=mesh_read(wood,d['actual_root_corrected_wood_xyz'],wf);tr=mesh_read(terrain,d['terrain_xyz'],tf);st=mesh_read(so,d['actual_soil_xyz'],sf);gr=mesh_read(grass,GV,GF)
 for n,t,dom,k in A:
  want=np.asarray(d[k],dtype='<i4' if t=='INT' else '<f4');out=np.empty(want.size,dtype=want.dtype);wood.data.attributes[n].data.foreach_get('value',out);need(np.array_equal(want,out),'exact original wood material source')
 for ob,mi in ((wood,d['wood_material']),(grass,GM)):
  v=np.empty(len(ob.data.polygons),dtype='<i4');ob.data.polygons.foreach_get('material_index',v);need(np.array_equal(v,mi),'exact original material face allocation')
 for ob,col in ((so,d['actual_soil_tint']),(grass,GC)):
  v=np.empty(col.size,dtype='<f4');ob.data.color_attributes['Body tint'].data.foreach_get('color',v);need(np.array_equal(v,col.reshape(-1)),'actual habitat color readback')
 bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();cache={};errs=[];names=set()
 for j,(g0,i) in enumerate([(str(g),int(i)) for g,i in zip(orig,oldids)]+[('juvenile node leaf',int(i)) for i in newids]):
  name='Actual f166 '+g0+' '+str(i);need(name not in names,'unique actual native actor');names.add(name);o=bpy.data.objects[name];new=j>=623;k=j-623 if new else j
  w0=float(d['actual_new_actor_fold'][k] if new else d['actor_fold'][k]);M=d['actual_new_actor_matrix'][k] if new else d['actor_matrix'][k];clock=d['actual_new_actor_growth_clocks'][k] if new else d['actor_clocks_birth_open_exit_drop_end_scale_reach_seat'][k]
  need(o['sourceOriginalGroup']==g0 and o['sourceOriginalRowIndex']==i and all(o[t]==float(v) for t,v in zip(rowkeys,clock)),'exact actor identity and clocks')
  wantcolor=[w0,0,0,1] if new else [d['actor_opening_tint'][k],d['actor_dry_tint'][k],0,1];need(np.allclose(o.color,wantcolor,atol=1e-7,rtol=0),'original local living/dry material gates')
  me=o.data
  if me.name not in cache:
   keys=me.shape_keys.key_blocks;need(len(keys)==2 and np.array_equal(xyz(keys[0].data),O) and np.array_equal(xyz(keys[1].data),C) and abs(keys[1].value-w0)<1e-6,'actual editable original leaf morphology');need([tuple(p.vertices) for p in me.polygons]==lf and len(me.materials)==2,'actual tissue topology')
   mi=np.empty(len(lf),dtype='<i4');me.polygons.foreach_get('material_index',mi);cv=np.empty(d['donor_body_tint'].size,dtype='<f4');me.color_attributes['Body tint'].data.foreach_get('color',cv);need(np.array_equal(mi,d['actual_original_and_new_leaf_material_slots']) and np.array_equal(cv,d['donor_body_tint'].reshape(-1)),'actual original tissue and tint')
   ev=o.evaluated_get(dep);em=ev.to_mesh()
   try:L=xyz(em.vertices).astype(float)
   finally:ev.to_mesh_clear()
   cache[me.name]=L
  L=cache[me.name];Q=np.asarray(o.matrix_world,dtype=float);Y=L@Q[:3,:3].T+Q[:3,3];A0=(1-w0)*O.astype(float)+w0*C.astype(float);want=d['actual_new_actor_world_xyz'][k] if new else A0@M[:3,:3].T+M[:3,3];err=float(np.max(np.linalg.norm(Y-want,axis=1)));need(err<4e-6,'actual source actor world geometry');errs.append(err)
 need(len(names)==714 and len([o for o in s.objects if o.type=='MESH'])==718 and not bpy.data.libraries and all(im.source=='GENERATED' for im in bpy.data.images),'actual fixed native original and rooted new scene')
 if a.operation=='author':bpy.ops.wm.save_as_mainfile(filepath=str(a.blend),compress=True,check_existing=False)
 out={'kind':'Actual Copper f166 fixed root soil crown plus actual qualified tip source native '+a.operation,'sourceBundleSHA256':SOURCE,'sourceReceiptSHA256':RECEIPT,'actualSourceFrame':166,'actualOriginalActorCount':623,'actualQualifiedTipCount':5,'actualNewTipVertices':65,'actualNewCapFaces':90,'actualNewRootedActorCount':91,'actualActorWorldMaxErrorM':max(errs),'wood':w,'terrain':tr,'soil':st,'grass':gr,'actualNativeAuthor':a.operation=='author','actualIndependentReopen':a.operation=='stock','nativeSceneSHA256':H(a.blend),'nativeSceneBytes':a.blend.stat().st_size,'blenderVersion':bpy.app.version_string,'wholeMaster':False,'executedBeautyFrames':0,'artAccepted':False}
 a.report.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
