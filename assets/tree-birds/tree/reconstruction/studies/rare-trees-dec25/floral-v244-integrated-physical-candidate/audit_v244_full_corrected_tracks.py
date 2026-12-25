"""Pure actual local source support-track audit, not native author or reopen.
Read both exact existing masters' actual topology and KeyBlock xyz; construct
the new candidate efficient 1-frame support source track and compare every
selected early physical source gate / every individual emergence, maturity
and abscission to the independent calibrated full local limit calculation.
No bpy or scene execution, no prior source writes, no opaque transfer.
"""
import bisect,json,math,os,resource,sys,time
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;DIAG=ROOT/'floral-v244-apical-evaluated-skin-source'
sys.path[:0]=[str(D),str(DIAG),str(ROOT/'floral-v2421-apical-runtime-source'),str(ROOT/'floral-pair-engine-v2.3-root-ribs')]
from plant_graph import graph
from animation_plan import scale_rows
from apical_node_plan import sample_curve
from limit_apical_seats import LimitSubdivision
from read_actual_limit_cambial_shapes import CambialKeys,sha
from limit_support_track import actual_limit_tracks
CAM=ROOT/'floral-v2421-camellia-native-ledger-readonly/actual-apical-native-ledger-comparison/actual-native-apical-ledger-canonical.json'
RHO=ROOT/'floral-v2421-same-bundled-python-ledger-proof/same-runtime-readable-proof/rhododendron-expected-same-runtime-pure-ledger-canonical.json'
def need(x,m):
 if not x:raise RuntimeError(m)
def interp(a,b,t):return tuple(x*(1-t)+y*t for x,y in zip(a,b))
assert 'bpy'not in sys.modules and len(os.sched_getaffinity(0))==1
resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,512*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(75,75));resource.setrlimit(resource.RLIMIT_FSIZE,(8*1024**2,8*1024**2))
need(sha(CAM)=='1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644'and sha(RHO)=='c720abcfb011ac25169bcfa422b9ebbc33a29e6a1c8db27724ed6a1c7766abda','native exact source ledger mismatch')
need(sha(DIAG/'actual-cage-vs-stock-limit-local-physical-proof.json')=='75f483a765e4f98d586fa7fc2bf85fc9d9bbd7e867227e8dc80aca4691a9f558','previous source diagnosis changed')
reports=[]
for p in (CAM,RHO):
 doc=json.loads(p.read_text());slug=doc['species'];nodes=doc['active_nodes'];cfg,axes,sites=graph(slug);actual=CambialKeys(slug);cc=LimitSubdivision(actual.faces,nodes);source_frames=sorted(actual.coords);coords=actual.subset(cc.indices);t0=time.monotonic()
 tracks,proof=actual_limit_tracks(actual.faces,nodes,axes,source_frames,coords)
 duration=time.monotonic()-t0;print(slug,'new full source track production seconds',duration,flush=True)
 maxe=0.;no=0;count=0;min_depth=1.;max_depth=0.;max_v=0.;largest_gap=0.;disagreement=0.;bad=[];all_samples=0
 for n in nodes:
  i=n['id'];track=tracks[i];trackmap=dict(track);a=n['emergence_frame'];b=n['abscission_frame']
  expected=set(source_frames)|set(range(a,b+1));need(set(trackmap)==expected,'candidate physical key coverage mismatch')
  for f in range(a,b):max_v=max(max_v,math.dist(trackmap[f],trackmap[f+1]));all_samples+=1
  for f in sorted(expected):
   if a<=f<=b:count+=1
  pts=sorted({a,a+3,n['substantial_frame'],n['full_frame'],b-1,b,140,180,205})
  for f in pts:
   if f<a or f>b:continue
   q0=source_frames[bisect.bisect_right(source_frames,f)-1];q1=source_frames[bisect.bisect_left(source_frames,f)];t=(f-q0)/(q1-q0)if q0!=q1 else 0.
   class Shape:
    def __getitem__(self,j):return interp(coords[q0][j],coords[q1][j],t)
   ref=cc.calculate(n,Shape(),axes,f,True);delta=math.dist(ref['seat'],trackmap[f]);maxe=max(maxe,delta);need(delta<5e-12,('efficient native support source differs from calibrated full limit calculation',slug,i,f,delta));no+=1
   depths=ref['corrected_radial_depth_both_diagonals']
   if not all(x is not None and .0001<=x<=.018 for x in depths):bad.append((i,f,depths))
   else:min_depth=min(min_depth,*depths);max_depth=max(max_depth,*depths)
 for i,v in proof.items():
  disagreement=max(disagreement,v['maximum_two_native_diagonal_disagreement_m'])
  need(.0003<=v['minimum_local_true_bark_inset_m']<=v['maximum_local_true_bark_inset_m']<=.00075,'candidate own real tissue inset outside designed range')
 result=dict(species=slug,exact_original_local_source_sha256=actual.digest,exact_prior_node_ledger_sha256=sha(p),real_node_count=len(nodes),complete_candidate_source_support_count=sum(len(x)for x in tracks.values()),candidate_active_integer_frame_keys=count,adjacent_active_frame_tracks_checked=all_samples,full_track_independent_actual_source_comparison_samples=no,maximum_efficient_vs_independent_full_limit_seat_error_m=maxe,minimum_predicted_true_source_depth_m=min_depth,maximum_predicted_true_source_depth_m=max_depth,maximum_visible_adjacent_source_motion_m=max_v,maximum_all_candidate_dual_diagonal_disagreement_m=disagreement,predicted_source_local_insertion_failure_count=len(bad),source_production_seconds=duration,actual_native_candidate_not_claimed=True)
 print(result,flush=True);need(not bad,('physical candidate source predicted unsafe cases',bad[:10]));reports.append(result)
 del cc,actual,coords,tracks,proof
assert 'bpy'not in sys.modules
report=dict(scope='Pure read-only corrected physical support track generated from actual earlier native body coordinates; exact independent predicted source geometry and sampled local depth only. No new native source authored/reopened, no optical or remote claim.',candidate_support_track_source_sha256=sha(D/'limit_support_track.py'),candidate_smooth_limit_source_sha256=sha(DIAG/'limit_apical_seats.py'),prior_calibrated_diagnosis_sha256=sha(DIAG/'actual-cage-vs-stock-limit-local-physical-proof.json'),species=reports)
print('RESULT '+json.dumps(report,separators=(',',':')),flush=True)
