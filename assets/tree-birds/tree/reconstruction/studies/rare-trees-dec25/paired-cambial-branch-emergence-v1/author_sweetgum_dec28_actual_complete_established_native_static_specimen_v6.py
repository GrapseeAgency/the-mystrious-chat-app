"""Distinct actual complete established young Sweetgum V6 static author.
Actual qualified lower established growth and explicit four nonplanar source
collar triangles, actual all30 pre-existing source actors with exact refined
nonconvex leaf/vein donors and physical geometric bark projector. Preserve
prior native V4 and all V5 source files. No native render here."""
import argparse,json,hashlib,sys,math
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parent
AGE=.236;YEAR=.5
KEY='f1b083e445dbf60ec65c7b9a740658471c257583311165ee2c9174e11942c54d'
V4KEY='b83000f478513076fe8dab42ecc8b40d9eeadff106cd5b7028583bff0ecca4f4'
LOW='13a4e5bebd98a5d72f9c89cf93896772367faadd512aa59faa00ffa6388440c1'
EXPLICIT='80961d4a7ffb0452cf0a384cf2cf02bee771b9ef0af5692deee11d83ea3eab38'
DONORS='ec43099490c3860fb5d824414643d621626311dde797dee96232783fb3d1b9a9'
COMPLETE='ff155aa9b480885c9d244cab41799327718c9b156a988b3593831621d915d2cd'
BARK='29963d61829947f4aa688d47b20298b653ed8b16201f09a4e70c0ef15fff1fc3'
PRIOR='79fddeb7b0b67b0efa1918aefeefc0f56131a95c0a140559362faedefa772b93'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def pin(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact original source '+p.name);return p
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
sys.path.insert(0,str(ROOT));pin(ROOT/'author_sweetgum_dec28_actual_age0236_static_specimen_v5.py',PRIOR)
import author_sweetgum_dec28_actual_age0236_static_specimen_v5 as prior
from author_sweetgum_dec28_actual_age0236_static_specimen_v5 import field,actual_mesh_rows,gradehit,grass_geometry
pin(ROOT/'sweetgum_dec28_actual_established_grain_projector_native_nodes.py','a4e6aa0fe6d5bffdf180e712bbdeecec3439ebb8ae25b13b52424e88a91b30fb')
from sweetgum_dec28_actual_established_grain_projector_native_nodes import make_grain_projection
def read(name,h):return json.loads(pin(ROOT/name,h).read_bytes())
MANIFEST={};DATA={};LAMINA=None;COMBINED={}
def source_donor(row):
 from botanical_geometry import lamina
 nur=row['spur']==-1;hetero=row.get('_heteroblasty',False)
 q=MANIFEST[(nur and not hetero,row['variant'])];data=DATA[(nur and not hetero,row['variant'])]
 V=np.asarray(data['vertices'],float).copy();f=data['faces'];m=data['roles'];ret=q['actual_nonconvex_blade_retessellation']['actual_original_source_retained_vertex_ids'];mapping={int(v):i for i,v in enumerate(ret)}
 if hetero:
  new=np.asarray(lamina('sweetgum',row['variant'],False)[0],float);old=np.asarray(lamina('sweetgum',row['variant'],True)[0],float);i0=np.flatnonzero((new[:,1]==0)&(np.linalg.norm(new[:,[0,2]],axis=1)>0));i1=np.flatnonzero((old[:,1]==0)&(np.linalg.norm(old[:,[0,2]],axis=1)>0));need(len(i0)==len(i1)==5,'actual original upper three source nursery foot ring')
  ii=[mapping[int(i)]for i in i0];need(np.array_equal(V[ii],new[i0]),'actual original refined adult donor foot mapping');V[ii]=old[i1]
 if '_foot_source'in row:
  ii=[mapping[int(i)]for i in row['_foot_source']];need(len(ii)==5 and np.all(V[ii,1]==0),'actual original distal narrow foot mapping');V[np.asarray(ii)[:,None],[0,2]]*=row['_foot_scale']
 q=COMBINED[row['index']];need(digest(np.ascontiguousarray(V,dtype='<f8'))==q['actual_refined_donor_coords_sha256'] and len(V)==q['actual_refined_donor_vertices']and len(f)==q['actual_refined_donor_faces'],'actual original refined donor exact source body')
 return V.tolist(),f,m
def source(base,key,donordir,barkdir):
 global MANIFEST,DATA,COMBINED
 oldkey=pin(base.parent/'Sweetgum-Dec28-Actual-Juvenile-Primary-Shoot-Extension-Age0236.f32le',V4KEY)
 st,b,oldV,o,f,roles,leaves,mask=prior.source(base,oldkey)
 sys.path.insert(0,str(st));import author_rare_tree as src;c=src.SPEC['sweetgum']
 weights,records,grass,distal,v3stock,ext,hetero,v4stock=prior.revised_inputs(base)
 expected=prior.add_distal(oldV,prior.leaf_rows(oldV,leaves,c,weights,records),distal,base);expected=prior.hetero_rows(oldV,expected,hetero)
 V=np.fromfile(pin(key,KEY),'<f4').reshape(-1,3);need(V.shape==oldV.shape and np.isfinite(V).all()and np.array_equal(V[mask>0],oldV[mask>0]),'actual final established source geometry and unchanged true root/grade')
 low=read('Sweetgum-Dec28-Actual-V4-Lower-Established-Leader-And-All30-Source-Clearance.json',LOW);ex=read('Sweetgum-Dec28-Actual-V4-Lower-Leader-Collar-Explicit-Triangles-Source-Clearance.json',EXPLICIT);combined=read('Sweetgum-Dec28-Actual-Complete-Established-Young-Refined-Donor-Source-Clearance.json',COMPLETE);dm=read('Sweetgum-Dec28-Actual-Original-Donor-Nonconvex-Blade-And-Veins-v3-Manifest.json',DONORS);bm=read('Sweetgum-Dec28-Actual-Complete-Established-Bark-Metrics-Source-v2-Manifest.json',BARK)
 need(not low['held'] and not ex['held']and not combined['held']and ex['actual_source_geometry_key_sha256']==combined['actual_source_key_sha256']==bm['actual_source_key_sha256']==KEY and combined['actual_wood_explicit_triangle_source_sha256']==EXPLICIT and combined['actual_eight_donor_manifest_sha256']==DONORS and bm['actual_complete_source_clearance_sha256']==COMPLETE,'actual complete source proof chain')
 need(all(r['actual_refined_leaf_actor_count']==30 and r['actual_refined_leaf_world_triangle_count']==203307 and not r['actual_held_leaf_wood_actors'] and not r['actual_held_leaf_peer_pairs'] for r in combined['rows']),'actual complete physical all30 source clearance both diagonals')
 need(bm['actual_bound_visible_material_rows']==bm['actual_visible_material_rows']==15872 and bm['actual_visible_source_faces']==15706,'actual complete geometry-bound metric fields')
 # Exact original topology except four explicit qualified old quad faces.
 quads={r['actual_original_source_face_id']:r for r in ex['actual_exact_four_source_quad_overrides']};need(set(quads)=={7858,7859,9043,9044},'actual exact four source quad overrides')
 faces=[];material=[];newids=[]
 for i,k in enumerate(roles):
  q=f[o[i]:o[i+1]]
  if i in quads:
   row=quads[i];need(q.tolist()==row['actual_original_source_vertices']and int(k)==row['actual_material_role'],'same original face boundary material')
   for t in row['actual_explicit_native_triangles']:faces.append(t);material.append(k);newids.append(i)
  else:faces.append(q);material.append(k);newids.append(i)
 sizes=np.asarray([len(q)for q in faces],np.int32);off=np.r_[0,np.cumsum(sizes,dtype=np.int32)];flat=np.concatenate(faces).astype(np.int32);newroles=np.asarray(material,np.int32);need(len(newroles)==len(roles)+4 and len(flat)==len(f)+8,'actual four original quads explicitly split and no other topology change')
 MANIFEST={(r['nursery'],r['source_variant']):r for r in dm['actual_all8_original_source_donors']};DATA={}
 for k,q in MANIFEST.items():
  p=pin(donordir/q['actual_output_file'],q['actual_output_sha256']);need(p.stat().st_size==q['actual_output_bytes'],'exact actual refined donor size');DATA[k]=json.loads(p.read_bytes())
 need(len(DATA)==8,'actual all eight original refined donor files')
 COMBINED={r['source_id']:r for r in combined['actual_all30_existing_source_actor_rows']};need(set(COMBINED)=={r['index']for r,w,M in expected},'all30 actual stable source sites')
 for r,w,M in expected:
  q=COMBINED[r['index']];need(q['actual_source_host']==r['host']and q['actual_source_birth']==r['age']and q['actual_source_phase']==r['phase']and q['actual_source_scale']==r['scale']and q['actual_display_scale']==w and np.array_equal(V[r['host']],np.asarray(q['actual_source_host_m'],np.float32)) and np.max(np.abs(M-np.asarray(q['actual_rest_matrix'])))<1e-9,'actual exact current source leaf site, clock, donor weight and rest matrix');source_donor(r)
 fields={}
 for name,q in bm['members'].items():
  p=pin(barkdir/name,q['sha256']);need(p.stat().st_size==q['bytes'],'actual exact current bark field length');fields[name]=np.fromfile(p,'<f4')
 bfields={'source_axial_direction':fields['Flow.f32le'].reshape(-1,3),'source_birth_age':fields['Birth.f32le'],'source_grain_projector_diag':fields['GrainProjectorDiagonal.f32le'].reshape(-1,3),'source_grain_projector_offdiag':fields['GrainProjectorOffDiagonal.f32le'].reshape(-1,3),'physical_root_site':mask}
 need(digest(bfields['source_birth_age'])=='9d866028775891b1a591f3ef24ff05b69713b6eda1452a332d6d3811a129cc42','actual original biological field unchanged')
 return src,c,V,off,flat,newroles,expected,mask,grass,v4stock,bfields,oldV,np.asarray(newids,np.int32)
def geometry_proof(s,V,off,flat,roles,expected_leaves,mask,grass,base,v4stock,bfields,sourceface):
 wood=s.objects['Exact recovered Sweetgum wood .236'];v,o,f,r=actual_mesh_rows(wood)
 need(np.array_equal(v,V) and np.array_equal(o,off) and np.array_equal(f,flat) and np.array_equal(r,roles),'actual native exact material coordinates, mesh topology and roles')
 for name,a0 in bfields.items():
  x=np.empty_like(a0);wood.data.attributes[name].data.foreach_get('vector'if a0.ndim==2 else 'value',x.reshape(-1));need(np.array_equal(x,a0),'actual native exact geometry-bound bark material row '+name)
 at=wood.data.attributes['original_source_face_id'];x=np.empty(len(roles),np.int32);at.data.foreach_get('value',x);need(np.array_equal(x,sourceface),'actual native explicit source-face identity preserved')
 for mat0 in wood.data.materials:
  ns={n.label:n for n in mat0.node_tree.nodes if n.label};an={n.attribute_name for n in mat0.node_tree.nodes if n.bl_idname=='ShaderNodeAttribute'}
  need({'source_grain_projector_diag','source_grain_projector_offdiag','physical_root_site','grade_distance_m'}<=an and 'source_axial_direction' not in an and all(ns[k].operation=='DOT_PRODUCT'and all(s0.is_linked for s0 in ns[k].inputs[:2])for k in ('Actual projected X','Actual projected Y','Actual projected Z')) and all(x0.is_linked for x0 in ns['Actual sign-invariant grain projection'].inputs[:3]),'actual complete native sign-invariant grain material graph')
 terrain=s.objects['Actual continuous native source loam'];de=bpy.context.evaluated_depsgraph_get();tree=BVHTree.FromObject(terrain,de)
 import author_rare_tree as src
 grid=grass['true_source_ground_grid_axes_m'];N=len(grid);gv=np.asarray([(x,y,src.land_z(x,y))for y in grid for x in grid],np.float32)
 tv,to,tf,tr=actual_mesh_rows(terrain);need(np.array_equal(tv,gv) and len(tr)==grass['native_ground_faces'] and np.array_equal(np.diff(to),np.full(len(tr),4,np.int32)),'actual original metric source terrain coordinates and widened grade face count')
 expected_tf=np.asarray([(y*N+x,y*N+x+1,(y+1)*N+x+1,(y+1)*N+x)for y in range(N-1)for x in range(N-1)],np.int32).reshape(-1)
 need(np.array_equal(tf,expected_tf),'exact actual native terrain triangulation topology')
 near=np.flatnonzero(mask>0);vals=[];at=wood.data.attributes['grade_distance_m'];dis=np.empty(len(V),np.float32);at.data.foreach_get('value',dis)
 for i in near:
  z=float(V[i,2]-gradehit(tree,*V[i,:2]));need(abs(z-dis[i])<2e-6,'actual independently measured terrain grade at each root point');vals.append(z)
 g=base/'geometry';md=json.loads((g/'Source-Geometry-Metadata.json').read_bytes());dense=np.fromfile(g/'Dense-Vertex-Map.i32le',dtype='<i4');root_rows=[]
 for q in md['axes'][1:8]:
  start=md['offset'][q['id']];ri=dense[start:start+q['rings']*q['sides']].reshape(q['rings'],q['sides']);need(np.all(ri>=0),'exact root source material topology')
  h=dis[ri];vis=h.max(1)>.005;floating=vis&(h.min(1)>.003);need(not floating.any() and h[-1].max()<0,'actual native physical root grades seated and distal tips embedded')
  root_rows.append({'axis':q['id'],'actual_native_visible_grade_stations':int(vis.sum()),'actual_native_floating':int(floating.sum()),'actual_native_tip_grade_m':float(h[-1].max())})
 # Native actual original meadow geometry, independently reconstruct
 # each foot on the exact native soil triangles, preserve blade source XY.
 blades=s.objects['Restored original near meadow blades'];av,ao,af,ar=actual_mesh_rows(blades);gv,gf,gr,site=grass_geometry(tree,grass)
 need(np.array_equal(av,gv) and np.array_equal(af,np.asarray([i for p in gf for i in p],np.int32)) and np.array_equal(ar,gr),'actual original native grass geometry and material rows')
 at=blades.data.attributes['original_yard_tuft_id'];native_site=np.empty(len(gv),np.int32);at.data.foreach_get('value',native_site);need(np.array_equal(site,native_site),'exact original meadow tuft IDs')
 err=0.
 for i in range(0,len(av),5):
  for k in (i,i+1):err=max(err,abs(float(av[k,2])-gradehit(tree,*av[k,:2])+.0005))
 need(err<2e-6,'actual native grass base embeds 0.5mm into true terrain')
 rows=[];world=[]
 for r,scale,M in expected_leaves:
  ob=s.objects['Original leaf %05d'%r['index']];need(ob['source_host']==r['host'] and ob['source_branch']==r['branch'] and abs(ob['source_birth_age']-r['age'])<1e-10 and abs(ob['source_phase']-r['phase'])<1e-10 and abs(ob['source_scale']-r['scale'])<1e-10 and np.max(np.abs(np.asarray(ob.location)-V[r['host']]))<2e-6 and np.max(np.abs(np.asarray(ob.scale)-scale))<2e-6,'actual native visible source leaf seat, clock and growth weight')
  dv,df,dm=source_donor(r);nv,no,nf,nr=actual_mesh_rows(ob)
  need(np.array_equal(nv,np.asarray(dv,dtype=np.float32)) and np.array_equal(np.diff(no),np.asarray([len(x) for x in df],np.int32)) and np.array_equal(nf,np.asarray([v for f in df for v in f],np.int32)) and np.array_equal(nr,np.asarray(dm,np.int32)),'actual exact full source blade, petiole, vein topology and roles')
  mat=np.asarray(ob.matrix_world,dtype=float);expected=np.asarray(dv,dtype=float)*scale@M.T+V[r['host']];native=nv.astype(float)@mat[:3,:3].T+mat[:3,3];error=float(np.max(np.abs(native-expected)))
  need(error<2e-6 and np.max(np.abs(mat[:3,:3]-M*scale))<2e-6,'actual native world leaf geometry and qualified source rigid orientation')
  if '_foot_source' in r:need(ob['source_parent_latent_axis']==r['source_parent_latent_axis'] and abs(ob['source_foot_scale']-r['_foot_scale'])<1e-10,'actual exact new latent node and petiole foot source')
  rows.append(int(r['index']));world.append({'source_id':int(r['index']),'native_world_vertices_sha256':digest(np.asarray(native,dtype='<f4')),'max_actual_vertex_error_m':error})
 need(sum(x.name.startswith('Original leaf ')for x in s.objects)==len(rows)==30,'actual all 30 physically qualified source leaf actors')
 need(set(rows)=={r['source_id']for r in v4stock['proof']['actual_native_leaf_world_rows']} and all(s.objects['Original leaf %05d'%i].get('source_heteroblastic_five_lobe')==(i in (7,8,9))for i in (6,7,8,9)),'actual original native all30 source identities preserved and actual upper heteroblastic donor states')
 need(root_rows==v4stock['proof']['actual_native_root_rows'] and digest(tv)==v4stock['proof']['native_terrain_vertices_sha256'] and digest(av)==v4stock['proof']['actual_native_grass_geometry_sha256'] and digest(site)==v4stock['proof']['actual_native_grass_site_sha256'],'actual prior V4 native root, terrain and meadow geometry exact')
 return {'wood_key_sha256':digest(v),'actual_native_new_source_face_mapping_sha256':digest(sourceface),'actual_native_grain_projector_graph_verified':True,'actual_native_bark_metric_fields_sha256':{k:digest(v0)for k,v0 in bfields.items()},'face_offsets_sha256':digest(o),'face_indices_sha256':digest(f),'material_roles_sha256':digest(roles),'actual_native_root_grade_rays':len(near),'grade_range_m':[min(vals),max(vals)],'actual_native_root_rows':root_rows,'actual_leaf_source_ids':rows,'actual_source_leaf_count':len(rows),'actual_native_leaf_world_rows':world,'native_terrain_vertices_sha256':digest(tv),'actual_original_native_grass_blades':len(gv)//5,'actual_native_grass_base_rays':len(gv)//5*2,'actual_native_grass_base_max_error_m':err,'actual_native_grass_geometry_sha256':digest(av),'actual_native_grass_site_sha256':digest(site)}
def main():
 p=argparse.ArgumentParser();p.add_argument('--mode',choices=('author','reopen'),required=True)
 for n in ('base','key','donordir','barkdir','master','receipt'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--master-sha');a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(not a.receipt.exists(),'fresh native receipt')
 src,c,V,off,flat,roles,expected,mask,grass,v4stock,bfields,oldV,sourceface=source(a.base,a.key,a.donordir,a.barkdir)
 if a.mode=='reopen':
  pin(a.master,a.master_sha);bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene
  need(s['static_source_age']==AGE and s['static_source_season']==YEAR,'actual exact static established young specimen')
  proof=geometry_proof(s,V,off,flat,roles,expected,mask,grass,a.base,v4stock,bfields,sourceface)
 else:
  need(not a.master.exists() and not a.master_sha,'fresh separate static native only')
  bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.name='American Sweetgum | exact .236 corrected summer source specimen V6';s['static_source_age']=AGE;s['static_source_season']=YEAR
  tree=src.coll(s,'Living specimen | original source anatomy');ground=src.coll(s,'Physical soil and daylight');cams=src.coll(s,'Close botanical inspection cameras')
  faces=[tuple(flat[off[i]:off[i+1]]) for i in range(len(roles))]
  wood=src.mesh(tree,'Exact recovered Sweetgum wood .236',V.tolist(),faces,[],None,True);del faces
  # Fine metric source bark and actual root-site contact. No falsely claimed age animation.
  m=wood.data
  for n0,a0 in bfields.items():field(m,n0,a0,'FLOAT_VECTOR'if a0.ndim==2 else 'FLOAT')
  at=m.attributes.new('original_source_face_id','INT','FACE');at.data.foreach_set('value',sourceface)
  u=grass['true_source_ground_grid_axes_m'];N=len(u);vv=[(float(x),float(y),src.land_z(x,y)) for y in u for x in u];ff=[(y*N+x,y*N+x+1,(y+1)*N+x+1,(y+1)*N+x) for y in range(N-1) for x in range(N-1)]
  soil=src.material_ground(c)
  for n in soil.node_tree.nodes:
   if n.bl_idname=='ShaderNodeBump':n.inputs['Distance'].default_value=.0008
  t=src.mesh(ground,'Actual continuous native source loam',vv,ff,[soil],None,True);bpy.context.view_layer.update();tree_bvh=BVHTree.FromObject(t,bpy.context.evaluated_depsgraph_get())
  dis=np.full(len(V),64.,np.float32)
  for i in np.flatnonzero(mask>0):
   hit=tree_bvh.ray_cast(Vector((float(V[i,0]),float(V[i,1]),2.)),Vector((0.,0.,-1.)),4.)
   need(hit[0] is not None,'real native grade hit');dis[i]=V[i,2]-hit[0].z
  field(m,'grade_distance_m',dis)
  gv,gf,gr,site=grass_geometry(tree_bvh,grass);cols=[(92,117,63),(119,132,73),(134,137,87),(147,139,91),(104,124,66)]
  grass_mats=[src.material('Original source meadow blade '+str(j),co,.79)[0]for j,co in enumerate(cols)]
  gobj=src.mesh(ground,'Restored original near meadow blades',gv.tolist(),gf,grass_mats,gr)
  at=gobj.data.attributes.new('original_yard_tuft_id','INT','POINT');at.data.foreach_set('value',site)
  # Root tips/soil and actual grass foot contacts are read back independently.
  # Use species-specific restrained young bark, fine elongated shallow lenticels
  # and real soil-distance tint. Actual old source slots 0/1/2 preserved.
  for i in range(3):
   mat,nt,bs=src.material('Young Sweetgum living cortex | '+str(i),(137,88,60) if i<2 else (130,111,72),.72)
   L=nt.links;n=nt.nodes
   tex=n.new('ShaderNodeTexCoord');along,across=make_grain_projection(n,L,tex.outputs['Object'])
   a0=n.new('ShaderNodeVectorMath');a0.operation='SCALE';L.new(across,a0.inputs[0]);a0.inputs['Scale'].default_value=165.;a1=n.new('ShaderNodeVectorMath');a1.operation='SCALE';L.new(along,a1.inputs[0]);a1.inputs['Scale'].default_value=640.;metric=n.new('ShaderNodeVectorMath');metric.operation='ADD';L.new(a0.outputs['Vector'],metric.inputs[0]);L.new(a1.outputs['Vector'],metric.inputs[1]);noise=src.noise(nt,1.,2.);L.new(metric.outputs['Vector'],noise.inputs['Vector']);ramp=src.ramp(nt,[(.2,(113,78,49)),(.8,(149,112,79)),(.49,(134,96,66))]);L.new(noise.outputs['Fac'],ramp.inputs[0])
   root=n.new('ShaderNodeAttribute');root.attribute_name='physical_root_site';dist=n.new('ShaderNodeAttribute');dist.attribute_name='grade_distance_m';r=n.new('ShaderNodeMapRange');r.clamp=True;r.inputs['From Min'].default_value=.001;r.inputs['From Max'].default_value=.031;r.inputs['To Min'].default_value=1.;r.inputs['To Max'].default_value=0.;L.new(dist.outputs['Fac'],r.inputs['Value'])
   mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';L.new(root.outputs['Fac'],mul.inputs[0]);L.new(r.outputs['Result'],mul.inputs[1]);mix=n.new('ShaderNodeMixRGB');L.new(mul.outputs[0],mix.inputs[0]);L.new(ramp.outputs['Color'],mix.inputs[1]);mix.inputs[2].default_value=src.srgb((77,61,44));L.new(mix.outputs[0],bs.inputs['Base Color'])
   fine=src.noise(nt,640.,2.);L.new(tex.outputs['Object'],fine.inputs['Vector']);bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.00016;bump.inputs['Strength'].default_value=.24;L.new(fine.outputs['Fac'],bump.inputs['Height']);L.new(bump.outputs['Normal'],bs.inputs['Normal']);m.materials.append(mat)
  m.polygons.foreach_set('material_index',roles)
  donors={}
  for row,w,M in expected:
   i=row['variant'];nur=row['spur']==-1;k=(i,nur,row['index'] if '_foot_source'in row or row.get('_heteroblasty') else None)
   if k not in donors:
    v,f,mat=source_donor(row);data=bpy.data.meshes.new('Original source lamina '+str(k));data.from_pydata(v,[],f)
    greens=c['leaf_green'][i];cols=[greens,(109,98,56),tuple(round(x*.83+y*.17) for x,y in zip(greens,(162,179,91)))]
    for j,color in enumerate(cols):
     material,nt,bs=src.material('Summer source leaf pigment '+str(k)+'-'+str(j),color,.42)
     if j==0:bs.inputs['Subsurface Weight'].default_value=.059
     data.materials.append(material)
    data.polygons.foreach_set('material_index',np.asarray(mat,np.int32))
    for q in data.polygons:q.use_smooth=True
    donors[k]=data
   ob=bpy.data.objects.new('Original leaf %05d'%row['index'],donors[k]);tree.objects.link(ob);ob.location=V[row['host']];ob.rotation_mode='QUATERNION';ob.rotation_quaternion=Matrix(M.tolist()).to_quaternion();ob.scale=(w,w,w);ob['source_host']=row['host'];ob['source_branch']=row['branch'];ob['source_birth_age']=row['age'];ob['source_phase']=row['phase'];ob['source_scale']=row['scale']
   ob['source_heteroblastic_five_lobe']=bool(row.get('_heteroblasty'))
   if '_foot_source'in row:ob['source_parent_latent_axis']=row['source_parent_latent_axis'];ob['source_foot_scale']=row['_foot_scale']
  world=bpy.data.worlds.new('Soft open afternoon');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.60,.72,.87,1.);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.48;s.world=world
  light=bpy.data.lights.new('Large soft daylight','AREA');light.energy=160.;light.shape='DISK';light.size=3.;ob=bpy.data.objects.new(light.name,light);ground.objects.link(ob);ob.location=(-2.,-2.,3.);ob.rotation_euler=(Vector((0.,0.,.8))-ob.location).to_track_quat('-Z','Y').to_euler()
  gj=a.base/'geometry';meta=json.loads((gj/'Source-Geometry-Metadata.json').read_bytes());dd=np.fromfile(gj/'Dense-Vertex-Map.i32le',dtype='<i4');q=meta['axes'][8];ii=meta['collar_offsets'][8][1];actual_new_seat=V[dd[ii:ii+q['sides']]].mean(0);seat=oldV[dd[ii:ii+q['sides']]].mean(0);collar_target=tuple(map(float,seat))
  for label,pos,target,lens in [('Whole juvenile',(3.,-4.,1.70),(0.,0.,.95),52),('Root collar macro',(.47,-.59,.28),(0.,0.,.05),58),('Young lateral collar',tuple(map(float,seat+np.array([.43,-.55,.12]))),collar_target,65),('Corrected active juvenile lateral',tuple(map(float,actual_new_seat+np.array([.43,-.55,.12]))),tuple(map(float,actual_new_seat)),65)]:
   d0=bpy.data.cameras.new(label);d0.lens=lens;d0.clip_start=.01;d0.clip_end=420.;o0=bpy.data.objects.new(label,d0);cams.objects.link(o0);o0.location=pos;o0.rotation_euler=(Vector(target)-o0.location).to_track_quat('-Z','Y').to_euler()
   if label=='Whole juvenile':s.camera=o0
  s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=16;s.render.resolution_x=540;s.render.resolution_y=810;s.render.resolution_percentage=100;s.render.threads_mode='FIXED';s.render.threads=2
  bpy.context.view_layer.update();proof=geometry_proof(s,V,off,flat,roles,expected,mask,grass,a.base,v4stock,bfields,sourceface)
  bpy.ops.wm.save_as_mainfile(filepath=str(a.master),compress=True)
 need(1024<a.master.stat().st_size<80_000_000,'bounded distinct native master')
 result={'schema':'anuxeve.sweetgum.dec28.actual_age0236.native_static_specimen_v6','mode':a.mode,'master_sha256':sha(a.master),'master_bytes':a.master.stat().st_size,'proof':proof,'actual_prior_v4_master_sha256':v4stock['master_sha256'],'actual_complete_lower_architecture_key_sha256':KEY,'actual_lower_leader_source_clearance_sha256':LOW,'actual_explicit_source_triangles_sha256':EXPLICIT,'actual_refined_donor_manifest_sha256':DONORS,'actual_complete_all30_source_clearance_sha256':COMPLETE,'actual_geometry_bound_bark_metric_source_sha256':BARK,'scope':'Distinct actual source complete established young Sweetgum static .236 summer specimen. Existing widened shafts, corrected lower material scale, source-qualified all30 refined donors and geometry-bound native grain fields, original root/terrain/grass and prior source custody. Matched authored cameras retained. No previous binary recovery, no device/app/full lifecycle/optical acceptance.'}
 with a.receipt.open('x')as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':main()
