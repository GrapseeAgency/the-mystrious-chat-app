"""Fresh static provisional Jacaranda f15 editable specimen from qualified
actual rooted, four juvenile leaves and apex source. Not historical native,
full animation, final render, taxonomic certainty or app integration.
Root-only author then independent existing-file stock; no rendering."""
from pathlib import Path
import ast,hashlib,importlib.util,json,sys
import numpy as np
import bpy
from mathutils import Vector as V,Matrix
D=Path(__file__).resolve().parent;R=D.parent.parent
I=D/'dec28-jac-f15-fresh-native-source-input-v2';P=I/'fresh-jac-f15-native-source-input.npz';Jp=I/'fresh-jac-f15-native-source-input-receipt.json'
PS='205e09dc2d55dec930970a100f29c70323db77bcc99d90f796d282d617f5b8da';JS='e80a9d458927bd1ed503276e27e82c277dcaf9f136ea0fe03299590e20d8b811'
ROOT='000 | fresh rooted Jacaranda seedling and living apex';GROUND='Exact Cerrado f15 original terrain';AFF='Original witnessed young vertical field f15';CAM='Diagnostic | full fresh Jacaranda f15 rooted specimen'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def need(p,h):assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p
def inputs():
 need(P,PS);need(Jp,JS);J=json.loads(Jp.read_bytes());assert J['source_frame']==15
 for p,h in J['source_hashes'].items():need(D/p,h)
 Z=dict(np.load(P,allow_pickle=False));assert set(Z)==set(J['source_array_members'])
 for k,v in Z.items():assert list(v.shape)==J['source_array_members'][k]['shape']and hd(v)==J['source_array_members'][k]['sha256']
 clock=json.loads(need(D/'DEC28-JAC-FIRST-LEAF-ORIGINAL-CLOCK-SOURCE-v1.json',J['source_original_clock_witness_sha256']).read_bytes());assert clock['actual_original_v1_scale_rotation_hash_pass']
 return J,Z,clock
def faces(c,o):return [c[a:b].tolist()for a,b in zip(o[:-1],o[1:])]
def tube_faces():
 F=[]
 for j in range(2):
  for i in range(11):
   k=(i+1)%11;F.append([j*11+i,j*11+k,(j+1)*11+k,(j+1)*11+i])
 F.extend([list(range(10,-1,-1)),list(range(22,33))]);return F
def coords(rows):
 a=np.empty(len(rows)*3,dtype='f4');rows.foreach_get('co',a);return a.reshape(-1,3)
def link(n,data):
 o=bpy.data.objects.new(n,data);bpy.context.scene.collection.objects.link(o);return o
def mesh(n,v,f):
 m=bpy.data.meshes.new(n);m.from_pydata(v.tolist(),[],f);m.update();assert len(m.vertices)==len(v)and len(m.polygons)==len(f);return m
def points(a,path,idx,values,interp='LINEAR'):
 f=a.fcurves.new(path,index=idx);x=np.asarray(values,dtype='f4');f.keyframe_points.add(len(x));f.keyframe_points.foreach_set('co',x.reshape(-1))
 for k in f.keyframe_points:k.interpolation=interp
 f.update()
def fcread(f,kind):
 assert all(k.interpolation==kind for k in f.keyframe_points);x=np.empty(len(f.keyframe_points)*2,dtype='f4');f.keyframe_points.foreach_get('co',x);return x.reshape(-1,2)
def action(o,n):
 o.animation_data_create();a=bpy.data.actions.new(n);o.animation_data.action=a;return a
