"""Root-coordinated distinct editable actual raw f82 Redbud specimen.
Exact original source wood/ground material closure plus 40 actual
living g1 source leaf actors, target-only correction. Four mesh donors
shared appropriately; original old source never overwritten. Fresh
author and independent stock only, no rendering, no whole lifecycle."""
from pathlib import Path
import argparse,ast,json,hashlib,sys,math
import numpy as np
import bpy
from mathutils import Matrix,Vector
HERE=Path(__file__).resolve().parent
B=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'
sys.path.insert(0,str(HERE));sys.path.insert(0,str(B))
from cercis_f82_young_composition_native_scene_source_dec28_v1 import plan,make_actor_source
from cercis_juvenile_leaf_actor_composed_source_dec28_v1 import compose
import botanical_primitives as bp
import species_anatomy as SA
SOURCE_BUNDLE='75db38ab9f87cea53e12948ab8f8614519d8ff1b5b470e3fafe71393b5048c26'
SOURCE_RECEIPT='155312f4572c790fb8ebec7bf4f88b1e895b998f06c67d2faeee87ea5dd7e8d4'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(a,d):return hashlib.sha256(np.asarray(a,dtype=d).tobytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def load(bundle,receipt):
 need(H(bundle)==SOURCE_BUNDLE and H(receipt)==SOURCE_RECEIPT,'exact bounded material source')
 q=json.loads(receipt.read_text())
 with np.load(bundle,allow_pickle=False) as d:r={k:d[k] for k in d.files}
 need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in r.items()},'exact source arrays')
 ids=r['wood_original_ids'];I=np.searchsorted(ids,r['wood_poly_vertices']);need(np.array_equal(ids[I],r['wood_poly_vertices']),'actual wood face closure')
 return r,[tuple(map(int,I[a:b])) for a,b in zip(r['wood_offsets'][:-1],r['wood_offsets'][1:])],[tuple(map(int,r['terrain_vertices'][a:b])) for a,b in zip(r['terrain_offsets'][:-1],r['terrain_offsets'][1:])]
def attr(me,name,typ,domain,value):
 d=me.attributes.new(name,typ,domain);v=np.asarray(value,dtype='<i4' if typ=='INT' else '<f4');d.data.foreach_set('vector' if typ=='FLOAT_VECTOR' else 'value',v.reshape(-1))
def mesh(col,name,xyz,faces,mats):
 me=bpy.data.meshes.new(name+' Mesh');me.from_pydata(xyz.tolist(),[],faces);me.update();o=bpy.data.objects.new(name,me);col.objects.link(o)
 for m in mats:me.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 return o
def arr(me):a=np.empty(len(me.vertices)*3,dtype='<f4');me.vertices.foreach_get('co',a);return a.reshape(-1,3)
def mesh_check(o,xyz,faces):
 need(np.array_equal(arr(o.data),xyz),'actual source mesh XYZ '+o.name);need([tuple(p.vertices) for p in o.data.polygons]==faces,'actual source mesh polygons '+o.name)
 return {'vertices':len(xyz),'polygons':len(faces),'xyzSHA256':F(xyz,'<f4'),'actualSourceGeometryExact':True}
def read_attr(me,name,typ,size):
 a=np.empty(size,dtype='<i4' if typ=='INT' else '<f4');me.attributes[name].data.foreach_get('vector' if typ=='FLOAT_VECTOR' else 'value',a);return a
def ground_mat():
 G=B/'build_species.py';need(H(G)=='5684c83e5eecf3a60a11aca3bad18e31cc58cdade40827b829024f0326c35c25','actual original shader pin')
 # Exact original authored loam material statements, no source habitat
 # extras or scene work. Actual original terrain geometry from bundle.
 m=ast.parse(G.read_text());nodes=[q for q in m.body if 364<=q.lineno<=382];need(nodes and nodes[0].lineno==364 and nodes[-1].lineno==382,'original ground material block')
 ns={'bpy':bpy,'math':math,'np':np,'bee':False,**{k:getattr(bp,k) for k in ('lin','material','node','link','ramp','texture_noise','shader_detail')}}
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(G),'exec'),ns);return ns['mat']
def set_actor(o,spec):
 k=spec['identity'];o.name='Cercis actual f82 '+k[0]+' '+str(k[1]);o.matrix_world=Matrix(spec['sourceWorldMatrix'].tolist())
 o['sourceOriginalGroup']=k[0];o['sourceOriginalRowIndex']=int(k[1]);o['sourceOriginalBirth']=float(spec['actualActor']['originalActor']['birth']);o['sourceOriginalOpenSpan']=float(spec['actualActor']['actualOriginalOpenSpan']);o['sourceOriginalEnd']=float(spec['actualActor']['originalActor']['end']);o['sourceScope']='Actual original raw f82 fixed specimen; not whole growth animation'
