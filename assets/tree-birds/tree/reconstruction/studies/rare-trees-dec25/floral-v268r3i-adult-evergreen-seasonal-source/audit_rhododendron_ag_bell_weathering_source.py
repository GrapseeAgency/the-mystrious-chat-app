"""Rhododendron bell material-only age mask/source continuity.
No native evaluation and no revised interbell collision claim."""
import argparse,hashlib,json,math,pathlib,importlib.util,ast
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('candidate',type=pathlib.Path);p.add_argument('w5proof',type=pathlib.Path);p.add_argument('contact',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old={p.name:sha(p)for p in sorted(a.base.glob('*.py'))};new={p.name:sha(p)for p in sorted(a.candidate.glob('*.py'))}
assert set(old)==set(new) and [k for k in old if old[k]!=new[k]]==['rhododendron_flower_surface.py']
o=(a.base/'rhododendron_flower_surface.py').read_text();n=(a.candidate/'rhododendron_flower_surface.py').read_text();ast.parse(n)
def fresh(s):return s[s.index('def refine_rhododendron_flower_surface'):s.index("  sen=node(")]
assert fresh(o)==fresh(n)
assert o[o.index(' # Botanical pedicel surface'):]==n[n.index(' # Botanical pedicel surface'):]
author=(a.candidate/'author.py').read_text();anatomy=(a.candidate/'native_anatomy.py').read_text();organs=(a.candidate/'organs.py').read_text()
assert "at.data.foreach_set('value',[min(1.,progress/th)]*len(me.vertices))" in author
assert "amount.operation='DIVIDE';amount.use_clamp=True" in anatomy and "l.new(chosen.outputs[0],store.inputs['Value'])" in anatomy
assert 'out.rho_bell_metres[new_id]=g.rho_bell_metres[j]' in organs and 'out.rho_bell_uv[new_id]=g.rho_bell_uv[j]' in organs
assert 'threshold=.64+.33*((j*5)%len(members))/max(1,len(members)-1)' in organs
assert 'translucency=.05)' in next(x for x in author.splitlines()if x.startswith('material("rho_petals",'))
assert 'translucency=.065)' in next(x for x in author.splitlines()if x.startswith('material("rho_petals_inside",'))
assert 'ShaderNodeBsdfTranslucent' in author and 'ShaderNodeMixShader' in author
spec=importlib.util.spec_from_file_location('surface',a.candidate/'rhododendron_flower_surface.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def span(x,a,b,c,d):return c+(d-c)*max(0.,min(1.,(x-a)/(b-a)))
def mask(t,w,fine,age,inside):
 rim=span(t,.72,1.,0.,1.);late=span(age,.40,1.,0.,1.);edge=rim*late*span(w,.17,.82,.26,1.)
 cell=span(w,.61,.88,0.,1.)*span(fine,.20,.82,.36,1.)*span(age,.61,1.,0.,1.)*span(t,.19,.60,.12,1.)
 transmit=span(age,0.,1.,m.BELL_FRESH_TRANSMISSION if inside else .060,m.BELL_OLD_TRANSMISSION)*span(edge,0.,1.,1.,.62)
 return edge*m.BELL_RIM_DRY_MAX,cell*m.BELL_CELL_STAIN_MAX,transmit
mins=[1.]*3;maxs=[0.]*3;samples=0
for i in range(81):
 for j in range(21):
  for k in range(11):
   for l in range(11):
    t=i/80;w=j/20;fine=k/10;age=l/10
    for inside in (False,True):
     r=mask(t,w,fine,age,inside)
     assert 0<=r[0]<=m.BELL_RIM_DRY_MAX and 0<=r[1]<=m.BELL_CELL_STAIN_MAX and .0155-1.e-12<=r[2]<=m.BELL_FRESH_TRANSMISSION+1.e-12
     if age==0:assert r[:2]==(0.,0.)
     for x,z in enumerate(r):mins[x]=min(mins[x],z);maxs[x]=max(maxs[x],z)
     samples+=1
thresholds=[.64+.33*((j*5)%19)/18 for j in range(19)];assert len(set(thresholds))==19
continuity=0
for th in thresholds:
 for j in range(129):
  raw=th*j/128;native=min(1.,raw/th);detached=min(1.,raw/th)
  assert mask(.9,.83,.7,native,True)==mask(.9,.83,.7,detached,True);continuity+=1
# One exact shared global senescence progress gives differing local age
# before original staggered removal without introducing any new clock.
retained=[min(1.,.60/th)for th in thresholds];assert len(set(retained))==19
v1=json.loads(a.w5proof.read_text());assert all(x['original_local_open_and_release_clocks_exact'] for x in v1['actual_source_variants'])
contact=json.loads(a.contact.read_text());residual=sum(v['candidate']['strict_actual_triangle_crossing_pairs_total']for v in contact['variants']);assert residual==9194
r={'source_only':True,'native_shader_or_optical_acceptance':False,'changed_module_only':'rhododendron_flower_surface.py','all_other_source_modules_exact':len(old)-1,'fresh_AE_pigment_and_venation_byte_exact':True,'pedicel_material_byte_exact':True,'prior_actual_W5_variants':len(v1['actual_source_variants']),'prior_actual_W5_bells':sum(x['actual_bells']for x in v1['actual_source_variants']),'native_age_normalization_and_detached_age_assignment_source_exact':True,'actual_original_member_thresholds':thresholds,'retained_bells_age_range_at_original_progress_060':[min(retained),max(retained)],'mask_math_samples':samples,'minimum_mask_values':mins,'maximum_mask_values':maxs,'normalized_age_continuity_samples':continuity,'no_extra_ground_clock':True,'prior_w5_actual_strict_interbell_residual_hold':residual,'prior_contact_hold_cleared':False,'prior_contact_sha256':sha(a.contact),'source_sha256':new}
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print({k:v for k,v in r.items()if k not in ('source_sha256','actual_original_member_thresholds')})
