"""Actual prior accepted native-source donor leaf shape, exact source old leaf/vascular anatomy proof. One species. No bpy/native."""
import sys,os,resource,ast,types,math,json,hashlib,statistics,collections
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;OLD=ROOT/'floral-pair-engine-v2.3-root-ribs';JUV=ROOT/'floral-v24-juvenile-persistence';V245=ROOT/'floral-v245-young-branch-anatomy-source';SRC=ROOT/'floral-v2421-apical-runtime-source';AUTHOR=ROOT/'floral-v24731-coupled-collar-age-source/author_v24731_candidate.py'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert len(os.sched_getaffinity(0))==1 and 'bpy'not in sys.modules and sha(Path(sys.executable))=='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85'
resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(155,155));resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_FSIZE,(16*1024**2,16*1024**2))
assert sha(JUV/'source_only_juvenile_audit.py')=='661201c7bbeb9ee6983f676d0cedc782ff6f9f408c434883d0277eda956b2c60';p=JUV/'source_only_juvenile_audit.py';a=ast.parse(p.read_text());cl=next(x for x in a.body if isinstance(x,ast.ClassDef)and x.name=='Vec');mod=ast.Module(body=[cl],type_ignores=[]);ast.fix_missing_locations(mod);scope={'math':math};exec(compile(mod,str(p),'exec'),scope);Vec=scope['Vec'];m=types.ModuleType('mathutils');m.Vector=Vec;sys.modules['mathutils']=m
for p in (OLD,JUV,V245,SRC,D,ROOT/'floral-v260-rhododendron-real-ovary-lineage-source',ROOT/'floral-v255-real-species-anthesis-continuity-source',ROOT/'floral-v257-true-floral-abscission-source'):sys.path.insert(0,str(p))
import organs_traced as org
from plant_graph import graph
from graph_text_codec import encode_graph
from animation_plan import flower_schedule,scale_rows,flower_open_rows
from chronological_flower_bud_source import corrected_flower_rows
from apical_node_plan import sample_curve
sys.path.insert(0,str(ROOT/'floral-v256-true-species-fruit-dehiscence-source'));from species_capsule_dehiscence import complete_source_capsule
sys.path.insert(0,str(ROOT/'floral-v2561-true-seed-release-corridor-source'));from physical_seed_corridor import prepare_shell,choose_path
# Use the real native author material index order, not arbitrary placeholders.
M={}
for q in ast.parse(AUTHOR.read_text()).body:
 if isinstance(q,ast.Expr)and isinstance(q.value,ast.Call)and isinstance(q.value.func,ast.Name)and q.value.func.id=='material':
  name=ast.literal_eval(q.value.args[0]);assert name not in M;M[name]=len(M)
assert {'rho_capsule','cam_capsule','capsule_suture','rho_pedicel','sepal'}<=set(M)
INNER_MAT=len(M)




