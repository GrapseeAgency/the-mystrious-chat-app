"""Distinct actual larger Sweetgum .345 native static source. Exact V6
source topology with four prior explicit triangles, current corrected
mother geometry and living grain projector, actual 82 source-visible
leaf actors with 23 physically qualified targets. Legacy 59 peer
actors preserved, NOT globally certified. No previous scene overwritten.
No render, full life or artistic acceptance.
"""
import argparse,json,hashlib,sys,math
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from compose_sweetgum_dec28_actual_0345_larger_native_source import compose,AGE,KEY
from compose_sweetgum_dec28_actual_0345_larger_native_source_canonical import canonical_manifest
from sweetgum_dec28_actual_established_grain_projector_native_nodes import make_grain_projection
from author_sweetgum_dec28_actual_age0236_static_specimen_v5 import actual_mesh_rows,field,gradehit,grass_geometry
COMP='5c00c2041c4b2d27e7d804d553d7dcc07a0e054d871f829a52fd6c00771496f3'
V6='758d979146c5b1d279756d2fe7e214ac7fcd8ed4807be5ceb912c265b1abdaec'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def digest(a,t=None):return hashlib.sha256(np.ascontiguousarray(a,dtype=t).tobytes()).hexdigest()
def pin(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'actual exact source/custody '+p.name);return p
def stock(w):
 for rel,h in (
 ('sweetgum-dec28-native-static-0236-v6-author/actual-sweetgum-juvenile-v6.blend',V6),
 ('sweetgum-dec28-native-static-0236-v6-author/guard.json','eed2688c16052c81b0dc48585d1b36252d7212b53444ed8c7be3a7079a50dded'),
 ('sweetgum-dec28-native-static-0236-v6-author/receipt.json','c951cbb8a70a6d4ab91c0670bef904776a06192081b25701c3d80aed536495bb'),
 ('sweetgum-dec28-native-static-0236-v6-reopen/guard.json','e825b5b0f33e25ee4aa1d9716be02f5353355d0e975fd55593cf3e555ce20a24'),
 ('sweetgum-dec28-native-static-0236-v6-reopen/receipt.json','eb39b5706bf2148f312018c33f13106ff7053bb81dabe48e3e03f49543d21ffa'),
 ('sweetgum-dec28-native-static-0236-v6-draft-whole/draft.png','388d5714aadc50eb1914f3e7e4f2a574442ef3f67e0d80410bb9a03d4cb702ec')):pin(w/rel,h)
def attribute(mesh,n,expected,kind):
 a=mesh.attributes[n];need(a.domain=='POINT' and a.data_type==kind,'actual native source attribute '+n)
 z=np.empty(expected.size,np.float32);a.data.foreach_get('vector'if kind=='FLOAT_VECTOR'else 'value',z);need(np.array_equal(z.reshape(expected.shape),expected),'actual native exact source field '+n)
