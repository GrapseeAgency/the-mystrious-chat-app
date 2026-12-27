"""Six original temporary seedling sites per species are not adult woody
terminal sprays. Keep exact graph IDs/site clocks, replace temporary visual
donor with a single actual species leaf and measured real bark petiole."""
import argparse,hashlib,json,pathlib,shutil,re
p=argparse.ArgumentParser()
for k in ('previous','previous-manifest','output','manifest'):p.add_argument('--'+k,type=pathlib.Path,required=True)
p.add_argument('--revision',required=True);a=p.parse_args()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'plant_graph.py';s=f.read_text()
old="   if s.get('individual_upper'):\n    assert i in bracket";new="""   if s.get('individual_upper') or true_seedling_individual_site(s):
    assert i in bracket"""
assert s.count(old)==1;s=s.replace(old,new)
old='    radial=individual_leaf_radial(s)';new="    radial=individual_leaf_radial(s if s.get('individual_upper') else dict(s,real_leaf_azimuth=seedling_individual_azimuth(i,s)))";assert s.count(old)==1;s=s.replace(old,new)
s+='''
def true_seedling_individual_site(s):
 return bool(s.get('juvenile') and not s.get('interim') and not s.get('individual_upper') and s['axis']==0 and s['birth']<=180)
def seedling_individual_azimuth(i,s):
 return (i*2.399963229728653+.22*math.sin(s['phase']*TAU))%TAU
'''
f.write_text(s)
f=a.output/'animation_plan.py';s=f.read_text();s+='''
def seedling_individual_growth_rows(s):
 old=foliage_rows(s);fade=max(s['birth']+43,142+round(s['phase']*29))
 return [x for x in old if x[0]<=fade]+[(720,1.)]
def seedling_individual_turnover_rows(s):
 fade=max(s['birth']+43,142+round(s['phase']*29))
 return juvenile_leaf_turnover_rows(dict(s,fade_start=fade,fade_end=fade+48))
'''
f.write_text(s)
f=a.output/'author.py';s=f.read_text()
s=s.replace('source_mounted_tracks\n','source_mounted_tracks,true_seedling_individual_site,seedling_individual_azimuth\n',1)
s=s.replace('representative_juvenile_leaf_members\n','representative_juvenile_leaf_members,seedling_individual_growth_rows,seedling_individual_turnover_rows\n',1)
old=' f=mesh_link("Evergreen leaf cohort %04d"%i,FOL[variant],leafc,wind)'
new=""" if true_seedling_individual_site(s):
  # Original six temporary juvenile site IDs/clocks remain. A true small
  # seedling leaf has no decorative woody adult branch spray.
  f=mesh_link("Evergreen leaf cohort %04d"%i,UPPER[variant],leafc,wind)
  f.rotation_euler=(0.,0.,seedling_individual_azimuth(i,s))
  f["true_original_seedling_single_leaf"]=True
  adult_foliage_keys(f,seedling_individual_growth_rows(s),seedling_individual_turnover_rows(s))
  foliage_objects.append(f)
  continue
 f=mesh_link("Evergreen leaf cohort %04d"%i,FOL[variant],leafc,wind)"""
assert s.count(old)==1;s=s.replace(old,new)
s=s.replace('scene["revision"]="Fresh ','scene["revision"]="Fresh '+a.revision+' actual original seedling individual leaf anatomy, continued from ',1);s=re.sub(r'Young-V268R3[a-zA-Z0-9]+\.blend','Young-'+a.revision+'.blend',s);f.write_text(s)
for f in a.output.glob('*.py'):compile(f.read_text(),str(f),'exec')
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Original six seedling source site IDs/clocks retained, actual single leaf instead of adult spray source, real raw bark seats to validate. Native/art pending.'),indent=2,sort_keys=True)+'\n')