def camera(col,name,eye,target,lens):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);col.objects.link(o);o.location=eye;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_start=.001;d.clip_end=1000.;return o
def key_arrays(me):
 K=me.shape_keys.key_blocks;need(len(K)==2,'actual two original source shape states');v=[]
 for k in K:
  a=np.empty(len(k.data)*3,dtype='<f4');k.data.foreach_get('co',a);v.append(a.reshape(-1,3))
 return v
def check_actors(spec,scene):
 # 4 unique meshes: one common non-target donor plus 3 real corrections.
 expected={};ownership={};rows=[]
 bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get()
 for s in spec:
  k=s['identity'];tag=k if np.any(s['localShift']) or s['sourceRelativeFoldAt82']>0 else 'unchanged-shared'
  o=bpy.data.objects['Cercis actual f82 '+k[0]+' '+str(k[1])]
  need(o['sourceOriginalGroup']==k[0] and o['sourceOriginalRowIndex']==k[1] and o['sourceOriginalBirth']==s['actualActor']['originalActor']['birth'] and o['sourceOriginalOpenSpan']==s['actualActor']['actualOriginalOpenSpan'] and o['sourceOriginalEnd']==s['actualActor']['originalActor']['end'],'exact actor identity and clock readback')
  if tag not in expected:
   O,C,fs,*_=compose(s['actualActor'],s['localShift']);K0,K1=key_arrays(o.data);need(np.array_equal(K0,O) and np.array_equal(K1,C),'exact original/candidate source shape vertices');need([tuple(p.vertices) for p in o.data.polygons]==fs,'actual donor source faces exact');need(len(o.data.color_attributes['Body tint'].data)==len(O),'actual source color point count')
   expected[tag]=(O,C,fs);ownership[tag]=o.data.name
  else:need(o.data.name==ownership[tag],'shared non-target mesh instance')
  O,C,fs=expected[tag];u=s['sourceRelativeFoldAt82'];need(abs(o.data.shape_keys.key_blocks[-1].value-u)<1e-6,'actual source shape weight')
  M=np.asarray(o.matrix_world,dtype=float);want=s['sourceWorldMatrix'];local=(1-u)*O.astype(float)+u*C.astype(float);world=local@want[:3,:3].T+want[:3,3]
  ev=o.evaluated_get(dep);me=ev.to_mesh()
  try:
   q=arr(me).astype(float)@M[:3,:3].T+M[:3,3];need(q.shape==world.shape,'actual evaluated source vertex count');error=float(np.max(np.linalg.norm(q-world,axis=1)));need(error<4e-6,'actual original source rest world pose tolerance')
  finally:ev.to_mesh_clear()
  rows.append({'identity':list(k),'actualEvaluatedWorldMaxErrorM':error,'actualSourceRelativeFold':u,'actualMeshDataName':o.data.name,'actualBasisSHA256':F(O,'<f4'),'actualAlternateSHA256':F(C,'<f4')})
 need(len(expected)==4 and len(rows)==40,'actual bounded actor/donor count')
 return rows
