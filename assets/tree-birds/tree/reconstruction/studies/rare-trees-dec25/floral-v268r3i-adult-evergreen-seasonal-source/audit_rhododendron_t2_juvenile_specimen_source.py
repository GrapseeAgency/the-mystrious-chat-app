"""Source-only audit of exact fixed-date native specimen's geometry and actor inputs."""
import argparse,ast,collections,hashlib,importlib.util,json,pathlib,random,re,struct,sys,types
p=argparse.ArgumentParser();p.add_argument('engine',type=pathlib.Path);p.add_argument('plan',type=pathlib.Path);p.add_argument('author',type=pathlib.Path);p.add_argument('vector_stub',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
stub=load('vector_stub',a.vector_stub);m=types.ModuleType('mathutils');m.Vector=stub.Vector;sys.modules['mathutils']=m
sys.path.insert(0,str(a.engine));p=load('actual_specimen_plan',a.plan);z=p.build_plan()
import organs,plant_graph as pg
cfg=z['cfg'];source=(a.engine/'author.py').read_text();author=a.author.read_text();ast.parse(author)
assert source[source.index('materials=[];M={}'):source.index('stage("materials_ready"')] in author
M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',source))}
assert len(z['points'])==37618 and len(z['skin'].faces)==38054
def digest(g):
 return {'vertices':len(g.v),'faces':len(g.f),'actual_leaf_blades':g.leaf_count,'actual_vertex_float32_sha256':hashlib.sha256(b''.join(struct.pack('<fff',*q)for q in g.v)).hexdigest(),'actual_faces_sha256':hashlib.sha256(json.dumps(g.f,separators=(',',':')).encode()).hexdigest(),'actual_material_indices_sha256':hashlib.sha256(json.dumps(g.mi,separators=(',',':')).encode()).hexdigest()}
donors={}
for r in z['active']:
 k,v=r['kind'],r['variant'];key=f'{k}:{v}'
 if key not in donors:
  g=organs.juvenile_upper_leaf_geo(True,cfg,v,M) if k=='upper' else organs.pioneer_geo(True,cfg,v,M) if k=='pioneer' else organs.adult_annual_foliage_geo(True,cfg,v,M)[0]
  donors[key]=digest(g)
# Exact source seed/meristem donor sequence, including original RNG state.
rng=random.Random(cfg['seed']+503);g=organs.Geo();S0=.026
organs.tube(g,[(0,0,0),(0,0,S0*.5),(0,0,S0)],[.0021,.0016,.001],M['twig_rho'],7)
for k in range(3):organs.leaf(g,True,(0,0,S0*(k+1)/3),k*2.399963,.037+.012*k,.012,.006,.05+.10*k,rng,M,True)
seed=digest(g);g=organs.Geo();organs.ellipsoid(g,(0,0,.012),(.0055,.0050,.013),M['leaf_new'],10,7)
for k in range(3):organs.leaf(g,True,(0,0,.006+k*.002),k*2.399963,.018+.003*k,.0045,.002,rng.uniform(.8,1.1),rng,M,True)
mer=digest(g)
rows=[]
for q in z['active']:
 endpoints=[(f,v)for f,v in q['wind_samples']if f in (113,129)]
 assert len(endpoints)==2
 rows.append({k:v for k,v in q.items()if k!='wind_samples'}|{'wind_source_bracket':endpoints})
r={'source_only':True,'native_author_not_run':True,'not_whole_tree_master':True,'not_animated_lifecycle':True,'not_rooted_habitat':True,'actual_source_frame':p.FRAME,'exact_engine_pins':{n.name:sha(n)for n in sorted(a.engine.glob('*.py'))},'plan_sha256':sha(a.plan),'author_sha256':sha(a.author),'actual_raw_wood_vertices':len(z['points']),'actual_raw_wood_faces':len(z['skin'].faces),'actual_raw_wood_vertex_float32_sha256':z['vertex_float32_sha256'],'actual_raw_wood_faces_sha256':z['faces_sha256'],'actual_connected_skin_proof':z['skin'].proof,'actual_active_site_count':len(rows),'actual_active_kind_counts':dict(collections.Counter(q['kind']for q in rows)),'actual_active_source_rows':rows,'actual_donor_prototypes':donors,'actual_seed_donor':seed,'actual_meristem_donor':mer,'actual_leader_tip_m':z['leader_tip'],'actual_leader_tangent':z['leader_tangent'],'nonintegrated_visible_wood_axes':0,'active_flower_sites':0,'expected_native_objects':116,'expected_native_geometry_objects':57}
a.output.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
print('PASS actual source f115,',len(rows),'actors,',len(donors),'distinct prototypes,',len(z['points']),'wood vertices',flush=True)