def materials(J):
 src=need(R/'author_native_tree.py','7fa6aea85a77d03c1e3a31a2ee1fb62489fa7381c3a58ddd4e65281a4c747837');T=ast.parse(src.read_bytes());ns={'D':bpy.data,'A':False}
 f=[x for x in T.body if isinstance(x,ast.FunctionDef)and x.name in ('scalar_mat','substrate')];assert len(f)==2;exec(compile(ast.Module(body=f,type_ignores=[]),str(src),'exec'),ns)
 n=[x for x in T.body if isinstance(x,ast.Assign)and any(isinstance(y,ast.Name)and y.id in ('bark','greens','sand')for y in x.targets)];assert len(n)==3;exec(compile(ast.Module(body=n,type_ignores=[]),str(src),'exec'),ns)
 bark=ns['bark'];greens=ns['greens'];sand=ns['sand'];young=bark.copy();young.name='Jac f15 living yellow-green cortex | actual soil field'
 t=young.node_tree;n=t.nodes;l=t.links;bs=n.get('Principled BSDF');old=bs.inputs['Base Color'].links[0].from_socket;b=[q for q in n if q.type=='BUMP'];assert len(b)==1;b[0].inputs['Distance'].default_value=J['source_young_cortex_microrelief_distance_m']
 attr=n.new('ShaderNodeAttribute');attr.name='Exact living cortex source mask';attr.attribute_name=attr.name
 mix=n.new('ShaderNodeMixRGB');mix.name='Original root brown to living Jac rachis';l.new(attr.outputs['Fac'],mix.inputs[0]);l.new(old,mix.inputs[1]);mix.inputs[2].default_value=greens[3].node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value;l.new(mix.outputs[0],bs.inputs['Base Color'])
 rootb=bark.copy();rootb.name='Jac f15 buried young root cortex';nb=[q for q in rootb.node_tree.nodes if q.type=='BUMP'];assert len(nb)==1;nb[0].inputs['Distance'].default_value=J['source_young_cortex_microrelief_distance_m']
 soil=sand.copy();soil.name='Exact Cerrado earth palette | physical grain-scale diagnostic';t=soil.node_tree;n=t.nodes;l=t.links
 noises=[q for q in n if q.type=='TEX_NOISE'];assert len(noises)==2;macro,fine=sorted(noises,key=lambda q:q.inputs['Scale'].default_value);fine.name='Cerrado physical mineral grain';fine.inputs['Scale'].default_value=J['source_soil_microtexture_scale_per_m'];bs=n.get('Principled BSDF');b=[q for q in n if q.type=='BUMP'];assert len(b)==1;b[0].inputs['Distance'].default_value=J['source_soil_microrelief_distance_m']
 ramps=[q for q in n if q.type=='VALTORGB'];assert len(ramps)==1;mix=n.new('ShaderNodeMixRGB');mix.name='Old soil palette macro/fine variation';mix.inputs[0].default_value=.45;l.new(macro.outputs['Fac'],mix.inputs[1]);l.new(fine.outputs['Fac'],mix.inputs[2]);l.new(mix.outputs[0],ramps[0].inputs[0])
 return young,rootb,soil,greens
def lighting():
 def area(n,xyz,to,color,e,size):
  l=bpy.data.lights.new(n,'AREA');l.energy=e;l.color=color;l.shape='DISK';l.size=size;o=link(n,l);o.location=xyz;o.rotation_euler=(V(to)-o.location).to_track_quat('-Z','Y').to_euler()
 area('Soft high side sunlit sky',(-7,-8,14),(0,0,3),(1,.86,.70),1760,8);area('Cool open sky opposite',(8,6,9),(0,0,4),(.66,.81,1),1340,9)
 l=bpy.data.lights.new('Low warm sun grazing the collar','SUN');l.energy=1.35;l.angle=.19;l.color=(1,.88,.74);o=link(l.name,l);o.rotation_euler=(.62,-.48,-.43)
 S=bpy.context.scene;S.world=bpy.data.worlds.new('Diffuse sky | fresh static specimen');S.world.use_nodes=True;N=S.world.node_tree.nodes.get('Background');N.inputs[0].default_value=(.36,.43,.50,1);N.inputs[1].default_value=.46
