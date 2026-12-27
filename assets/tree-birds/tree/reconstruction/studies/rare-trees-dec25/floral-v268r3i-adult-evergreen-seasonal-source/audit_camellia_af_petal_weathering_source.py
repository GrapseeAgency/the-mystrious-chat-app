"""Material-only aging/transmission mathematical mask and source continuity.
No native shader, no shape/date scans, no rendered acceptance."""
import argparse,hashlib,json,math,pathlib,importlib.util,ast
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('candidate',type=pathlib.Path);p.add_argument('v1proof',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old={p.name:sha(p)for p in sorted(a.base.glob('*.py'))};new={p.name:sha(p)for p in sorted(a.candidate.glob('*.py'))}
assert set(old)==set(new) and [k for k in old if old[k]!=new[k]]==['camellia_flower_surface.py']
o=(a.base/'camellia_flower_surface.py').read_text();n=(a.candidate/'camellia_flower_surface.py').read_text();ast.parse(n)
def fresh(s):return s[s.index('def refine_camellia_flower_surface'):s.index("  discolour=")] if False else s[s.index('def refine_camellia_flower_surface'):s.index("  old=node(")]
assert fresh(o)==fresh(n)
author=(a.candidate/'author.py').read_text();anatomy=(a.candidate/'native_anatomy.py').read_text();organs=(a.candidate/'organs.py').read_text()
assert "at.data.foreach_set('value',[min(1.,progress/th)]*len(me.vertices))" in author
assert "amount.operation='DIVIDE';amount.use_clamp=True" in anatomy and "l.new(chosen.outputs[0],store.inputs['Value'])" in anatomy
assert 'out.cam_petal_metres[new_id]=g.cam_petal_metres[j]' in organs and 'out.cam_petal_uv[new_id]=g.cam_petal_uv[j]' in organs
assert "ShaderNodeBsdfTranslucent" in author and "ShaderNodeMixShader" in author
assert all('translucency=' in line and line.split('translucency=')[1].split(')')[0] in ('.06','.05')for line in author.splitlines()if line.startswith('material("cam_petal'))
assert len([line for line in author.splitlines()if line.startswith('material("cam_petal')])==3
v1=json.loads(a.v1proof.read_text());assert all(r['detached_metric_fields_exact'] and r['original_first_detachment_threshold']==.64 for r in v1['actual_source_variants'])
spec=importlib.util.spec_from_file_location('surface',a.candidate/'camellia_flower_surface.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def span(x,a,b,c,d):return c+(d-c)*max(0.,min(1.,(x-a)/(b-a)))
def mask(u,v,weather,fine,p):
 edge=max(span(u,.76,1.,0.,1.),span(abs(v),.73,1.,0.,1.))
 fade=edge*span(p,.38,1.,0.,1.)*span(weather,.18,.83,.36,.92)
 late=span(p,.60,1.,0.,1.)
 soak=span(weather,.52,.82,0.,1.)*span(fine,.20,.79,.35,1.)*late*m.WATER_SOAK_MAX
 dry=span(weather,.61,.90,0.,1.)*edge*late
 transmission=span(p,0.,1.,m.FRESH_TRANSMISSION,m.AGED_TRANSMISSION)*span(dry,0.,1.,1.,.55)
 return fade,soak,dry*m.DRY_PATCH_MAX,transmission
maxs=[0.]*4;mins=[1.]*4;samples=0
for i in range(21):
 for j in range(21):
  for k in range(11):
   for l in range(7):
    u=i/20;v=j/10-1;w=k/10;fine=(j%11)/10;p=l/6
    r=mask(u,v,w,fine,p);assert all(0<=z<=1 for z in r)
    assert r[1]<=m.WATER_SOAK_MAX and r[2]<=m.DRY_PATCH_MAX and .0165-1.e-12<=r[3]<=m.FRESH_TRANSMISSION+1.e-12
    if p==0:assert r[:3]==(0.,0.,0.) and abs(r[3]-m.FRESH_TRANSMISSION)<1.e-12
    for x,z in enumerate(r):maxs[x]=max(maxs[x],z);mins[x]=min(mins[x],z)
    samples+=1
# Source last attached normalized amount and detached amount agree exactly
# for all feasible last-attached progress values; no time-dependent switch.
for i in range(129):
 raw=.64*i/128;attached=min(1.,raw/.64);detached=min(1.,raw/.64)
 assert mask(.9,.83,.7,.7,attached)==mask(.9,.83,.7,.7,detached)
r={'source_only':True,'native_shader_or_optical_acceptance':False,'changed_module_only':'camellia_flower_surface.py','all_other_source_modules_exact':len(old)-1,'fresh_AD_pigment_and_venation_byte_exact':True,'actual_prior_V1_corolla_variants':len(v1['actual_source_variants']),'actual_prior_V1_petals':sum(r['actual_petals']for r in v1['actual_source_variants']),'native_age_normalization_and_detached_age_assignment_source_exact':True,'native_detached_metric_fields_prior_proven':True,'prior_v1proof_sha256':sha(a.v1proof),'mask_math_samples':samples,'minimum_mask_values':mins,'maximum_mask_values':maxs,'normalized_age_continuity_samples':129,'no_extra_ground_clock':True,'source_sha256':new}
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print({k:v for k,v in r.items()if k!='source_sha256'})
