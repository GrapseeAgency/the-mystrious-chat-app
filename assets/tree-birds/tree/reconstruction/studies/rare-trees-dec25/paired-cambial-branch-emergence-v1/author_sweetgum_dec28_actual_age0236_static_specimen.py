"""New editable static .236 Sweetgum native specimen only. Complete actual
source wood coordinates/topology, all summer-visible original anatomical
leaf actors; source ground formula sampled into a new actual native terrain.
Not historical master, complete lifecycle or visual approval. No render."""
import argparse,hashlib,json,sys,math
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parent
AGE=.236;YEAR=.5
BASE='6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb'
KEY='8c9d2a0bf638e9a118428509cf1aa3ba7d41170c4458652642148d4c04536235'
STAGE='90be7489da8dcb5c5b2dd5763491ea86b28f24059553744da936e503ddde91bb'
BARK='608278db77b4e19b77473f2577f994232822e31ecf044a4c2229ae3256fa7240'
TAPER='80cc3b1cbaeed28c9b0a82fb8ee1f1a6494c26fb8d400b0d2d157e4d4fd25acc'
GRADE='4b70f13c54648c95ce08d86ee2acf5c69b2212baec477d19dba872124c1cce4e'
def need(q,m):
 if not q:raise RuntimeError(m)
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def pinned(p,h):need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact bounded input '+p.name);return p
def manifest(dir,name,h,field):
 j=json.loads(pinned(dir/name,h).read_bytes());rows=j[field]
 for n,r in rows.items():
  p=pinned(dir/n,r['sha256']);need(p.stat().st_size==r['bytes'],'exact member length '+n)
 return j
def source(base,key):
 st=base/'stage';g=base/'geometry';b=base/'bark'
 manifest(st,'source-stage-manifest.json',STAGE,'files');j=manifest(g,'Reconstructed-Cambial-Source-Cache.json',BASE,'members');manifest(b,'Reconstructed-Living-Bark-Source.json',BARK,'members')
 need(sha(ROOT/'Sweetgum-Dec28-Actual-Juvenile-Taper-Age0236-Source-Candidate.json')==TAPER and sha(ROOT/'Sweetgum-Dec28-Actual-Age0236-Taper-Local-Wood-And-Root-Grade-Screen.json')==GRADE,'exact actual source positive narrow screen')
 V=np.fromfile(pinned(key,KEY),dtype='<f4').reshape(-1,3);need(V.shape==(290461,3) and np.isfinite(V).all(),'actual full source key')
 off=np.fromfile(g/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(g/'Face-Indices.i32le',dtype='<i4');roles=np.fromfile(g/'Face-Material-Roles.i32le',dtype='<i4')
 need(len(off)==308410 and len(roles)==308409 and int(flat.min())==0 and int(flat.max())==len(V)-1,'actual full source topology')
 leaves,repro=json.loads((g/'Original-Organ-Rows.json').read_bytes());meta=json.loads((g/'Source-Geometry-Metadata.json').read_bytes());d=np.fromfile(g/'Dense-Vertex-Map.i32le',dtype='<i4')
 mask=np.zeros(len(V),np.float32)
 for q in meta['axes'][:8]:
  if q['order']!=-1:continue
  ids=np.r_[d[meta['offset'][q['id']]:meta['offset'][q['id']]+q['rings']*q['sides']],*[d[x:x+q['sides']] for x in meta['collar_offsets'][q['id']]]];mask[ids[ids>=0]]=1.
 k=meta['axes'][0];n=meta['offset'][0]
 for i,w in enumerate((1.,.88,.58,.25)):
  ids=d[n+i*k['sides']:n+(i+1)*k['sides']];mask[ids[ids>=0]]=w
 return st,b,V,off,flat,roles,leaves,mask
def smooth(x,l,h):
 t=max(0.,min(1.,(x-l)/(h-l)));return t*t*(3-2*t)
def leaf_rows(V,leaves,c):
 out=[]
 for r in leaves:
  z=float(V[r['host'],2]);early=1.-smooth(AGE,.30,.50) if r['spur']==-1 else smooth(AGE,r['age'],r['age']+.071)*smooth(z,.055,.175)
  bud=c['flush']+r['phase']*c['flush_spread'];scale=r['scale']*early*smooth(YEAR,bud,bud+.068)
  if scale<=.018:continue
  # Existing organ GN summer rest angle at wind-neutral rather than animated t.
  out.append((r,float(scale)))
 return out
def actual_mesh_rows(o):
 m=o.data;v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v)
 a=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('loop_total',a);off=np.r_[0,np.cumsum(a,dtype=np.int32)]
 f=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',f);mat=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('material_index',mat)
 return v.reshape(-1,3),off,f,mat
