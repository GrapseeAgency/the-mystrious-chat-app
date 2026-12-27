"""Material-only W5 periodic UV mask math; no native shader evaluation."""
import argparse,hashlib,json,math,pathlib,importlib.util,ast
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('candidate',type=pathlib.Path);p.add_argument('w5',type=pathlib.Path);p.add_argument('contact',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old={p.name:sha(p)for p in sorted(a.base.glob('*.py'))};new={p.name:sha(p)for p in sorted(a.candidate.glob('*.py'))}
assert set(new)==set(old) and [n for n in old if old[n]!=new[n]]==['rhododendron_flower_surface.py']
o=(a.base/'rhododendron_flower_surface.py').read_text();n=(a.candidate/'rhododendron_flower_surface.py').read_text();ast.parse(n)
def age(s):return s[s.index("  sen=node("):s.index("  micro=noise(")]
assert age(o)==age(n)
assert o[o.index(' # Botanical pedicel surface'):]==n[n.index(' # Botanical pedicel surface'):]
def funcs(p):return {k.name:ast.dump(k,include_attributes=False)for k in ast.parse(p.read_text()).body if isinstance(k,ast.FunctionDef)}
v=funcs(a.w5/'organs.py');g=funcs(a.candidate/'organs.py')
for f in ('rose_bell','rho_crowded_truss_lobe_flex','rho_truss','rho_bell_senescence_fields','local_anthesis_donor'):assert v[f]==g[f]
assert 'g.rho_bell_uv[idx]=(t,cos5,sin5)' in (a.candidate/'organs.py').read_text()
s=importlib.util.spec_from_file_location('surface',a.candidate/'rhododendron_flower_surface.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def span(x,a,b,c,d):return c+(d-c)*max(0.,min(1.,(x-a)/(b-a)))
def masks(t,theta,grain,grain2):
 c,s=math.cos(5*theta),math.sin(5*theta)
 warm=span(t,.09,.32,0.,1.)*span(t,.57,.94,1.,0.)
 axial=c+s*span(grain,.12,.88,-.08,.08)*span(t,.10,.80,0.,1.)
 vein=max(span(axial,.90,.997,0.,1.),span(abs(s),.975,.999,0.,.40))*span(t,.13,.32,0.,1.)*span(t,.76,.98,1.,0.)
 pouch=span(c,.57,.98,0.,1.)*span(t,.025,.13,0.,1.)*span(t,.29,.47,1.,0.)*span(grain2,.24,.78,.60,1.)
 fleck=span(grain2,.72,.88,0.,1.)*span(t,.15,.28,0.,1.)*span(t,.49,.72,1.,0.)*span(c,.15,.90,.15,1.)
 return warm,vein,pouch,fleck
maxima=[0.]*4;means=[0.]*4;samples=0
for i in range(61):
 t=i/60
 for j in range(121):
  q=math.tau*j/120
  for k in range(11):
   x=k/10
   r=masks(t,q,x,1-x);r2=masks(t,q+math.tau/5,x,1-x)
   assert all(0<=v<=1 for v in r) and max(abs(v-w)for v,w in zip(r,r2))<1.e-12
   for l,y in enumerate(r):maxima[l]=max(maxima[l],y);means[l]+=y
   samples+=1
assert all(masks(0,0,.5,.5)[k]==0 and masks(1,0,.5,.5)[k]==0 for k in range(4))
assert masks(.23,0,.5,.5)[2]>masks(.23,math.pi/5,.5,.5)[2]
r0=json.loads(a.contact.read_text());residual=sum(v['candidate']['strict_actual_triangle_crossing_pairs_total']for v in r0['variants']);assert residual==9194
r={'source_only':True,'native_material_or_optical_acceptance':False,'changed_module_only':'rhododendron_flower_surface.py','all_other_source_modules_exact':len(old)-1,'prior_native_age_branch_and_pedicel_byte_exact':True,'w5_bell_geometry_and_anthesis_functions_AST_exact':True,'prior_w5_contact_diagnostic_sha256':sha(a.contact),'prior_w5_actual_strict_interbell_residual_hold':residual,'prior_contact_hold_cleared':False,'uv_periodic_mask_samples':samples,'max_masks':maxima,'mean_masks':[x/samples for x in means],'max_pigment_weights':[m.WARM_THROAT_MAX,m.VEIN_COLOR_MAX,m.POUCH_PIGMENT_MAX,m.FLECK_PIGMENT_MAX],'source_sha256':new}
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print({k:v for k,v in r.items()if k!='source_sha256'})
