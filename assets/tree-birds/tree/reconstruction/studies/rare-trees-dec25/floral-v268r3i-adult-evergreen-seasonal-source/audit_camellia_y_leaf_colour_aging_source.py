"""Light actual Cam source donor, existing clock and field audit.
No Skin, no wood shape dates, no native, no shader evaluation."""
import argparse,ast,collections,hashlib,importlib.util,json,math,pathlib,random,re,sys,types
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('candidate',type=pathlib.Path);p.add_argument('vector_stub',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
stub=load('stub',a.vector_stub);V=stub.Vector;m=types.ModuleType('mathutils');m.Vector=V;sys.modules['mathutils']=m
old=load('old_organs',a.base/'organs.py');new=load('new_organs',a.candidate/'organs.py');legacy=load('legacy_graph',a.candidate/'legacy_plant_graph.py')
state=load('cam_state',a.candidate/'camellia_leaf_surface.py')
oldpins={p.name:sha(p)for p in sorted(a.base.glob('*.py'))};newpins={p.name:sha(p)for p in sorted(a.candidate.glob('*.py'))}
assert [n for n in oldpins if oldpins[n]!=newpins[n]]==['author.py','organs.py']
assert set(newpins)-set(oldpins)=={'camellia_leaf_surface.py'}
def astmap(path):
 return {q.name:ast.dump(q,include_attributes=False)for q in ast.parse(path.read_text()).body if isinstance(q,ast.FunctionDef)}
o=astmap(a.base/'organs.py');n=astmap(a.candidate/'organs.py')
unchanged=['rose_bell','rho_crowded_truss_lobe_flex','rho_truss','rho_bell_senescence_fields','petal','cam_adnate_corolla_band','cam_flower','cam_corolla_senescence_fields','local_anthesis_donor','bud_geo','fruit_geo','capsule_dehiscence_geo']
assert all(o[k]==n[k]for k in unchanged)
def materials(engine,rho):
 ns=re.findall(r'material\("([A-Za-z0-9_]+)"',(engine/'author.py').read_text())
 return {n:i for i,n in enumerate([n for n in ns if not(rho and(n.startswith('cam_bud_')or n.startswith('cam_leaf_')))and not(not rho and(n.startswith('rho_mature_')or n=='rho_ovary_tomentum'))])}
M0=materials(a.base,False);M=materials(a.candidate,False);assert all(M[n]==i for n,i in M0.items())and len(M)==len(M0)+8
names={i:n for n,i in M.items()};oldnames={i:n for n,i in M0.items()}
reverse={
 'cam_leaf_mature_dark':'leaf_dark','cam_leaf_mature_green':'leaf_green','cam_leaf_mature_deep':'leaf_deep',
 'cam_leaf_young_top':'leaf_new','cam_leaf_mature_under':'cam_under','cam_leaf_young_under':'cam_under',
 'cam_leaf_mature_vein':'vein_cam','cam_leaf_young_vein':'vein_cam'}
def compare(g,h):
 assert g.v==h.v and g.f==h.f and g.leaf_pivots==h.leaf_pivots and g.leaf_count==h.leaf_count
 assert len(g.mi)==len(h.mi)and all(oldnames[x]==reverse.get(names[y],names[y])for x,y in zip(g.mi,h.mi))
 assert set(h.cam_leaf_metres)==set(h.cam_leaf_uv)
 for q in h.cam_leaf_uv.values():assert 0<=q[0]<=1 and -1<=q[1]<=1 and 0<=q[2]<=1
 for f,k in zip(h.f,h.mi):
  if names[k].startswith('cam_leaf_'):assert all(i in h.cam_leaf_uv for i in f)
 return len(h.cam_leaf_metres)
cfg=legacy.SPECIES['camellia-japonica'];rows=[]
for j in range(8):
 variants=[]
 for f in ('pioneer_geo','juvenile_upper_leaf_geo','upper_individual_leaf_geo'):
  g=getattr(old,f)(False,cfg,j,M0);h=getattr(new,f)(False,cfg,j,M);variants.append((f,compare(g,h)))
 g,L=old.foliage_geo(False,cfg,j,M0,True);h,S=new.foliage_geo(False,cfg,j,M,True);assert L==S;variants.append(('renewal',compare(g,h)))
 g,L=old.adult_annual_foliage_geo(False,cfg,j,M0);h,S=new.adult_annual_foliage_geo(False,cfg,j,M);assert L==S;vx=compare(g,h)
 assert g.senescence_members==h.senescence_members
 selected={i for inds,_,_ in h.senescence_members for i in inds}
 assert all(g.senescence_fields[i]==h.senescence_fields[i]for i in range(len(h.v))if i not in selected)
 maxw=0.;detached=0
 for member,(inds,base,th)in enumerate(h.senescence_members):
  assert all(h.senescence_fields[i][0]==h.v[i]for i in inds[:18])
  assert all(h.senescence_fields[i][1:]==g.senescence_fields[i][1:]for i in inds)
  maxw=max(maxw,max(math.dist(h.v[i],h.senescence_fields[i][0])for i in inds))
  out,b,ids,t=new.detached_original_member_geo(h,member,.95*th)
  assert all(out.cam_leaf_metres[k]==h.cam_leaf_metres[i]and out.cam_leaf_uv[k]==h.cam_leaf_uv[i]for k,i in enumerate(ids))
  detached+=len(ids)
 assert .002<maxw<.012
 # Actual S2 bud geometry/material and V1 connected flower parts unchanged.
 g0=old.bud_geo(False,cfg,j,M0);h0=new.bud_geo(False,cfg,j,M)
 assert g0.v==h0.v and g0.f==h0.f and g0.mi==h0.mi
 f0=old.local_anthesis_donor(cfg,j,False,M0);f1=new.local_anthesis_donor(cfg,j,False,M)
 assert f0.v==f1.v and f0.f==f1.f and f0.mi==f1.mi and f0.folded_v==f1.folded_v and f0.senescence_fields==f1.senescence_fields
 rows.append(dict(variant=j,actual_mature_leaf_count=h.leaf_count,actual_mature_metric_field_vertices=vx,actual_young_metric_field_vertices=dict(variants),rest_geometry_and_petiole_exact=True,old_leaf_original_thresholds=[q[2]for q in h.senescence_members],actual_max_mild_wilt_m=maxw,detached_original_metric_vertices_exact=detached,S2_bud_and_V1_flower_exact=True))
 print('Cam actual donor variant',j,'old leaf wilt',maxw,flush=True)
# One actual graph source only; no Skin, no source positions or shape dates.
sys.path.insert(0,str(a.candidate));import plant_graph as pg,animation_plan as ap
from seasonal_tip_renewal import renewal_branch_plan,leaf_scale_rows
cfg,axes,sites=pg.graph('camellia-japonica');clocks=collections.Counter();bounds={}
def event(kind,rows,fix=False,perm=False):
 x=state.cam_leaf_state_bounds(ap.scale_rows(rows),fix,perm)
 assert 0<=x[0]<=x[1]<=1 and x[2]==(1. if perm else .5 if fix else 0.)
 clocks[kind]+=1;b=bounds.setdefault(kind,[720.,0.]);b[0]=min(b[0],x[0]*720);b[1]=max(b[1],x[1]*720)
for i,s in enumerate(sites):
 if s.get('individual_upper'):event('individual_upper',ap.upper_individual_leaf_rows(s));continue
 if s.get('interim'):event('pioneer',ap.pioneer_rows(s));continue
 event('foliage',ap.foliage_rows(s))
 if ap.seasonal_renewal_site(s,False):event('fixed_renewal',ap.renewal_rows(s,False),True)
 if s['flower']:
  q=ap.second_year_reproductive_plan(i,s,False)
  if q['selected']:
   for k in range(2):event('second_annual_fixed_leaf',q['leaf'],True)
for branch,ms in renewal_branch_plan(axes,sites,False):
 for q in ms:event('adult_tip_fixed_leaf',leaf_scale_rows(q),True)
event('seed',[(1,.88),(35,1),(102,.77),(151,.00001),(720,.00001)])
event('permanent_young_meristem',[(1,.72),(65,1),(axes[0].end-6,1),(axes[0].end+4,.00001),(720,.00001)],perm=True)
# Direct Rhodo source leaf preservation at representative same RNG, entire
# W5 floral function AST exact and no native anatomy or animation edits.
M0r=materials(a.base,True);Mr=materials(a.candidate,True);assert M0r==Mr
for young in (True,False):
 g=old.Geo();h=new.Geo();old.leaf(g,True,(0,0,0),0,.105,.034,.014,0,random.Random(5),M0r,young,mature_surface=not young);new.leaf(h,True,(0,0,0),0,.105,.034,.014,0,random.Random(5),Mr,young,mature_surface=not young)
 assert g.v==h.v and g.f==h.f and g.mi==h.mi and g.rho_mature_leaf_metres==h.rho_mature_leaf_metres and not h.cam_leaf_metres
r={'source_only':True,'native_material_or_visual_acceptance':False,'no_shape_positions_called':True,'original_animation_plan_sha256':oldpins['animation_plan.py'],'original_native_anatomy_sha256':oldpins['native_anatomy.py'],'actual_camellia_variants':rows,'actual_source_actor_colour_metadata_census':dict(clocks),'actual_source_clock_bounds':bounds,'all_original_W5_flower_functions_AST_exact':True,'all_existing_geometry_source_rest_exact':True,'source_sha256':newpins,'botanical_sources':['https://efloras.org/florataxon.aspx?flora_id=2&taxon_id=200014034','https://camellia.iflora.cn/Species/Detail?latin=Camellia+japonica','https://pmc.ncbi.nlm.nih.gov/articles/PMC10943193/']}
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print('PASS 8 actual Cam donors and',sum(clocks.values()),'existing source actor colour dates; no shape scan',flush=True)
