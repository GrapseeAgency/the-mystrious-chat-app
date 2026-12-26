"""Bounded native-free Camellia extra fixed leaf candidate source check.
Use actual now independently accepted V24731 native body SDNA topology and
exact original real KeyBlock float32 coordinates. Reuse exact prior
mathematical subdivision/real finite donor/abscission source. No new native
claims or geometry edits; a future native check still necessary.
"""
import sys,json,hashlib,math,types,bisect,os
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert len(os.sched_getaffinity(0))==1 and 'bpy'not in sys.modules
P=ROOT/'floral-v24731-coupled-collar-age-source/audit_actual_source_v24731_physical_leaves.py'
assert sha(P)=='1337ee94daef8565c6985f1b88b473465cc341d05493d9bcf8fa6b50f97d2db9'
sys.path.insert(0,str(P.parent))
# Exact prior pure geometry implementation, no runtime native or bpy.
import audit_actual_source_v24731_physical_leaves as a
slug='camellia-japonica';sp=ROOT/slug
source=sp/'native-v24731-living-cambium-owner-clean/Camellia-Japonica-Winter-Rose-v2.4.7.3.1-Living-Cambium-Owner-Continuity.blend'
native_sha='39c27e4a53e2aa0879774c47078cc479b0ef89c277501bd84560a12cb663bccb'
stockp=sp/'native-v24731-living-cambium-owner-clean-reopen/native-reopen-receipt.json';stocksha='d9604607b4fe861531dc47be9b57b23d380c455b67f85f471f49c0820d606f23'
candidatep=D/'targeted-distal-f180-source-node-candidate.json';candidatesha='1a9ad190f47bca46af7e5caafdc1202ff696c64c625802e3d9a5ac944a134c82'
assert sha(stockp)==stocksha and sha(source)==native_sha and sha(candidatep)==candidatesha and source.stat().st_size==29247343
stock=json.loads(stockp.read_text());bodyproof=stock['v24731_actual_native_independent_body_and_owner_motion']['actual_independent_native_all_body_float32_keys_verified'];assert bodyproof['actual_native_all_shape_coord_bytes_equal_exact_source']and bodyproof['actual_native_full_body_shape_frame_count']==56
a.rr.SPECS[slug]=(source.parent.name,source.name,native_sha,29247343)
# Real accepted native physical source topology/shape keys read from the
# exact local master independently, not predicted sample coordinates.
native=a.CambialKeys(slug);keyptr={p:f for f,p in native.coords.items()};hashes={}
def capture(c,n,p,t,k,b):
 assert n==native.vertex_count*12;hashes[str(keyptr[p])]=hashlib.sha256(b).hexdigest()
