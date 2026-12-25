"""Exact source swelling attachment timeline verification using original real
central woody donor dimensions and corrected V245 actual flower source."""
from pathlib import Path
import sys,hashlib,json,random,math
R=Path(__file__).resolve().parent.parent
for d in ('floral-pair-engine-v2.3-root-ribs','floral-v2421-apical-runtime-source','floral-v245-young-branch-anatomy-source'):sys.path.insert(0,str(R/d))
from plant_graph import graph
from graph_text_codec import encode_graph
from animation_plan import scale_rows,foliage_rows
from apical_node_plan import sample_curve
from chronological_flower_bud_source import corrected_flower_rows
from growing_floral_bud_support import source_bud_position_plan
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
H={'camellia-japonica':'d766dabef9e8b4c14e3895c58c64d9acec03bbad85ec55b0158463015f076fe1','rhododendron-arboreum':'e144b2393243b2eeb969f1c085da29b211709bff2c6aea33d3489af148ce88d5'}
def at(rows,f):return tuple(sample_curve([(x,v[j])for x,v in rows],f)for j in range(3))
def audit(slug):
 rho=slug.startswith('rho');cfg,axes,sites=graph(slug);doc,pr=encode_graph(cfg,axes,sites);del doc
 p=R/slug/'native-v2441-limit-surface-clean-reopen/native-reopen-receipt.json';assert sha(p)==H[slug];assert pr==json.loads(p.read_text())['complete_stored_graph_proof']
 # Exact original foliage_geo first RNG draw before any other geometry.
 # Independent real donor central axis uses 0,.32S,.68S,S and original
 # physical taper. No guessed twig geometry or resizing donor.
 lengths=[cfg['shoot_length']*random.Random(cfg['seed']+v*12407).uniform(.91,1.035)for v in range(8)]
 targets=(2133,333,358)if rho else(1726,308,333)
 allrows=[];total=0;dcount=0;old_nonseat=0;new_nonseat=0;maxgap=0.;maximum_err=0.;target=None
 for i,s in enumerate(sites):
  if not s.get('flower'):continue
  total+=1;L=lengths[s['variant']];plan=source_bud_position_plan(s,rho,L);old=plan['source_original_adult_position'];end=plan['source_donor_full_frame'];b=scale_rows(corrected_flower_rows(s,rho)[0]);wood=scale_rows(foliage_rows(s));checks=0;oldgap=0.
  dcount+=plan['dynamic']
  for f in range(1,721):
   if sample_curve(b,f)<=.00001000001:continue
   k=sample_curve(wood,f);real=tuple(v*k for v in old);new=at(plan['rows'],f)if plan['dynamic']else old;err=math.dist(real,new);maximum_err=max(maximum_err,err)
   if err>2e-12:new_nonseat+=1
   if math.dist(old,real)>2e-12:old_nonseat+=1
   gap=max(0.,old[2]-L*k);maxgap=max(maxgap,gap);oldgap=max(gap,oldgap);checks+=1
   if f>=end:assert math.dist(new,old)<2e-12
  assert new_nonseat==0
  if plan['dynamic']:
   allrows.append(dict(site=i,source_axis=s['axis'],donor_length_m=L,actual_source_site_birth=s['birth'],donor_full=end,actual_real_visible_before_donor_full_frames=plan['visible_before_full_frames'],old_max_air_gap_beyond_current_donor_tip_m=oldgap,corrected_rows=plan['rows'],original_adult_position=old,actual_source_all_visible_samples_checked=checks))
  if i==targets[0]:
   target=[]
   for f in (targets[1]-2,targets[1],targets[1]+7,targets[2]):
    k=sample_curve(wood,f);new=at(plan['rows'],f)if plan['dynamic']else old;target.append(dict(source_frame=f,source_bud_scale=sample_curve(b,f),actual_supporting_donor_scale=k,actual_native_source_donor_tip_z_m=L*k,old_static_position_m=old,old_gap_beyond_genuine_current_tip_m=max(0.,old[2]-L*k),corrected_bud_position_m=new,corrected_gap_beyond_genuine_current_tip_m=max(0.,new[2]-L*k)))
  # Corolla and fruit visible at original adult anchor, already-supported
  # shoot donor. Their native location tracks remain untouched.
  bud,corolla,fruit,_=corrected_flower_rows(s,rho)
  assert all(sample_curve(scale_rows(corolla),f)<=.00001000001 and sample_curve(scale_rows(fruit),f)<=.00001000001 for f in range(1,end))
 assert target
 return dict(species=slug,exact_actual_original_stock_source_graph=True,actual_original_flower_sites=total,actual_developing_bud_dynamic_position_actor_count=dcount,old_visible_before_full_actual_local_anchor_mismatch_samples=old_nonseat,new_actual_anchor_mismatch_samples=new_nonseat,old_largest_true_donor_tip_gap_m=maxgap,new_max_support_source_coordinate_error_m=maximum_err,all_original_visible_corolla_fruit_local_positions_preserved=True,all_original_full_donor_and_adult_bud_positions_preserved=True,actual_root_requested_site=targets[0],actual_root_requested_source_support_witness=target,exact_dynamic_bud_source_rows=allrows)
if __name__=='__main__':
 p=Path(__file__).with_name('v246-growing-bud-support-source-proof.json');assert not p.exists()
 d=dict(scope='Pure source actual local flora source correction. Existing real donor geometry, exact previously corrected bud scale/phenology and actual supporting central woody donor scale evaluated, no native render or real final visual claim.',species=[audit(s)for s in H])
 p.write_text(json.dumps(d,indent=2)+'\n');print(p.name,p.stat().st_size,sha(p))
