"""Pure actual donor geometry and field audit. No shader evaluation or Blender."""
import argparse,ast,collections,hashlib,importlib.util,json,math,pathlib,random,re,sys,types
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('candidate',type=pathlib.Path);p.add_argument('vector_stub',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
stub=load('vector_stub',a.vector_stub);m=types.ModuleType('mathutils');m.Vector=stub.Vector;sys.modules['mathutils']=m
old=load('old_organs',a.base/'organs.py');new=load('new_organs',a.candidate/'organs.py');legacy=load('legacy_graph',a.candidate/'legacy_plant_graph.py')
assert set(p.name for p in a.candidate.glob('*.py'))-set(p.name for p in a.base.glob('*.py'))=={'rhododendron_mature_surface.py'}
assert [n for n in sorted(p.name for p in a.base.glob('*.py'))if sha(a.base/n)!=sha(a.candidate/n)]==['author.py','organs.py']
def material_map(engine,rho):
 ns=re.findall(r'material\("([A-Za-z0-9_]+)"',(engine/'author.py').read_text())
 return {n:i for i,n in enumerate([n for n in ns if (not rho or not n.startswith('cam_bud_')) and (rho or not n.startswith('rho_mature_'))])}
def same(g,h):return g.v==h.v and g.f==h.f and g.mi==h.mi and g.leaf_pivots==h.leaf_pivots and g.folded_v==h.folded_v
def unwrap(q):return q[0] if isinstance(q,tuple) else q
rows=[];mature_rows=[];samples=[]
for rho,slug in [(False,'camellia-japonica'),(True,'rhododendron-arboreum')]:
 cfg=legacy.SPECIES[slug];M0=material_map(a.base,rho);M=material_map(a.candidate,rho)
 assert all(M[n]==v for n,v in M0.items())
 if not rho:assert M==M0
 else:assert len(M)==len(M0)+8
 for j in range(8):
  # True juvenile/pioneer, fixed renewed foliage, bud and second-year
  # leaf source untouched even when a prior pioneer had young=False.
  for f in ('pioneer_geo','juvenile_upper_leaf_geo','upper_individual_leaf_geo','bud_geo'):
   g=unwrap(getattr(old,f)(rho,cfg,j,M0));h=unwrap(getattr(new,f)(rho,cfg,j,M))
   assert same(g,h) and not h.rho_mature_leaf_metres
  g,L=old.foliage_geo(rho,cfg,j,M0,True);h,S=new.foliage_geo(rho,cfg,j,M,True)
  assert L==S and same(g,h) and not h.rho_mature_leaf_metres
  g,L=old.adult_annual_foliage_geo(rho,cfg,j,M0);h,S=new.adult_annual_foliage_geo(rho,cfg,j,M)
  assert L==S and g.f==h.f and g.leaf_pivots==h.leaf_pivots and g.leaf_count==h.leaf_count
  if not rho:
   assert same(g,h) and not h.rho_mature_leaf_metres
  else:
   assert set(h.rho_mature_leaf_metres)==set(h.rho_mature_leaf_uv)
   assert len(h.rho_mature_leaf_metres)>0
   for l,z,base in h.leaf_pivots:assert g.v[l:l+18]==h.v[l:l+18]
   for i,q in h.rho_mature_leaf_uv.items():
    assert 0<=q[0]<=1 and -1<=q[1]<=1 and q[2] in range(18,23)
    assert all(math.isfinite(v)for v in h.rho_mature_leaf_metres[i])
   # All actual faces receiving a per-leaf material have fields on their vertices.
   mapped=set(M[n] for n in M if n.startswith('rho_mature_') and n!='rho_mature_shoot')
   assert all(all(i in h.rho_mature_leaf_uv for i in f) for f,k in zip(h.f,h.mi) if k in mapped)
   assert all(h.v[i]==g.v[i] for i in range(len(g.v)) if i not in h.rho_mature_leaf_metres)
   assert [m[:2]for m in g.senescence_members]==[m[:2]for m in h.senescence_members]
   # Actual old detached members carry the exact leaf-local metric field
   # through the existing wilt and source-member vertex remap.
   for member in range(len(h.senescence_members)):
    out,base,ids,th=new.detached_original_member_geo(h,member,.85*h.senescence_members[member][2])
    assert all(out.rho_mature_leaf_metres[k]==h.rho_mature_leaf_metres[i] and out.rho_mature_leaf_uv[k]==h.rho_mature_leaf_uv[i]for k,i in enumerate(ids))
   mature_rows.append(dict(variant=j,actual_leaf_count=h.leaf_count,topology_exact=True,actual_leaf_field_vertices=len(h.rho_mature_leaf_metres),nonleaf_coordinates_exact=True,primary_petiole_vertices_exact=True,detached_members_exact_local_fields=len(h.senescence_members),material_face_counts={n:h.mi.count(M[n])for n in M if n.startswith('rho_mature_')}))
   # Standalone real metric source shell at known local frame. Test actual
   # midrib ring beneath the lower tissue and dorsal center depression.
   L=.110;W=.035;lp=.015
   x=old.Geo();y=new.Geo()
   old.leaf(x,True,(0,0,0),0,L,W,lp,0,random.Random(j),M0)
   new.leaf(y,True,(0,0,0),0,L,W,lp,0,random.Random(j),M,mature_surface=True)
   assert x.f==y.f and x.v[:18]==y.v[:18] and len(x.v)==len(y.v)
   blade=18;mid=blade+17*14+6
   depression=x.v[mid][2]-y.v[mid][2]
   assert abs(depression-.00022)<1e-12
   assert all(x.v[i][:2]==y.v[i][:2]for i in range(blade,blade+490))
   ring0=blade+490+6*5;zv=[v[2]for v in y.v[ring0:ring0+5]]
   assert max(zv)<y.v[mid][2] and min(zv)<y.v[mid+1][2]
   samples.append(dict(variant=j,dorsal_midrib_additional_depression_m=depression,upper_actual_skin_z_m=y.v[mid][2],lower_actual_skin_z_m=y.v[mid+1][2],native_input_rib_top_m=max(zv),native_input_rib_bottom_m=min(zv),blade_xy_unchanged=True))
  rows.append(dict(species=slug,variant=j,juvenile_and_renewal_and_bud_exact=True,adult_cam_exact=not rho))
sh=(a.candidate/'rhododendron_mature_surface.py').read_text();ast.parse(sh);ast.parse((a.candidate/'author.py').read_text())
assert 'rho_mature_leaf_metres' in sh and 'rho_mature_leaf_uv' in sh and 'living_tissue_birth'in sh
assert 'ShaderNodeBump' in sh and 'ShaderNodeMapRange' in sh
result={'source_only':True,'native_material_or_visual_acceptance':False,'source_sha256':{p.name:sha(p)for p in sorted(a.candidate.glob('*.py'))},'preserved_donors':rows,'mature_source_donors':mature_rows,'actual_metric_leaf_samples':samples,'botanical_sources':['https://efloras.org/florataxon.aspx?flora_id=2&taxon_id=200016337','https://rhodygarden.org/eb-rhododendron-arboreum/','https://apps.worldagroforestry.org/treedb2/speciesprofile.php/AFTPDFS/docs?Spid=18106'],'bark_geometry_and_graph_source_exact':True}
a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print('PASS Cam+Rhodo preserved donors',len(rows),'mature Rhodo',len(mature_rows),'actual leaf samples',len(samples),flush=True)
