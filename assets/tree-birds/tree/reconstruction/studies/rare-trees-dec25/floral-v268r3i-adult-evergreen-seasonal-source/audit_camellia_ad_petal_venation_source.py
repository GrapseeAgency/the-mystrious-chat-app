"""Material-only petal masks checked in the actual V1 UV domain.
Native shader nodes and rendered appearance not evaluated."""
import argparse,hashlib,json,math,pathlib,importlib.util,ast
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('candidate',type=pathlib.Path);p.add_argument('v1proof',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old={p.name:sha(p)for p in sorted(a.base.glob('*.py'))};new={p.name:sha(p)for p in sorted(a.candidate.glob('*.py'))}
assert set(new)==set(old) and [n for n in old if old[n]!=new[n]]==['camellia_flower_surface.py']
o=(a.base/'camellia_flower_surface.py').read_text();n=(a.candidate/'camellia_flower_surface.py').read_text();ast.parse(n)
def aged(s):return s[s.index("  old=node("):s.index("  micro=noise(")]
assert aged(o)==aged(n)
g=(a.candidate/'organs.py').read_text()
assert 'g.cam_petal_uv[idx]=(u,v,phase/TAU)' in g and 'shell_grid(g,pg,15,8,mat,back,.00048,tx)' in g
assert "for name,base,tip,faded,rough in (" in n
assert all(name in n for name in ("'cam_petal'","'cam_petal_light'","'cam_petal_back'","'cam_petal_uv'","'cam_petal_metres'","'native_senescence_amount'"))
s=importlib.util.spec_from_file_location('surface',a.candidate/'camellia_flower_surface.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def span(x,a,b,c,d):return c+(d-c)*max(0.,min(1.,(x-a)/(b-a)))
def mask(u,v,phase):
 fan=span(u,.08,.81,.36,1.);vv=v+.013*math.sin(8.6*u+phase*math.tau)
 strands=max(math.exp(-((vv-fan*c)/(m.VEIN_WIDTH*(1.20 if j==0 else 1.)))**2)*(1. if j==0 else .67 if j<3 else .46)for j,c in enumerate(m.VEIN_CENTERS))
 along=span(u,.045,.18,0.,1.)*span(u,.74,.985,1.,0.)
 pale=span(u,.025,.52,m.PALE_THROAT_MAX,0.)*span(abs(v),.16,.88,1.,.40)
 edge=max(span(u,.76,.98,0.,1.),span(abs(v),.68,.99,0.,1.))
 return strands*along,pale,edge
samples=0;max_vein=0.;mean=0.
for ph in range(8):
 for i in range(81):
  u=i/80
  for j in range(161):
   v=j/80-1;a0,b,c=mask(u,v,ph/8)
   assert 0<=a0<=1 and 0<=b<=m.PALE_THROAT_MAX and 0<=c<=1
   max_vein=max(max_vein,a0);mean+=a0;samples+=1
 assert mask(0,0,ph/8)[0]==0 and mask(1,0,ph/8)[0]==0
 assert mask(.06,0,ph/8)[1]>.65 and mask(.65,0,ph/8)[1]==0
 assert mask(.45,.2,ph/8)[2]==0 and mask(.99,.99,ph/8)[2]==1
v1=json.loads(a.v1proof.read_text());variants=v1['actual_source_variants']
r={'source_only':True,'native_material_or_optical_acceptance':False,'changed_module_only':'camellia_flower_surface.py','all_other_source_modules_exact':len(old)-1,'prior_native_age_branch_byte_exact':True,'prior_v1_corolla_proof_sha256':sha(a.v1proof),'prior_actual_v1_variant_count':len(variants),'prior_actual_v1_petals':sum(q['actual_petals']for q in variants),'uv_mask_math_samples':samples,'max_vein_mask':max_vein,'mean_vein_mask':mean/samples,'max_vein_color_mix':m.VEIN_SMALL_WEIGHT,'max_pale_center_mix':m.PALE_THROAT_MAX,'max_live_edge_mix':m.EDGE_ROSE_MAX,'source_sha256':new}
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print({k:v for k,v in r.items()if k!='source_sha256'})