def field(m,name,a,kind='FLOAT'):
 at=m.attributes.new(name,kind,'POINT');at.data.foreach_set('vector' if kind=='FLOAT_VECTOR' else 'value',a.reshape(-1))
def geometry_proof(s,V,off,flat,roles,expected_leaves,mask):
 wood=s.objects['Exact recovered Sweetgum wood .236'];v,o,f,r=actual_mesh_rows(wood)
 need(np.array_equal(v,V) and np.array_equal(o,off) and np.array_equal(f,flat) and np.array_equal(r,roles),'actual native exact material coordinates, mesh topology and roles')
 terrain=s.objects['Actual continuous native source loam'];de=bpy.context.evaluated_depsgraph_get();tree=BVHTree.FromObject(terrain,de)
 near=np.flatnonzero(mask>0);vals=[]
 at=wood.data.attributes['grade_distance_m'];dis=np.empty(len(V),np.float32);at.data.foreach_get('value',dis)
 for i in near:
  hit=tree.ray_cast(Vector((float(V[i,0]),float(V[i,1]),2.)),Vector((0.,0.,-1.)),4.)
  need(hit[0] is not None,'actual native terrain hit at every root/basal tag')
  z=float(V[i,2]-hit[0].z);need(abs(z-dis[i])<2.e-6,'actual independently measured terrain grade at each root point');vals.append(z)
 rows=[]
 for r,scale in expected_leaves:
  ob=s.objects['Original leaf %05d'%r['index']];need(ob['source_host']==r['host'] and np.max(np.abs(np.asarray(ob.location)-V[r['host']]))<2e-6 and np.max(np.abs(np.asarray(ob.scale)-scale))<2e-6 and np.max(np.abs(np.asarray(ob.rotation_euler)-np.array([r['tilt'],r['roll'],r['spin']])))<2e-6,'actual native visible source leaf seat, angle and growth weight')
  from botanical_geometry import lamina
  dv,df,dm=lamina('sweetgum',r['variant'],r['spur']==-1);nv=np.empty(len(ob.data.vertices)*3,np.float32);ob.data.vertices.foreach_get('co',nv)
  need(np.array_equal(nv.reshape(-1,3),np.asarray(dv,dtype=np.float32)) and len(ob.data.polygons)==len(df),'actual exact source leaf donor vertices and face count')
  rows.append(int(r['index']))
 need(sum(x.name.startswith('Original leaf ') for x in s.objects)==len(rows),'actual all visible native donor actors exactly')
 return {'wood_key_sha256':digest(v),'face_offsets_sha256':digest(o),'face_indices_sha256':digest(f),'material_roles_sha256':digest(roles),'actual_native_root_grade_rays':len(near),'grade_range_m':[min(vals),max(vals)],'actual_leaf_source_ids':rows,'actual_source_leaf_count':len(rows)}
