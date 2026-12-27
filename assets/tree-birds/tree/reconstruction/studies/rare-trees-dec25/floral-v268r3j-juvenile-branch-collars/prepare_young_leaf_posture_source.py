"""Actual H3 young native optical foliage posture correction only.
More naturally varied inclined Rhodo leathery upper leaves, less rigid
Cam upper leaves, subtle continuous distal curvature and twist. Exact
same true leaf material/face anatomy, petiole base and existing graph
stations retained; original mature leaf donor source unchanged."""
import argparse,ast,hashlib,json,shutil,re
from pathlib import Path
p=argparse.ArgumentParser()
for n in 'previous','previous-manifest','output','manifest':p.add_argument('--'+n,type=Path,required=True)
p.add_argument('--revision',required=True);a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'organs.py';s=f.read_text()
old=""" tilt=rng.uniform(.12,.56) if rho else rng.uniform(.05,.43)
 leaf(g,rho,(0,0,0),0.,L,W,lp,tilt,rng,M,True)
 assert g.leaf_count==1 and len(g.leaf_pivots)==1"""
new=""" # Natural juvenile blades do not all stand steeply erect like rigid
 # spears. Rhodo leathery leaves include gently inclined/drooping blades;
 # Camellia remains somewhat more erect but naturally varied.
 tilt=rng.uniform(-.42,.22) if rho else rng.uniform(-.15,.39)
 leaf(g,rho,(0,0,0),0.,L,W,lp,tilt,rng,M,True)
 # Preserve the actual complete 3-ring/6-vertex petiole and physical
 # attachment exactly. Bend all distal blade/vein vertices consistently,
 # not a separate fake textured region or a cut silhouette.
 for i,v in enumerate(g.v):
  if i<18:continue
  u=max(0.,min(1.,(math.sqrt(sum(x*x for x in v))-lp)/L))
  sag=L*(.045 if rho else .027)*(.84+.16*math.sin(variant*3.1))*u**2.2
  twist=L*.006*math.sin(variant*2.4)*math.sin(PI*u)
  g.v[i]=(v[0],v[1]+twist,v[2]-sag)
 assert g.leaf_count==1 and len(g.leaf_pivots)==1"""
assert s.count(old)==1;s=s.replace(old,new,1);ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('scene["revision"]="Fresh ','scene["revision"]="Fresh '+a.revision+' soft true upper leaf posture, continued from ',1);s=re.sub(r'Young-V268R3[a-zA-Z0-9]+\.blend','Young-'+a.revision+'.blend',s);ast.parse(s);f.write_text(s)
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Only actual upper single-leaf geometry posture changed; identical graph/root/wood/seasonal mature donor source. Native optics still required.'),indent=2,sort_keys=True)+'\n')
