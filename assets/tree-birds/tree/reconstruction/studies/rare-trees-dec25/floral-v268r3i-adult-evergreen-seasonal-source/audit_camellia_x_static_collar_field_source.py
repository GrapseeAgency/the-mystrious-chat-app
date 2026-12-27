"""Single static source atlas only. No positions(), shape date, organ donor
loop, native scene, render or shader evaluation."""
import argparse,hashlib,json,math,pathlib,sys
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('candidate',type=pathlib.Path);p.add_argument('prior_static_manifest',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old={p.name:sha(p)for p in sorted(a.base.glob('*.py'))};new={p.name:sha(p)for p in sorted(a.candidate.glob('*.py'))}
assert [n for n in old if old[n]!=new[n]]==['author.py','native_anatomy.py']
assert set(new)-set(old)=={'camellia_wood_surface.py'}
sys.path.insert(0,str(a.candidate))
from plant_graph import graph
from vascular_skin_final import Skin
from graph_text_codec import canonical
from camellia_wood_surface import camellia_collar_fields
slug='camellia-japonica';cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug)
# Explicitly forbid any shape sample in this source-only audit.
def forbidden(*args,**kwargs):raise AssertionError('shape positions prohibited in static audit')
skin.positions=forbidden
prev=json.loads(a.prior_static_manifest.read_text());digest=lambda x:hashlib.sha256(canonical(x)).hexdigest()
assert skin.proof==prev['topology'] and digest(skin.faces)==prev['faces_sha256'] and digest(skin.descriptors)==prev['descriptors_sha256']
collar,tangents,counts=camellia_collar_fields(skin)
assert len(collar)==len(tangents)==len(skin.descriptors)
roots=sum(1 for i,k,j in skin.descriptors if axes[i].kind=='root')
assert not any(collar[v]for v,d in enumerate(skin.descriptors)if axes[d[0]].kind=='root')
seed=set()
for f,ax in zip(skin.faces,skin.face_axis):
 if axes[ax].kind=='wood'and len({skin.descriptors[v][0]for v in f})>1:seed.update(f)
assert seed and all(collar[i]==1 for i in seed)
affected=sum(w>0 for w in collar);falloff=sum(0<w<1 for w in collar)
assert len(seed)<affected<len(collar) and falloff>0
assert all(math.isfinite(w)and 0<=w<=1 for w in collar)
r={'source_only':True,'native_material_or_visual_acceptance':False,'prior_static_cache_manifest_sha256':sha(a.prior_static_manifest),'same_exact_prior_static_faces_and_descriptors':True,'same_actual_welded_topology':skin.proof,'actual_wood_branch_collar_count':len(counts),'actual_bridge_seed_vertices':len(seed),'actual_falloff_vertices':falloff,'actual_collar_field_vertices':affected,'actual_root_vertices':roots,'all_root_weights_zero':True,'actual_tangent_field_vectors':len(tangents),'actual_collar_scalar_sha256':digest(collar),'actual_tangent_field_sha256':digest(tangents),'actual_collar_falloff_per_axis':{str(k):v for k,v in counts.items()},'source_sha256':new,'no_shape_positions_called':True,'botanical_sources':['https://camellia.iflora.cn/Species/Detail?latin=Camellia+japonica','https://efloras.org/florataxon.aspx?flora_id=2&taxon_id=200014034','https://dendro.cnre.vt.edu/dendrology/syllabus/factsheet.cfm?ID=486']}
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
print('PASS static actual welded source',len(counts),'collars',len(seed),'seed',falloff,'falloff',roots,'root vertices excluded',flush=True)
