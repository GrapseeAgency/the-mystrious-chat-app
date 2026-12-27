"""Exact piecewise-linear detachment event query without scanning every
frame for every mature shoot. Preserve every native source clock and
representative selected ID. Ordinary source acceleration only."""
import argparse,ast,hashlib,json,shutil
from pathlib import Path
p=argparse.ArgumentParser()
for n in 'previous','previous-manifest','output','manifest':p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'animation_plan.py';s=f.read_text()
old=""" birth=next(f for f in range(2,721) if evaluated_scalar_rows(rows,f)>threshold)
 assert evaluated_scalar_rows(rows,birth-1)<=threshold<evaluated_scalar_rows(rows,birth)
 return birth"""
new=""" for (a,x),(b,y) in zip(rows,rows[1:]):
  if x>threshold:
   birth=max(2,a)
  elif y>threshold and y>x:
   crossing=a+(threshold-x)*(b-a)/(y-x)
   birth=max(2,int(math.floor(crossing))+1)
  else:continue
  # Exact original piecewise-linear predicate resolves floating boundary
  # values, including equality to the actual member threshold.
  while birth<=720 and evaluated_scalar_rows(rows,birth)<=threshold:birth+=1
  while birth>2 and evaluated_scalar_rows(rows,birth-1)>threshold:birth-=1
  assert evaluated_scalar_rows(rows,birth-1)<=threshold<evaluated_scalar_rows(rows,birth)
  return birth
 raise AssertionError('absent physical tissue release')"""
assert s.count(old)==1;s=s.replace(old,new,1);ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('V268R3i5 exact natural release batches','V268R3i51 exact native-timed release query, natural release batches').replace('Young-V268R3i5.blend','Young-V268R3i51.blend');ast.parse(s);f.write_text(s)
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Ordinary source exact event query acceleration, actual all eligible source dates must match previous scan. No geometry/animation clock change.'),indent=2,sort_keys=True)+'\n')
