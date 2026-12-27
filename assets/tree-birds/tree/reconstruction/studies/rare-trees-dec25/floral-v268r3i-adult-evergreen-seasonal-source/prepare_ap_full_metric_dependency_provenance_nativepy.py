"""Read exact AP ordinary dependency closure and source graph/owner census.
No native runtime/Blender, no Skin.positions or full shape-date producer."""
import argparse,hashlib,json,pathlib,sys,ast
p=argparse.ArgumentParser()
for k in ('engine','manifest','delivery','output'):p.add_argument('--'+k,type=pathlib.Path,required=True)
p.add_argument('--manifest-sha256',required=True);p.add_argument('--delivery-sha256',required=True)
a=p.parse_args()
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert tuple(sys.version_info[:3])==(3,11,9) and sha(pathlib.Path(sys.executable))=='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85'
assert not a.output.exists() and sha(a.manifest)==a.manifest_sha256 and sha(a.delivery)==a.delivery_sha256
m=json.loads(a.manifest.read_text());d=json.loads(a.delivery.read_text());pins=m['prepared_source_sha256'];assert d['ap_manifest_sha256']==a.manifest_sha256
assert set(pins)=={q.name for q in a.engine.glob('*.py')} and all(sha(a.engine/n)==v==d['ordinary_source_modules'][n]['sha256']for n,v in pins.items())
# Direct ordinary imports from source, audited closure includes every
# module rather than only metric producer's direct imports.
modules={pathlib.Path(n).stem:n for n in pins};edges={}
for n in pins:
 tree=ast.parse((a.engine/n).read_text());imports=set()
 for q in ast.walk(tree):
  if isinstance(q,ast.ImportFrom)and q.module in modules:imports.add(modules[q.module])
  if isinstance(q,ast.Import):
   for k in q.names:
    if k.name in modules:imports.add(modules[k.name])
 edges[n]=sorted(imports)
sys.path.insert(0,str(a.engine))
from plant_graph import graph,living_mount_site
from graph_text_codec import encode_graph
from native_anatomy import shape_frames
from seasonal_tip_renewal import renewal_branch_plan
from animation_plan import representative_seasonal_members,second_year_reproductive_plan,scale_rows,foliage_rows,pioneer_rows,upper_individual_leaf_rows,evaluated_scalar_rows,seasonal_renewal_site
frames=shape_frames();bark=sorted(set(frames)|{(x+y)/2 for x,y in zip(frames,frames[1:])if y>=230 and y-x>=2})
assert len(frames)==61 and len(bark)==82
static=json.loads((a.manifest.parent/'floral-r3ap-integrated-source-audit.json').read_text())
rows={}
for slug in ('camellia-japonica','rhododendron-arboreum'):
 rho=slug.startswith('rho');cfg,axes,sites=graph(slug);_,gp=encode_graph(cfg,axes,sites)
 ownerids=[i for i,s in enumerate(sites)if living_mount_site(s)]
 leafids,flowerids=representative_seasonal_members(sites,rho,8)
 # Actual original native scalar census (no geometry), compare later actual
 # author receipt; old R2 constants are not blindly reused.
 evergreen=[];pioneer=[]
 for s in sites:
  if s.get('individual_upper'):pioneer.append(evaluated_scalar_rows(scale_rows(upper_individual_leaf_rows(s)),180));continue
  if s.get('interim'):pioneer.append(evaluated_scalar_rows(scale_rows(pioneer_rows(s)),180));continue
  evergreen.append(evaluated_scalar_rows(scale_rows(foliage_rows(s)),365))
 flowers=sum(bool(s['flower'])for s in sites if not s.get('individual_upper')and not s.get('interim'))
 renewals=sum(bool(seasonal_renewal_site(s,rho))for s in sites if not s.get('individual_upper')and not s.get('interim'))
 second=sum(second_year_reproductive_plan(i,s,rho)['selected']for i,s in enumerate(sites)if s['flower'])
 ext=renewal_branch_plan(axes,sites,rho);extra=sum(1+2*len(members)for _,members in ext)
 union=set(leafids)|set(flowerids);captures=len(leafids)+len(flowerids)+len(union)+sum(i in ownerids for i in union)
 actor_count=len(axes)+2*len(sites)+len(ownerids)+renewals+3*flowers+5*second+extra+3+2+6+5+2+len(leafids)+len(flowerids)
 rows[slug]={'actual_expected_full_AP_native_actor_count':actor_count,'actual_expected_source_release_dependency_actor_count':captures,'actual_original_flower_sites':flowers,'actual_adult_turnover_sites':renewals,'actual_adult_tip_extension_actors':extra,'axes':len(axes),'sites':len(sites),'graph_text_proof':gp,'actual_owner_site_ids':ownerids,'actual_owner_scalar_sample_count':len(ownerids)*len(frames)*3,'actual_full_evergreen_count_f365':sum(v>.9 for v in evergreen),'actual_pioneer_count_f180':sum(v>.45 for v in pioneer),'actual_representative_leaf_release_ids':list(leafids),'actual_representative_corolla_release_ids':list(flowerids),'actual_core_topology':static['active_actual_source_census'][slug]['native_core_topology'],'actual_second_annual_selected_sites':sum(second_year_reproductive_plan(i,s,rho)['selected'] for i,s in enumerate(sites)if s['flower']),'actual_f115_active_site_census':static['active_actual_source_census'][slug]['visible_source_sites']}
 print(slug,len(ownerids),len(axes),len(sites),flush=True)
prior={}
for slug,pre in (('camellia-japonica','camellia'),('rhododendron-arboreum','rhododendron')):
 p0=a.manifest.parent/f'actual-{pre}-r3r2-native-python-source-cache-manifest.json';q=json.loads(p0.read_text())
 prior[slug]={'old_cache_manifest_sha256':sha(p0),'old_producer_source_sha256':q['source_sha256'],'old_source_files_changed':sorted(n for n,v in q['source_sha256'].items()if pins[n]!=v),'new_ordinary_source_files':sorted(set(pins)-set(q['source_sha256'])),'old_metric_cache_rebind_allowed':False}
r={'revision':'V268R3ap','source_only':True,'heavy_cache_producer_executed':False,'blender_runtime_launched':False,'pure_source_interpreter_version':list(sys.version_info[:3]),'pure_source_interpreter_sha256':sha(pathlib.Path(sys.executable)),'AP_manifest_sha256':a.manifest_sha256,'AP_ordinary_delivery_sha256':a.delivery_sha256,'prepared_source_sha256':pins,'ordinary_module_import_edges':edges,'all_33_source_modules_pinned':len(pins)==33,'exact_source_frames':frames,'exact_bark_source_frames':bark,'per_species':rows,'old_R2_cache_provenance':prior,'native_acceptance':False}
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(sha(a.output),flush=True)
