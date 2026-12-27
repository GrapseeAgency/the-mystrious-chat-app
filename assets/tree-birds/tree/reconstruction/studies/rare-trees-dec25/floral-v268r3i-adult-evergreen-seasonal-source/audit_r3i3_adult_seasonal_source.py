"""Exact original donor geometry, member topology/attachment and real
species cohort schedules, from pure source only. Double-precision
mathutils-compatible Vector used for both original and new donor; no native
Blender or pixel claim."""
import argparse,sys,hashlib,json,math,re,importlib.util,types
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser()
for n in 'previous','candidate','manifest','output','vector-reference':p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.manifest.read_text());assert all(sha(a.candidate/n)==h for n,h in m['prepared_source_sha256'].items())
sys.path.insert(0,str(a.candidate.resolve()))
# Reuse exact pure vector implementation from previous sealed source audit.
spec=importlib.util.spec_from_file_location('vector_reference',a.vector_reference);vr=importlib.util.module_from_spec(spec);spec.loader.exec_module(vr)
mock=types.ModuleType('mathutils');mock.Vector=vr.Vector;sys.modules['mathutils']=mock
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);x=importlib.util.module_from_spec(spec);spec.loader.exec_module(x);return x
old_org=load('prior_h3_organs',a.previous/'organs.py');new_org=load('new_annual_organs',a.candidate/'organs.py')
old_clock=load('prior_h3_clock',a.previous/'animation_plan.py');new_clock=load('new_annual_clock',a.candidate/'animation_plan.py')
from plant_graph import graph
M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(a.previous/'author.py').read_text()))}
assert M=={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(a.candidate/'author.py').read_text()))}
def wt(rows,f):return float(np.interp(f,*zip(*rows)))
def exact_donor(x,y):
 return x.v==y.v and x.f==y.f and x.mi==y.mi and x.folded_v==y.folded_v and x.leaf_count==y.leaf_count
def tissue_audit(g,flower,rho):
 chosen={i for ids,base,th in g.senescence_members for i in ids};assert chosen=={i for i,(p,t,v)in enumerate(g.senescence_fields)if v==1.}
 assert all(g.senescence_fields[i]==(g.v[i],2.,0.)for i in range(len(g.v))if i not in chosen)
 static=0;distal=[];thresholds=[]
 for ids,base,th in g.senescence_members:
  assert 0.<th<1.;thresholds.append(th)
  roots=ids[:(100 if rho else 18) if flower else 6]
  assert all(g.senescence_fields[i][0]==g.v[i]for i in roots);static+=len(roots)
  distal.extend(math.dist(g.v[i],g.senescence_fields[i][0])for i in ids if i not in roots)
 assert max(distal)>.002
 assert all(sum(i in chosen for i in f)in (0,len(f))for f in g.f)
 # Direct native-input preservation at zero progress and whole-member
 # removal at individual thresholds, no torn shared wood/tissue face.
 return dict(all_original_base_ring_vertices_exact=static,actual_selected_vertices=len(chosen),actual_selected_members=len(g.senescence_members),actual_member_thresholds=thresholds,maximum_distal_wilt_displacement_m=max(distal),nonselected_geometry_exact=True,actual_no_cross_member_faces=True)
