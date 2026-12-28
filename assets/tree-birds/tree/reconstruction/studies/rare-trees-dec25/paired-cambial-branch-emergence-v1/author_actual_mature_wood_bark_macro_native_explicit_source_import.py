"""Root-coordinated distinct actual mature lower bark macro wood-only source. Real geometric relief + source tissue pigment, original full wood shape; no foliage or full-tree artistic acceptance. Native author/reopen only, no render launch in this file."""
import argparse,json,hashlib,sys,math
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;G=D.parent/'ginkgo-visible-root-taper-v4'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def pin(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'actual exact source '+p.name);return p
def dig(v,t='<f4'):return hashlib.sha256(np.ascontiguousarray(v,dtype=t).tobytes()).hexdigest()
def coll(s,n):c=bpy.data.collections.new(n);s.collection.children.link(c);return c
def packed(c,n,V,off,flat,roles,mat):
 m=bpy.data.meshes.new(n);m.vertices.add(len(V));m.loops.add(len(flat));m.polygons.add(len(roles));m.vertices.foreach_set('co',np.ascontiguousarray(V,np.float32).reshape(-1));m.loops.foreach_set('vertex_index',flat);m.polygons.foreach_set('loop_start',off[:-1]);m.polygons.foreach_set('loop_total',np.diff(off).astype(np.int32));
 for i in range(int(roles.max())+1):m.materials.append(mat)
 m.polygons.foreach_set('material_index',roles);m.polygons.foreach_set('use_smooth',np.ones(len(roles),bool));m.update(calc_edges=True);o=bpy.data.objects.new(n,m);c.objects.link(o);return o
def array(o):
 m=o.data;v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);r=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('material_index',r);n=np.empty(len(r),np.int32);m.polygons.foreach_get('loop_total',n);off=np.r_[0,np.cumsum(n,dtype=np.int32)];f=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',f);return v.reshape(-1,3),off,f,r
