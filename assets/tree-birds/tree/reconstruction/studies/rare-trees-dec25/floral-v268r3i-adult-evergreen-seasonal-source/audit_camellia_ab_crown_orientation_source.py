"""Actual donor frames and exact source site rolls. No native/shape dates."""
import argparse,hashlib,importlib.util,json,math,pathlib,re,sys,types,collections
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('candidate',type=pathlib.Path);p.add_argument('stub',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old={p.name:h(p)for p in sorted(a.base.glob('*.py'))};new={p.name:h(p)for p in sorted(a.candidate.glob('*.py'))}
assert [k for k in old if old[k]!=new[k]]==['author.py'];assert set(new)-set(old)=={'camellia_crown_orientation.py'}
spec=importlib.util.spec_from_file_location('stub',a.stub);stub=importlib.util.module_from_spec(spec);spec.loader.exec_module(stub);m=types.ModuleType('mathutils');m.Vector=stub.Vector;sys.modules['mathutils']=m
sys.path.insert(0,str(a.candidate))
from plant_graph import graph
from organs import adult_annual_foliage_geo
from camellia_crown_orientation import cluster_signature,camellia_crown_roll,exposure,align_z,local_roll
from animation_plan import seasonal_renewal_site,foliage_rows,renewal_rows,foliage_turnover_rows
cfg,axes,sites=graph('camellia-japonica')
M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(a.candidate/'author.py').read_text()))}
signatures=[];geos=[]
for v in range(8):
 g,L=adult_annual_foliage_geo(False,cfg,v,M);geos.append(g);signatures.append(cluster_signature(g))
 assert len(signatures[-1])==g.leaf_count
rows=[];before=[];after=[];leaves=0;renewal=0;axes_changed=set();max_rigid=0.;counts=collections.Counter()
for i,s in enumerate(sites):
 sig=signatures[s['variant']];theta=camellia_crown_roll(s,sig)
 if s.get('interim')or s.get('juvenile')or s.get('individual_upper')or s.get('flower'):
  assert theta==0.;counts['protected']+=1;continue
 e0=exposure(sig,s,0.);e1=exposure(sig,s,theta);before.append(e0);after.append(e1)
 assert abs(theta)<=.88 and e1>=e0-1.e-12
 if not theta:continue
 counts['rolled']+=1;axes_changed.add(s['axis']);leaves+=len(sig);renewal+=bool(seasonal_renewal_site(s,False))
 assert e1-e0>=.004-1.e-12
 g=geos[s['variant']];p=s['point'];t=s['tangent']
 # Every original leaf base lies on same actual central stem centerline.
 # Rigid orientation cannot change pairwise local geometric distances.
 for lo,hi,base in g.leaf_pivots:
  assert math.dist(base,local_roll(base,theta))<1.e-13
  for k in (lo,lo+17,(lo+hi)//2,hi-1):
   q=g.v[k];r=g.v[lo]
   max_rigid=max(max_rigid,abs(math.dist(q,r)-math.dist(local_roll(q,theta),local_roll(r,theta))))
 rows.append([i,s['axis'],s['variant'],theta,e0,e1])
assert counts['rolled']>50 and max_rigid<1.e-12
r={'source_only':True,'native_or_optical_acceptance':False,'source_sha256':new,'unchanged_previous_modules':len(old)-1,'actual_source_sites':len(sites),'actual_eligible_mature_nonflower_sites':len(before),'protected_original_sites':counts['protected'],'actual_rolled_sites':counts['rolled'],'actual_rolled_leaf_blades':leaves,'actual_rolled_renewal_sites':renewal,'actual_rolled_source_axes':len(axes_changed),'max_rigid_distance_error_m':max_rigid,'mean_light_exposure_score_before':sum(before)/len(before),'mean_light_exposure_score_after':sum(after)/len(after),'minimum_rolled_score_gain':min(r[-1]-r[-2]for r in rows),'max_abs_roll_radians':max(abs(r[3])for r in rows),'actual_variant_leaf_counts':[len(x)for x in signatures],'rows':rows}
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print({k:v for k,v in r.items()if k not in ('rows','source_sha256')})
