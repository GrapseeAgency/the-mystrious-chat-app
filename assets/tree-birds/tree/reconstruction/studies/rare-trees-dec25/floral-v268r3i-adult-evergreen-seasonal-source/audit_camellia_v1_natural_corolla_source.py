"""Actual source Cam corolla morphology, opening continuum and cohesive release.
Pure geometry, no native shader or rendering, no changed global lifecycle clock."""
import argparse,collections,hashlib,importlib.util,json,math,pathlib,re,sys,types
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('candidate',type=pathlib.Path);p.add_argument('vector_stub',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
stub=load('vector_stub',a.vector_stub);V=stub.Vector;m=types.ModuleType('mathutils');m.Vector=V;sys.modules['mathutils']=m
old=load('old_organs',a.base/'organs.py');new=load('new_organs',a.candidate/'organs.py');legacy=load('legacy_graph',a.candidate/'legacy_plant_graph.py')
assert sha(a.base/'animation_plan.py')==sha(a.candidate/'animation_plan.py')
assert [n for n in sorted(p.name for p in a.base.glob('*.py'))if sha(a.base/n)!=sha(a.candidate/n)]==['author.py','native_anatomy.py','organs.py']
assert set(p.name for p in a.candidate.glob('*.py'))-set(p.name for p in a.base.glob('*.py'))=={'camellia_flower_surface.py'}
def material_map(engine,rho):
 ns=re.findall(r'material\("([A-Za-z0-9_]+)"',(engine/'author.py').read_text())
 return {n:i for i,n in enumerate([n for n in ns if (not rho or not n.startswith('cam_bud_'))and(rho or not n.startswith('rho_mature_'))])}
def exact(g,h):
 return g.v==h.v and g.f==h.f and g.mi==h.mi and g.folded_v==h.folded_v and g.anthesis_fields==h.anthesis_fields and g.senescence_fields==h.senescence_fields and g.senescence_members==h.senescence_members
def closed(g,ids):
 ids=set(ids);faces=[q for q in g.f if all(i in ids for i in q)];c=collections.Counter(tuple(sorted((x,y)))for q in faces for x,y in zip(q,q[1:]+q[:1]))
 assert c and set(c.values())=={2};return len(faces)
def old_parts(g,M,names):
 return [[tuple(g.v[i]for i in f) for f,k in zip(g.f,g.mi)if k==M[n]]for n in names]
def pt(g,i,phase):
 start,finish=g.anthesis_fields[i];t=max(0.,min(1.,(phase-start)/(finish-start)));t=t*t*(3-2*t)
 return V(g.folded_v[i])*(1-t)+V(g.v[i])*t
def actual_outer_inner_radius(g,band_start,z,theta):
 N=32;stage=[.0025,.0064,.0118];radii=[]
 for inner in (False,True):
  rs=[]
  for stage_i in range(3):
   j=stage_i*2*N+(N if inner else 0);q=[V(g.v[band_start+j+k])for k in range(N)]
   # Actual faceted horizontal ring ray, not analytic radius.
   d=V((math.cos(theta),math.sin(theta),0));normal=V((-math.sin(theta),math.cos(theta),0));hit=[]
   for x,y in zip(q,q[1:]+q[:1]):
    a=x.dot(normal);b=y.dot(normal)
    if a*b<=0 and abs(a-b)>1e-12:
     r=(x+(y-x)*(-a/(b-a))).dot(d)
     if r>0:hit.append(r)
   assert hit;rs.append(min(hit))
  for i in range(2):
   if stage[i]<=z<=stage[i+1]:rsz=rs[i]+(rs[i+1]-rs[i])*(z-stage[i])/(stage[i+1]-stage[i]);break
  else:raise AssertionError(z)
  radii.append(rsz)
 return radii
rows=[]
for rho,slug in [(True,'rhododendron-arboreum'),(False,'camellia-japonica')]:
 cfg=legacy.SPECIES[slug];M0=material_map(a.base,rho);M=material_map(a.candidate,rho);assert M==M0
 for j in range(8):
  # Existing S2 leaf/bud donors and Rhodo U2 adult flower remain exact.
  for f in ('bud_geo','juvenile_upper_leaf_geo','pioneer_geo'):
   g=getattr(old,f)(rho,cfg,j,M0);h=getattr(new,f)(rho,cfg,j,M);assert exact(g,h)
  g,_=old.foliage_geo(rho,cfg,j,M0);h,_=new.foliage_geo(rho,cfg,j,M);assert exact(g,h)
  g=old.local_anthesis_donor(cfg,j,rho,M0);h=new.local_anthesis_donor(cfg,j,rho,M)
  if rho:assert exact(g,h);continue
  n=6+j%2;oldgroups=[tuple(q[0])for q in g.senescence_members];assert len(oldgroups)==n
  groups=[tuple(sorted(i for i,q in h.cam_petal_frames.items()if q[5]==phase)) for phase in dict.fromkeys(q[5]for q in h.cam_petal_frames.values())]
  assert len(groups)==n and all(len(q)==288 for q in groups)
  assert [g.anthesis_fields[q[0]]for q in oldgroups]==[h.anthesis_fields[q[0]]for q in groups]
  assert all(closed(h,q)>0 for q in groups)
  # Original actual calyx and gynoecium, filament/anther geometry remain
  # exact; physical annular corolla band is the only added tissue geometry.
  names=['sepal','cam_under','cam_style','cam_filament','cam_anther'];assert old_parts(g,M0,names)==old_parts(h,M,names)
  band_start=h.cam_corolla_adnate_ids[0];band=tuple(range(band_start,band_start+192));closed(h,band)
  basal=[]
  for q in groups:
   for i in q[:18]:
    x,y,z=h.v[i];rr=math.hypot(x,y);outer,inner=actual_outer_inner_radius(h,band_start,z,math.atan2(y,x));basal.append(min(outer-rr,rr-inner))
  assert min(basal)>.0001
  assert set(h.folded_v)==set(i for q in groups for i in q)
  assert all(h.folded_v[i]==h.v[i]for i in h.cam_corolla_fixed_ids if i in h.folded_v)
  open_d=max(math.dist((h.v[i][0],h.v[i][1]),(h.v[k][0],h.v[k][1]))for i in [q[-18+8]for q in groups]for k in [q[-18+8]for q in groups])
  closed_d=max(math.hypot(h.folded_v[i][0],h.folded_v[i][1])for i in h.folded_v)*2
  assert .060<=open_d<=.100 and closed_d<open_d*.72,(j,open_d,closed_d)
  min_thick=1.;min_area=1.;max_step=0.
  for q in groups:
   fs=[f for f in h.f if all(i in q for i in f)]
   for phase in (0.,.1,.25,.5,.75,.9,1.):
    P={i:pt(h,i,phase)for i in q}
    min_thick=min(min_thick,min((P[x]-P[y]).length for x,y in zip(q[::2],q[1::2])))
    for f in fs:
     for k in range(1,len(f)-1):
      area=(P[f[k]]-P[f[0]]).cross(P[f[k+1]]-P[f[0]]).length/2
      min_area=min(min_area,area)
   # Smoothstep local morph boundaries: no sudden jump across source onset.
   start,finish=h.anthesis_fields[q[0]];step=.001
   max_step=max(max_step,max((pt(h,i,start+step)-pt(h,i,start)).length for i in q),max((pt(h,i,finish)-pt(h,i,finish-step)).length for i in q))
  assert min_thick>.00030 and min_area>1e-10 and max_step<1e-6
  selected,base,threshold=h.senescence_members[0]
  assert len(h.senescence_members)==1 and threshold==g.senescence_members[0][2]==.64 and set(selected)==set(h.folded_v)|set(h.cam_corolla_adnate_ids)
  sel=set(selected);assert all(h.senescence_fields[i][0]==h.v[i] for i in h.cam_corolla_fixed_ids)
  assert all(h.senescence_fields[i][0]==h.v[i] and h.senescence_fields[i][2]==0 for i in range(len(h.v))if i not in sel)
  maxw=max(math.dist(h.senescence_fields[i][0],h.v[i])for i in selected);assert .004<maxw<.013
  out,base,ids,th=new.detached_original_member_geo(h,0,.60)
  assert len(out.v)==len(selected) and all(out.cam_petal_uv[k]==h.cam_petal_uv[i] and out.cam_petal_metres[k]==h.cam_petal_metres[i]for k,i in enumerate(ids)if i in h.cam_petal_uv)
  rows.append(dict(variant=j,actual_petals=n,existing_same_local_onset_finish=True,actual_closed_petals=n,actual_open_diameter_m=open_d,closed_radial_envelope_m=closed_d,min_actual_basal_annular_seat_clearance_m=min(basal),minimum_actual_opening_sample_shell_thickness_m=min_thick,minimum_actual_opening_sample_triangle_area_m2=min_area,maximum_opening_endpoint_001_step_m=max_step,original_calyx_gynoecium_and_filaments_anthers_exact=True,actual_annular_band_vertices=len(band),cohesive_corolla_member_count=1,actual_selected_corolla_vertices=len(selected),original_first_detachment_threshold=threshold,maximum_tissue_wilt_m=maxw,detached_metric_fields_exact=True))
  print('Cam variant',j,'diam',open_d,'closed',closed_d,'min seat',min(basal),flush=True)
result={'source_only':True,'native_render_or_material_acceptance':False,'original_global_animation_plan_sha256':sha(a.base/'animation_plan.py'),'actual_source_variants':rows,'Rhodo_U2_flower_and_S2_Cam_leaf_bud_preserved':True,'botanical_sources':['https://efloras.org/florataxon.aspx?flora_id=2&taxon_id=200014034','https://camellia.iflora.cn/Species/Detail?latin=Camellia+japonica','https://hortflora.rbg.vic.gov.au/taxon/ad910c4c-5340-11e7-b82b-005056b0018f','https://www.rhodogroup-rhs.org/media/docs/publications/Camellias%20and%20Magnolias%20Conference%20Report%201950.pdf'],'source_sha256':{p.name:sha(p)for p in sorted(a.candidate.glob('*.py'))}}
a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print('PASS eight Cam actual opening/release source variants, eight exact Rhodo',flush=True)
