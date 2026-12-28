"""Distinct actual f166 Redbud original active source plus qualified local
terminal wood and measured existing leaf98. Native author and independent
stock only, root guard, exact source/sidecar. No held bridge applied, no
appearance or lifecycle acceptance; no rendering or new external resources.
"""
from pathlib import Path
import argparse,ast,hashlib,json,math,sys
import numpy as np
import bpy
from mathutils import Matrix,Vector
HERE=Path(__file__).resolve().parent;B=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src';sys.path.insert(0,str(HERE));sys.path.insert(0,str(B))
import botanical_primitives as bp
import species_anatomy as SA
from redbud_f166_actual_qualified_terminal_crown_leaf_allocator_dec29_v1 import allocate
from f166_actual_source_leaf_instance_material_bridge_dec29_v1 import material_phase_bridge
SOURCE='eb559887cf083f82b5b9131b0ef7202791711df398cfc73e6e2138fb5913fe32';SOURCE_RECEIPT='a9ae078ec7fd0d31c71f2a0d114b4cf44210ff5335f4c71f3c7f32747c4867a8';OVERRIDE='8cbae86ae52dccf0eb53308ab1bad877eb6bfbfb25eae1d83c678e4d0d5ded05';OVERRIDE_RECEIPT='d96e5adeaab5bdb6c699e1316d387ed112579d3909befc2618473064d6f71fad';COMPOSITION='c4cb23a5eaf025ae7b8b87665857f012285935472b2bf52a431323a6970aa65d'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(v,d):return hashlib.sha256(np.asarray(v,dtype=d).tobytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def load(path,receipt,expect,expected_receipt):
 need(H(path)==expect and H(receipt)==expected_receipt,'exact qualified source custody')
 with np.load(path,allow_pickle=False) as d:r={k:d[k] for k in d.files}
 q=json.loads(receipt.read_text());need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in r.items()},'exact source array readback');return r

def mesh(col,name,xyz,faces,mats):
 me=bpy.data.meshes.new(name+' Mesh');me.from_pydata(xyz.tolist(),[],faces);me.update();o=bpy.data.objects.new(name,me);col.objects.link(o)
 for m in mats:me.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 return o

def xyz(me):
 a=np.empty(len(me.vertices)*3,dtype='<f4');me.vertices.foreach_get('co',a);return a.reshape(-1,3)
def attr(me,name,typ,domain,v):
 a=me.attributes.new(name,typ,domain);s=np.asarray(v,dtype='<i4' if typ=='INT' else '<f4');a.data.foreach_set('vector' if typ=='FLOAT_VECTOR' else 'value',s.reshape(-1))
def read_attr(me,name,typ,size):
 a=np.empty(size,dtype='<i4' if typ=='INT' else '<f4');me.attributes[name].data.foreach_get('vector' if typ=='FLOAT_VECTOR' else 'value',a);return a
ATTR=(('Original source vertex ID','INT','POINT','wood_original_ids'),('Original source face ID','INT','FACE','wood_face_ids'),('Original face birth frame','INT','FACE','wood_original_face_start'),('Original face exit frame','INT','FACE','wood_original_face_end'),('Bark maturation starts at','FLOAT','POINT','bark_start'),('Bark maturation span','FLOAT','POINT','bark_span'),('Bark root tissue weight','FLOAT','POINT','bark_root'),('Bark local axial grain coordinates','FLOAT_VECTOR','POINT','bark_current_axial'))
def ground_mat():
 G=B/'build_species.py';need(H(G)=='5684c83e5eecf3a60a11aca3bad18e31cc58cdade40827b829024f0326c35c25','original loam source')
 m=ast.parse(G.read_text());nodes=[q for q in m.body if 364<=q.lineno<=382];need(nodes and nodes[0].lineno==364 and nodes[-1].lineno==382,'exact old ground material block')
 ns={'bpy':bpy,'math':math,'np':np,'bee':False,**{k:getattr(bp,k) for k in ('lin','material','node','link','ramp','texture_noise','shader_detail')}};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(G),'exec'),ns);return ns['mat']
def camera(col,name,eye,target,lens):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);col.objects.link(o);o.location=eye;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_start=.001;d.clip_end=1000.;return o