def main():
 p=argparse.ArgumentParser();p.add_argument('--operation',choices=('author','stock'),required=True);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--source-receipt',type=Path,required=True);p.add_argument('--blend',type=Path,required=True);p.add_argument('--report',type=Path,required=True);args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 need(bpy.app.version[:3]==(4,3,2) and not args.report.exists(),'exact installed runtime and fresh receipt');r,wf,tf=load(args.bundle,args.source_receipt);spec=plan();scene=bpy.context.scene
 if args.operation=='author':
  need(not args.blend.exists(),'fresh additive native output only');bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;c=bpy.data.collections.new('Actual raw f82 young Redbud source specimen');scene.collection.children.link(c)
  woodmat=[SA.age_aware_bark('rising-sun-redbud',i) for i in (0,1)];soilmat=ground_mat();leafmat=SA.leaf_shader(False,1,True)
  wood=mesh(c,'Redbud actual original raw f82 active wood',r['wood_xyz'],wf,woodmat);terrain=mesh(c,'Original authored Redbud source ground',r['terrain_xyz'],tf,[soilmat]);wood.data.polygons.foreach_set('material_index',r['wood_material'])
  for name,typ,domain,key in (('Original source vertex ID','INT','POINT','wood_original_ids'),('Original source face ID','INT','FACE','wood_face_ids'),('Bark maturation starts at','FLOAT','POINT','bark_start'),('Bark maturation span','FLOAT','POINT','bark_span'),('Bark root tissue weight','FLOAT','POINT','bark_root'),('Bark local axial grain coordinates','FLOAT_VECTOR','POINT','bark_current_axial')):attr(wood.data,name,typ,domain,r[key])
  wood['scope']='Actual original raw f82 wood, original exact station age fields, current raw f82 local axial grain not historical mature axial grain.'
  shared=None
  for s in spec:
   k=s['identity'];target=np.any(s['localShift']) or s['sourceRelativeFoldAt82']>0
   if target or shared is None:
    o=make_actor_source(s,bp.Soup,c,leafmat,Matrix,bp.lin,SA.slightly);set_actor(o,s)
    if not target:shared=o
   else:
    o=bpy.data.objects.new('Young shared source leaf',shared.data);c.objects.link(o);set_actor(o,s)
  scene.frame_start=scene.frame_end=82;scene.frame_set(82);bpy.context.view_layer.update()
  active=r['wood_xyz'][np.unique(np.searchsorted(r['wood_original_ids'],r['wood_poly_vertices']))];lo=active.min(0);hi=active.max(0);center=(lo+hi)*.5
  # Source-informed framing, whole raw active geometry; fixed camera
  # excludes distant ground bounds and uncomputed dormant rows.
  extent=float(np.linalg.norm(hi-lo));eye=center+np.array((.66,-1.,.36))*extent*1.6;scene.camera=camera(c,'Whole actual young specimen portrait',eye,center,48)
  for k,title,d in ((('juvenile leaf',1),'Actual stem juvenile leaf long petiole',.27),(('juvenile node leaf',15),'Actual primary branch cordate leaf seating',.25),(('juvenile node leaf',73),'Actual emerging folded node leaf macro',.035)):
   s=next(v for v in spec if v['identity']==k);P=s['sourceWorldMatrix'][:3,3];N=np.asarray(s['actualActor']['actualPhysicalHostOutward']);target=P+(s['sourceWorldMatrix'][:3,1]*.06);eye=target+N*d+np.array((0,0,d*.36));camera(c,title,eye,target,78)
  sun=bpy.data.lights.new('Neutral daylight Sun','SUN');so=bpy.data.objects.new(sun.name,sun);c.objects.link(so);so.rotation_euler=(.62,-.4,-.55);sun.energy=2.2;sun.angle=.18
  scene.world=bpy.data.worlds.new('Neutral diffuse daylight');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.63,.72,.82,1.);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.55
  scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=32;scene.render.resolution_x=640;scene.render.resolution_y=900;scene.render.resolution_percentage=100
  scene['scope']='RAW ORIGINAL f82 YOUNG SOURCE SPECIMEN ONLY — 40 actual leaf source poses and original raw wood, original terrain. No full lifecycle, grass, mature optics, or V7 corrected native.'
  scene['source bundle sha256']=SOURCE_BUNDLE;scene['source receipt sha256']=SOURCE_RECEIPT
 else:
  need(Path(bpy.data.filepath).resolve()==args.blend.resolve(),'actual independent reopened specimen');wood=bpy.data.objects['Redbud actual original raw f82 active wood'];terrain=bpy.data.objects['Original authored Redbud source ground'];need(scene.frame_current==82 and scene.frame_start==82 and scene.frame_end==82 and scene['source bundle sha256']==SOURCE_BUNDLE,'exact bounded scene scope')
 woodr=mesh_check(wood,r['wood_xyz'],wf);terr=mesh_check(terrain,r['terrain_xyz'],tf)
 for name,typ,key in (('Original source vertex ID','INT','wood_original_ids'),('Original source face ID','INT','wood_face_ids'),('Bark maturation starts at','FLOAT','bark_start'),('Bark maturation span','FLOAT','bark_span'),('Bark root tissue weight','FLOAT','bark_root'),('Bark local axial grain coordinates','FLOAT_VECTOR','bark_current_axial')):
  expect=r[key].reshape(-1);need(np.array_equal(read_attr(wood.data,name,typ,len(expect)),expect),'actual native source attr '+name)
 mat=np.empty(len(wf),dtype='<i4');wood.data.polygons.foreach_get('material_index',mat);need(np.array_equal(mat,r['wood_material']),'actual original source material index')
 actors=check_actors(spec,scene);need(len([o for o in scene.objects if o.type=='MESH'])==42 and len([o for o in scene.objects if o.type=='CAMERA'])==4 and not bpy.data.libraries and all(im.source=='GENERATED' for im in bpy.data.images),'actual native source object count/resources')
 if args.operation=='author':bpy.ops.wm.save_as_mainfile(filepath=str(args.blend),compress=True,check_existing=False)
 report={'kind':'Distinct actual raw f82 young Redbud source specimen '+args.operation,'sourceBundleSHA256':SOURCE_BUNDLE,'sourceReceiptSHA256':SOURCE_RECEIPT,'nativeSceneSHA256':H(args.blend),'nativeSceneBytes':args.blend.stat().st_size,'blenderVersion':bpy.app.version_string,'wood':woodr,'terrain':terr,'actualActorRows':actors,'actualIndependentReopen':args.operation=='stock','actualNativeAuthor':args.operation=='author','actualSourceFrame':82,'actualActorCount':len(actors),'actualMaxNativeWorldVertexErrorM':max(r['actualEvaluatedWorldMaxErrorM'] for r in actors),'wholeMaster':False,'executedBeautyFrames':0,'artAccepted':False}
 args.report.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('REDBUD_F82_YOUNG_NATIVE',args.operation,H(args.report),flush=True)
if __name__=='__main__':main()
