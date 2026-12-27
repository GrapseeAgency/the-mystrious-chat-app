"""Selected true upper leaf donor morphs and exact source map verify.
No shape-date calls. Prior f115 collision source diagnostic composed."""
import argparse,hashlib,json,pathlib,sys,math,importlib.util,types,re,copy
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('candidate',type=pathlib.Path);p.add_argument('stub',type=pathlib.Path);p.add_argument('opt',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old={p.name:h(p)for p in sorted(a.base.glob('*.py'))};new={p.name:h(p)for p in sorted(a.candidate.glob('*.py'))}
assert [k for k in old if old[k]!=new[k]]==['author.py'];assert set(new)-set(old)=={'juvenile_arrangement.py'}
s=importlib.util.spec_from_file_location('stub',a.stub);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);mu=types.ModuleType('mathutils');mu.Vector=m.Vector;sys.modules['mathutils']=mu
sys.path.insert(0,str(a.candidate))
from plant_graph import graph
from organs import juvenile_upper_leaf_geo
from juvenile_arrangement import JUVENILE_ARRANGEMENT,flex_upper_blade
M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(a.candidate/'author.py').read_text()))}
opt=json.loads(a.opt.read_text());rows=[];contacts={}
for x in opt['rows']:
 slug=x['species'];cfg,axes,sites=graph(slug);rho=slug.startswith('rhodo')
 expected={int(k):(int(v[4]),float(v[0]),float(v[1]))for k,v in x['selected_site_flex'].items()}
 assert JUVENILE_ARRANGEMENT[slug]==expected
 oldpairs={(q[0],q[2]):q[-1]for q in x['baseline_contact_pairs']};newpairs={(q[0],q[2]):q[-1]for q in x['contact_pairs']}
 assert set(newpairs)<=set(oldpairs) and all(v<=oldpairs[k]for k,v in newpairs.items())
 contacts[slug]={'baseline':sum(oldpairs.values()),'candidate':sum(newpairs.values()),'residual_hold':True,'new_contact_pairs':0}
 for sid,(v,pitch,roll) in expected.items():
  s=sites[sid];assert s['individual_upper'] and s['variant']==v
  g=juvenile_upper_leaf_geo(rho,cfg,v,M);q=flex_upper_blade(copy.deepcopy(g),pitch,roll)
  assert g.f==q.f and g.mi==q.mi and g.leaf_pivots==q.leaf_pivots and g.v[:18]==q.v[:18]
  assert g.cam_leaf_uv==q.cam_leaf_uv and g.cam_leaf_metres==q.cam_leaf_metres
  n=35 if rho else 49;t0=min(math.dist(g.v[i],g.v[i+1])for i in range(18,18+n*14,2));t1=min(math.dist(q.v[i],q.v[i+1])for i in range(18,18+n*14,2))
  assert t1>=.9*t0
  rows.append({'species':slug,'site':sid,'variant':v,'actual_host_axis':s['axis'],'actual_host_station':s['station'],'actual_host_point':s['point'],'actual_host_azimuth':s['real_leaf_azimuth'],'original_birth':s['birth'],'pitch_rad':pitch,'roll_rad':roll,'actual_fixed_petiole_vertices':18,'actual_min_shell_thickness_before_m':t0,'actual_min_shell_thickness_after_m':t1,'actual_max_distal_vertex_movement_m':max(math.dist(x,y)for x,y in zip(g.v,q.v))})
r={'source_only':True,'frame_115_source_model_contact_diagnostic_sha256':h(a.opt),'native_or_full_lifecycle_collision_acceptance':False,'actual_selected_donor_sites':rows,'source_contact_summary':contacts,'original_graph_geometry_and_clocks_byte_exact':True,'source_sha256':new}
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(len(rows),contacts,flush=True)
