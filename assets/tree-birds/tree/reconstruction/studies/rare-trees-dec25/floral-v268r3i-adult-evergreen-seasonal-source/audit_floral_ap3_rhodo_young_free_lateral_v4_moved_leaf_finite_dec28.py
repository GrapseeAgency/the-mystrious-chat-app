"""Distinct V4 existing young two-lateral source f115 changed-leaf-only closure with AABB/BVH culling.
All actual moved existing lateral actor sources, actual grade wood, immediate actual unchanged/
moved old actor neighbors, two real terminal buds. No global wood self-pairs,
seed/leader meristem full acceptance, native, full-life or old 150s rerun.
"""
import hashlib,json,sys,copy
from pathlib import Path
D=Path(__file__).resolve().parent;P=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P)=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7'
direct=D/'floral-ap3-rhodo-young-free-lateral-v4-direct-dec28-proof.json';assert sha(direct)=='086805bddbbe80ff6f6618cbd2c904f86bd32c0f8109449c90adcba476f57a94'
assert json.loads(direct.read_text())['pass_direct']
s=P.read_text();prefix=s[:s.index('tip_rows=[]')];assert prefix.count('matrix(host)@matrix(wind)')==1
prefix=prefix.replace('matrix(host)@matrix(wind)','matrix(wind)@matrix(host)')
exec(compile(prefix,str(P)+' exact actual corrected native order donors','exec'))
from floral_ap3_rhodo_juvenile_distal_internode_cogrowth_v2_dec28 import source as prior_source
from floral_ap3_rhodo_young_free_lateral_internodes_v4_dec28 import source,TARGETS
from floral_ap3_rhodo_terminal_preformed_blade_unfold_dec28 import apply as apply_terminal
from floral_ap3_rhodo_dec28_qualified_artist_candidate import apply_existing_leaf,QUALIFIED_LEAVES
from floral_ap3_juvenile_root_transition_dec28 import transition
from floral_ap3_rhodo_supported_living_tip_v2_dec28 import build
from floral_ap3_exact_source_contact_bvh_dec28 import hits as finite_hits,vector_gap,overlapping
from plant_graph import depth_fraction
previous,old_station,_=prior_source(skin,raw,115)
new,station,meta=source(skin,raw,115)
basal=cfg['base_radius']*depth_fraction(axes[0],115)
a0=transition(skin,previous,115,basal);a1=transition(skin,new,115,basal)
assert a0.faces==a1.faces
face_axis=[skin.face_axis[j]for j,f in enumerate(skin.faces)for _ in a0.replacements.get(j,(f,))]
assert len(face_axis)==len(a0.faces)
for row in visible:
 i=row['id'];g=copy.deepcopy(row['g'])
 if i in QUALIFIED_LEAVES:apply_existing_leaf(g,i,row['site']['variant'],115)
 apply_terminal(g,i,row['site'],row['scale'],115)
 row['g']=g;prior_shift=np.asarray(old_station(row['site']['axis'],row['site']['station']))
 row['world']=row['scale']*np.asarray(g.v)@row['R'].T+row['loc']+prior_shift
 shift=np.asarray(station(row['site']['axis'],row['site']['station']))-prior_shift
 row['shift']=shift;row['candidate_world']=row['world']+shift
moved=[r for r in visible if np.linalg.norm(r['shift'])>1e-12]
assert all(r['site']['axis']in TARGETS for r in moved)
assert len(moved)>0 and {r['id']for r in moved}<={x['site']for x in json.loads(direct.read_text())['actual_existing_mounts']}
# Two actual pre-existing corrected terminal bud meshes, reauthor from measured caps.
for x,y in zip(live_tip_poses(skin,previous,115),live_tip_poses(skin,new,115)):
 b0=build(x,org,M);b1=build(y,org,M)
 assert b0['faces']==b1['faces']
 visible.append(dict(id='tip-'+str(x['axis']),g=types.SimpleNamespace(f=b0['faces']),world=np.asarray(b0['points']),candidate_world=np.asarray(b1['points'])))
print('actual moved source actors',len(moved),'actual neighbor roster',len(visible),flush=True)
def box_hit(A,B):
 return not(np.any(A[4].max(0)<B[3].min(0)-MARGIN)or np.any(A[3].min(0)>B[4].max(0)+MARGIN))