def cameras(J):
 p=need(R/'cerrado-jacaranda-study/v2-additive-source/existing_jacaranda_axis_recipe.py','299ade3512f8feb4ea442fdfa70622acfec783b91bcda327a5cecbfa0994a5f2');spec=importlib.util.spec_from_file_location('exact_old_jac_source_axis_camera',p);L=importlib.util.module_from_spec(spec);spec.loader.exec_module(L)
 old=json.loads(need(R/'cerrado-jacaranda-study/v2-publish-source/cerrado-jacaranda-native-v2-dry-living-crown.author.json','539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3').read_bytes());row=next(x for x in old['life_camera_rows']if x['frame']==15)
 pts=[ar.point(1.,L.age(15),15)for ar in L.axes if not ar.root and ar.e(L.age(15))>.05];hi=max(v.z for v in pts);lo=min(0.,min(v.x for v in pts));mx=max(0.,max(v.x for v in pts));aim=V(((lo+mx)*.46,0.,hi*.51));eye=aim+V((-.07,-1,.16)).normalized()*20
 Cn='01 | Portrait from seedling through standing seasons';d=bpy.data.cameras.new(Cn);d.type='ORTHO';d.clip_start=.004;d.clip_end=450.;d.ortho_scale=max(1.17,(hi+(.38 if hi<2 else 1.2))*1.13,(mx-lo+.34)*1.12*920/540);o=link(Cn,d);o.location=eye;o.rotation_euler=(aim-o.location).to_track_quat('-Z','Y').to_euler()
 error=max(abs(hi-row['max_tip_z_m']),abs(mx-lo-row['actual_x_span_m']),abs(float(d.ortho_scale)-row['ortho_scale_m']));assert error<2e-5,(error,hi,mx-lo)
 dc=bpy.data.cameras.new(CAM);dc.type='ORTHO';dc.clip_start=.004;dc.clip_end=450.;plan=J['source_diagnostic_camera'];dc.ortho_scale=plan['orthographic_scale_m'];diag=link(CAM,dc);diag.matrix_world=Matrix(plan['camera_matrix_world']);bpy.context.scene.camera=o;bpy.context.view_layer.update()
 return dict(actual_source_original_portrait_stats_max_error_m=error,original_camera_matrix_world=[list(x)for x in o.matrix_world],original_camera_ortho_m=float(d.ortho_scale),actual_diagnostic_camera_matrix_world=[list(x)for x in diag.matrix_world],actual_diagnostic_camera_ortho_m=float(dc.ortho_scale))
def build(J,Z,C):
 bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.name='Fresh provisional Jacaranda f15 static rooted seedling';S.frame_start=S.frame_end=15;S.render.fps=24;S.render.resolution_x=384;S.render.resolution_y=682;S.render.resolution_percentage=100;S['Scope']='Fresh source static f15; no historical restoration/full lifecycle';S['Taxon']='Provisional Jacaranda cuspidifolia Mart.'
 young,rootb,soil,greens=materials(J);lighting();cam=cameras(J)
 h=link(ROOT,mesh(ROOT,Z['apex_corrected_compact_host_world'],Z['apex_corrected_compact_host_triangles'].tolist()));h.data.materials.append(young)
 attr=h.data.attributes.new('Exact living cortex source mask','FLOAT','POINT');attr.data.foreach_set('value',Z['fresh_young_cortex_mask'])
 for i,v in enumerate(Z['six_active_roots_world'],1):
  n=f'{i:03d} | actual early grounded lateral root';o=link(n,mesh(n,v,tube_faces()));o.data.materials.append(rootb)
 gm=mesh(GROUND,Z['ground_basis'],faces(Z['ground_corners'],Z['ground_offsets']));go=link(GROUND,gm);gm.materials.append(soil);go.shape_key_add(name='Original ground basis');k=go.shape_key_add(name='Exact original relative pressure');k.data.foreach_set('co',Z['ground_pressure'].reshape(-1));k.value=J['source_true_ground_pressure']
 parent=link(AFF,None);g=J['source_original_young_growth'];plane=J['source_fixed_initial_ground_plane'];parent.scale=(1.,1.,g);parent.location=(0.,0.,plane*(1-g))
 for i,row in enumerate(C['rows']):
  n=row['actor']['name'];o=link(n,mesh(n,Z[f'leaf_{i}_local'],Z[f'leaf_{i}_triangles'].tolist()));o.parent=parent;o.location=Z[f'leaf_{i}_fresh_carrier_location_xyz'];o.rotation_mode='XYZ';o.rotation_euler=Z[f'leaf_{i}_original_rotation_xyz'];o.scale=Z[f'leaf_{i}_original_scale_xyz'];a=action(o,'Original source scale and rotation clocks | static f15 source only')
  F=np.asarray([x['frame']for x in row['keys']])
  for k in range(3):
   points(a,'scale',k,np.column_stack((F,[x['scale_xyz'][k]for x in row['keys']])));points(a,'rotation_euler',k,np.column_stack((F,[x['rotation_xyz_rad'][k]for x in row['keys']])))
  for path in ('hide_render','hide_viewport'):points(a,path,0,np.asarray(row['source_gate'],dtype='f4'),'CONSTANT')
  for m in greens:o.data.materials.append(m)
  o.data.polygons.foreach_set('material_index',Z[f'leaf_{i}_material_indices']);o['Source scope']='Fresh local material-seat shape; original source scale/rotation/gates, fresh location not historic bytes'
 for m in bpy.data.meshes:
  for poly in m.polygons:poly.use_smooth=len(poly.vertices)<8
 S.frame_set(15);bpy.context.view_layer.update();return cam