from true_leaf_venation import modified_donor,dig
STOCK={'camellia-japonica':('native-v248-living-shade-understory-clean-reopen','0a5f8b8918eb4de4fc619838e05c45f25d545ceefc44eeac672ca395150f7981','41e311496bd821c4c3242a96f7fdef67cf10d58d40f708b47c80360544dc0128'),'rhododendron-arboreum':('native-v24731-living-cambium-owner-clean-dual-dialect-composed-reopen','fd8f869db020a71587b3509417a2a2be0e89414e87fb650ff1e648bcb5cac716','8915716d147a68f3860437f54f823e1d7f5904ecb45470811eb5743293695f4d')};assert len(sys.argv)==2 and sys.argv[1]in STOCK;slug=sys.argv[1];rho=slug.startswith('rho');stage,pin,master=STOCK[slug];p=ROOT/slug/stage/'native-reopen-receipt.json';assert sha(p)==pin;rr=json.loads(p.read_text());cfg,axes,sites=graph(slug);_,proof=encode_graph(cfg,axes,sites);assert proof==rr['complete_stored_graph_proof']and rr['sha256']==master;V258=ROOT/'floral-v258-fixed-seat-evergreen-renewal-source';pp=V258/f'v258-true-fixed-evergreen-renewal-source-proof-{slug}.json';pr=json.loads(pp.read_text());rows=[]
for v in range(8):
 for fam in ('mature','renewal','pioneer'):
  if fam=='pioneer':old,S0=org.pioneer_geo(rho,cfg,v,M),None
  else:old,S0=org.foliage_geo(rho,cfg,v,M,fam=='renewal')
  if fam!='pioneer':
   z=pr['source_true_eight_variant_existing_renewal_donor_fixed_seats'][v];key='source_exact_original_old_mature_twig_and_leaf_donor_geometry_sha256'if fam=='mature' else'source_exact_original_renewal_donor_geometry_sha256';assert dig([old.v,old.f,old.mi])==z[key]
  new,add,record,S1=modified_donor(org,cfg,v,rho,M,fam);assert S0==S1 and old.f==new.f and old.mi==new.mi and old.leaf_ranges==new.leaf_ranges and old.leaf_count==new.leaf_count==len(record) and len(old.v)==len(new.v)
  expect=[]
  for r,l in zip(record,old.leaf_ranges):
   b=r['source_exact_prior_leaf_range']['first_vertex'];c=l['first_vertex'];expect.extend(i for a,z in r['source_actual_old_vein_vertex_local_ranges']for i in range(c+a-b,c+z-b))
  changed=[i for i,(a,b)in enumerate(zip(old.v,new.v))if a!=b]
  assert (changed==sorted(set(expect)) and not add)if rho else(not changed and len(add)==old.leaf_count)
  rows.append(dict(variant=v,old_donor_family=fam,source_exact_previous_actual_native_source_donor_sha256=dig([old.v,old.f,old.mi]),source_candidate_modified_geometry_sha256=dig([new.v,new.f,new.mi,add]),source_original_old_crown_leaf_count=old.leaf_count,source_original_old_topology_and_face_materials_exact=True,source_original_true_leaf_pivot_dimensions_and_wood_exact=True,source_rho_old_raised_adaxial_vein_vertex_count_relocated_only=len(changed),source_cam_new_additive_lower_midrib_mesh_vertex_count=sum(len(x['v'])for x in add),source_actual_all_original_leaf_surface_geometry_and_metric_vein_roles=record));print(slug,v,fam,'leafs',old.leaf_count,'old relocated',len(changed),'new lower',sum(len(x['v'])for x in add),flush=True)
out=D/f'v262-actual-{slug}-true-venation-source-proof.json';assert not out.exists();out.write_text(json.dumps(dict(species=slug,scope='Exact previous accepted local actual native source graph/donor leaf geometry. Actual discrete previous shell lower surface and vascular geometry contact correction, all old leaf identities, dimensions, branch/wood/petiole phases unchanged, no native/visual/root claim.',source_actual_previous_native_master_sha256=master,source_actual_previous_native_stock_sha256=pin,source_actual_old_previous_v258_donor_proof_sha256=sha(pp),source_prior_original_leaf_role_desc_botany='Flora of China Rhododendron arboreum upper midrib deeply impressed, lower veins prominent and dense pale tomentum: https://efloras.org/florataxon.aspx?flora_id=2&taxon_id=200016337'if rho else'Flora of China Camellia japonica midvein elevated on both sides, 6–9 paired lateral veins: https://efloras.org/florataxon.aspx?flora_id=2&taxon_id=200014034',source_exact_actual_old_donor_family_count=len(rows),source_real_original_all_leaf_geometry_count=sum(r['source_original_old_crown_leaf_count']for r in rows),source_new_rho_relocated_old_true_vein_vertices=sum(r['source_rho_old_raised_adaxial_vein_vertex_count_relocated_only']for r in rows),source_new_cam_lower_midvein_vertices=sum(r['source_cam_new_additive_lower_midrib_mesh_vertex_count']for r in rows),source_actual_source_discrete_lower_surface_ring_vertex_checks=sum(x['source_actual_discrete_surface_ring_vertex_checks']for r in rows for x in r['source_actual_all_original_leaf_surface_geometry_and_metric_vein_roles']),source_actual_leaf_donor_proofs=rows),sort_keys=True,separators=(',',':'))+'\n');print(out.name,out.stat().st_size,sha(out),flush=True)