rows=[]
for slug in ('rhododendron-arboreum','camellia-japonica'):
 c,axes,sites=graph(slug);rho=slug.startswith('rho')
 old_counts=[];donors=[];thresholds={}
 for v in range(8):
  old,L=old_org.foliage_geo(rho,c,v,M);new,L2=new_org.adult_annual_foliage_geo(rho,c,v,M)
  assert L==L2 and exact_donor(old,new)
  old_counts.append(old.leaf_count)
  old2,_=old_org.foliage_geo(rho,c,v,M,True);new2,_=new_org.foliage_geo(rho,c,v,M,True);assert exact_donor(old2,new2) and old2.leaf_pivots==new2.leaf_pivots
  oldf=old_org.local_anthesis_donor(c,v,rho,M);newf=new_org.local_anthesis_donor(c,v,rho,M)
  assert exact_donor(oldf,newf) and oldf.anthesis_fields==newf.anthesis_fields
  a1=tissue_audit(new,False,rho);a2=tissue_audit(newf,True,rho);thresholds[v]=a1['actual_member_thresholds']
  assert len(a1['actual_member_thresholds'])==(3 if rho else 2) and len(a2['actual_member_thresholds'])==(19 if rho else 6+v%2) and len(set(a2['actual_member_thresholds']))==len(a2['actual_member_thresholds'])
  donors.append(dict(variant=v,original_full_foliage_vertices_faces_material_indices_exact=True,original_fixed_renewal_exact=True,original_full_corolla_and_fold_geometry_exact=True,original_leaf_count=old.leaf_count,leaf=a1,corolla=a2))
 eligible=[s for s in sites if new_clock.seasonal_renewal_site(s,rho)]
 all_mature=[s for s in sites if not s.get('interim') and not s.get('juvenile')]
 leaf_total=sum(old_counts[s['variant']]for s in all_mature)
 old_renew=[s for s in all_mature if s['phase']<.42]
 min_overlap=1.;split=0;max_old_swell=0.
 for s in eligible:
  old=new_clock.foliage_turnover_rows(s,rho);renew=new_clock.scale_rows(new_clock.renewal_rows(s,rho))
  days=np.arange(365,721);values=np.interp(days,*zip(*old))
  for th in thresholds[s['variant']]:
   day=int(days[np.where(values>th)[0][0]])
   grown=wt(renew,day);min_overlap=min(min_overlap,grown);assert grown>=.80
   split+=1
  assert all(wt(old,f)==0 for f in (1,85,115,180,263,365))
 # Count adult canopy old/new leaves as actual discrete source donor units,
 # not arbitrary scale/badge numbers. New fully grown cohort ranges 0..3.
 dates=[]
 for f in (365,390,407,430,450,465,480,500,533,594,648,720):
  loss=0;new_visible=0;complete=0
  for s in eligible:
   phase=wt(new_clock.foliage_turnover_rows(s,rho),f)
   lost=sum(phase>th for th in thresholds[s['variant']]);loss+=lost
   size=wt(new_clock.scale_rows(new_clock.renewal_rows(s,rho)),f)
   if size>.10:new_visible+=3
   if size>.95:complete+=3
  dates.append(dict(frame=f,original_mature_leaf_units=leaf_total,former_H3_renewal_shoots=len(old_renew),new_active_old_leaf_loss=loss,new_visible_replacement_individual_leaves=new_visible,new_near_full_replacement_individual_leaves=complete,actual_combined_visible_leaf_units=leaf_total-loss+new_visible))
  assert leaf_total-loss>leaf_total*.85
 # Preserve original younger timing and initial reproductive anatomy, with
 # new late actual corolla abscission and fruit maturity cohorts.
 flower_sites=[s for s in sites if s['flower']]
 first_loss=[];fruit_release=[];young_bud=[];fruit_actors=0
 for s in flower_sites:
  assert old_clock.flower_schedule(s,rho)==new_clock.flower_schedule(s,rho) and old_clock.flower_open_rows(s,rho)==new_clock.flower_open_rows(s,rho)
  b0,f0,r0,e0=old_clock.flower_rows(s,rho);b1,f1,r1,e1=new_clock.flower_rows(s,rho);assert b0==b1 and e0==e1
  for f in (1,85,115,140,180,235,263):
   assert wt(new_clock.scale_rows(b1),f)<=.00001+1e-12 and wt(new_clock.scale_rows(f1),f)<=.00001+1e-12
  a0,p,e,ret0,ret1,shift=new_clock.flower_schedule(s,rho)
  sen=new_clock.flower_senescence_rows(s,rho)
  assert wt(sen,p)==0 and wt(sen,e-2)==1 and wt(sen,ret0)==0
  first_loss.append(next(f for f in range(p,e)if wt(sen,f)>.64))
  assert wt(new_clock.scale_rows(f1),e-2)>.98 and wt(new_clock.scale_rows(f1),e)<=.00001+1e-12
  if s['phase']<.32:
   fruit_actors+=1;release=next(f for f in range(585,650)if wt(new_clock.scale_rows(r1),f)<.05)
   fruit_release.append(release);assert wt(new_clock.scale_rows(r1),release-1)>.99
   assert wt(new_clock.fruit_maturity_rows(s,rho),585)==1.
 report=dict(species=slug,original_graph_geometry_and_living_source_files_exact=all(sha(a.previous/n)==sha(a.candidate/n)for n in ('plant_graph.py','vascular_skin_final.py','root_refinement.py','bark_refinement.py','graph_text_codec.py')) and (a.candidate/'surface_floor.py').read_text().startswith((a.previous/'surface_floor.py').read_text()),all_actual_original_donor_geometry_preserved=True,actual_species_original_primary_leaf_units_per_old_spray=old_counts,actual_source_donors=donors,actual_mature_shoot_sites=len(all_mature),former_H3_renewal_shoot_sites=len(old_renew),actual_new_renewal_shoot_sites=len(eligible),actual_individual_old_leaf_units_removed=split,minimum_actual_new_replacement_size_at_old_leaf_abscission=min_overlap,actual_mature_canopy_calendar=dates,actual_first_corolla_member_abscission_frame_range=[min(first_loss),max(first_loss)],actual_fruiting_sites=fruit_actors,actual_capsule_full_size_release_range=[min(fruit_release),max(fruit_release)],scope='Actual source graph/donor geometry/member field/scheduled tissue life, no native GN evaluation or optical acceptance.')
 assert report['original_graph_geometry_and_living_source_files_exact']
 rows.append(report);print(slug,'old renewal',len(old_renew),'new',len(eligible),'old individual losses',split,'min overlap',min_overlap,'corolla abscission',report['actual_first_corolla_member_abscission_frame_range'],'fruit release',report['actual_capsule_full_size_release_range'],flush=True)
a.output.write_text(json.dumps(rows,indent=2,sort_keys=True)+'\n');print('SEALED',sha(a.output),flush=True)