def world(o,dg):
 e=o.evaluated_get(dg);m=e.to_mesh()
 try:c=coords(m.vertices).astype('f8');A=np.asarray(e.matrix_world,dtype='f8');return c@A[:3,:3].T+A[:3,3]
 finally:e.to_mesh_clear()
def verify(J,Z,C):
 S=bpy.context.scene;assert (S.frame_start,S.frame_end,S.render.fps)==(15,15,24);S.frame_set(15);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();rows=[]
 h=bpy.data.objects[ROOT];assert np.array_equal(coords(h.data.vertices),Z['apex_corrected_compact_host_world'])and [list(p.vertices)for p in h.data.polygons]==Z['apex_corrected_compact_host_triangles'].tolist()
 x=np.empty(len(h.data.vertices),dtype='f4');h.data.attributes['Exact living cortex source mask'].data.foreach_get('value',x);assert np.array_equal(x,Z['fresh_young_cortex_mask'])
 for i,v in enumerate(Z['six_active_roots_world'],1):
  o=bpy.data.objects[f'{i:03d} | actual early grounded lateral root'];assert np.array_equal(coords(o.data.vertices),v)and [list(p.vertices)for p in o.data.polygons]==tube_faces()
 go=bpy.data.objects[GROUND];G=go.data.shape_keys;assert np.array_equal(coords(G.key_blocks[0].data),Z['ground_basis'])and np.array_equal(coords(G.key_blocks[1].data),Z['ground_pressure']);ge=float(np.max(abs(world(go,dg)-Z['ground_f15_world'])));assert ge<3e-7
 assert np.array_equal(coords(h.data.vertices),Z['apex_corrected_compact_host_world']);rooterror=float(np.max(abs(world(h,dg)-Z['apex_corrected_compact_host_world'])));assert rooterror<3e-7
 parent=bpy.data.objects[AFF];assert abs(parent.scale.z-J['source_original_young_growth'])<1e-8
 for i,row in enumerate(C['rows']):
  o=bpy.data.objects[row['actor']['name']];assert not o.hide_render and not o.hide_viewport and o.parent==parent;assert np.array_equal(coords(o.data.vertices),Z[f'leaf_{i}_local'])and [list(p.vertices)for p in o.data.polygons]==Z[f'leaf_{i}_triangles'].tolist()
  m=np.empty(len(o.data.polygons),dtype='i4');o.data.polygons.foreach_get('material_index',m);assert np.array_equal(m,Z[f'leaf_{i}_material_indices'])
  a=o.animation_data.action;F=np.asarray([x['frame']for x in row['keys']])
  for k in range(3):
   for path,key in (('scale','scale_xyz'),('rotation_euler','rotation_xyz_rad')):
    exp=np.column_stack((F,[x[key][k]for x in row['keys']])).astype('f4');assert np.array_equal(fcread(a.fcurves.find(path,index=k),'LINEAR'),exp)
  for path in ('hide_render','hide_viewport'):assert np.array_equal(fcread(a.fcurves.find(path,index=0),'CONSTANT'),np.asarray(row['source_gate'],dtype='f4'))
  err=float(np.max(abs(world(o,dg)-Z[f'leaf_{i}_world'])));assert err<3e-6,(i,err);rows.append(dict(actor=o.name,actual_source_world_error_m=err,actual_source_world_bounds_m=[world(o,dg).min(0).tolist(),world(o,dg).max(0).tolist()]))
 m=h.data.materials[0];nodes=m.node_tree.nodes;b=[q for q in nodes if q.type=='BUMP'];assert len(b)==1 and abs(b[0].inputs['Distance'].default_value-J['source_young_cortex_microrelief_distance_m'])<1e-9
 soil=go.data.materials[0].node_tree.nodes;assert abs(soil['Cerrado physical mineral grain'].inputs['Scale'].default_value-J['source_soil_microtexture_scale_per_m'])<1e-5 and abs(next(q for q in soil if q.type=='BUMP').inputs['Distance'].default_value-J['source_soil_microrelief_distance_m'])<1e-9
 plan=J['source_diagnostic_camera'];diag=bpy.data.objects[CAM];assert np.max(abs(np.asarray(diag.matrix_world,dtype='f8')-np.asarray(plan['camera_matrix_world'])))<2e-6 and abs(diag.data.ortho_scale-plan['orthographic_scale_m'])<2e-7;assert S.camera.name=='01 | Portrait from seedling through standing seasons'
 return dict(root_source_world_error_m=rooterror,ground_source_world_error_m=ge,actual_leaf_world_witnesses=rows,actual_young_cortex_mask_sha256=hd(x),actual_camera_name=S.camera.name,actual_original_camera_matrix=[list(x)for x in S.camera.matrix_world],actual_original_camera_ortho_m=float(S.camera.data.ortho_scale),actual_diagnostic_camera_matrix=[list(x)for x in diag.matrix_world],actual_diagnostic_camera_ortho_m=float(diag.data.ortho_scale))
