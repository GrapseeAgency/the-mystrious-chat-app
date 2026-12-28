"""Distinct editable native f18 Fagus root-base study. Actual source arrays
already qualified in compact source scope. No full master/foliage/biology,
no rendering, no old native modification. Separate fresh author and
independent native readback operations. Invoked only by bounded parent."""
from pathlib import Path
import argparse,ast,hashlib,json,sys,math
import numpy as np
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
B=HERE.parent/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src'
PINS={B/'species_anatomy.py':'94585e800745fd2baf2a07361d44dc8b1a7d68a6e8eef0475aad3045642c032f',B/'botanical_primitives.py':'aa90b63b0c5043659802658f07b4a1944a42bce4daabec548bbc709c244232b6',B/'build_species.py':'5cd10de6f4a7028f0d0068aba9465d69ed3b14199291c0caaf8c2e7c1b13ae85',B/'bark_age_fields.py':'5020e0f34f335609c20f131694937b03452b460a7cc1d39760d22c1b5c2ff3b9'}
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def F(a,d):return hashlib.sha256(np.asarray(a,dtype=d).tobytes()).hexdigest()
def need(c,s):
 if not c:raise RuntimeError(s)
def read_source(bundle,receipt):
 need(H(bundle)=='06bc16d7b594ce3dcd46b0fe5c251f4f9bda23f121edc2e9d6a062e9fefd7e02' and H(receipt)=='b5b432d75ef5c399bd2664fab71cffb787508358ad642ef5cf9111fcf68b7419','exact actual f18 source bundle required')
 q=json.loads(receipt.read_text())
 with np.load(bundle,allow_pickle=False) as d:r={k:d[k] for k in d.files}
 for key,typ,field in (('wood_xyz','<f4','actualWoodXYZSHA256'),('wood_original_vertex_ids','<i8','actualWoodOriginalIDsSHA256'),('wood_original_face_ids','<i8','actualWoodFaceIDsSHA256'),('wood_polygon_offsets','<i8','actualWoodOffsetsSHA256'),('wood_original_polygon_vertices','<i8','actualWoodFacesSHA256'),('wood_root_tissue_weight','<f4','actualRootMixSHA256'),('terrain_xyz','<f4','terrainXYZSHA256'),('terrain_polygon_offsets','<i8','terrainOffsetsSHA256'),('terrain_polygon_vertices','<i8','terrainFacesSHA256')):
  need(F(r[key],typ)==q[field],'exact source array '+key)
 return q,r
def faces(offset,flat):return [tuple(map(int,flat[a:b])) for a,b in zip(offset[:-1],offset[1:])]
def source_mats():
 # Use exact original young-exterior function and original terrain shader
 # statements, not import unrelated donor factory. The old-bark maturity
 # factor is analytically zero on ALL actual level0 source rows at f18.
 sys.path.insert(0,str(B));import botanical_primitives as bp
 ns={'bpy':bpy,'math':math,'np':np,'bee':True,**{k:getattr(bp,k) for k in ('lin','material','node','link','ramp','texture_noise','shader_detail')}}
 m=ast.parse((B/'species_anatomy.py').read_text());members=[n for n in m.body if isinstance(n,ast.FunctionDef) and n.name in ('bark','age_aware_bark')];need(len(members)==2,'exact original material functions')
 exec(compile(ast.Module(body=members,type_ignores=[]),str(B/'species_anatomy.py'),'exec'),ns)
 wood=ns['age_aware_bark']('copper-beech',0)
 m=ast.parse((B/'build_species.py').read_text());members=[n for n in m.body if 453<=n.lineno<=466]
 need(members and members[0].lineno==453 and members[-1].lineno==466,'exact original ground shader block')
 exec(compile(ast.Module(body=members,type_ignores=[]),str(B/'build_species.py'),'exec'),ns)
 return wood,ns['mat']
