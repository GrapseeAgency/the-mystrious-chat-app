"""Exact source author optimization; same raw coordinates, geometry, actors,
61 shape dates, clock checks and independent native stock. No cap change."""
import argparse,hashlib,json,pathlib,shutil,re
p=argparse.ArgumentParser()
for n in ('previous','previous-manifest','output','manifest'):p.add_argument('--'+n,type=pathlib.Path,required=True)
p.add_argument('--revision',required=True);a=p.parse_args()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'vascular_skin_final.py';s=f.read_text()
old="  self.plans={};self.start={0:0.};"
new="""  # Every vertex of an axis used to repeat the same exact static parent
  # tangent ArcPath query. Compute once per actual core parent/axis pair,
  # preserving operation order and values; all 61 native dates remain.
  self.parent_tangents={a.id:self.paths[a.parent].at(a.station)[1] for a in axes if a.parent>=0 and core_candidate(a)}
  self.plans={};self.start={0:0.};"""
assert s.count(old)==1;s=s.replace(old,new)
old='   _,parent_t,_=self.paths[a.parent].at(a.station)';new='   parent_t=self.parent_tangents[a.id]';assert s.count(old)==1;s=s.replace(old,new)
f.write_text(s)
f=a.output/'plant_graph.py';s=f.read_text()
old=""" for i,a in enumerate(axes):
  assert a.id==i and a.birth<a.end and all(x>0 for x in a.radii)"""
new=""" # Clock functions are exact pure schedules by kind/birth/end; the
 # seven living-parent-limited axes retain independent metric keys.
 # Reuse only equal input schedules, evaluating every original 720-date
 # monotonic curve once. Every axis remains geometrically validated.
 checked_clock_schedules=set()
 for i,a in enumerate(axes):
  assert a.id==i and a.birth<a.end and all(x>0 for x in a.radii)"""
assert s.count(old)==1;s=s.replace(old,new)
old="""  for func in (length_fraction,depth_fraction):
   f0=func(a,1.)
   for qf in range(2,721):
    f1=func(a,qf)
    assert f1>=f0-1e-10
    f0=f1
   assert abs(f0-1.)<1e-10"""
new="""  for func in (length_fraction,depth_fraction):
   key=(func.__name__,a.kind,a.birth,a.end,a.id if hasattr(a,'_living_parent_support') else None)
   if key not in checked_clock_schedules:
    f0=func(a,1.)
    for qf in range(2,721):
     f1=func(a,qf)
     assert f1>=f0-1e-10
     f0=f1
    assert abs(f0-1.)<1e-10
    checked_clock_schedules.add(key)"""
assert s.count(old)==1;s=s.replace(old,new);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('scene["revision"]="Fresh ','scene["revision"]="Fresh '+a.revision+' exact source acceleration, continued from ',1);s=re.sub(r'Young-V268R3[a-zA-Z0-9]+\.blend','Young-'+a.revision+'.blend',s);f.write_text(s)
for f in a.output.glob('*.py'):compile(f.read_text(),str(f),'exec')
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Exact pure source acceleration; actual all dates coordinate/proof equality to be audited; no native cap increase.'),indent=2,sort_keys=True)+'\n')
