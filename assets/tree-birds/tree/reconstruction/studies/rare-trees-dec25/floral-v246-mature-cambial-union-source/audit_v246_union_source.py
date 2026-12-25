"""Source-only geometry audit of distinct V246 seam construction, comparing
exact prior native-stock-bound source metrics and same actual V244.1 stored
cambial control geometry. No native launch or write to prior sources."""
import sys,json,hashlib,struct,time,math
from pathlib import Path
R=Path(__file__).resolve().parent.parent
for d in ('floral-v2441-mature-anatomy-source-audit','floral-pair-engine-v2.3-root-ribs','floral-v244-apical-evaluated-skin-source','floral-v2421-apical-runtime-source'):sys.path.insert(0,str(R/d))
from audit_actual_mature_root_and_fork_source import local_junction_audit,root_audit
from plant_graph import graph
from vascular_skin_final import Skin
from limit_apical_seats import LimitSubdivision
from root_refinement import RootTerrain
from surface_floor import MeshGrade
from graph_text_codec import encode_graph
from cambial_union_zipper_v246 import SkinV246,TARGETS
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def f32(v):return struct.unpack('f',struct.pack('f',v))[0]
OLD=R/'floral-v2441-mature-anatomy-source-audit/actual-source-mature-root-fork-evidence.json';assert sha(OLD)=='33cb9a475a742ed679f191853249d2f7c759f60722cfb7a3b54cb462e04f4966'
def scan(s):
 slug=s['species'];cfg,axes,sites=graph(slug);stockp=R/slug/'native-v2441-limit-surface-clean-reopen/native-reopen-receipt.json';assert sha(stockp)==s['actual_native_stock_sha256'];stock=json.loads(stockp.read_text());doc,pr=encode_graph(cfg,axes,sites);del doc;assert pr==stock['complete_stored_graph_proof']
 old=Skin(cfg,axes,slug);assert old.proof==stock['whole_connected_skin']
 t=time.monotonic();new=SkinV246(cfg,axes,slug);elapsed=time.monotonic()-t;print(slug,'same-coordinate candidate zipper built',round(elapsed,2),flush=True)
 assert old.descriptors==new.descriptors and old.plans==new.plans and old.start==new.start and old.rootangles==new.rootangles
 assert new.proof['vertices']==old.proof['vertices'] and new.proof['connected_components']==1 and new.proof['boundary_edges']==new.proof['orientation_errors']==0 and new.proof['euler_characteristic']==2
 # Original source shape vertices exact through genuine developmental
 # stages, independent of candidate face connectivity.
 same={}
 for f in (1,85,140,180,205,365,720):
  a=old.positions(f);b=new.positions(f);assert a==b
  same[str(f)]=dict(points=len(a),byte_identity_sha256=hashlib.sha256(struct.pack('<'+'f'*(len(a)*3),*(x for p in a for x in p))).hexdigest())
 # Only selected mixed-axis bridge patches may change.
 buckets=lambda skin:{i:sorted(f for f in skin.faces if len({skin.descriptors[j][0]for j in f})>1 and i in {skin.descriptors[j][0]for j in f} and skin.holes.get(i,(None,None))[0]in{skin.descriptors[j][0]for j in f})for i in skin.holes}
 # linear single traversal to retain exact side-face arrays + mixed bins
 def split(skin):
  original=[];mixed={}
  for f in skin.faces:
   a={skin.descriptors[v][0]for v in f}
   if len(a)==1:original.append(f);continue
   child=[i for i in a if i in skin.holes and skin.holes[i][0]in a];assert len(child)==1
   mixed.setdefault(child[0],[]).append(f)
  return original,mixed
 oa,ob=split(old);na,nb=split(new)
 assert oa==na and set(ob)==set(nb)
 changed=sorted(i for i in ob if ob[i]!=nb[i]);assert set(changed)<=set(TARGETS[slug])
 shape=[tuple(f32(x)for x in p)for p in new.positions(365)];cc=LimitSubdivision(new.faces,[])
 r=local_junction_audit(new,axes,shape,cc)
 oldrows={x['child_axis_id']:x for x in s['source_limit_welded_junctions']['rows']};newrows={x['child_axis_id']:x for x in r['rows']}
 rows=[]
 for i in TARGETS[slug]:
  a=oldrows[i];b=newrows[i]
  rows.append(dict(axis=i,kind=a['kind'],old_turns_over_90=a['source_limit_seam_normal_turns_over_90deg'],new_turns_over_90=b['source_limit_seam_normal_turns_over_90deg'],old_p95_deg=a['source_limit_seam_adjacent_subquad_normal_turn_degrees_p95'],new_p95_deg=b['source_limit_seam_adjacent_subquad_normal_turn_degrees_p95'],old_max_deg=a['source_limit_seam_adjacent_subquad_normal_turn_degrees_max'],new_max_deg=b['source_limit_seam_adjacent_subquad_normal_turn_degrees_max'],old_aspect_max=a['source_limit_mixed_subquad_aspect_ratio_max'],new_aspect_max=b['source_limit_mixed_subquad_aspect_ratio_max']))
 unchanged=[dict(axis=i,old_p95=oldrows[i]['source_limit_seam_adjacent_subquad_normal_turn_degrees_p95'],new_p95=newrows[i]['source_limit_seam_adjacent_subquad_normal_turn_degrees_p95']) for i in oldrows if i not in TARGETS[slug]]
 terrain=RootTerrain(cfg,axes);g0=terrain.grid();g=MeshGrade([f32(x)for x in g0],[(f32(x),f32(y),f32(terrain.height(x,y)))for x in g0 for y in g0])
 roots=root_audit(new,axes,cfg,shape,cc,g,stock['v22_actual_root_terrain_contact'])
 return dict(species=slug,actual_baseline_native_stock_sha256=sha(stockp),same_actual_source_graph_identity=True,same_source_cambial_coordinates_all_witnesses=same,all_unchanged_side_faces=len(oa),changed_mixed_junction_ids=changed,old_source_topology=old.proof,new_source_topology=new.proof,source_build_seconds=round(elapsed,3),target_compared_actual_source_limit_seam_turns=rows,nontarget_metrics_unchanged=unchanged,old_total_target_turns_over90=sum(x['old_turns_over_90']for x in rows),new_total_target_turns_over90=sum(x['new_turns_over_90']for x in rows),old_max_target_p95=max(x['old_p95_deg']for x in rows),new_max_target_p95=max(x['new_p95_deg']for x in rows),targeted_seams_with_worse_source_fold_count=[x['axis']for x in rows if x['new_turns_over_90']>x['old_turns_over_90']],candidate_source_roots=roots,candidate_source_zipper_roster=new.v246_seam_rows)
if __name__=='__main__':
 p=Path(__file__).with_name('v246-mature-union-source-candidate-proof.json');assert not p.exists()and 'bpy'not in sys.modules
 q=dict(scope='Actual native-stock-bound mature source shape/geometry topology candidate. No new native source authored/reopened/rendered. Strict unchanged vertices and coordinate source; source-only seam quality estimates.',actual_v2441_diagnosis_sha256=sha(OLD),species=[scan(s)for s in json.loads(OLD.read_text())['species']])
 p.write_text(json.dumps(q,indent=2)+'\n');print(p.name,p.stat().st_size,sha(p))