def main():
 p=argparse.ArgumentParser();p.add_argument('--mode',choices=('author','reopen'),required=True)
 for n in ('base','key','master','receipt'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--master-sha');a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 need(not a.receipt.exists(),'fresh receipt only')
 st,b,V,off,flat,roles,leaves,mask=source(a.base,a.key);sys.path.insert(0,str(st));import author_rare_tree as src
 c=src.SPEC['sweetgum'];expected=leaf_rows(V,leaves,c)
 need(0<len(expected)<=100,'bounded real juvenile summer source cohort')
 if a.mode=='reopen':
  pinned(a.master,a.master_sha);bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene
  need(s['static_source_age']==AGE and s['static_source_season']==YEAR,'exact age-specific native-only specimen')
  proof=geometry_proof(s,V,off,flat,roles,expected,mask)
 else:
  need(not a.master.exists() and not a.master_sha,'fresh separate static native only')
  bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.name='American Sweetgum | exact .236 summer source specimen';s['static_source_age']=AGE;s['static_source_season']=YEAR
  tree=src.coll(s,'Living specimen | original source anatomy');ground=src.coll(s,'Physical soil and daylight');cams=src.coll(s,'Close botanical inspection cameras')
  faces=[tuple(flat[off[i]:off[i+1]]) for i in range(len(roles))]
  wood=src.mesh(tree,'Exact recovered Sweetgum wood .236',V.tolist(),faces,[],None,True);del faces
  # Fine metric source bark and actual root-site contact. No falsely claimed age animation.
  m=wood.data;flow=np.fromfile(b/'Flow.f32le',dtype='<f4').reshape(-1,3);birth=np.fromfile(b/'Birth.f32le',dtype='<f4')
  field(m,'source_axial_direction',flow,'FLOAT_VECTOR');field(m,'source_birth_age',birth);field(m,'physical_root_site',mask)
  u=np.linspace(-1.5,1.5,151);N=len(u);vv=[(float(x),float(y),src.land_z(x,y)) for y in u for x in u];ff=[(y*N+x,y*N+x+1,(y+1)*N+x+1,(y+1)*N+x) for y in range(N-1) for x in range(N-1)]
  soil=src.material_ground(c)
  for n in soil.node_tree.nodes:
   if n.bl_idname=='ShaderNodeBump':n.inputs['Distance'].default_value=.0008
  t=src.mesh(ground,'Actual continuous native source loam',vv,ff,[soil],None,True);bpy.context.view_layer.update();tree_bvh=BVHTree.FromObject(t,bpy.context.evaluated_depsgraph_get())
  dis=np.full(len(V),64.,np.float32)
  for i in np.flatnonzero(mask>0):
   hit=tree_bvh.ray_cast(Vector((float(V[i,0]),float(V[i,1]),2.)),Vector((0.,0.,-1.)),4.)
   need(hit[0] is not None,'real native grade hit');dis[i]=V[i,2]-hit[0].z
  field(m,'grade_distance_m',dis)
  # Use species-specific restrained young bark, fine elongated shallow lenticels
  # and real soil-distance tint. Actual old source slots 0/1/2 preserved.
  for i in range(3):
   mat,nt,bs=src.material('Young Sweetgum living cortex | '+str(i),(137,88,60) if i<2 else (130,111,72),.72)
   L=nt.links;n=nt.nodes
   tex=n.new('ShaderNodeTexCoord');flowattr=n.new('ShaderNodeAttribute');flowattr.attribute_name='source_axial_direction';dot=n.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';L.new(tex.outputs['Object'],dot.inputs[0]);L.new(flowattr.outputs['Vector'],dot.inputs[1]);along=n.new('ShaderNodeVectorMath');along.operation='SCALE';L.new(flowattr.outputs['Vector'],along.inputs[0]);L.new(dot.outputs['Value'],along.inputs['Scale']);across=n.new('ShaderNodeVectorMath');across.operation='SUBTRACT';L.new(tex.outputs['Object'],across.inputs[0]);L.new(along.outputs['Vector'],across.inputs[1]);a0=n.new('ShaderNodeVectorMath');a0.operation='SCALE';L.new(across.outputs['Vector'],a0.inputs[0]);a0.inputs['Scale'].default_value=165.;a1=n.new('ShaderNodeVectorMath');a1.operation='SCALE';L.new(along.outputs['Vector'],a1.inputs[0]);a1.inputs['Scale'].default_value=640.;metric=n.new('ShaderNodeVectorMath');metric.operation='ADD';L.new(a0.outputs['Vector'],metric.inputs[0]);L.new(a1.outputs['Vector'],metric.inputs[1]);noise=src.noise(nt,1.,2.);L.new(metric.outputs['Vector'],noise.inputs['Vector']);ramp=src.ramp(nt,[(.2,(113,78,49)),(.8,(149,112,79)),(.49,(134,96,66))]);L.new(noise.outputs['Fac'],ramp.inputs[0])
   root=n.new('ShaderNodeAttribute');root.attribute_name='physical_root_site';dist=n.new('ShaderNodeAttribute');dist.attribute_name='grade_distance_m';r=n.new('ShaderNodeMapRange');r.clamp=True;r.inputs['From Min'].default_value=.001;r.inputs['From Max'].default_value=.031;r.inputs['To Min'].default_value=1.;r.inputs['To Max'].default_value=0.;L.new(dist.outputs['Fac'],r.inputs['Value'])
   mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';L.new(root.outputs['Fac'],mul.inputs[0]);L.new(r.outputs['Result'],mul.inputs[1]);mix=n.new('ShaderNodeMixRGB');L.new(mul.outputs[0],mix.inputs[0]);L.new(ramp.outputs['Color'],mix.inputs[1]);mix.inputs[2].default_value=src.srgb((77,61,44));L.new(mix.outputs[0],bs.inputs['Base Color'])
   fine=src.noise(nt,640.,2.);L.new(tex.outputs['Object'],fine.inputs['Vector']);bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.00016;bump.inputs['Strength'].default_value=.24;L.new(fine.outputs['Fac'],bump.inputs['Height']);L.new(bump.outputs['Normal'],bs.inputs['Normal']);m.materials.append(mat)
  m.polygons.foreach_set('material_index',roles)
  donors={}
  for row,w in expected:
   i=row['variant'];nur=row['spur']==-1;k=(i,nur)
   if k not in donors:
    v,f,mat=src.lamina('sweetgum',i,nur);data=bpy.data.meshes.new('Original source lamina '+str(k));data.from_pydata(v,[],f)
    greens=c['leaf_green'][i];cols=[greens,(109,98,56),tuple(round(x*.83+y*.17) for x,y in zip(greens,(162,179,91)))]
    for j,color in enumerate(cols):data.materials.append(src.material('Summer source leaf pigment '+str(k)+'-'+str(j),color,.42)[0])
    data.polygons.foreach_set('material_index',np.asarray(mat,np.int32))
    for q in data.polygons:q.use_smooth=True
    donors[k]=data
   ob=bpy.data.objects.new('Original leaf %05d'%row['index'],donors[k]);tree.objects.link(ob);ob.location=V[row['host']];ob.rotation_euler=(row['tilt'],row['roll'],row['spin']);ob.scale=(w,w,w);ob['source_host']=row['host'];ob['source_branch']=row['branch']
  world=bpy.data.worlds.new('Soft open afternoon');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.60,.72,.87,1.);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.48;s.world=world
  light=bpy.data.lights.new('Large soft daylight','AREA');light.energy=160.;light.shape='DISK';light.size=3.;ob=bpy.data.objects.new(light.name,light);ground.objects.link(ob);ob.location=(-2.,-2.,3.);ob.rotation_euler=(Vector((0.,0.,.8))-ob.location).to_track_quat('-Z','Y').to_euler()
  gj=a.base/'geometry';meta=json.loads((gj/'Source-Geometry-Metadata.json').read_bytes());dd=np.fromfile(gj/'Dense-Vertex-Map.i32le',dtype='<i4');q=meta['axes'][8];ii=meta['collar_offsets'][8][1];seat=V[dd[ii:ii+q['sides']]].mean(0);collar_target=tuple(map(float,seat))
  for label,pos,target,lens in [('Whole juvenile',(3.,-4.,1.70),(0.,0.,.95),52),('Root collar macro',(.47,-.59,.28),(0.,0.,.05),58),('Young lateral collar',tuple(map(float,seat+np.array([.43,-.55,.12]))),collar_target,65)]:
   d0=bpy.data.cameras.new(label);d0.lens=lens;d0.clip_start=.01;d0.clip_end=20.;o0=bpy.data.objects.new(label,d0);cams.objects.link(o0);o0.location=pos;o0.rotation_euler=(Vector(target)-o0.location).to_track_quat('-Z','Y').to_euler()
   if label=='Whole juvenile':s.camera=o0
  s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=16;s.render.resolution_x=540;s.render.resolution_y=810;s.render.resolution_percentage=100;s.render.threads_mode='FIXED';s.render.threads=2
  bpy.context.view_layer.update();proof=geometry_proof(s,V,off,flat,roles,expected,mask)
  bpy.ops.wm.save_as_mainfile(filepath=str(a.master),compress=True)
 need(1024<a.master.stat().st_size<80_000_000,'bounded new static specimen')
 result={'schema':'anuxeve.sweetgum.dec28.actual_age0236.native_static_specimen','mode':a.mode,'master_sha256':sha(a.master),'master_bytes':a.master.stat().st_size,'proof':proof,'scope':'New static source specimen; close-up cameras without render. No animation, old native master recovery, wind, full-season or artistic acceptance.'}
 with a.receipt.open('x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':main()