def scene_setup(s,c,r):
 i=np.unique(np.searchsorted(r['wood_original_ids'],r['wood_poly_vertices']));active=r['wood_xyz'][i];lo=active.min(0);hi=active.max(0);centre=(lo+hi)*.5;e=float(np.linalg.norm(hi-lo));s.camera=camera(c,'Actual f166 whole active Redbud portrait',centre+np.array((.66,-1.,.36))*e*1.6,centre,48)
 # Exact source leaf98 host and distal terminal cap are separate views,
 # not a fake substitute for whole-tree imaging.
 M=r['actor_matrix'][58];P=M[:3,3];J=np.searchsorted(r['wood_original_ids'],r['wood_original_ids'][-1]);tip=r['wood_xyz'][J];target=(P+tip)*.5;eye=target+np.array((.16,-.24,.12));camera(c,'Actual qualified distal woody tip and leaf98',eye,target,75)
 camera(c,'Actual existing crown closer portrait',centre+np.array((.66,-1.,.36))*e*.85,centre+np.array((0,0,.17*(hi[2]-lo[2]))),55)
 sun=bpy.data.lights.new('Neutral daylight Sun','SUN');so=bpy.data.objects.new(sun.name,sun);c.objects.link(so);so.rotation_euler=(.62,-.4,-.55);sun.energy=2.2;sun.angle=.18;s.world=bpy.data.worlds.new('Neutral diffuse daylight');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.63,.72,.82,1.);s.world.node_tree.nodes['Background'].inputs[1].default_value=.55
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=32;s.render.resolution_x=640;s.render.resolution_y=900;s.render.resolution_percentage=100

def mesh_check(o,expected,faces):
 need(np.array_equal(xyz(o.data),expected) and [tuple(p.vertices) for p in o.data.polygons]==faces,'actual original mesh geometry '+o.name);return {'vertices':len(expected),'polygons':len(faces),'xyzSHA256':F(expected,'<f4'),'actualSourceGeometryExact':True}
def key_xyz(k):
 a=np.empty(len(k.data)*3,dtype='<f4');k.data.foreach_get('co',a);return a.reshape(-1,3)

def material_check(leaf):
 t=leaf.node_tree;phase=[n for n in t.nodes if n.bl_idname=='ShaderNodeRGB' and n.label=='Independent seasonal pigment curve per leaf-age cohort'];info=[n for n in t.nodes if n.bl_idname=='ShaderNodeObjectInfo' and n.label=='Actual individual source leaf age weights R/G'];mix=[n for n in t.nodes if n.bl_idname=='ShaderNodeMixRGB' and n.label=='Original early nursery tissue → old phase, local opening'];need(len(phase)==len(info)==len(mix)==1,'actual original shader and local age bridge nodes');phase=phase[0];info=info[0];mix=mix[0];need(len(phase.outputs[0].links)==1 and phase.outputs[0].links[0].to_socket==mix.inputs[1],'exact original phase → opening blend');need(len(info.outputs['Color'].links)==1 and info.outputs['Color'].links[0].to_node.bl_idname=='ShaderNodeSeparateColor','actual source ObjectInfo age weights');sep=info.outputs['Color'].links[0].to_node;need(any(l.to_socket==mix.inputs[0] for l in sep.outputs['Red'].links),'actual individual opening socket');need(len(mix.outputs[0].links)==1 and mix.outputs[0].links[0].to_socket==mix.outputs[0].links[0].to_node.inputs[1],'actual age blend joins original pigment body');return {'actualOriginalSeasonalNode':phase.name,'actualOpeningObjectNode':info.name,'actualOriginalBodyTintPreserved':True,'actualNativePhaseBridgeReadback':True}

