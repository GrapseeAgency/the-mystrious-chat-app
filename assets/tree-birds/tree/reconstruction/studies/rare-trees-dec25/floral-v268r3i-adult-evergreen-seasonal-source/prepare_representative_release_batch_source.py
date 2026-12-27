"""Reduce native depsgraph work while preserving every actual tissue clock:
choose representative source owners whose naturally staggered detachment
dates happen to share 3 early/mid/late dates per organ type. No forced date
or geometry change. Ordinary source."""
import argparse,ast,hashlib,json,shutil
from pathlib import Path
p=argparse.ArgumentParser()
for n in 'previous','previous-manifest','output','manifest':p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'animation_plan.py';s=f.read_text()
start=s.index('def representative_seasonal_members(')
s=s[:start]+'''def representative_seasonal_members(sites,rho,count=8):
 # Exactly the existing biological member release dates. Select spatially
 # spread source owners in natural early/middle/late release groups, rather
 # than forcing any tissue to detach at another frame. This reduces the
 # actual native evaluation batches from up to 16 dates to six.
 import collections
 def eligible(kind):
  ids=[i for i,s in enumerate(sites)if seasonal_renewal_site(s,rho)]if kind=='leaf' else [i for i,s in enumerate(sites)if s['flower']]
  buckets=collections.defaultdict(list)
  for i in ids:
   s=sites[i];rows=foliage_turnover_rows(s,rho) if kind=='leaf' else flower_senescence_rows(s,rho)
   d=member_detachment_date(rows,.68 if kind=='leaf' else .64);buckets[d].append(i)
  viable=sorted(k for k,v in buckets.items()if len(v)>=4);assert len(viable)>=3
  dates=[viable[round((len(viable)-1)*q)]for q in (.12,.50,.88)];assert len(set(dates))==3
  # Diverse true canopy source position, stable graph-ID tie break.
  out=[]
  for d,n in zip(dates,(3,3,2)):
   vals=sorted(buckets[d],key=lambda i:(math.atan2(sites[i]['point'][1],sites[i]['point'][0]),sites[i]['point'][2],i))
   out.extend(vals[round((len(vals)-1)*j/max(1,n-1))]for j in range(n))
  assert len(out)==count and len(set(out))==count
  return out
 return eligible('leaf'),eligible('flower')
'''
ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('V268R3i4 actual woody valve dehiscence','V268R3i5 exact natural release batches, actual woody valve dehiscence').replace('Young-V268R3i4.blend','Young-V268R3i5.blend');ast.parse(s);f.write_text(s)
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Ordinary source-only bounded actual representative release selection, unchanged biological per-owner clocks and exact original member geometry. No native invocation.'),indent=2,sort_keys=True)+'\n')
