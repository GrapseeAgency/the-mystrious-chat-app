"""Pure measured species node/attachment/leaf-clock audit. No native launch."""
import sys,json,hashlib,math,collections
from pathlib import Path
D=Path(__file__).resolve().parent
OLD=D.parent/'floral-pair-engine-v2.3-root-ribs'
assert hashlib.sha256((OLD/'plant_graph.py').read_bytes()).hexdigest()=='9a022a41639ca4fc48871733633434bb4b4b14f56fdd2ad83e577b1bfabb788e'
assert hashlib.sha256((OLD/'animation_plan.py').read_bytes()).hexdigest()=='fc293e1b68f762e33c1858392e818bc5fa1189a261d63db7f5db1850da6f0fe7'
sys.path.insert(0,str(OLD));sys.path.insert(0,str(D))
from plant_graph import graph,sub,dot,norm,length_fraction
from vascular_skin_final import Skin
from animation_plan import pioneer_rows
from apical_node_plan import plan_leader_nodes,surface_plan,seat_from_shape,source_gap,sample_curve,scale_rows
results=[]
for slug in ('camellia-japonica','rhododendron-arboreum'):
 cfg,axes,sites=graph(slug);main=axes[0];skin=Skin(cfg,axes,slug)
 nodes,old=plan_leader_nodes(cfg,axes,sites,slug);actual,omitted=surface_plan(skin,nodes)
 census=[source_gap(cfg,axes,old,actual,f,pioneer_rows) for f in (85,110,140,160,180,205,230,258,365,648,720)]
 recs=[r for r in census if r['frame']==180][0]
 assert recs['new']['arc_gap_m']<recs['old']['arc_gap_m']*.7 and recs['new_small']['arc_gap_m']<recs['old_small']['arc_gap_m']
 assert sum(r['new']['new_visible_individual_leaf_blades'] for r in census if r['frame']>=365)==0
 assert max(q['emergence_frame'] for q in actual)<=main.end
 assert all(q['reach_frame']<q['emergence_frame']<q['full_frame']<q['senescence_frame']<q['abscission_frame'] for q in actual)
 assert all(length_fraction(main,q['emergence_frame'])>=q['station'] for q in actual)
 assert all(sample_curve(scale_rows(q['attached_scale_rows']),q['abscission_frame']-1)==1. and sample_curve(scale_rows(q['attached_scale_rows']),q['abscission_frame'])<=.00001 for q in actual)
 assert all(q['source_axis']==0 and q['station']>.26 for q in actual)
 for q in actual:
  # Exact controlled shape seat at the representative source frames, never
  # on a removed root/branch collar; actual stock subdiv contact still open.
  assert tuple(q['trunk_face_indices']) in skin.faces and all(skin.descriptors[i][0]==0 for i in q['triangle_indices'])
 frames=(140,180,205,258,365)
 coords={f:skin.positions(f) for f in frames}
 maxerr=0.;seats=[]
 for q in actual:
  evidence=[]
  for f in frames:
   loc,face,inset=seat_from_shape(q,coords[f],axes,f)
   err=abs(dot(sub(face,loc),q['actual_radial_direction'])-inset)
   assert err<1e-12 and norm(sub(face,loc))<=.0018000001
   maxerr=max(maxerr,err);evidence.append(dict(source_frame=f,pure_control_surface_m=face,actual_model_seat_m=loc,inset_m=inset))
  seats.append(dict(**q,pure_source_surface_seats=evidence))
 gap=[b['arc_length_m']-a['arc_length_m'] for a,b in zip(actual,actual[1:])]
 result=dict(species=slug,old_main_leader_pioneer_source_sites=[i for i,q in old],exact_graph_axes_sites_preserved=True,all_other_source_organs_unmodified=True,source_main_leader_end=main.end,planned_true_leaf_nodes=len(nodes),actual_control_surface_nodes=len(actual),omitted_phyllotactic_collar_nodes=omitted,physical_spacing_min_m=min(gap),physical_spacing_max_m=max(gap),physical_spacing_median_m=sorted(gap)[len(gap)//2],new_leaf_groups=len({q['flush_group'] for q in actual}),max_pure_surface_inset_projection_error_m=maxerr,census=census,source_nodes=seats,juvenile_vegetative_bud_geometry='next traced morphology source; adult winter/flower bud source unchanged')
 results.append(result);print(slug,len(nodes),len(actual),len(omitted),'gap f180',recs['old']['arc_gap_m'],recs['new']['arc_gap_m'],'small',recs['old_small']['arc_gap_m'],recs['new_small']['arc_gap_m'],file=sys.stderr)
print(json.dumps(dict(scope='Pure measured existing source control-face, shape vertex seating, real juvenile leaf node timing and source gap comparison. No native Blender author or render, no literal calendar/day claim, no actual post-subdivision surface/pixel acceptance.',native_launch=False,species=results),indent=2))