def leaf_material(name,linear):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*linear,1.);bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*linear,1.);bs.inputs['Roughness'].default_value=.42;return m,bs
def bark_material(src,c,i):
 cols=c['woods'][i];mat,nt,bs=src.material('Sweetgum living older cortex | actual source '+str(i),cols[1],.78)
 n=nt.nodes;L=nt.links;tex=n.new('ShaderNodeTexCoord');along,across=make_grain_projection(n,L,tex.outputs['Object'])
 # Physically metric longitudinal bark structure: slow along-axis change,
 # faster transverse variation. Restrained original Sweetgum muted gray-
 # brown/olive palette rather than prior uniform reddish cortex.
 a0=n.new('ShaderNodeVectorMath');a0.operation='SCALE';L.new(across,a0.inputs[0]);a0.inputs['Scale'].default_value=92. if i==0 else 124.
 a1=n.new('ShaderNodeVectorMath');a1.operation='SCALE';L.new(along,a1.inputs[0]);a1.inputs['Scale'].default_value=7.5 if i==0 else 14.
 both=n.new('ShaderNodeVectorMath');both.operation='ADD';L.new(a0.outputs['Vector'],both.inputs[0]);L.new(a1.outputs['Vector'],both.inputs[1]);coarse=src.noise(nt,1.,2.6);L.new(both.outputs['Vector'],coarse.inputs['Vector'])
 ramp=src.ramp(nt,[(.18,cols[0]),(.78,cols[2]),(.49,cols[1])]);L.new(coarse.outputs['Fac'],ramp.inputs[0])
 birth=n.new('ShaderNodeAttribute');birth.attribute_name='source_birth_age';age=n.new('ShaderNodeMath');age.operation='SUBTRACT';age.inputs[0].default_value=AGE;L.new(birth.outputs['Fac'],age.inputs[1])
 age0=n.new('ShaderNodeMapRange');age0.clamp=True;age0.interpolation_type='SMOOTHERSTEP';age0.inputs['From Min'].default_value=.018;age0.inputs['From Max'].default_value=.24;age0.inputs['To Min'].default_value=.26;age0.inputs['To Max'].default_value=1.;L.new(age.outputs[0],age0.inputs['Value'])
 dye=n.new('ShaderNodeMixRGB');L.new(age0.outputs['Result'],dye.inputs[0]);dye.inputs[1].default_value=src.srgb(c['woods'][2][1]);L.new(ramp.outputs['Color'],dye.inputs[2])
 root=n.new('ShaderNodeAttribute');root.attribute_name='physical_root_site';dist=n.new('ShaderNodeAttribute');dist.attribute_name='grade_distance_m';gr=n.new('ShaderNodeMapRange');gr.clamp=True;gr.inputs['From Min'].default_value=.001;gr.inputs['From Max'].default_value=.035;gr.inputs['To Min'].default_value=1.;gr.inputs['To Max'].default_value=0.;L.new(dist.outputs['Fac'],gr.inputs['Value'])
 mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';L.new(root.outputs['Fac'],mul.inputs[0]);L.new(gr.outputs['Result'],mul.inputs[1]);wet=n.new('ShaderNodeMixRGB');L.new(mul.outputs[0],wet.inputs[0]);L.new(dye.outputs['Color'],wet.inputs[1]);wet.inputs[2].default_value=src.srgb((70,59,44));L.new(wet.outputs['Color'],bs.inputs['Base Color'])
 # Shallow, fine, irregular longitudinal living bark relief. No coarse
 # polygonal cell/fabric pattern; root shell and branch geometry remain
 # actual source not shader-generated fake anatomy.
 b0=n.new('ShaderNodeBump');b0.inputs['Distance'].default_value=.00062 if i==0 else .00030;L.new(age0.outputs['Result'],b0.inputs['Strength']);L.new(coarse.outputs['Fac'],b0.inputs['Height'])
 f0=n.new('ShaderNodeVectorMath');f0.operation='SCALE';L.new(across,f0.inputs[0]);f0.inputs['Scale'].default_value=410.
 f1=n.new('ShaderNodeVectorMath');f1.operation='SCALE';L.new(along,f1.inputs[0]);f1.inputs['Scale'].default_value=115.
 finevec=n.new('ShaderNodeVectorMath');finevec.operation='ADD';L.new(f0.outputs['Vector'],finevec.inputs[0]);L.new(f1.outputs['Vector'],finevec.inputs[1]);fine=src.noise(nt,1.,2.);L.new(finevec.outputs['Vector'],fine.inputs['Vector'])
 b1=n.new('ShaderNodeBump');b1.inputs['Distance'].default_value=.00013;b1.inputs['Strength'].default_value=.22;L.new(b0.outputs['Normal'],b1.inputs['Normal']);L.new(fine.outputs['Fac'],b1.inputs['Height']);L.new(b1.outputs['Normal'],bs.inputs['Normal'])
 return mat
