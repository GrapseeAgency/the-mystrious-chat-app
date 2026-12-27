"""Static actual welded topology emergence fields. No shape dates."""
import argparse,hashlib,json,pathlib,sys,math
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('candidate',type=pathlib.Path);p.add_argument('aj',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old={p.name:h(p)for p in sorted(a.base.glob('*.py'))};new={p.name:h(p)for p in sorted(a.candidate.glob('*.py'))}
assert [n for n in old if old[n]!=new[n]]==['author.py','native_anatomy.py'];assert set(new)-set(old)=={'juvenile_emergence_surface.py'}
s=(a.candidate/'author.py').read_text().replace('from juvenile_emergence_surface import refine_juvenile_emergence\n','').replace('\nrefine_juvenile_emergence(materials,M,color,rho)','')
assert s==(a.base/'author.py').read_text()
s=(a.candidate/'native_anatomy.py').read_text();i=s.index(' from juvenile_emergence_surface import emergence_fields');j=s.index(" o=obj('Connected cambial wood",i)
assert s[:i]+s[j:]==(a.base/'native_anatomy.py').read_text()
assert sum(x['changed_rings']for x in json.loads(a.aj.read_text())['samples'])==0
sys.path.insert(0,str(a.candidate))
from plant_graph import graph
from vascular_skin_final import Skin
from juvenile_emergence_surface import emergence_fields
rows={}
for slug in ('camellia-japonica','rhododendron-arboreum'):
 cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug)
 w,b,d,r=emergence_fields(skin);assert len(w)==len(b)==len(d)==len(skin.descriptors)
 assert all(0<=q<=1 for q in w+d)
 assert all((w[i]==d[i]==0)for i,q in enumerate(skin.descriptors)if axes[q[0]].kind=='root')
 assert all(b[i]>0 for i,x in enumerate(w)if x>0)
 assert r['actual_welded_branch_axes']==sum(axes[i].kind=='wood'for i in skin.holes)
 r.update({'actual_atlas_vertices':len(skin.descriptors),'actual_root_vertices_unpainted':sum(axes[q[0]].kind=='root'for q in skin.descriptors),'welded_euler':skin.proof['euler_characteristic']})
 rows[slug]=r;print(slug,r,flush=True)
r={'source_only':True,'no_geometry_or_shape_date_changes':True,'prior_author_and_native_anatomy_exact_after_field_addition_removal':True,'prior_AJ_taper_sample_noop_hold':True,'prior_AJ_taper_sha256':h(a.aj),'native_or_optical_acceptance':False,'actual_static_atlas_fields':rows,'source_sha256':new}
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
