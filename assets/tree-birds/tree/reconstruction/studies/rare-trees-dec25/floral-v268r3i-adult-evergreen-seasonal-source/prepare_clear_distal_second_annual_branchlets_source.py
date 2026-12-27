"""Actual 16 donor variants measured clear at 5 real growth fractions.
New terminal branchlets attach to true existing upper twig station .975
and use only measured clear azimuth. Persistent old fruit sites separately
retain dry capsules rather than colliding with new reproductive tissue."""
import argparse,hashlib,json,pathlib,shutil,re
p=argparse.ArgumentParser()
for k in ('previous','previous-manifest','output','manifest','clearance-proof'):p.add_argument('--'+k,type=pathlib.Path,required=True)
p.add_argument('--revision',required=True);a=p.parse_args()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items())
proof=json.loads(a.clearance_proof.read_text());table={}
for row in proof['species']:
 vs=row['variants'];assert len(vs)==8
 assert all(x['selected_base_fraction']==.975 and x['selected_azimuth_shift_rad'] is not None and len(x['actual_trials'][-1]['strict_triangle_cross_hits'])==10 and not any(x['actual_trials'][-1]['strict_triangle_cross_hits'])for x in vs)
 table[row['species'].startswith('rhododendron')]=tuple(x['selected_azimuth_shift_rad']for x in vs)
assert set(table)=={True,False};a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'organs.py';s=f.read_text();old='rng=random.Random(cfg[\'seed\']+variant*6037+1251);phi=variant*2.399963229728653+rng.uniform(-.3,.3)'
new=old+f"+({table[True]!r} if rho else {table[False]!r})[variant]"
assert s.count(old)==1;s=s.replace(old,new);f.write_text(s)
f=a.output/'author.py';s=f.read_text();old='base=V((0,0,L*(.82 if rho else .63)))';new='base=V((0,0,L*.975))';assert s.count(old)==1;s=s.replace(old,new)
s=s.replace('scene["revision"]="Fresh ','scene["revision"]="Fresh '+a.revision+' actually clear distal second-year branchlets, continued from ',1);s=re.sub(r'Young-V268R3[a-zA-Z0-9]+\.blend','Young-'+a.revision+'.blend',s);f.write_text(s)
f=a.output/'animation_plan.py';s=f.read_text();old="selected=((i*0.6180339887498949)%1)<(.38 if has_fruit else .78)";new="""# In this representative plant year, persistently fruiting prior sites
 # do not also make a crowded new reproductive shoot. Distinct nonfruiting
 # sites support the next bloom, preserving separate old woody capsules.
 selected=not has_fruit and ((i*0.6180339887498949)%1)<.88"""
assert s.count(old)==1;s=s.replace(old,new);f.write_text(s)
for f in a.output.glob('*.py'):compile(f.read_text(),str(f),'exec')
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},actual_clearance_scout_sha256=sha(a.clearance_proof),actual_azimuth_shift_rad=table,scope='Actual measured old donor raw strict triangle clear new stem variants at five growth fractions, true upper existing twig station; source/native/optical separate.'),indent=2,sort_keys=True)+'\n')
