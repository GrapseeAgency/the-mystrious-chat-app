"""Pure source reproduction of current actual V244.1 f180 young tree actor
timing and attachment. No bpy/native launch or source mutation."""
import hashlib,math,json,sys,collections
from pathlib import Path
R=Path(__file__).resolve().parent.parent
for n in ('floral-pair-engine-v2.3-root-ribs','floral-v2421-apical-runtime-source','floral-v243-branch-flush-bark-source'):sys.path.insert(0,str(R/n))
from plant_graph import graph,ArcPath,length_fraction,reach_frame
from vascular_skin_final import Skin
from graph_text_codec import encode_graph
from animation_plan import scale_rows,pioneer_rows,foliage_rows,flower_rows,renewal_rows,branch_rows
from branch_flush_plan import target,candidate_rows
from apical_node_plan import sample_curve,plan_leader_nodes,surface_plan
F=180
H={'camellia-japonica':'d766dabef9e8b4c14e3895c58c64d9acec03bbad85ec55b0158463015f076fe1','rhododendron-arboreum':'e144b2393243b2eeb969f1c085da29b211709bff2c6aea33d3489af148ce88d5'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def scan(slug):
 rho=slug.startswith('rho');p=R/slug/'native-v2441-limit-surface-clean-reopen/native-reopen-receipt.json';assert sha(p)==H[slug];stock=json.loads(p.read_text())
 cfg,axes,sites=graph(slug);encoded,proof=encode_graph(cfg,axes,sites);del encoded
 assert proof==stock['complete_stored_graph_proof'];skin=Skin(cfg,axes,slug);assert skin.proof==stock['whole_connected_skin']
 paths=[ArcPath(a.points,a.radii)for a in axes]
 oldmain,old=plan_leader_nodes(cfg,axes,sites,slug);legacy={i for i,s in old}
 f=F;front=length_fraction(axes[0],f);lead=paths[0].at(front)[0][2];counts=collections.defaultdict(list)
 def prim(i):
  while axes[i].order>1:i=axes[i].parent
  return i
 def record(i,s,kind,rows):
  v=sample_curve(scale_rows(rows),f)
  if v<=.05:return
  a=axes[s['axis']];u=s['station'];z=s['point'][2]
  counts[kind].append(dict(site=i,axis=a.id,order=a.order,primary_axis=prim(a.id),site_birth=s['birth'],physical_axis_birth=a.birth,physical_axis_end=a.end,source_site_reached=reach_frame(a,u),source_axis_front_at_f180=length_fraction(a,f),station=u,scale=v,source_seat_z_m=z,source_site_seat_at_current_axis_reach=length_fraction(a,f)>=u-1e-9,days_since_reach=f-reach_frame(a,u)))
 for i,s in enumerate(sites):
  if s.get('interim'):
   if i not in legacy:record(i,s,'Juvenile pioneer foliage',candidate_rows(axes[s['axis']],s,rho)if target(axes[s['axis']],s)else pioneer_rows(s))
   continue
  if s.get('juvenile'):continue
  record(i,s,'Evergreen leaf cohort',foliage_rows(s))
  if s['phase']<.42:record(i,s,'New flush',renewal_rows(s,rho))
  if s['flower']:
   b,o,fr,_=flower_rows(s,rho);record(i,s,'Resting bud',b);record(i,s,'Open flower',o);record(i,s,'Fruit capsule',fr)
 minor=[]
 for a in axes:
  if a.id in skin.plans:continue
  u=sample_curve(branch_rows(a)[0],f)
  if u<=.005:continue
  q,t,r=paths[a.id].at(u);pts=[p for p,v in zip(a.points,paths[a.id].us)if v<=u]+[q]
  minor.append(dict(axis=a.id,primary=prim(a.id),source_order=a.order,source_birth=a.birth,source_end=a.end,source_bevel_fraction=u,physical_arc_front=length_fraction(a,f),maximum_revealed_source_centerline_z_m=max(v[2]for v in pts),source_full_axis_tip_z_m=a.points[-1][2]))
 # Per-order primary leaf cohorts and exposed branch front gap. Same fixed
 # current site donor dimensions; no fabricated "photo" coverage.
 byaxis=collections.defaultdict(list)
 for q in counts['Juvenile pioneer foliage']:byaxis[q['axis']].append(q)
 primary_rows=[]
 for a in axes:
  if a.order!=1 or a.birth>f:continue
  u=length_fraction(a,f);tip=paths[a.id].at(u)[0];ss=[q for q in byaxis[a.id]if q['scale']>.45];hi=max((q['station']for q in ss),default=0)
  primary_rows.append(dict(axis=a.id,source_seat_z_m=a.points[0][2],source_front=u,true_source_tip_z_m=tip[2],source_current_length_m=u*paths[a.id].length,distance_current_tip_to_latest_substantially_open_old_source_pioneer_node_m=(u-hi)*paths[a.id].length,substantial_existing_direct_pioneer_site_count=len(ss),all_substantial_descendant_pioneer_count=sum(q['primary_axis']==a.id and q['scale']>.45 for q in counts['Juvenile pioneer foliage'])))
 out=dict(species=slug,actual_stock_sha256=H[slug],exact_current_graph_and_source_topology=True,source_frame=f,source_juvenile_main_arc_front=front,source_actual_main_centerline_tip_z_m=lead,actual_control_body_max_z_from_stock_source=max(x[2]for x in skin.positions(f)),current_visible_counts={k:len(v)for k,v in counts.items()},current_substantial_counts={k:sum(x['scale']>.45 for x in v)for k,v in counts.items()},current_maximum_native_source_site_z={k:max(q['source_seat_z_m']for q in v)for k,v in counts.items()},current_source_visibly_scaled_before_true_site_reached={k:[q for q in v if not q['source_site_seat_at_current_axis_reach']]for k,v in counts.items()},current_top_source_actor_sites={k:sorted(v,key=lambda q:q['source_seat_z_m'],reverse=True)[:8]for k,v in counts.items()},current_source_resting_buds=counts['Resting bud'],current_source_visible_minor_axis_count=len(minor),current_source_highest_revealed_minor_curve_centerlines=sorted(minor,key=lambda q:q['maximum_revealed_source_centerline_z_m'],reverse=True)[:8],current_source_highest_full_but_not_necessarily_visible_minor_curve=sorted(minor,key=lambda q:q['source_full_axis_tip_z_m'],reverse=True)[:8],primary_current_source_leaf_gap_rows=primary_rows,actual_stock_f180_substantial_state=stock['states']['180'])
 if rho:
  rr=R/slug/'native-v2441-exact-local-whole-young-f0180/complete.json';assert sha(rr)=='09ec96757d17242543097142fd095c01ddd17c78c37fb95535d321b5fa43ddad';actual=json.loads(rr.read_text())['composition']
  for k in ('Evergreen leaf cohort','Juvenile pioneer foliage','Resting bud'):
   n=k+' ' if k=='Resting bud' else k
   assert len(counts[k])==actual['actual_native_visible_counts_by_type'][n],(k,len(counts[k]),actual['actual_native_visible_counts_by_type'][n])
  out['exact_actual_optical_actor_census_matches_source']=True;out['actual_optical_receipt_sha256']=sha(rr);out['actual_optical_young_body_bounds']=actual['actual_live_body_wood_bounds'];out['actual_optical_fit_bounds']=actual['projection']['world_fit_bounds'];out['actual_optical_curve_meshes_in_fit']=actual['actual_minor_wood_meshes_in_fit']
 return out
if __name__=='__main__':
 p=Path(__file__).with_name('current-actual-young-timing-source-proof.json');assert not p.exists()and 'bpy'not in sys.modules
 x=dict(scope='Exact source graph matches actual independently verified V244.1 native source; reproduced real actor census at f180, no native execution.',species=[scan(s)for s in H])
 p.write_text(json.dumps(x,indent=2)+'\n');print(p.name,p.stat().st_size,sha(p))
