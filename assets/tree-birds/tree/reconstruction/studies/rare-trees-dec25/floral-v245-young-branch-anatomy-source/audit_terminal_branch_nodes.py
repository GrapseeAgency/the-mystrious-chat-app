"""Bounded pure source actual-metric terminal branch node candidate proof."""
import hashlib,json,sys,collections,math,struct,bisect
from pathlib import Path
R=Path(__file__).resolve().parent.parent
for q in ('floral-pair-engine-v2.3-root-ribs','floral-v2421-apical-runtime-source','floral-v243-branch-flush-bark-source','floral-v244-apical-evaluated-skin-source','floral-v244-integrated-physical-candidate'):sys.path.insert(0,str(R/q))
from terminal_branch_leaf_nodes import make_candidate_plan,scale
from plant_graph import graph,length_fraction,add,mul,sub,norm,dot
from vascular_skin_final import Skin
from graph_text_codec import encode_graph
from native_anatomy import shape_frames
from limit_apical_seats import LimitSubdivision
from limit_support_track import source_sample,interpolated_quad
H={'camellia-japonica':'d766dabef9e8b4c14e3895c58c64d9acec03bbad85ec55b0158463015f076fe1','rhododendron-arboreum':'e144b2393243b2eeb969f1c085da29b211709bff2c6aea33d3489af148ce88d5'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def f32(v):return struct.unpack('f',struct.pack('f',v))[0]
def scan(slug):
 p=R/slug/'native-v2441-limit-surface-clean-reopen/native-reopen-receipt.json';assert sha(p)==H[slug];stock=json.loads(p.read_text())
 cfg,axes,sites=graph(slug);doc,proof=encode_graph(cfg,axes,sites);del doc;assert proof==stock['complete_stored_graph_proof']
 skin=Skin(cfg,axes,slug);assert skin.proof==stock['whole_connected_skin']
 plan=make_candidate_plan(cfg,axes,sites,skin,slug);nodes=plan['nodes'];cc=LimitSubdivision(skin.faces,nodes);ids=cc.indices
 frames=shape_frames();needframes=set()
 for n in nodes:
  for f in (140,180,205):
   if scale(n,f)>.05:
    needframes.add(frames[bisect.bisect_right(frames,f)-1]);needframes.add(frames[bisect.bisect_left(frames,f)])
 # Actual same complete source coordinates, float32 as current stock native
 # KeyBlocks; just the exact local sparse fan, no new native run.
 coords={}
 for f in sorted(needframes):
  v=skin.positions(f);coords[f]={i:tuple(f32(e)for e in v[i])for i in ids}
 # Verify actual local source physical finite seat on each living display,
 # same existing stock limit method. Full integer source proof follows when
 # independent author/stock binding is prepared.
 samples=[]
 for n in nodes:
  fi,near,corner,uv,used=cc.plan[n['id']]
  a=axes[n['source_axis']]
  for f in (140,180,205):
   if scale(n,f)<=.05:continue
   k=frames[bisect.bisect_right(frames,f)-1];l=frames[bisect.bisect_left(frames,f)];t=(f-k)/(l-k)if k!=l else 0
   aa=cc.evaluate_patch(fi,coords[k]);bb=cc.evaluate_patch(fi,coords[l]);own=aa if k==l else [interpolated_quad(i,j,t)for i,j in zip(aa,bb)]
   assert n['station']<length_fraction(a,f)
   q,diag,inset=source_sample(own,corner,uv,n['actual_radial_direction'])
   assert all(math.isfinite(v)for v in q) and .0003-1e-9<=inset<=.00075+1e-9
   samples.append(dict(node_id=n['id'],source_axis=n['source_axis'],frame=f,scale=scale(n,f),actual_source_limit_seat_candidate_m=q,source_two_native_diagonal_disagreement_m=diag,source_candidate_inset_m=inset))
 plan['actual_v2441_source_stock_sha256']=H[slug];plan['actual_source_closure_complete_graph_and_topology_exact']=True;plan['source_physical_sample_count']=len(samples);plan['source_limit_physical_candidate_samples']=samples
 plan['stage_counts']={str(f):dict(visible_new_individuals=sum(scale(n,f)>.05 for n in nodes),substantially_open_new_individuals=sum(scale(n,f)>.45 for n in nodes),sum_previous_naked_end_lengths_m=sum(x['previous_substantial_leaf_gap_m']for a in plan['affected_axis_metrics']for x in a['source_witness_gaps']if x['frame']==f),sum_candidate_naked_end_lengths_m=sum(x['candidate_substantial_leaf_gap_m']for a in plan['affected_axis_metrics']for x in a['source_witness_gaps']if x['frame']==f))for f in (140,180,205)}
 return plan
if __name__=='__main__':
 p=Path(__file__).with_name('actual-source-terminal-branch-node-candidate-proof.json');assert not p.exists()and 'bpy'not in sys.modules
 doc=dict(scope='Pure source fixed real branch leaf node candidate bound to exact stored V244.1 source. Actual native rendering/physical full timeline not yet performed.',species=[scan(s)for s in H])
 p.write_text(json.dumps(doc,indent=2)+'\n');print(p.name,p.stat().st_size,sha(p))