def attr(me,name,typ,domain,values):
 a=me.attributes.new(name,typ,domain);a.data.foreach_set('value',np.asarray(values,dtype='<i4' if typ=='INT' else '<f4'))
def mesh(name,xyz,polys,mat,col):
 me=bpy.data.meshes.new(name+' Mesh');me.from_pydata(xyz.tolist(),[],polys);me.update()
 ob=bpy.data.objects.new(name,me);col.objects.link(ob);me.materials.append(mat)
 for p in me.polygons:p.use_smooth=True
 return ob
def camera(col,name,eye,target,lens):
 data=bpy.data.cameras.new(name);ob=bpy.data.objects.new(name,data);col.objects.link(ob);ob.location=eye;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler();data.lens=lens;data.clip_start=.001;data.clip_end=5.;return ob
def verify_mesh(ob,expected_xyz,expected_faces,expected_ids=None,expected_fids=None):
 me=ob.data;p=np.empty(len(me.vertices)*3,dtype='<f4');me.vertices.foreach_get('co',p);p=p.reshape(-1,3)
 need(np.array_equal(p,expected_xyz),'actual native source coordinates changed '+ob.name)
 native_faces=[tuple(v.vertices) for v in me.polygons];need(native_faces==expected_faces,'actual native original polygon order differs')
 if expected_ids is not None:
  def read(name,n):
   d=np.empty(n,dtype='<i4');me.attributes[name].data.foreach_get('value',d);return d
  need(np.array_equal(read('Original source vertex ID',len(p)),expected_ids),'actual native original vertex IDs changed')
  need(np.array_equal(read('Original source face ID',len(native_faces)),expected_fids),'actual native original face IDs changed')
 return {'actualVertices':len(p),'actualPolygons':len(native_faces),'actualXYZSHA256':F(p,'<f4'),'actualSourceGeometryExact':True}