def main(mode,out,ms,ars,permit):
 assert mode in ('author','stock') and permit=='ROOT_COORDINATED_DEC28_JAC_F15_FRESH_ROOTED_JUVENILE_APEX_V1_'+mode.upper()+'_ONLY'
 assert out==D/'dec28-jac-f15-fresh-rooted-juvenile-apex-native-v1' and out.is_dir()and bpy.app.version[:3]==(4,3,2)
 J,Z,C=inputs();master=out/'Jacaranda-Fresh-Rooted-Juvenile-Apex-f15-v1.blend';ar=out/'fresh-native-author-receipt.json';st=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir());cam=build(J,Z,C);proof=verify(J,Z,C);bpy.ops.wm.save_as_mainfile(filepath=str(master));assert master.is_file()
  rec=dict(scope='Fresh source static provisional Jac f15 editable specimen, not historic native/full lifecycle or final optics.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(master),actual_master_bytes=master.stat().st_size,actual_source_input_sha256=PS,actual_source_receipt_sha256=JS,camera_source_recipe_witness=cam,actual_stock_observations=proof)
  ar.write_text(json.dumps(rec,indent=2)+'\n');print(sha(ar),sha(master),flush=True)
 else:
  need(master,ms);need(ar,ars);assert Path(bpy.data.filepath).resolve()==master and not st.exists()
  A=json.loads(ar.read_bytes());assert A['actual_fresh_native_author_pass']and A['actual_master_sha256']==ms and A['actual_source_input_sha256']==PS and A['actual_source_receipt_sha256']==JS
  proof=verify(J,Z,C);assert proof==A['actual_stock_observations'];need(master,ms)
  st.write_text(json.dumps(dict(scope='Independent existing-file stock: fresh Jac f15 source only; no native save/render.',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_source_input_sha256=PS,actual_source_receipt_sha256=JS,actual_stock_observations=proof),indent=2)+'\n');print(sha(st),flush=True)
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
