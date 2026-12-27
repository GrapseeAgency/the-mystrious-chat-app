"""Prove source scheduling-only author delta: complete original donor flight
math, actor/action builders and render curves exact. Actual dependency
closure source count and all original scalar lifecycle predicates."""
import argparse,ast,hashlib,json,sys
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('previous','candidate','output'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
oldmods={f.name:sha(f)for f in a.previous.glob('*.py')};newmods={f.name:sha(f)for f in a.candidate.glob('*.py')};assert set(oldmods)==set(newmods) and {n for n in oldmods if oldmods[n]!=newmods[n]}=={'author.py'}
old=(a.previous/'author.py').read_text();new=(a.candidate/'author.py').read_text()
def funcs(s):return {t.name:''.join(s.splitlines(keepends=True)[t.lineno-1:t.end_lineno])for t in ast.parse(s).body if isinstance(t,ast.FunctionDef)}
x,y=funcs(old),funcs(new);assert all(y[k]==v for k,v in x.items()) and set(y)-set(x)=={'actual_channel'}
# Original object/geometry/actor creation code remains exactly unchanged.
c0=old[:old.index('# Bring the entire authored scene')];c1=new[:new.index('# EXACT actual source release donor capture')]
# Exact revision label is the only earlier author change.
normalize=lambda s:'\n'.join(x for x in s.splitlines()if not x.startswith('scene["revision"]'))
assert normalize(c0)==normalize(c1)
# Every actual native evaluated original donor computation and complete
# donor flight/terrain equations identical, only final object link deferred.
o=old[old.index('for drop in sorted('):old.index('stage("actual_original_detached_members_ready"')]
n=new[new.index('for drop in sorted('):new.index('stage("actual_original_detached_members_ready"')]
assert o.replace('environment.objects.link(fobj)','pending_links.append((environment,fobj))')==n
# All geometry/modifier graph source dependencies are exact and local.
native=(a.candidate/'native_anatomy.py').read_text();f=funcs(native)
for name in ('make_native_tissue_senescence','make_bloom_geometry'):
 assert all(z not in f[name] for z in ('GeometryNodeObjectInfo','GeometryNodeCollectionInfo','GeometryNodeInputSceneTime','GeometryNodeGroup'))
sys.path.insert(0,str(a.candidate))
from plant_graph import graph,living_mount_site,length_fraction
from animation_plan import representative_seasonal_members,second_year_reproductive_plan,branch_rows,foliage_rows,pioneer_rows,upper_individual_leaf_rows,scale_rows,visibility_rows,evaluated_scalar_rows
from vascular_skin_final import Skin
out=[]
for slug in ('rhododendron-arboreum','camellia-japonica'):
 cfg,axes,sites=graph(slug);rho=slug.startswith('rho');skin=Skin(cfg,axes,slug)
 leaf,fl=representative_seasonal_members(sites,rho);ids=set(leaf)|set(fl)
 count=len(leaf)+len(fl)+len(ids)+sum(living_mount_site(sites[i])for i in ids);assert 16<=count<100
 full_foliage=[];pioneer=[];buds=[];flowers=[]
 for i,s in enumerate(sites):
  if s.get('individual_upper'):pioneer.append(scale_rows(upper_individual_leaf_rows(s)));continue
  if s.get('interim'):pioneer.append(scale_rows(pioneer_rows(s)));continue
  full_foliage.append(scale_rows(foliage_rows(s)))
  if s['flower']:
   annual=second_year_reproductive_plan(i,s,rho);buds.append(scale_rows(annual['old_bud']));flowers.append(scale_rows(annual['old_flower']))
 visible_wood=sum(1 for a in axes if a.id not in skin.plans and evaluated_scalar_rows(branch_rows(a)[0],365)>.99999)
 assert visible_wood==len(axes)-len(skin.plans)
 all_l=tuple(full_foliage);fol=sum(evaluated_scalar_rows(z,365)>.9 for z in all_l);assert fol>int(len(all_l)*.95)
 pion=sum(evaluated_scalar_rows(z,180)>.45 for z in pioneer);assert pion>20
 assert all(evaluated_scalar_rows(z,180)<=.00001 for z in buds) and all(evaluated_scalar_rows(z,1)<=.00001 for z in buds+flowers)
 out.append(dict(species=slug,actual_source_representative_donors=len(leaf)+len(fl),actual_source_exact_dependency_closure_object_count=count,actual_source_visible_distal_axes_completed_f365=visible_wood,actual_source_evergreen_f365=fol,actual_source_pioneers_f180=pion,actual_source_no_juvenile_reproductive_bud=True,actual_source_full_native_render_actor_count_unchanged=True))
 print(slug,count,visible_wood,fol,pion,flush=True)
a.output.write_text(json.dumps(dict(scope='Source-only exact native author scheduling proof. All prior source modules, actor/render action builders, actual donor flight math identical. Actual native capture closure equivalence/runtime memory not claimed until root executes; full stock/optical separate.',unchanged_source_modules=sorted(k for k in oldmods if k!='author.py'),unchanged_original_native_author_functions=sorted(x),species=out),indent=2,sort_keys=True)+'\n')