def main():
 p=argparse.ArgumentParser();p.add_argument('--operation',choices=('author','stock'),required=True);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--source-receipt',type=Path,required=True);p.add_argument('--blend',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 need(bpy.app.version[:3]==(4,3,2),'distinct installed runtime mismatch')
 for path,h in PINS.items():need(H(path)==h,'exact original shader source pin')
 need(not a.report.exists(),'new native receipt only')
 q,r=read_source(a.bundle,a.source_receipt);woodids=r['wood_original_vertex_ids'];remap=np.full(221272,-1,int);remap[woodids]=np.arange(len(woodids))
 v=remap[r['wood_original_polygon_vertices']];need((v>=0).all(),'original native input polygon closure')
 wf=faces(r['wood_polygon_offsets'],v);tf=faces(r['terrain_polygon_offsets'],r['terrain_polygon_vertices'])
 scene=bpy.context.scene
 if a.operation=='author':
  need(not a.blend.exists(),'new native output only')
  bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
  col=bpy.data.collections.new('Copper f18 actual root and central stem — source specimen only');scene.collection.children.link(col)
  woodmat,soilmat=source_mats();wood=mesh('Copper f18 actual active stem + seven root axes',r['wood_xyz'],wf,woodmat,col);soil=mesh('Original actual triangulated source terrain',r['terrain_xyz'],tf,soilmat,col)
  attr(wood.data,'Original source vertex ID','INT','POINT',woodids);attr(wood.data,'Original source face ID','INT','FACE',r['wood_original_face_ids']);attr(wood.data,'Bark root tissue weight','FLOAT','POINT',r['wood_root_tissue_weight'])
  # Current-frame-only equivalent of actual source bark maturity. Every
  # original active level0 axis gives start>=25; f18 old weight zero.
  # Do NOT imply genuine chronological per-station field reconstruction.
  attr(wood.data,'Bark maturation starts at','FLOAT','POINT',np.full(len(woodids),25.,dtype='<f4'));attr(wood.data,'Bark maturation span','FLOAT','POINT',np.full(len(woodids),139.,dtype='<f4'))
  wood['scope']='Exact V6 active f18 original indexed stem and roots. No foliage or mature geometry.'
  wood['material scope']='Original source juvenile exterior shader at f18; exact root-tissue mix, zero old factor proven analytically; no full age field claimed.'
  scene.frame_start=scene.frame_end=18;scene.frame_set(18)
  scene.camera=camera(col,'Root00-root01 actual basal junction macro',(0.18,0.23,0.105),(0.006,0.012,0.015),78)
  camera(col,'Opposite root01-root02 separation macro',(-0.16,0.23,0.12),(0.006,0.012,0.015),78)
  sun=bpy.data.lights.new('Neutral daylight study Sun','SUN');s=bpy.data.objects.new(sun.name,sun);col.objects.link(s);s.rotation_euler=(0.62,-0.40,-0.55);sun.energy=2.2;sun.angle=.18
  scene.world=bpy.data.worlds.new('Neutral overcast fill');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.63,.72,.82,1.);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.55
  scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=32;scene.render.resolution_x=640;scene.render.resolution_y=800;scene.render.resolution_percentage=100
  scene['scope']='COLD F18 ROOT-BASE STUDY ONLY — real source wood and source terrain; no plant lifecycle, foliage, grass, runtime or original native master.'
  scene['source bundle sha256']=H(a.bundle);scene['source receipt sha256']=H(a.source_receipt)
  need(not list(bpy.data.images) or all(im.source=='GENERATED' for im in bpy.data.images),'no external image resources')
  woodr=verify_mesh(wood,r['wood_xyz'],wf,woodids,r['wood_original_face_ids']);soilr=verify_mesh(soil,r['terrain_xyz'],tf)
  bpy.ops.wm.save_as_mainfile(filepath=str(a.blend),compress=True,check_existing=False)
 else:
  need(Path(bpy.data.filepath).resolve()==a.blend.resolve(),'independent reopened specimen required')
  wood=bpy.data.objects['Copper f18 actual active stem + seven root axes'];soil=bpy.data.objects['Original actual triangulated source terrain']
  need(scene.frame_current==18 and scene.frame_start==18 and scene.frame_end==18 and scene['source bundle sha256']==H(a.bundle),'actual native fixed source frame/scope')
  woodr=verify_mesh(wood,r['wood_xyz'],wf,woodids,r['wood_original_face_ids']);soilr=verify_mesh(soil,r['terrain_xyz'],tf)
  for key,n in [('Bark root tissue weight',r['wood_root_tissue_weight']),('Bark maturation starts at',np.full(len(woodids),25.,dtype='<f4')),('Bark maturation span',np.full(len(woodids),139.,dtype='<f4'))]:
   v=np.empty(len(woodids),dtype='<f4');wood.data.attributes[key].data.foreach_get('value',v);need(np.array_equal(v,n),'actual native study young material attribute mismatch '+key)
  need(len([o for o in scene.objects if o.type=='MESH'])==2 and len([o for o in scene.objects if o.type=='CAMERA'])==2,'actual native source study object scope')
  need(not bpy.data.libraries and all(im.source=='GENERATED' for im in bpy.data.images),'actual no external native dependencies')
 report={'kind':'Distinct native Copper f18 root-base '+a.operation,'sourceBundleSHA256':H(a.bundle),'sourceReceiptSHA256':H(a.source_receipt),'nativeSceneSHA256':H(a.blend),'nativeSceneBytes':a.blend.stat().st_size,'blenderVersion':bpy.app.version_string,'wood':woodr,'terrain':soilr,'actualNativeAuthor':a.operation=='author','actualIndependentReopen':a.operation=='stock','actualSourceFrame':18,'wholeMaster':False,'executedBeautyFrames':0,'artAccepted':False}
 a.report.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('COPPER_BASE_NATIVE',a.operation,H(a.report),flush=True)
if __name__=='__main__':main()
