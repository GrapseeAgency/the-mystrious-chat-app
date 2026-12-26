"""Native-free exact juvenile source census after V24731 cambial-only
revision. Use former actual V246 stock receipt and sealed V245 individual
leaf source. For each active primary/secondary wood axis, measure exposed
arc beyond actual source leaf seats OR any active leafy descendant. Give
undetermined non-pioneer actor a conservative potential leaf after actual
birth (overestimates cover rather than claiming falsely bare). No native,
render, visual acceptance or further source addition.
"""
import sys,json,math,hashlib,collections,resource,os
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
for d in ('floral-pair-engine-v2.3-root-ribs','floral-v243-branch-flush-bark-source','floral-v2421-apical-runtime-source'):sys.path.insert(0,str(ROOT/d))
from plant_graph import graph,length_fraction,ArcPath
from animation_plan import scale_rows,pioneer_rows,foliage_rows
from branch_flush_plan import candidate_rows,target
from apical_node_plan import sample_curve
from graph_text_codec import encode_graph
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
PINS={'camellia-japonica':'217f2b4e3bc23d4e4bcd388f5b9e9f0f71b3e285fa7cfc6dfce6da074a837988','rhododendron-arboreum':'4eb8767457402052c84334144f8aa05f3fc8d327697fe1b4b2eccbaa226c805e'}
def census(label,oldbranch,frames):
 cfg,axes,sites=graph(label);rho=label.startswith('rho');prior=ROOT/label/'native-v246-cambial-union-growing-flower-clean-reopen/native-reopen-receipt.json';assert sha(prior)==PINS[label]
 rr=json.loads(prior.read_text());whole,proof=encode_graph(cfg,axes,sites);assert proof==rr['complete_stored_graph_proof'];del whole
 assert rr['v245_actual_native_branch_leaf_proof']['actual_branch_individual_count']==len(oldbranch['nodes'])
 groups=collections.defaultdict(list)
 for j,s in enumerate(sites):
  a=axes[s['axis']]
  if s.get('interim'):
   rows=scale_rows(candidate_rows(a,s,rho)if target(a,s)else pioneer_rows(s));groups[a.id].append((s['station'],rows,'actual original pioneer'))
  else:
   # Give the previous exact source ALL other possible donor support at birth;
   # real native juvenile leaf emergence can be later, so this is purposely
   # a generous coverage upper bound. It cannot invent a bare gap.
   groups[a.id].append((s['station'],[(1,0.),(max(1,s['birth']-1),0.),(s['birth'],1.),(720,1.)],'potential original leaf actor'))
 for n in oldbranch['nodes']:groups[n['source_axis']].append((n['station'],scale_rows(n['attached_scale_rows']),'actual V245 branch individual'))
 children=collections.defaultdict(list)
 for a in axes:
  if a.parent is not None and a.parent>=0:children[a.parent].append(a)
 # Paths from exact immutable prior axial geometry.
 metric={a.id:ArcPath(a.points,a.radii).length for a in axes if a.kind=='wood'and a.order in (1,2)}
 result=[]
 for f in frames:
  front={a.id:length_fraction(a,f)for a in axes}
  def descend(q):
   if q.id in memo:return memo[q.id]
   k=front[q.id]
   near=[(u,kind)for u,rows,kind in groups[q.id]if u<=k+1e-10 and sample_curve(rows,f)>.05]
   viable=[(child.station,'any active leafy descendant')for child in children[q.id]if child.kind=='wood'and child.station<=k+1e-10 and front[child.id]>.00101 and descend(child)[0]]
   hits=near+viable;memo[q.id]=(bool(hits),hits)
   return memo[q.id]
  memo={};active=[];exposed=[]
  for ai,L in metric.items():
   a=axes[ai];u=front[ai];l=L*u
   if l<.08:continue
   _,hits=descend(a);tip=max((v for v,k in hits),default=0.);gap=max(0.,(u-tip)*L)
   rec=dict(axis_id=ai,order=a.order,source_birth=a.birth,source_end=a.end,source_physical_current_axis_arc_m=l,source_tip_station=u,source_last_potential_leaf_or_descendant_station=tip,source_distal_unsupported_by_existing_leaf_arc_m=gap,source_potential_support_count=len(hits),source_true_node_actor_count=sum(1 for v,k in hits if k.startswith('actual')),source_potential_other_leaf_or_child_count=sum(1 for v,k in hits if not k.startswith('actual')))
   active.append(rec)
   threshold=.23 if rho else .14
   if gap>threshold and gap/l>.40:exposed.append(rec)
  exposed.sort(key=lambda r:-r['source_distal_unsupported_by_existing_leaf_arc_m'])
  result.append(dict(frame=f,source_active_primary_secondary_arc_over_8cm_count=len(active),source_distinct_major_exposed_tip_count=len(exposed),source_largest_conservative_distal_bare_arcs=exposed[:20],source_measuring_threshold_m=.23 if rho else .14,source_measuring_relative_fraction=.40,source_true_old_actual_native_stage=rr['states'].get(str(f))))
 return dict(species=label,source_actual_former_stock_sha256=PINS[label],source_original_graph_complete_native_receipt_matches=True,source_prior_exact_branch_individual_count=len(oldbranch['nodes']),source_scope='Conservative existing potential leaf-bearing station or leaf-bearing descendant support, not an image, not a count of needles, not physiological requirement for every internode.',frames=result)
if __name__=='__main__':
 assert len(os.sched_getaffinity(0))==1 and 'bpy'not in sys.modules and sha(Path(sys.executable))=='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85'
 resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 p=ROOT/'floral-v245-young-branch-anatomy-source/actual-source-terminal-branch-node-candidate-proof.json';d=json.loads(p.read_text());out=D/'actual-exact-distal-living-shoot-coverage-source-census.json';assert not out.exists()
 result={'scope':'Exact former independently native V246 stock graph and retained V24731 source clocks; same exact official bundled standalone interpreter, pure conservative source census. No native/candidate modification, no visual acceptance. Dormant or very new growing leafless pieces can be natural; no automatic addition from these counts.','source_exact_existing_fixed_branch_leaf_ledger_file_sha256':sha(p),'species':[census(v['species'],v,(140,180,205))for v in d['species']]}
 out.write_text(json.dumps(result,indent=2)+'\n')
 for d in result['species']:print(d['species'],[(v['frame'],v['source_active_primary_secondary_arc_over_8cm_count'],v['source_distinct_major_exposed_tip_count'],[(k['axis_id'],round(k['source_distal_unsupported_by_existing_leaf_arc_m'],3))for k in v['source_largest_conservative_distal_bare_arcs'][:5]])for v in d['frames']])
