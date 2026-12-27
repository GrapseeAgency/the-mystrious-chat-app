"""Independent reopened Jac original source terrain and light stage, actual
old original shape/topology source exact, full previous actor routes and
legacy organ/wood metadata retained. Native art held."""
from pathlib import Path
import sys,json,hashlib
import numpy as np,bpy
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from author_actual_jac_living_terrain_stage_v1 import ground_check
from author_actual_jac_living_reproductive_stage_v1 import routes,hs
import reconstruct_archived_prior_wood_key_coordinates_v1 as source
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(master,ms,rs,out,permit):
 assert permit=='ROOT_COORDINATED_ACTUAL_JAC_LIVING_TERRAIN_STAGE_STOCK_ONLY'and Path(bpy.data.filepath).resolve()==master and sha(master)==ms and not out.exists()
 p=master.parent/'actual-jac-living-terrain-stage-author-receipt.json';assert sha(p)==rs;R=json.loads(p.read_bytes());A=json.loads(master.with_suffix('.author.json').read_bytes());assert R['actual_native_terrain_stage_author_pass']and R['actual_saved_master_sha256']==ms==A['sha256']and R['actual_saved_author_sha256']==sha(master.with_suffix('.author.json'))
 prior=D/'actual-jac-living-reproductive-stage-native-v1/Cerrado-Jacaranda-Living-Reproductive-Stage-v1.author.json';P=json.loads(prior.read_bytes());assert P['sha256']==R['actual_native_parent_master_sha256'];q=D/'actual-jac-living-reproductive-stage-native-stock-v1/actual-jac-living-reproductive-stage-stock-receipt.json';assert sha(q)==R['actual_native_prior_reproductive_stock_sha256']and json.loads(q.read_bytes())['actual_native_reproductive_stage_stock_pass'];H=json.loads(source.bound(D.parents[1],source.PINS['jac']['author']).read_bytes());assert all(A[k]==P[k]==H[k]for k in ('stable_axis_history','leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses','life_camera_rows','physical_pose_frames','full_profile_camera'))
 S=bpy.context.scene;B=bpy.data;G=B.objects['Jacaranda V2 • seamless planted bed'];assert ground_check(G)==R['actual_ground_source_proof'];old=routes(o for o in S.objects if o!=G);assert hs(old)==R['actual_old_native_actor_routes_sha256']and len(old)==R['actual_old_native_actor_count']
 assert all(B.objects[n].hide_render and B.objects[n].hide_viewport for n in R['actual_old_ground_object_names']);world=S.world;oldworld=B.worlds[R['actual_original_world_archived']];assert world!=oldworld and oldworld.use_fake_user and world.name=='Jacaranda V2 • softly open sky';b=world.node_tree.nodes['Background'];assert np.array_equal(np.asarray(b.inputs[0].default_value,dtype='f4'),np.asarray((.44,.55,.68,1),dtype='f4'))and np.float32(b.inputs[1].default_value)==np.float32(.60)
 assert all(float(B.objects[n].data.energy)==R['actual_new_light_energies'][n]and np.float32(R['actual_new_light_energies'][n])==np.float32(R['actual_original_light_energies'][n]*k)for n,k in (('Soft high side sunlit sky',1.11),('Cool open sky opposite',1.15),('Low warm sun grazing the collar',.88)))
 assert (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)and S.camera.name==A['full_profile_camera']and len([o for o in S.objects if o.type=='CAMERA'])==6
 out.write_text(json.dumps(dict(scope='Actual independently reopened living Jac terrain and light: exact original archival continuous bed 3937 vertices/3936 faces, shader graph/old world archive/three source lights/old ledge hidden, all old actor identity routes and historical source wood/organ metadata exact. Prior independent wood,foliage,reproductive stock chain, physical root/upper author and optics held.',actual_native_master_sha256=ms,actual_native_author_receipt_sha256=rs,actual_native_terrain_stage_stock_pass=True,actual_native_ground_source=R['actual_ground_source_proof'],actual_original_native_actor_routes_count=len(old),actual_complete_living_source_metadata_exact=True,actual_final_art_held=True),indent=2)+'\n')
if __name__=='__main__':
 p,h,r,o,t=sys.argv[sys.argv.index('--')+1:];main(Path(p).resolve(),h,r,Path(o).resolve(),t)
