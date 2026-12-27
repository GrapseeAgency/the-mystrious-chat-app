"""Actual standalone native Jac continuous local bed source after independent
actual wood/foliage/reproduction. Exact archived geometric bed and light
presentation source; original raised ledge/floor remain hidden; old world
archived. No old tree/organ/donor/camera edits, no final landscape claim."""
from pathlib import Path
import sys,json,hashlib,ast,math
from math import sin,cos,pi
import numpy as np,bpy
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from author_actual_jac_living_foliage_stage_v1 import bind_recipe
from author_actual_jac_living_reproductive_stage_v1 import routes,hs
from verify_actual_jac_living_foliage_stage_stock_v1 import co,hd
from actual_silk_artist_shader_signature_v1 import material_graph
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ground_check(o):
 p=D/'actual-jac-living-terrain-source-proof-v1.json';assert sha(p)=='658f2b16235f2ecf4711f37f9f96f25915ed32a7577c9bff796a9498de3abff5';R=json.loads(p.read_bytes());assert R['actual_pure_terrain_source_exact'];m=o.data;v=co(m.vertices,'co',3);f=co(m.loops,'vertex_index',1,'i4').reshape(-1);offset=np.r_[co(m.polygons,'loop_start',1,'i4').reshape(-1),len(m.loops)].astype('i4');assert m.name=='Jacaranda V2 • continuous ground mesh'and len(v)==3937 and len(m.polygons)==3936 and hd(v)==R['actual_basis_float32_sha256']and hd(f)==R['actual_corners_sha256']and hd(offset)==R['actual_offsets_sha256'] and m.shape_keys is None and o.parent is None and np.array_equal(np.asarray(o.matrix_world,dtype='f8'),np.eye(4));assert all(p.use_smooth for p in m.polygons)and len(m.materials)==1 and m.materials[0].name=='Jacaranda V2 • seamless oxidized Cerrado ground';return dict(actual_ground_source_basis_sha256=hd(v),actual_ground_source_corners_sha256=hd(f),actual_ground_source_offsets_sha256=hd(offset),actual_ground_material_graph_sha256=material_graph(m.materials[0]))
def main(master,ms,ss,out,permit):
 assert permit=='ROOT_COORDINATED_ACTUAL_JAC_LIVING_TERRAIN_STAGE_AUTHOR_ONLY'and Path(bpy.data.filepath).resolve()==master and sha(master)==ms and not out.exists()
 p=D/'actual-jac-living-reproductive-stage-native-stock-v1/actual-jac-living-reproductive-stage-stock-receipt.json';assert sha(p)==ss;R=json.loads(p.read_bytes());assert R['actual_native_master_sha256']==ms and R['actual_native_reproductive_stage_stock_pass']and R['actual_new_reproductive_source_pose_and_gates_verified']==2003
 A=json.loads(master.with_suffix('.author.json').read_bytes());assert A['sha256']==ms and [len(A[k])for k in ('stable_axis_history','leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses')]==[802,6128,2644,320]
 L,old,extra,axes,artist=bind_recipe(D.parents[1],A['stable_axis_history']);S=bpy.context.scene;B=bpy.data;CG=B.collections['Jacaranda V2 • seamless planted loam'];assert not CG.objects
 src=ast.parse(artist.read_bytes()).body;assert src[112].lineno==269 and src[168].lineno==294;orig={o.name for o in S.objects};before=routes(S.objects);beforehash=hs(before);origworld=S.world;origworld.use_fake_user=True;oldworld=origworld.name;oldenergies={n:float(B.objects[n].data.energy)for n in ('Soft high side sunlit sky','Cool open sky opposite','Low warm sun grazing the collar')};oldcamera=S.camera.name;oldframe=S.frame_current
 def actual(n):o=B.objects.get(n);assert o is not None;return o
 def obj(n,m,c):o=B.objects.new(n,m);c.objects.link(o);return o
 e={'__name__':'distinct_actual_jac_living_terrain_stage','D':B,'S':S,'L':L,'CG':CG,'W':2*pi,'sin':sin,'cos':cos,'actual':actual,'obj':obj,'math':math};tree=ast.Module(body=src[112:169],type_ignores=[]);ast.fix_missing_locations(tree);exec(compile(tree,str(artist),'exec'),e);bpy.context.view_layer.update()
 G=e['ground'];assert S.camera.name==oldcamera and S.frame_current==oldframe and len(CG.objects)==1 and G in CG.objects[:] and routes(o for o in S.objects if o.name in orig)==before and S.world!=origworld and origworld.use_fake_user
 ground=ground_check(G);assert all(B.objects[n].hide_render and B.objects[n].hide_viewport for n in ('Ground ledge with actual root contact','Continuous garden environment floor below local mineral soil'))
 applied={n:float(B.objects[n].data.energy)for n in oldenergies};assert all(np.float32(applied[n])==np.float32(oldenergies[n]*k)for n,k in (('Soft high side sunlit sky',1.11),('Cool open sky opposite',1.15),('Low warm sun grazing the collar',.88)))
 A['status']+=' Distinct actual continuous original Cerrado planted bed and source light settings. Native root/upper structural artist stages and optics held.';A['master']=out.name
 Q=dict(scope='Actual editable native Jac original V2 continuous ground and associated sky/three source lights, exact pure terrain recovered source payload, previous actual wood/foliage/reproduction routes and camera/clock retained; old raised ledge/floor hidden, old world archived. No final art.',actual_native_parent_master_sha256=ms,actual_native_prior_reproductive_stock_sha256=ss,actual_archived_terrain_artist_sha256=sha(artist),actual_ground_source_proof=ground,actual_old_ground_object_names=['Ground ledge with actual root contact','Continuous garden environment floor below local mineral soil'],actual_original_world_archived=oldworld,actual_original_light_energies=oldenergies,actual_new_light_energies=applied,actual_old_native_actor_routes_sha256=beforehash,actual_old_native_actor_count=len(orig),actual_native_terrain_stage_author_pass=True,actual_final_art_held=True)
 A['distinct_actual_living_terrain_stage']=Q;bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False);assert sha(master)==ms;A['sha256']=sha(out);A['nbytes']=out.stat().st_size;out.with_suffix('.author.json').write_text(json.dumps(A,ensure_ascii=False,indent=2)+'\n');(out.parent/'actual-jac-living-terrain-stage-author-receipt.json').write_text(json.dumps(dict(**Q,actual_saved_master_sha256=A['sha256'],actual_saved_master_bytes=A['nbytes'],actual_saved_author_sha256=sha(out.with_suffix('.author.json'))),indent=2)+'\n')
if __name__=='__main__':
 p,h,s,o,t=sys.argv[sys.argv.index('--')+1:];main(Path(p).resolve(),h,s,Path(o).resolve(),t)