checks=[];sample_errors=[];sampled=0
for diag in (0,1):
 W=[mesh_tri(a0.points,a0.faces,diag),mesh_tri(a1.points,a1.faces,diag)]
 cache={}
 for r in visible:cache[r['id']]=[mesh_tri(r['world'],r['g'].f,diag),mesh_tri(r['candidate_world'],r['g'].f,diag)]
 for r in moved:
  i=r['id'];A=cache[i];axis=r['site']['axis']
  contact=[];narrow=[];near=[];neighbor={};checked=[]
  for k in (0,1):
   c,n,b=finite_hits(A[k],W[k],bounded_gap,MARGIN);contact.append(c);narrow.append(n);near.append(b)
   # Direct paired actual source replay of unchanged scalar vs vector
   # gap on actual culling pairs; conservative boundary scalar fallback
   # applies everywhere, not just this spot-check.
   if sampled<1024:
    for ii,jj in overlapping(A[k],W[k],MARGIN):
     count=min(64,len(ii),1024-sampled);ii=ii[:count];jj=jj[:count];x=A[k][1][ii];y=W[k][1][jj]
     g=vector_gap(x,y);scalar=np.array([bounded_gap(a,b)for a,b in zip(x,y)])
     assert np.all((g<=MARGIN)==(scalar<=MARGIN))
     good=np.isfinite(g)&np.isfinite(scalar)
     sample_errors.extend(np.abs(g[good]-scalar[good]).tolist());sampled+=count
     if sampled>=1024:break
  for o in visible:
   j=o['id']
   if j==i:continue
   B=cache[j]
   if not(box_hit(A[0],B[0])or box_hit(A[1],B[1])):continue
   checked.append(j);c0,n0,b0=finite_hits(A[0],B[0],bounded_gap,MARGIN)if box_hit(A[0],B[0])else(set(),0,0)
   c1,n1,b1=finite_hits(A[1],B[1],bounded_gap,MARGIN)if box_hit(A[1],B[1])else(set(),0,0)
   neighbor[str(j)]=dict(old_face_pairs=len(c0),new_face_pairs=len(c1),new_pair_count=len(c1-c0),tests=n0+n1,borderline_scalar=b0+b1)
  f0={p for p in contact[0]if face_axis[p[1]]!=axis};f1={p for p in contact[1]if face_axis[p[1]]!=axis}
  own0=len(contact[0])-len(f0);own1=len(contact[1])-len(f1)
  qualified=not(f1-f0)and all(v['new_pair_count']==0 for v in neighbor.values())and (own1>0 or own0==0)
  checks.append(dict(site=i,axis=axis,diagonal=diag,old_own_pairs=own0,new_own_pairs=own1,old_foreign_pairs=len(f0),new_foreign_pairs=len(f1),new_foreign_pair_count=len(f1-f0),new_foreign_face_ids=sorted({p[1]for p in f1-f0}),actual_wood_narrow_tests=sum(narrow),actual_wood_borderline_scalar=sum(near),immediate_checked_neighbors=checked,neighbor_results=neighbor,pass_finite=qualified))
  print('finite',diag,i,qualified,'own',own0,own1,'foreign',len(f1-f0),'new neighbor',[(k,v['new_pair_count'])for k,v in neighbor.items()if v['new_pair_count']],flush=True)
receipt=dict(scope='actual V4 changed existing young lateral f115 leaf actors, prior V3 leaf expansion preserved, immediate source neighbors exact candidate grade wood; no native or whole tree acceptance',source_sha256=sha(D/'floral_ap3_rhodo_young_free_lateral_internodes_v4_dec28.py'),bvh_source_sha256=sha(D/'floral_ap3_exact_source_contact_bvh_dec28.py'),actual_direct_source_proof_sha256=sha(direct),audit_sha256=sha(Path(__file__)),source_margin_m=MARGIN,scalar_vector_comparison_actual_pairs=sampled,scalar_vector_gap_max_difference_m=max(sample_errors or[0.]),checks=checks,pass_finite=all(x['pass_finite']for x in checks),previous_150s_broad_audit_held=True,whole_wood_self_clearance_unverified=True,seed_and_leader_meristem_not_in_checked_neighbor_roster=True,native_acceptance=False)
a.output.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print('FINITE',receipt['pass_finite'],sha(a.output),flush=True)