def check_actors(r,v,s):
 faces=[tuple(map(int,r['donor_faces'][l:h])) for l,h in zip(r['donor_offsets'][:-1],r['donor_offsets'][1:])];O=r['donor_open'];C=r['donor_fold'];weights=r['exact_unique_morph_weights'];origidx=r['actor_exact_morph_mesh_index'];override=v['actual_actor_local_override_xyz'].astype('<f4');tint=r['donor_body_tint'];expected={};seen={};rows=[];bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get()
 for i,k in enumerate(origidx):
  group=str(r['actor_group'][i]);idx=int(r['actor_original_group_index'][i]);name='Actual f166 '+group+' '+str(idx);o=bpy.data.objects[name];tag='override58' if i==58 else int(k);need(o['sourceOriginalGroup']==group and o['sourceOriginalRowIndex']==idx and o['sourceReceiptRowIndex']==int(r['actor_receipt_index'][i]) and o['sourceMorphIndex']==int(k),'actual exact original actor identity')
  for key,value in zip(('sourceBirth','sourceOpeningSpan','sourceExitSpan','sourceDrop','sourceEnd','sourceScale','sourceHostReach','sourceHostSeat'),r['actor_clocks_birth_open_exit_drop_end_scale_reach_seat'][i]):need(o[key]==float(value),'actual source actor original clock')
  need(np.allclose(np.asarray(o.color),[r['actor_opening_tint'][i],r['actor_dry_tint'][i],0.,1.],atol=1e-7,rtol=0),'actual original object age colors')
  if tag not in seen:
   m=o.data;need([tuple(p.vertices) for p in m.polygons]==faces,'actual original donor polygon IDs');col=np.empty(tint.size,dtype='<f4');m.color_attributes['Body tint'].data.foreach_get('color',col);need(np.array_equal(col,tint.reshape(-1)),'actual exact original donor point colors')
   if i==58:need(o['sourceFixedOverrideFrame']==166 and o['sourceExactLocalActorOverride'] and m.shape_keys is None and np.array_equal(xyz(m),override),'actual one distinct qualified source leaf mesh');want=override.astype(float)
   else:
    keys=m.shape_keys.key_blocks;need(len(keys)==2 and np.array_equal(key_xyz(keys[0]),O) and np.array_equal(key_xyz(keys[1]),C) and abs(keys[1].value-weights[k])<1e-6,'actual source mesh shape inputs');want=(1-weights[k])*O.astype(float)+weights[k]*C.astype(float)
   ev=o.evaluated_get(dep);em=ev.to_mesh()
   try:local=xyz(em).astype(float);need(local.shape==want.shape,'actual evaluated donor local source row count');local_error=float(np.max(np.linalg.norm(local-want,axis=1)));need(local_error<1e-6,'actual evaluated local source tolerance')
   finally:ev.to_mesh_clear()
   expected[tag]=(local,want,local_error);seen[tag]=m.name
  else:need(o.data.name==seen[tag],'actual original morph sharing')
  local,want,le=expected[tag];M=np.asarray(o.matrix_world,dtype=float);Q=r['actor_matrix'][i];error=float(np.max(np.linalg.norm((local@M[:3,:3].T+M[:3,3])-(want@Q[:3,:3].T+Q[:3,3]),axis=1)));need(error<4e-6,'actual source actor world vertex tolerance');rows.append({'originalGroup':group,'originalIndex':idx,'actualMeshName':o.data.name,'actualLocalDonorErrorM':le,'actualWorldVertexErrorM':error,'qualifiedFixedOverride':i==58})
 need(len(seen)==233 and len(rows)==711,'actual original leaf actors and unique meshes');return rows,len(seen)

