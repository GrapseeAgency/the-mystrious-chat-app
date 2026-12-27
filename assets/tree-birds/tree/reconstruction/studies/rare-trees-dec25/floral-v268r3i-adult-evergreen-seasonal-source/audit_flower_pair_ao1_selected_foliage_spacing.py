"""Five exact targeted juvenile foliage member blade morphs.
No shape-date scan; compose one actual source f115 contact diagnostic."""
import argparse,hashlib,json,pathlib,sys,math,importlib.util,types,re,copy
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('candidate',type=pathlib.Path);p.add_argument('stub',type=pathlib.Path);p.add_argument('opt',type=pathlib.Path);p.add_argument('an',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old={p.name:h(p)for p in sorted(a.base.glob('*.py'))};new={p.name:h(p)for p in sorted(a.candidate.glob('*.py'))}
assert [k for k in old if old[k]!=new[k]]==['author.py'];assert set(new)-set(old)=={'juvenile_foliage_spacing.py'}
s=importlib.util.spec_from_file_location('stub',a.stub);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);mu=types.ModuleType('mathutils');mu.Vector=m.Vector;sys.modules['mathutils']=mu
sys.path.insert(0,str(a.candidate))
from plant_graph import graph
from organs import adult_annual_foliage_geo
from animation_plan import seasonal_renewal_site
from juvenile_foliage_spacing import JUVENILE_FOLIAGE_SPACING,foliage_members,flex_foliage_member
M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(a.candidate/'author.py').read_text()))}
opt=json.loads(a.opt.read_text());an={x['species']:x for x in json.loads(a.an.read_text())['rows']};rows=[];contacts={}
for x in opt['rows']:
 slug=x['species'];rho=slug.startswith('rhodo');cfg,axes,sites=graph(slug)
 expected={int(k):tuple((int(v[0]),float(v[1]),float(v[2]))for v in vs)for k,vs in x['selected_juvenile_foliage_members'].items()}
 assert JUVENILE_FOLIAGE_SPACING[slug]==expected
 assert x['baseline_contact_pairs']==an[slug]['contact_pairs']
 oldpairs={(q[0],q[2]):q[-1]for q in x['baseline_contact_pairs']};newpairs={(q[0],q[2]):q[-1]for q in x['contact_pairs']}
 assert set(newpairs)<=set(oldpairs) and all(v<=oldpairs[k]for k,v in newpairs.items())
 contacts[slug]={'baseline':sum(oldpairs.values()),'candidate':sum(newpairs.values()),'no_new_inter_site_pairs':True,'native_full_collision_acceptance':False}
 for sid,changes in expected.items():
  site=sites[sid];assert site['juvenile'] and not site['flower'] and not seasonal_renewal_site(site,rho)
  g,S=adult_annual_foliage_geo(rho,cfg,site['variant'],M);q=copy.deepcopy(g);members=foliage_members(g,rho)
  for j,pitch,roll in changes:
   lo,hi,fr=members[j];before=copy.deepcopy(q)
   flex_foliage_member(q,rho,j,pitch,roll)
   assert before.v[:lo+18]==q.v[:lo+18] and before.v[hi:]==q.v[hi:]
   assert before.f==q.f and before.mi==q.mi and before.leaf_pivots==q.leaf_pivots
   assert [x[1:]for x in before.senescence_fields]==[x[1:]for x in q.senescence_fields]
   assert before.senescence_fields[:lo+18]==q.senescence_fields[:lo+18] and before.senescence_fields[hi:]==q.senescence_fields[hi:]
   n=35 if rho else 49;t0=min(math.dist(before.v[i],before.v[i+1])for i in range(lo+18,lo+18+n*14,2));t1=min(math.dist(q.v[i],q.v[i+1])for i in range(lo+18,lo+18+n*14,2));assert t1>=.9*t0
   probe=next(v for v in x['selected_juvenile_foliage_members'][str(sid)]if v[0]==j);assert probe[4]<probe[3] and probe[6]<=probe[5]
   rows.append({'species':slug,'site':sid,'member':j,'variant':site['variant'],'original_host_axis':site['axis'],'original_host_station':site['station'],'original_site_birth':site['birth'],'actual_fixed_petiole_vertices':18,'physical_pitch_rad':pitch,'actual_min_shell_thickness_m':t1,'max_actual_vertex_change_m':max(math.dist(v,w)for v,w in zip(before.v[lo:hi],q.v[lo:hi])),'targeted_member_crossings_before':probe[3],'targeted_member_crossings_after':probe[4],'intra_donor_member_crossings_before':probe[5],'intra_donor_member_crossings_after':probe[6]})
  assert q.cam_leaf_metres==g.cam_leaf_metres and q.cam_leaf_uv==g.cam_leaf_uv and q.rho_mature_leaf_metres==g.rho_mature_leaf_metres and q.rho_mature_leaf_uv==g.rho_mature_leaf_uv
r={'source_only':True,'frame_115_source_model_contact_diagnostic_sha256':h(a.opt),'prior_AN_scope_sha256':h(a.an),'native_or_full_lifecycle_collision_acceptance':False,'actual_selected_donor_members':rows,'source_contact_summary':contacts,'original_graph_geometry_and_clocks_byte_exact':True,'source_sha256':new}
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(len(rows),contacts,flush=True)
