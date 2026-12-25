"""Bounded read-only local stock master diagnosis of old actual cage seat.
Exact Cam native f140 known failure; compare actual stored one-level source
shape vertices / real face topology for both species, without stock Blender.
Source correction analysis only, not successful native reopen or render.
"""
import bisect,hashlib,json,math,os,resource,sys,time
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
sys.path[:0]=[str(D),str(ROOT/'floral-v2421-apical-runtime-source'),str(ROOT/'floral-pair-engine-v2.3-root-ribs')]
from plant_graph import graph
from animation_plan import scale_rows
from apical_node_plan import sample_curve
from native_anatomy import shape_frames
from subdivided_apical_seats import MIN_DEPTH,MAX_DEPTH
from limit_apical_seats import LimitSubdivision
from read_actual_limit_cambial_shapes import CambialKeys,sha
CAM_LEDGER=ROOT/'floral-v2421-camellia-native-ledger-readonly/actual-apical-native-ledger-comparison/actual-native-apical-ledger-canonical.json'
RHO_LEDGER=ROOT/'floral-v2421-same-bundled-python-ledger-proof/same-runtime-readable-proof/rhododendron-expected-same-runtime-pure-ledger-canonical.json'
def need(x,m):
 if not x:raise RuntimeError(m)
def main():
 need('bpy'not in sys.modules and len(os.sched_getaffinity(0))==1,'bounded pure process only');resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,512*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(70,70));resource.setrlimit(resource.RLIMIT_FSIZE,(8*1024**2,8*1024**2))
 need(sha(CAM_LEDGER)=='1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644' and sha(RHO_LEDGER)=='c720abcfb011ac25169bcfa422b9ebbc33a29e6a1c8db27724ed6a1c7766abda','native ledger source mismatch')
 out=[]
 for p in (CAM_LEDGER,RHO_LEDGER):
  ledger=json.loads(p.read_text());slug=ledger['species'];nodes=ledger['active_nodes'];cfg,axes,sites=graph(slug);actual=CambialKeys(slug);cc=LimitSubdivision(actual.faces,nodes);frames=sorted(actual.coords)
  need(frames==shape_frames(),'actual stored native shape-key schedule changed')
  keys=actual.subset(cc.indices)
  rows=[]
  for n in nodes:
   samples=sorted({140,180,205,n['emergence_frame'],n['emergence_frame']+3,n['substantial_frame'],n['full_frame'],n['abscission_frame']-1})
   for f in samples:
    scale=sample_curve(scale_rows(n['attached_scale_rows']),f)
    if scale<=.05:continue
    a=frames[bisect.bisect_right(frames,f)-1];b=frames[bisect.bisect_left(frames,f)];t=(f-a)/(b-a)if a!=b else 0.
    class Shape:
     def __getitem__(self,i):return tuple(x*(1-t)+y*t for x,y in zip(keys[a][i],keys[b][i]))
    q=cc.calculate(n,Shape(),axes,f,True)
    rows.append(dict(node_id=n['id'],frame=f,scale=scale,source_radius_m=n['parent_radius_m'],**q))
  oldfail=[x for x in rows if any(a is None or not MIN_DEPTH<=a<=MAX_DEPTH for a in x['old_radial_depth_both_diagonals'])]
  newfail=[x for x in rows if any(a is None or not MIN_DEPTH<=a<=MAX_DEPTH for a in x['corrected_radial_depth_both_diagonals'])]
  key=next((x for x in rows if x['node_id']==13 and x['frame']==140),None)
  if slug.startswith('cam'):
   need(key is not None,'actual failed node not sampled');native=-.00046218985211510244
   # The two legal local face triangulations are kept separate. Independent
   # actual stock depth must fall within the measured near-equivalent band.
   key['actual_stock_previous_failure_depth_m']=native
   key['nearest_source_prediction_error_m']=min(abs(native-d)for d in key['old_radial_depth_both_diagonals']if d is not None)
   need(key['nearest_source_prediction_error_m']<4e-6,'actual native failed measurement not calibrated by limit model')
  print(slug,'samples',len(rows),'old failure',len(oldfail),'new failure',len(newfail),'Cam node13'if slug.startswith('cam')else'',key if slug.startswith('cam')else '',flush=True)
  if newfail:print('new fail preview',[(v['node_id'],v['frame'],v['corrected_radial_depth_both_diagonals'])for v in newfail[:15]],flush=True)
  out.append(dict(species=slug,actual_readonly_local_source_sha256=actual.digest,original_exact_ledger_sha256=sha(p),actual_welded_native_faces=actual.face_count,actual_welded_native_vertices=actual.vertex_count,actual_source_keyframes=frames,source_support_sparse_control_vertices=len(cc.indices),actual_single_catmull_clark_limit_modifier_verified=True,sampled_visible_node_frames=len(rows),previous_cage_depth_failure_count=len(oldfail),new_candidate_local_depth_failure_count=len(newfail),worst_old_depth_m=min(a for v in rows for a in v['old_radial_depth_both_diagonals']if a is not None),minimum_new_candidate_local_depth_m=min(a for v in rows for a in v['corrected_radial_depth_both_diagonals']if a is not None),maximum_new_candidate_local_depth_m=max(a for v in rows for a in v['corrected_radial_depth_both_diagonals']if a is not None),maximum_two_diag_local_disagreement_m=max(x['absolute_native_triangulation_disagreement']for x in rows),actual_failed_node_13_f140=key if slug.startswith('cam')else None,previous_local_failures=[dict(node_id=x['node_id'],frame=x['frame'],old_depth_both_diagonals=x['old_radial_depth_both_diagonals'],new_depth_both_diagonals=x['corrected_radial_depth_both_diagonals'])for x in oldfail],new_local_failures=[dict(node_id=x['node_id'],frame=x['frame'],candidate_depth=x['corrected_radial_depth_both_diagonals'])for x in newfail]))
  del actual,keys,cc
 need('bpy'not in sys.modules,'no bpy');report=dict(scope='Actual local stored mesh topology, one Catmull-Clark level and source KeyBlock xyz coordinates; independent pure local one-level smooth-limit analytic prediction at actual selected visible dates. Not stock-native result for new seats, no scene/render/transfer. Original gate still failed, old files retained.',candidate_source_sha256=sha(D/'limit_apical_seats.py'),recursive_stencil_source_sha256=sha(D/'subdivided_apical_seats.py'),actual_reader_sha256=sha(D/'read_actual_limit_cambial_shapes.py'),species=out)
 print('RESULT '+json.dumps(report,separators=(',',':')),flush=True)
if __name__=='__main__':main()
