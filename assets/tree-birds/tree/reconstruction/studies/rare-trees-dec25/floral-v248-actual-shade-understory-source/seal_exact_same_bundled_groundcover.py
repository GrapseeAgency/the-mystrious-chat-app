"""Pure official bundled interpreter candidate exact real native float32
ground blade proof. No bpy/Blender, no actual native or optical result.
"""
import os,resource,sys,argparse,pathlib,json,hashlib,struct,math
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parent
sys.path.insert(0,str(ROOT/'floral-pair-engine-v2.3-root-ribs'));sys.path.insert(0,str(D))
from plant_graph import graph
from root_refinement import RootTerrain
from surface_floor import MeshGrade
from shade_sedge_source_v248 import plan_shade_understory,blade_points,AGE_FRAMES
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
PIN='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85'
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--species',choices=('camellia-japonica','rhododendron-arboreum'),required=True);p.add_argument('--actual-prior-physical-proof',required=True);p.add_argument('--proof-sha256',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 out=pathlib.Path(a.output);prior=pathlib.Path(a.actual_prior_physical_proof);need(not out.exists()and sha(prior)==a.proof_sha256 and sha(pathlib.Path(sys.executable))==PIN and len(os.sched_getaffinity(0))==1 and 'bpy'not in sys.modules,'exact same bundled interpreter and prior actual-ground bound source proof required')
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(115,115));resource.setrlimit(resource.RLIMIT_FSIZE,(8*1024**2,8*1024**2))
 old=json.loads(prior.read_text());cfg,axes,sites=graph(a.species);terrain=RootTerrain(cfg,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid]);doc=plan_shade_understory(cfg,axes,a.species);rows=doc['source_real_native_blade_records']
 canon=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'));genome=hashlib.sha256(canon(rows).encode()).hexdigest()
 need(len(rows)==old['source_actual_seeded_new_blade_count']and len(doc['source_real_native_tufts'])==old['source_actual_real_tuft_count'],'exact same real source plant actor population differs')
 frames={};maxsame=0
 for f in AGE_FRAMES:
  h=hashlib.sha256()
  for row in rows:
   for q in blade_points(terrain,grade,row,f):h.update(struct.pack('<3f',*q))
  frames[str(f)]=h.hexdigest();maxsame+=frames[str(f)]==old['source_stages'][str(f)]['source_expected_full_native_float32_coordinate_sha256']
 o=dict(species=a.species,scope='Exact same official bundled Python expected future native float32 ground leaf stage geometry, no actual native or optical result.',same_official_bundled_python_sha256=PIN,actual_prior_native_ground_bound_physical_source_proof_sha256=a.proof_sha256,exact_new_existing_root_exclusion_radius_m=doc['source_real_root_exclusion_radius_m'],source_actual_seeded_new_blade_count=len(rows),source_actual_real_tuft_count=len(doc['source_real_native_tufts']),source_actual_irregular_colony_count=len({x['patch']for x in rows}),same_runtime_exact_source_genome_sha256=genome,source_native_full_float32_stage_key_hashes=frames,source_same_host_physical_proof_genome_identity=genome==old['source_genome_sha256'],source_same_host_physical_proof_frame_float32_hash_count=maxsame,source_native_vertex_count=len(rows)*11,source_native_face_count=len(rows)*5,source_original_stage_frames=list(AGE_FRAMES))
 with out.open('x')as fp:fp.write(json.dumps(o,indent=2)+'\n')
 print(a.species,'same official bundled source ground contract',maxsame,genome==old['source_genome_sha256'],sha(out),flush=True)