def field(m,n,a):x=m.attributes.new(n,'FLOAT_VECTOR'if a.ndim==2 else 'FLOAT','POINT');x.data.foreach_set('vector'if a.ndim==2 else 'value',a.reshape(-1))
def read(m,n,a):x=np.empty(a.shape,np.float32);m.attributes[n].data.foreach_get('vector'if a.ndim==2 else 'value',x.reshape(-1));return x
def shade():
 m=bpy.data.materials.new('Actual living mature cortex source, physical furrow relief');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');
 for attr,inp,output in [('PigmentLinear','Base Color','Vector'),('Roughness','Roughness','Fac')]:
  o=n.new('ShaderNodeAttribute');o.attribute_name='source_'+attr; l.new(o.outputs[output],p.inputs[inp])
 tex=n.new('ShaderNodeTexCoord');sys.path.insert(0,str(G));pin(G/'ginkgo_dec28_actual_primary_grain_projector_native_nodes.py','4606c8cb7938a790dea652b9f0b38ed95faf90871e322608b12fd42b56ad079e');from ginkgo_dec28_actual_primary_grain_projector_native_nodes import make_grain_projection
 # Source fields are renamed to graph's exact sign-invariant projector contract.
 along,cross=make_grain_projection(n,l,tex.outputs['Object']);x=n.new('ShaderNodeVectorMath');x.operation='SCALE';l.new(cross,x.inputs[0]);x.inputs['Scale'].default_value=300.;y=n.new('ShaderNodeVectorMath');y.operation='SCALE';l.new(along,y.inputs[0]);y.inputs['Scale'].default_value=75.;z=n.new('ShaderNodeVectorMath');z.operation='ADD';l.new(x.outputs['Vector'],z.inputs[0]);l.new(y.outputs['Vector'],z.inputs[1]);q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=1.;q.inputs['Detail'].default_value=2.;l.new(z.outputs['Vector'],q.inputs['Vector']);b=n.new('ShaderNodeBump');distance=n.new('ShaderNodeAttribute');distance.attribute_name='source_FineMicrograinDistance';l.new(distance.outputs['Fac'],b.inputs['Distance']);b.inputs['Strength'].default_value=.30;l.new(q.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal']);return m

def land(x,y):return .008*math.cos(.71*x+.48*y)-.008+.026*math.sin(.14*x)*math.sin(.12*y)-.016*(1-math.exp(-.22*(x*x+y*y)))
def attrname(k):return {'GrainProjectorDiagonal':'source_grain_projector_diag','GrainProjectorOffDiagonal':'source_grain_projector_offdiag'}.get(k,'source_'+k)
def main():
 p=argparse.ArgumentParser();p.add_argument('--mode',choices=('author','reopen'),required=True);p.add_argument('--species',choices=('ginkgo','sweetgum'),required=True)
 for n in ('workspace','master','receipt'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--master-sha');a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(not a.receipt.exists(),'fresh actual macro source receipt');W=a.workspace;sp=a.species
 if sp=='ginkgo':
  sys.path.insert(0,str(D));expected_module=pin(D/'compose_actual_mature_wood_bark_patch_native_source.py','bffe0abbea9712e182aebb75f66815770c08c44b247a8f2d528be1bce62303e9')
  import compose_actual_mature_wood_bark_patch_native_source as source_module
  need(Path(source_module.__file__).resolve()==expected_module,'actual pinned source module resolved');compose,manifest=source_module.compose,source_module.manifest
  comp=pin(G/'Ginkgo-Dec28-Actual-Mature-Wood-Bark-Native-Source-Composition.json','08ab786821cca115ff01a5b02439173e1d648dfffac244dfdc0935125d51d03b');gc=W/'ginkgo-dec28-v3-cache-cold';me=pin(G/'Ginkgo-Dec28-Actual-0345-Original-Yard-Meadow-Source.json','a4dca2b01eac9bfc2b9e27bedd1afd54c7fab620433755a23cb8de39ef4a6944');prior=pin(W/'ginkgo-dec28-young236-native-v3-author'/'actual-autumn-gold-young236-v3.blend','ffd4c0a6978f4b1b839b0d5c3a0d6ec43a952ef32c9eb4335de542df1ee513f3')
 else:
  sys.path.insert(0,str(D));expected_module=pin(D/'compose_actual_mature_wood_bark_patch_native_source_sweetgum_pin_v2.py','14ae381ace421427999eb25aa8dbb1f87f9e3efd0bf174aadb609ee06b74eef2')
  import compose_actual_mature_wood_bark_patch_native_source_sweetgum_pin_v2 as source_module
  need(Path(source_module.__file__).resolve()==expected_module,'actual pinned source module resolved');compose,manifest=source_module.compose,source_module.manifest
  comp=pin(D/'Sweetgum-Dec28-Actual-Mature-Wood-Bark-Native-Source-Composition.json','9e222a94e90e7093b1f346306cf25a9430dcfc4d02286d90f6c3683fd87189ec');gc=W/'sweetgum-dec28-cold-source'/'geometry';me=pin(D/'Sweetgum-Dec28-Actual-0345-Original-Yard-Meadow-Source.json','3ba087167c6e780b15f69d666c5cb3fa0022a7e579f2007a1e2e3a27a34a56e5');prior=pin(W/'sweetgum-dec28-native-static-0236-v6-author'/'actual-sweetgum-juvenile-v6.blend','758d979146c5b1d279756d2fe7e214ac7fcd8ed4807be5ceb912c265b1abdaec')
 x=compose(sp,W);need(manifest(*x,sp)==json.loads(comp.read_bytes()),'actual exact complete distinct source composition');V,off,f,roles,fid,fields,nv,nnew=x;del x;grid=json.loads(me.read_bytes())['true_source_ground_grid_axes_m'];N=len(grid);terrain_v=np.asarray([(x,y,land(x,y))for y in grid for x in grid],np.float32);terrain_f=[(y*N+x,y*N+x+1,(y+1)*N+x+1,(y+1)*N+x)for y in range(N-1)for x in range(N-1)]
 if a.mode=='reopen':pin(a.master,a.master_sha);bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;need(s['actual_source_age']==1. and s['actual_scope']=='wood only mature bark macro, no full tree or foliage acceptance','actual exact wood-only source')
 else:
  need(not a.master.exists() and not a.master_sha,'fresh master only');bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.name=f'{sp.title()} actual mature woody bark macro | source 1.0';s['actual_source_age']=1.;s['actual_scope']='wood only mature bark macro, no full tree or foliage acceptance';tree=coll(s,'Actual complete mature source wood and refined bark band');ground=coll(s,'Exact original terrain');cameras=coll(s,'Physical inspection cameras');wood=packed(tree,'Actual source mature wood with true relief patch',V,off,f,roles,shade());
  for k,q in fields.items():field(wood.data,attrname(k),q)
  ft=wood.data.attributes.new('original_source_face_lineage','INT','FACE');ft.data.foreach_set('value',fid)
  m=bpy.data.meshes.new('Actual original source terrain');m.from_pydata(terrain_v.tolist(),[],terrain_f);m.update();mat=bpy.data.materials.new('Original source loam neutral');mat.diffuse_color=(.17,.135,.085,1.);m.materials.append(mat);o=bpy.data.objects.new('Actual original source terrain',m);ground.objects.link(o)
  md=json.loads((gc/'Source-Geometry-Metadata.json').read_bytes());dd=np.fromfile(gc/'Dense-Vertex-Map.i32le','<i4');qq=md['axes'][0];ring=dd[:qq['rings']*qq['sides']].reshape(qq['rings'],qq['sides']);pts=V[ring[10][ring[10]>=0]].astype(float);center=pts.mean(0);R=float(np.median(np.linalg.norm(pts-center,axis=1)));direc=np.array((.71,-.70,0.12));direc=direc/np.linalg.norm(direc);macro_target=center+direc*R;macro_pos=macro_target+direc*.74
  for label,pos,target,lens in [('Mature bark physical macro',macro_pos,macro_target,85),('Mature lower bark context',center+direc*2.8,center,58),('Whole mature wood only',(16.,-19.,10.),(0.,0.,float(V[:,2].max())*.5),45)]:
   cam=bpy.data.cameras.new(label);cam.lens=lens;cam.clip_start=.005;cam.clip_end=420.;ob=bpy.data.objects.new(label,cam);cameras.objects.link(ob);ob.location=pos;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
   if label=='Mature bark physical macro':s.camera=ob
  world=bpy.data.worlds.new('Soft actual woodland daylight');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.74,.79,.86,1.);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.43;s.world=world;l=bpy.data.lights.new('Soft raking natural daylight','AREA');l.energy=180.;l.shape='DISK';l.size=3.;ob=bpy.data.objects.new(l.name,l);ground.objects.link(ob);ob.location=macro_target+np.array((2.4,-1.1,3.2));ob.rotation_euler=(Vector(macro_target)-ob.location).to_track_quat('-Z','Y').to_euler();s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=16;s.cycles.use_denoising=False;s.render.resolution_x=540;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.threads_mode='FIXED';s.render.threads=2;bpy.context.view_layer.update()
 wood=s.objects['Actual source mature wood with true relief patch'];v0,o0,f0,r0=array(wood);need(np.array_equal(v0,V)and np.array_equal(o0,off)and np.array_equal(f0,f)and np.array_equal(r0,roles),'actual native woody patch all source vertices and topology exact');rr=np.empty(len(fid),np.int32);wood.data.attributes['original_source_face_lineage'].data.foreach_get('value',rr);need(np.array_equal(rr,fid),'actual native exact original source face lineage')
 for k,q in fields.items():need(np.array_equal(q,read(wood.data,attrname(k),q)),'actual native exact source tissue material attribute '+k)
 mat=wood.data.materials[0];nodes=mat.node_tree.nodes;attr={n.attribute_name for n in nodes if n.bl_idname=='ShaderNodeAttribute'};need({'source_PigmentLinear','source_Roughness','source_FineMicrograinDistance','source_grain_projector_diag','source_grain_projector_offdiag'}<=attr,'actual native physical tissue field source nodes')
 terrain=s.objects['Actual original source terrain'];tv,to,tf,tr=array(terrain);need(np.array_equal(tv,terrain_v)and np.array_equal(tf,np.asarray(terrain_f,np.int32).reshape(-1)),'actual unchanged native source terrain');md=json.loads((gc/'Source-Geometry-Metadata.json').read_bytes());dd=np.fromfile(gc/'Dense-Vertex-Map.i32le','<i4');bvh=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());roots=[]
 for q in md['axes'][1:8]:
  k=md['offset'][q['id']];tip=dd[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides'])[-1];p=[]
  for i in tip:
   x,y,z=V[i];h=bvh.ray_cast(Vector((float(x),float(y),2.)),Vector((0,0,-1)),4.);need(h[0] is not None,'actual original terrain root ray');p.append(float(z)-float(h[0].z))
  need(max(p)<0,'actual separate native root tip below terrain');roots.append({'source_root':q['id'],'actual_native_tip_max_grade_m':max(p)})
 if a.mode=='author':bpy.ops.wm.save_as_mainfile(filepath=str(a.master),compress=True)
 need(a.master.exists()and 1024<a.master.stat().st_size<80_000_000,'actual bounded source wood macro master');res={'schema':'anuxeve.rare_trees.dec28.actual_mature_wood_bark_macro_native','mode':a.mode,'species':sp,'master_sha256':sha(a.master),'master_bytes':a.master.stat().st_size,'source_composition_sha256':sha(comp),'actual_earlier_native_master_sha256':sha(prior),'proof':{'actual_native_wood_geometry_sha256':dig(v0),'actual_native_face_offsets_sha256':dig(o0,'<i4'),'actual_native_face_indices_sha256':dig(f0,'<i4'),'actual_native_source_face_lineage_sha256':dig(rr,'<i4'),'actual_native_source_fields':{k:dig(v)for k,v in fields.items()},'actual_native_source_wood_vertices':len(v0),'actual_native_source_wood_faces':len(r0),'actual_native_source_bark_new_points':nnew,'actual_native_root_tip_rows':roots,'actual_native_terrain_sha256':dig(tv)},'scope':'Actual mature wood-only native macro candidate with source geometry, patch, material fields and terrain. No full canopy/foliage, no render, full contact or lifecycle/artistic acceptance.'};a.receipt.open('x').write(json.dumps(res,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