def main():
 p=argparse.ArgumentParser();p.add_argument('--operation',choices=('author','stock'),required=True);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--source-receipt',type=Path,required=True);p.add_argument('--override',type=Path,required=True);p.add_argument('--override-receipt',type=Path,required=True);p.add_argument('--composition',type=Path,required=True);p.add_argument('--blend',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(bpy.app.version[:3]==(4,3,2) and not a.report.exists() and H(a.composition)==COMPOSITION,'exact installed runtime and actual qualified composition source');r=load(a.bundle,a.source_receipt,SOURCE,SOURCE_RECEIPT);v=load(a.override,a.override_receipt,OVERRIDE,OVERRIDE_RECEIPT);ids=r['wood_original_ids'];I=np.searchsorted(ids,r['wood_poly_vertices']);need(np.array_equal(ids[I],r['wood_poly_vertices']),'actual source polygon closure');wf=[tuple(map(int,I[l:h])) for l,h in zip(r['wood_offsets'][:-1],r['wood_offsets'][1:])];tf=[tuple(map(int,r['terrain_vertices'][l:h])) for l,h in zip(r['terrain_offsets'][:-1],r['terrain_offsets'][1:])];s=bpy.context.scene
 if a.operation=='author':
  need(not a.blend.exists(),'fresh native source output only');bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;c=bpy.data.collections.new('Actual f166 qualified terminal Redbud source specimen');s.collection.children.link(c);mats=[SA.age_aware_bark('rising-sun-redbud',i) for i in (0,1)];leaf=SA.leaf_shader(False,1,True);material_phase_bridge(leaf,False,bp);wood=mesh(c,'Actual f166 original source wood plus qualified terminal',r['wood_xyz'],wf,mats);terrain=mesh(c,'Actual original f166 Redbud terrain',r['terrain_xyz'],tf,[ground_mat()]);wood.data.polygons.foreach_set('material_index',r['wood_material']);
  for name,typ,domain,k in ATTR:attr(wood.data,name,typ,domain,r[k])
  actors,shared,unique=allocate(bpy,Matrix,c,leaf,r,v);need(len(actors)==711 and len(shared)==232 and list(unique)==[58],'actual source composition allocation');s.frame_start=s.frame_end=166;s.frame_set(166);scene_setup(s,c,r);s['scope']='Actual f166 fixed original active wood/ground/leaf source with locally-qualified terminal wood and leaf98. Held bridge excluded; no continuous growth or visual claim.';s['source bundle sha256']=SOURCE;s['override bundle sha256']=OVERRIDE;s['composition sha256']=COMPOSITION
 else:
  need(Path(bpy.data.filepath).resolve()==a.blend.resolve() and s.frame_start==s.frame_end==s.frame_current==166 and s['source bundle sha256']==SOURCE and s['override bundle sha256']==OVERRIDE and s['composition sha256']==COMPOSITION,'exact independent reopened scene custody');wood=bpy.data.objects['Actual f166 original source wood plus qualified terminal'];terrain=bpy.data.objects['Actual original f166 Redbud terrain'];leaf=bpy.data.objects['Actual f166 age-fill leaf 98'].data.materials[0]
 W=mesh_check(wood,r['wood_xyz'],wf);T=mesh_check(terrain,r['terrain_xyz'],tf)
 for name,typ,domain,k in ATTR:
  expected=np.asarray(r[k],dtype='<i4' if typ=='INT' else '<f4').reshape(-1);need(np.array_equal(read_attr(wood.data,name,typ,len(expected)),expected),'actual exact original wood source attribute '+name)
 mat=np.empty(len(wf),dtype='<i4');wood.data.polygons.foreach_get('material_index',mat);need(np.array_equal(mat,r['wood_material']),'actual original wood material indices');shader=material_check(leaf);actors,nmesh=check_actors(r,v,s);need(len([o for o in s.objects if o.type=='MESH'])==713 and len([o for o in s.objects if o.type=='CAMERA'])==3 and not bpy.data.libraries and all(im.source=='GENERATED' for im in bpy.data.images),'actual original source scene counts and offline resources')
 if a.operation=='author':bpy.ops.wm.save_as_mainfile(filepath=str(a.blend),compress=True,check_existing=False)
 report={'kind':'Actual f166 qualified local terminal source Redbud active specimen '+a.operation,'sourceBundleSHA256':SOURCE,'sourceReceiptSHA256':SOURCE_RECEIPT,'overrideBundleSHA256':OVERRIDE,'overrideReceiptSHA256':OVERRIDE_RECEIPT,'compositionSHA256':COMPOSITION,'nativeSceneSHA256':H(a.blend),'nativeSceneBytes':a.blend.stat().st_size,'blenderVersion':bpy.app.version_string,'wood':W,'terrain':T,'actualNativeShaderPhaseBridge':shader,'actualActorRows':actors,'actualActorCount':len(actors),'actualDistinctLeafMeshes':nmesh,'actualMaxNativeWorldVertexErrorM':max(r0['actualWorldVertexErrorM'] for r0 in actors),'actualNativeAuthor':a.operation=='author','actualIndependentReopen':a.operation=='stock','actualSourceFrame':166,'wholeMaster':False,'executedBeautyFrames':0,'artAccepted':False};a.report.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('REDBUD_F166_QUALIFIED_TERMINAL_NATIVE',a.operation,H(a.report),flush=True)
if __name__=='__main__':main()
