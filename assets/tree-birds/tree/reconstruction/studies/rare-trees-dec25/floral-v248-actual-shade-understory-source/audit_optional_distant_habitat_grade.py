"""Pure source-only optional physical distant rolling grade proof."""
import sys,math,json,pathlib,hashlib,argparse
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parent
for p in (ROOT/'floral-pair-engine-v2.3-root-ribs',ROOT/'floral-v243-branch-flush-bark-source',D):sys.path.insert(0,str(p))
from plant_graph import graph
from root_refinement import RootTerrain
from floor_continuation import outer_floor_source
from optional_distant_habitat_grade_v248 import candidate_rolling_outer_grade
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();out=pathlib.Path(a.output);assert not out.exists()and 'bpy'not in sys.modules
 result=[]
 for slug in ('camellia-japonica','rhododendron-arboreum'):
  cfg,axes,sites=graph(slug);terrain=RootTerrain(cfg,axes);old,f=outer_floor_source(terrain);new,nf=candidate_rolling_outer_grade(terrain)
  assert f==nf and old[:512]==new[:512]and all(x[:2]==y[:2]for x,y in zip(old,new))
  slope=max(abs(new[i][2]-new[j][2])/math.hypot(new[i][0]-new[j][0],new[i][1]-new[j][1])for q in nf for i,j in zip(q,q[1:]+q[:1]));prior=max(abs(old[i][2]-old[j][2])/math.hypot(old[i][0]-old[j][0],old[i][1]-old[j][1])for q in f for i,j in zip(q,q[1:]+q[:1]))
  assert slope<.20 and len(f)==2048 and len(new)==2560
  result.append(dict(species=slug,source_original_inner_root_grid_unchanged=True,source_exact_original_512_seam_vertices=True,source_all_original_outer_horizontal_points_and_faces_exact=True,source_prior_max_edge_grade=prior,source_optional_new_max_edge_grade=slope,source_outer_native_vertex_count=len(new),source_outer_native_face_count=len(f),old_altitude_bounds_m=(min(x[2]for x in old),max(x[2]for x in old)),new_altitude_bounds_m=(min(x[2]for x in new),max(x[2]for x in new)),maximum_real_outer_elevation_correction_m=max(abs(x[2]-y[2])for x,y in zip(old,new))))
 out.write_text(json.dumps(dict(scope='Optional source-only physical landscape grade, not enabled or native rendered; original exact local root soil and outer seam untouched, original camera unchanged.',species=result),indent=2)+'\n');print(hashlib.sha256(out.read_bytes()).hexdigest())
