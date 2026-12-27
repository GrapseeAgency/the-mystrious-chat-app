"""Actual H3 f115 welded branch sail diagnosis: remap each developing first
child collar ring to age-sized attachment and narrow parent longitudinal
opening while keeping child tip growth, original axes, rooted world source,
and full adult original topology/coordinates from f365. No native launch."""
import argparse,ast,hashlib,json,shutil,re
from pathlib import Path
p=argparse.ArgumentParser()
for n in 'previous','previous-manifest','output','manifest':p.add_argument('--'+n,type=Path,required=True)
p.add_argument('--revision',required=True);a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'vascular_skin_final.py';s=f.read_text()
old="""  def effective(i,u):
   front=fronts[i]
   v=min(front,u)"""
new="""  def branch_collar_factor(i):
   a=self.axes[i]
   if a.kind!='wood' or a.parent<0 or frame>=365:return 1.
   # Actual young living radius fractions of child and parent, not the
   # fixed adult collar distance (Rhodo f115 old child patch max gap
   # 166mm at a 5.4mm live first-ring radius).
   live=max(.10,min(1.,.78*depth[a.parent]+.22*depth[i]))
   return 1-(1-smooth((frame-235)/130))*(1-live)
  def effective(i,u):
   front=fronts[i]
   raw_u=u
   # Parent collar opening longitudinally follows early local cambium. 
   # Non-root parent opening intervals are mutually separated by original
   # stock plan, so the remap remains monotone and all source ring IDs
   # and exact branch attachment stations are preserved.
   if frame<365:
    for h in self.plans[i]['holes']:
     child=h['child'];c=self.axes[child]
     if c.kind=='wood' and h['lo']-1e-10<=u<=h['hi']+1e-10:
      factor=max(.24,branch_collar_factor(child)*1.40)
      u=c.station+(u-c.station)*min(1.,factor)
      break
   v=min(front,u)"""
assert old in s;s=s.replace(old,new,1)
old="""   return v+max(0,u-front)*.000018"""
new="""   if self.axes[i].kind=='wood' and i!=0 and self.axes[i].parent>=0 and frame<365:
    # Child first exposed welded ring follows actual current parent/child
    # radius, not full adult geometric bridge. Retain the true advancing
    # child tip, with gradual remap of every distal ring.
    first=self.start[i];factor=branch_collar_factor(i);u0=min(first,front);target=u0*factor
    if raw_u<=first+1e-10:v=target
    elif front<=first+1e-10:v=front
    elif v<=first:v=target
    else:v=target+(front-target)*(v-first)/max(1e-10,front-first)
   return v+max(0,u-front)*.000018"""
assert s.count(old)==1;s=s.replace(old,new,1)
# Evaluate true living first ring section at active effective station.
old="""    if u>front+1e-9:r=min(r*d*.028,.00007)
    elif front<.999999:
     # Small live meristem, not a thick blunt truncation. Older proximal
     # rings continue cambial growth while newly emerged tips are thin.
     w=max(.008, min(.10,3*a.radii[0]/path.length));r*=d*(.09+.91*smooth((front-u)/w))
    else:r*=d"""
new="""    # The first exposed juvenile branch collar is active at its actual
    # mapped age-sized seat, even before the adult nominal ring parameter
    # is crossed. It must not be a tiny fake meristem attached to an
    # adult-length collar wedge. Other future rings remain compressed.
    collar_live=(a.kind=='wood' and i!=0 and k==0 and a.birth<=frame<365 and front>1e-6)
    if u>front+1e-9 and not collar_live:r=min(r*d*.028,.00007)
    elif front<.999999:
     w=max(.008,min(.10,3*a.radii[0]/path.length))
     live_u=min(front,ue) if collar_live else u
     r*=d*(.09+.91*smooth((front-live_u)/w))
    else:r*=d"""
assert old in s;s=s.replace(old,new,1);ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text()
s=s.replace('scene["revision"]="Fresh ','scene["revision"]="Fresh '+a.revision+' age-sized genuine juvenile branch collar, continued from ',1)
s=re.sub(r'Young-V268R3[a-zA-Z0-9]+\.blend','Young-'+a.revision+'.blend',s)
ast.parse(s);f.write_text(s)
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Actual source age-sized juvenile welded first branch ring and parent axial opening; original full adult coordinates from f365 intended exact. Source raw geometry and optical gates pending.'),indent=2,sort_keys=True)+'\n')
