"""Verify new sealed union connectivity preserves exact original measured
main, lower juvenile and V245 fixed branch node plans, not silently relocate
existing organs. Same bundled Python as author. No native/scene launch."""
import sys,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent
for d in ('floral-pair-engine-v2.3-root-ribs','floral-v241-juvenile-surface-seats','floral-v2421-apical-runtime-source','floral-v243-branch-flush-bark-source','floral-v245-young-branch-anatomy-source'):sys.path.insert(0,str(R/d))
from plant_graph import graph
from vascular_skin_final import Skin
from sealed_cambial_skin_v246 import SealedSkinV246
from apical_node_plan import plan_leader_nodes,surface_plan
from surface_seats import plan_surface_seats
from terminal_branch_leaf_nodes import make_candidate_plan
def canon(q):return json.dumps(q,sort_keys=True,separators=(',',':')).encode()
def sh(q):return hashlib.sha256(canon(q)).hexdigest()
M={'camellia-japonica':('1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644','35707e380d98cf34148c00ba8317d1c8c623872d64c5930369c0e90f14216174'),'rhododendron-arboreum':('c720abcfb011ac25169bcfa422b9ebbc33a29e6a1c8db27724ed6a1c7766abda','6c8468f6c563353a4bc44239b6c8c7d8902125e92a49a13df07f48e4eadcbe6c')}
def audit(slug):
 cfg,axes,sites=graph(slug);a=Skin(cfg,axes,slug);b=SealedSkinV246(cfg,axes,slug)
 assert a.descriptors==b.descriptors and a.plans==b.plans and a.start==b.start and a.rootangles==b.rootangles
 planned,old=plan_leader_nodes(cfg,axes,sites,slug);ma,oa=surface_plan(a,planned);mb,ob=surface_plan(b,planned)
 ledger=dict(species=slug,old_main_leader_pioneer_sites=sorted(i for i,q in old),active_nodes=ma,omitted_collar_nodes=oa)
 assert ma==mb and oa==ob and sh(ledger)==M[slug][0]
 la=plan_surface_seats(a,sites,slug);lb=plan_surface_seats(b,sites,slug);assert la==lb
 ba=make_candidate_plan(cfg,axes,sites,a,slug);bb=make_candidate_plan(cfg,axes,sites,b,slug);assert ba==bb
 doc=dict(species=slug,nodes=bb['nodes'],source_existing_branch_axes=sorted({n['source_axis']for n in bb['nodes']}));assert sh(doc)==M[slug][1]
 return dict(species=slug,source_body_descriptors_and_parameters_exact=True,source_main_node_count=len(ma),source_main_ledger_sha256=sh(ledger),source_lower_six_original_seat_plans_exact=True,source_lower_six_seat_plan_sha256=sh(la),source_V245_real_branch_node_count=len(bb['nodes']),source_V245_branch_ledger_sha256=sh(doc),source_switching_seam_preserves_all_original_real_node_ids_dimensions_clocks=True)
if __name__=='__main__':
 p=D/'v246-exact-unchanged-physical-node-plans.json';assert not p.exists();d=dict(scope='Exact original source node plan identity on sealed geometry seam revision. Actual new stock physical evaluation still needed.',species=[audit(s)for s in M]);p.write_text(json.dumps(d,indent=2)+'\n');print(p.name,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