native.walk(lambda c,n,p,t,k:p in keyptr,capture)
assert hashes==bodyproof['actual_native_full_float32_body_key_hashes']
cfg,axes,sites=a.graph(slug);skin=a.SealedSkinV246(cfg,axes,slug);assert tuple(skin.faces)==native.faces
c=next(v for v in json.loads(candidatep.read_text())['species']if v['species']==slug);nodes=c['source_candidate_distinct_fixed_leaf_nodes']
assert len(nodes)==3 and all(n['source_axis']>0 and n['source_axis']==n['actual_source_parent_face_axis_id']for n in nodes)
cc=a.LimitSubdivision(native.faces,nodes);frames=sorted(native.coords);coords=native.subset(sorted(cc.indices));assert frames==a.shape_frames()
tracks,seats=a.branch_tracks(native.faces,nodes,axes,frames,coords);terrain=a.RootTerrain(cfg,axes);grid=terrain.grid();grade=a.MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid])
rows=[];bad=[]
for n in nodes:
 i=n['id'];start=n['emergence_frame'];drop=n['abscission_frame'];q=dict(tracks[i]);assert set(q)==set(frames)|set(range(start,drop+1))
 donor=a.make_leaf_donor(cfg,False,n,a.M);checks=[]
 fs=sorted({1,start,drop-1,drop,720,*range(start,drop,8)});wind=[]
 for x in fs:
  e=max(0.,min(1.,(x-start)/6,(drop-x)/8))if start<x<drop else 0.
  wind.append((x,(.014*e*math.sin(x*.11+i*1.7),.025*e*math.sin(x*.14+i*2.1),.012*e*math.cos(x*.10+i*.9))))
 radius=max(math.sqrt(sum(x*x for x in v))for v in donor.v);keysc=a.scale_rows(n['attached_scale_rows'])
 # Every actual integer visible date, all physical old gate thresholds.
 for f in range(start,drop+1):
  f0=frames[bisect.bisect_right(frames,f)-1];f1=frames[bisect.bisect_left(frames,f)];t=(f-f0)/(f1-f0)if f0!=f1 else 0.
  class Shape:
   def __getitem__(self,j):return a.interp(coords[f0][j],coords[f1][j],t)
  ref=cc.calculate(n,Shape(),axes,f,True);depths=ref['corrected_radial_depth_both_diagonals'];err=math.dist(ref['seat'],q[f]);assert err<5e-12
  good=all(v is not None and .0001<=v<=.018 for v in depths)
  if not good:bad.append(dict(id=i,axis=n['source_axis'],frame=f,kind='native_body_limit_surface_depth',depths_m=depths))
  sc=a.sample_curve(keysc,f);lower=None
  if sc>.05 and good:
   pitch=a.sample_curve(n['attached_pitch_rows'],f);dr=tuple(a.sample_curve([(x,v[j])for x,v in wind],f)for j in range(3));extent=max(math.cos(pitch)*v[0]+math.sin(pitch)*v[2]for v in donor.v)
   lower=sc*(extent-radius*sum(abs(x)for x in dr))-max(depths)
   if lower<=.0025:bad.append(dict(id=i,axis=n['source_axis'],frame=f,kind='actual_finite_donor_exterior',lower_m=lower))
  checks.append(dict(frame=f,body_limit_depths_m=depths,independent_source_seat_error_m=err,finite_donor_lower_exterior_m=lower))
 support=a.O('V249 future actual source fixed seat');support.rotation_quaternion=a.orient(n);support.animation_data=types.SimpleNamespace(action=types.SimpleNamespace(fcurves=[a.FC(j,list(q.items()))for j in range(3)]))
 fall=a.fallen_leaf(None,n,donor,None,support,None,a.obj,a.bulk,a.scale,grade,terrain,a.Vec,a.Quat);land=fall['v242_landing_frame'];end=a.Vec(fall['v242_actual_landing_world_m']);startv=a.Vec(fall['v242_actual_start_world_m']);ef=a.Quat(fall.tracks['rotation_quaternion'][-1][1])
 pts=[end+ef@a.Vec(v)for v in donor.v];lo=min(p.z-grade.pair(p.x,p.y)[0]for p in pts);hi=min(p.z-grade.pair(p.x,p.y)[1]for p in pts)
 assert math.dist(startv,q[drop])<1e-9 and 10<land-drop<=42
 if hi<-.003 or lo>.0009:bad.append(dict(id=i,axis=n['source_axis'],kind='actual_source_leaf_ground_landing',lower_m=lo,upper_m=hi))
 rows.append(dict(id=i,axis=n['source_axis'],source_exact_node_geometry_unchanged=True,actual_native_body_shape_key_coords_all_scene_frames_preserved=True,source_candidate_full_support_key_count=len(q),actual_source_fixed_support_visible_dates=len(checks),source_candidate_actual_stored_body_limit_and_donor_witnesses=checks,source_candidate_fall=dict(drop=drop,land=land,actual_release_m=list(startv),actual_ground_final_m=list(end),minimum_ground_clearance_lower_m=lo,minimum_ground_clearance_upper_m=hi)))
assert sha(source)==native_sha and sha(stockp)==stocksha and sha(candidatep)==candidatesha and 'bpy'not in sys.modules
out=D/'actual-cam-v24731-stored-body-distal-candidate-physics.json';assert not out.exists()
report=dict(species=slug,scope='Actual accepted native V24731 source real stored mesh coordinates and mathematical existing native-limit/donor source candidate for additional fixed young leaves, not run through Blender or rendered; unchanged existing source. Future independent native candidate required.',source_exact_actual_local_clean_native_master_sha256=native_sha,source_actual_local_full_stock_receipt_sha256=stocksha,source_exact_candidate_node_sha256=candidatesha,actual_all_56_native_body_key_hashes_independently_reextracted=hashes,source_candidate_actual_stored_native_body_topology_matches=True,source_candidate_all_visible_integer_support_rows=sum(r['actual_source_fixed_support_visible_dates']for r in rows),source_candidate_source_finite_leaf_physics_failure_count=len(bad),source_candidate_physical_failures=bad,source_candidate_nodes=rows)
out.write_text(json.dumps(report,indent=2)+'\n');print('Cam candidate exact actual native-body stored geometry support / finite donor source witnesses:',sum(r['actual_source_fixed_support_visible_dates']for r in rows),'failures',bad[:20],flush=True)