def geometry_proof(s,V,off,flat,roles,fid,bfields,grass,actors,source_manifest,cold):
 wood=s.objects['Actual Sweetgum wood .345'];v,o,f,r=actual_mesh_rows(wood)
 need(np.array_equal(V,v)and np.array_equal(off,o)and np.array_equal(flat,f)and np.array_equal(roles,r),'actual full native wood topology and material roles')
 for k,z in bfields.items():attribute(wood.data,k,z,'FLOAT_VECTOR'if z.ndim==2 else 'FLOAT')
 ai=np.empty(len(fid),np.int32);wood.data.attributes['original_source_face_id'].data.foreach_get('value',ai);need(np.array_equal(ai,fid),'actual explicit original source face ID mapping')
 for mat0 in wood.data.materials:
  an={n.attribute_name for n in mat0.node_tree.nodes if n.bl_idname=='ShaderNodeAttribute'};ns={n.label:n for n in mat0.node_tree.nodes if n.label}
  need({'source_grain_projector_diag','source_grain_projector_offdiag','physical_root_site','source_birth_age','grade_distance_m'}<=an and all(ns[k].operation=='DOT_PRODUCT' and all(q.is_linked for q in ns[k].inputs[:2])for k in ('Actual projected X','Actual projected Y','Actual projected Z')),'actual current source bark field driven material')
 import author_rare_tree as src
 terrain=s.objects['Actual continuous native source loam .345'];de=bpy.context.evaluated_depsgraph_get();tree=BVHTree.FromObject(terrain,de);grid=grass['true_source_ground_grid_axes_m'];N=len(grid);tv,to,tf,tr=actual_mesh_rows(terrain);gv=np.asarray([(x,y,src.land_z(x,y))for y in grid for x in grid],np.float32)
 expected_tf=np.asarray([(y*N+x,y*N+x+1,(y+1)*N+x+1,(y+1)*N+x)for y in range(N-1)for x in range(N-1)],np.int32).reshape(-1)
 need(np.array_equal(tv,gv)and len(tr)==grass['native_ground_faces']and np.array_equal(tf,expected_tf),'actual current exact original terrain mesh')
 near=np.flatnonzero(bfields['physical_root_site']>0);dis=np.empty(len(V),np.float32);wood.data.attributes['grade_distance_m'].data.foreach_get('value',dis);err=0.
 for i in near:err=max(err,abs(float(V[i,2])-gradehit(tree,*V[i,:2])-float(dis[i])))
 need(err<2e-6 and len(near)==1621,'actual independent root/basal grade rays')
 gj=cold/'geometry';md=json.loads((gj/'Source-Geometry-Metadata.json').read_bytes());dense=np.fromfile(gj/'Dense-Vertex-Map.i32le','<i4');root=[]
 for q in md['axes'][1:8]:
  k=md['offset'][q['id']];ri=dense[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides']);need(np.all(ri>=0),'actual root source ring topology')
  h=dis[ri];vis=h.max(1)>.005;floating=vis&(h.min(1)>.003);need(not floating.any()and h[-1].max()<0,'actual larger root grade seated/tips buried');root.append({'axis':q['id'],'visible_grade_stations':int(vis.sum()),'floating_stations':int(floating.sum()),'tip_grade_m':float(h[-1].max())})
 g=s.objects['Actual original larger meadow blades'];gv0,gf,gr,site=grass_geometry(tree,grass);av,ao,af,ar=actual_mesh_rows(g)
 need(np.array_equal(av,gv0)and np.array_equal(af,np.asarray(gf,np.int32).ravel())and np.array_equal(ar,gr),'actual original authored current grass geometry')
 at=np.empty(len(site),np.int32);g.data.attributes['original_yard_tuft_id'].data.foreach_get('value',at);need(np.array_equal(at,site),'actual original tuft site identities')
 er=0.
 for i in range(0,len(av),5):
  for j in (i,i+1):er=max(er,abs(float(av[j,2])-gradehit(tree,*av[j,:2])+.0005))
 need(er<2e-6 and len(av)//5==2469,'actual source grass and 4938 independent native grade rays')
 wr=[]
 for a0 in actors:
  rr=a0['row'];i=rr['index'];ob=s.objects['Sweetgum actual source leaf %05d'%i];w=a0['weight'];M=a0['matrix'];v=a0['vertices'];ff=a0['faces'];mm=a0['roles'];nv,no,nf,nm=actual_mesh_rows(ob)
  need(np.array_equal(nv,np.asarray(v,np.float32))and np.array_equal(np.diff(no),np.asarray([len(x)for x in ff],np.int32))and np.array_equal(nf,np.asarray([z for x in ff for z in x],np.int32))and np.array_equal(nm,np.asarray(mm,np.int32)),'actual exact source donor blade/vein/petiole geometry')
  need(ob['source_host']==rr['host']and ob['source_branch']==rr['branch']and abs(ob['source_birth_age']-rr['age'])<1e-10 and abs(ob['source_phase']-rr['phase'])<1e-10 and abs(ob['source_scale']-rr['scale'])<1e-10 and abs(ob['source_display_scale']-w)<1e-10 and ob['source_physical_target']==a0['physical_target'],'actual native site/birth/rest classification')
  mat=np.asarray(ob.matrix_world,float);native=nv.astype(float)@mat[:3,:3].T+mat[:3,3];expect=v*w@M.T+V[rr['host']];e=float(np.max(np.abs(native-expect)));need(e<2e-6 and np.max(np.abs(mat[:3,:3]-M*w))<2e-6,'actual native same source world geometry')
  for j,color in enumerate(a0['color_linear']):
   bs=ob.data.materials[j].node_tree.nodes.get('Principled BSDF');need(np.max(np.abs(np.asarray(bs.inputs['Base Color'].default_value[:3])-color))<2e-6,'actual source pigment exact')
  wr.append({'source_id':i,'actual_native_world_sha256':digest(native,'<f4'),'actual_native_max_world_error_m':e,'actual_scoped_physical_target':a0['physical_target']})
 need(len(wr)==82 and sum(r['actual_scoped_physical_target']for r in wr)==23 and sum(o.name.startswith('Sweetgum actual source leaf ')for o in s.objects)==82,'actual native 82 visible actors and scoped 23 target, not all82 contact certified')
 return {'actual_wood_key_sha256':digest(V,'<f4'),'actual_face_offsets_sha256':digest(off,'<i4'),'actual_face_indices_sha256':digest(flat,'<i4'),'actual_material_roles_sha256':digest(roles,'<i4'),'actual_source_face_mapping_sha256':digest(fid,'<i4'),'actual_native_bark_fields_sha256':{k:digest(a,'<f4')for k,a in bfields.items()},'actual_native_root_grade_rays':len(near),'actual_native_root_grade_max_error_m':err,'actual_native_root_rows':root,'actual_native_grass_blades':len(av)//5,'actual_native_grass_base_rays':len(av)//5*2,'actual_native_grass_base_error_m':er,'actual_grass_geometry_sha256':digest(av,'<f4'),'actual_native_terrain_sha256':digest(tv,'<f4'),'actual_native_leaf_rows':wr,'actual_visible_leaf_count':82,'actual_scoped_source_physical_target_count':23,'actual_other_source_peers_not_globally_certified':59}
def main():
 p=argparse.ArgumentParser();p.add_argument('--mode',choices=('author','reopen'),required=True)
 for n in ('cold','anchor','key','donordir','barkdir','master','receipt'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--master-sha');a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(not a.receipt.exists(),'fresh native stage receipt');w=a.cold.parent;stock(w)
 x=compose(a.cold,a.anchor,a.key,a.donordir,a.barkdir);jm=canonical_manifest(*x);need(jm==json.loads(pin(D/'Sweetgum-Dec28-Actual-0345-Larger-Native-Canonical-Source-Composition.json',COMP).read_bytes()),'actual exact source composition reproducibility')
 V,off,flat,roles,fid,bfields,grass,actors=x;del x
 sys.path.insert(0,str(a.cold/'stage'));import author_rare_tree as src;c=src.SPEC['sweetgum']
 if a.mode=='reopen':
  pin(a.master,a.master_sha);bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;need(s['static_source_age']==AGE and s['static_source_season']==.5,'actual exact .345 stage age and summer')
 else:
  need(not a.master.exists()and not a.master_sha,'fresh distinct source stage only');bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.name='American Sweetgum | actual .345 larger summer source';s['static_source_age']=AGE;s['static_source_season']=.5;s['source_scope']='82 visible source actors; 23 scoped physically qualified target actors, 59 not globally certified'
  tree=src.coll(s,'Actual larger living wood and palmate canopy');ground=src.coll(s,'True source terrain and rooted original meadow');cams=src.coll(s,'Actual larger source cameras')
  faces=[tuple(flat[off[i]:off[i+1]])for i in range(len(roles))];wood=src.mesh(tree,'Actual Sweetgum wood .345',V.tolist(),faces,[],None,True);del faces
  for k,v in bfields.items():field(wood.data,k,v,'FLOAT_VECTOR'if v.ndim==2 else 'FLOAT')
  at=wood.data.attributes.new('original_source_face_id','INT','FACE');at.data.foreach_set('value',fid)
  u=grass['true_source_ground_grid_axes_m'];N=len(u);vv=[(float(x),float(y),src.land_z(x,y))for y in u for x in u];ff=[(j*N+i,j*N+i+1,(j+1)*N+i+1,(j+1)*N+i)for j in range(N-1)for i in range(N-1)]
  soil=src.material_ground(c)
  for n in soil.node_tree.nodes:
   if n.bl_idname=='ShaderNodeBump':n.inputs['Distance'].default_value=.0008
  terrain=src.mesh(ground,'Actual continuous native source loam .345',vv,ff,[soil],None,True);bpy.context.view_layer.update();bvh=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());dis=np.full(len(V),64.,np.float32)
  for i in np.flatnonzero(bfields['physical_root_site']>0):dis[i]=V[i,2]-gradehit(bvh,*V[i,:2])
  field(wood.data,'grade_distance_m',dis)
  for i in range(3):wood.data.materials.append(bark_material(src,c,i))
  wood.data.polygons.foreach_set('material_index',roles)
  gv,gf,gr,site=grass_geometry(bvh,grass);colors=[(92,117,63),(119,132,73),(134,137,87),(147,139,91),(104,124,66)]
  g=src.mesh(ground,'Actual original larger meadow blades',gv.tolist(),gf,[src.material('Original stage meadow blade '+str(i),co,.79)[0]for i,co in enumerate(colors)],gr)
  at=g.data.attributes.new('original_yard_tuft_id','INT','POINT');at.data.foreach_set('value',site)
  donors={}
  for a0 in actors:
   rr=a0['row'];i=rr['index'];v=a0['vertices'];w0=a0['weight'];M=a0['matrix'];colors=a0['color_linear'];k=(digest(v,'<f8'),tuple(tuple(q)for q in colors))
   if k not in donors:
    data=bpy.data.meshes.new('Actual palmate source donor '+str(i));data.from_pydata(v.tolist(),[],a0['faces'])
    for j,col in enumerate(colors):
     mat,bs=leaf_material('Actual source pigment '+str(i)+'-'+str(j),col)
     if j==0:bs.inputs['Subsurface Weight'].default_value=.059
     data.materials.append(mat)
    data.polygons.foreach_set('material_index',np.asarray(a0['roles'],np.int32));data.polygons.foreach_set('use_smooth',np.ones(len(data.polygons),dtype=bool));donors[k]=data
   ob=bpy.data.objects.new('Sweetgum actual source leaf %05d'%i,donors[k]);tree.objects.link(ob);ob.location=V[rr['host']];ob.rotation_mode='QUATERNION';ob.rotation_quaternion=Matrix(M.tolist()).to_quaternion();ob.scale=(w0,w0,w0)
   for n,val in (('source_host',rr['host']),('source_branch',rr['branch']),('source_birth_age',rr['age']),('source_phase',rr['phase']),('source_scale',rr['scale']),('source_display_scale',w0),('source_physical_target',a0['physical_target'])):ob[n]=val
  world=bpy.data.worlds.new('Soft enlarged natural source daylight');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.60,.72,.87,1.);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.48;s.world=world
  light=bpy.data.lights.new('Broad soft daylight larger specimen','AREA');light.energy=650.;light.shape='DISK';light.size=5.;ob=bpy.data.objects.new(light.name,light);ground.objects.link(ob);ob.location=(-3.,-4.,6.);ob.rotation_euler=(Vector((0.,0.,1.5))-ob.location).to_track_quat('-Z','Y').to_euler()
  # Actual physical whole camera fit, not crop to hide sparse branches.
  bmin=V.min(0).astype(float);bmax=V.max(0).astype(float)
  for r in jm['actual_leaf_actor_rows']:bmin=np.minimum(bmin,r['actual_source_world_bounds_m'][0]);bmax=np.maximum(bmax,r['actual_source_world_bounds_m'][1])
  target=(bmin+bmax)*.5;target[2]=(max(0.,bmin[2])+bmax[2])*.5
  direction=np.array((.72,-1.,.13));direction/=np.linalg.norm(direction);right=np.cross((0.,0.,1.),direction);right/=np.linalg.norm(right);up=np.cross(direction,right)
  corners=np.array([[x0,y0,z0]for x0 in (bmin[0],bmax[0])for y0 in (bmin[1],bmax[1])for z0 in (max(0.,bmin[2]),bmax[2])]);rel=corners-target;th=36./(2*52.);tv=th*1.5
  distance=max(np.max(rel@direction+np.abs(rel@right)/th),np.max(rel@direction+np.abs(rel@up)/tv))*1.12
  gj=a.cold/'geometry';md=json.loads((gj/'Source-Geometry-Metadata.json').read_bytes());d=np.fromfile(gj/'Dense-Vertex-Map.i32le','<i4');q=md['axes'][15];ii=md['collar_offsets'][15][1];seat=V[d[ii:ii+q['sides']]].mean(0)
  for label,pos,targ,lens in [('Whole larger specimen',target+direction*distance,target,52),('Root collar enlarged macro',(.85,-1.05,.44),(0.,0.,.075),58),('Actual later primary15 collar',seat+np.array([.43,-.55,.12]),seat,65)]:
   cam=bpy.data.cameras.new(label);cam.lens=lens;cam.sensor_fit='HORIZONTAL';cam.sensor_width=36.;cam.clip_start=.01;cam.clip_end=420.;o0=bpy.data.objects.new(label,cam);cams.objects.link(o0);o0.location=tuple(pos);o0.rotation_euler=(Vector(tuple(targ))-o0.location).to_track_quat('-Z','Y').to_euler()
   if label=='Whole larger specimen':s.camera=o0
  s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=16;s.cycles.use_denoising=False;s.render.resolution_x=540;s.render.resolution_y=810;s.render.resolution_percentage=100;s.render.threads_mode='FIXED';s.render.threads=2;bpy.context.view_layer.update()
 pv=geometry_proof(s,V,off,flat,roles,fid,bfields,grass,actors,jm,a.cold)
 if a.mode=='author':bpy.ops.wm.save_as_mainfile(filepath=str(a.master),compress=True)
 stock(w);need(1024<a.master.stat().st_size<80_000_000,'actual bounded distinct larger native master')
 out={'schema':'anuxeve.sweetgum.dec28.actual_age0345.native_larger_canonical_static_specimen','mode':a.mode,'master_sha256':sha(a.master),'master_bytes':a.master.stat().st_size,'actual_earlier_v6_master_sha256':V6,'actual_current_source_composition_sha256':COMP,'proof':pv,'scope':'Actual distinct larger .345 source specimen, 82 exact source-visible leaf actors (23 qualified scoped source targets, 59 preserved peers not globally certified), exact current geometry/bark/terrain/original meadow. Prior V6 master and rejected optic preserved. No render, whole contact, full lifecycle or artistic acceptance.'}
 with a.receipt.open('x')as fp:json.dump(out,fp,indent=2,sort_keys=True);fp.write('\n')
if __name__=='__main__':main()
