"""Real juvenile ramification: four added persistent laterals already in
prior candidate; add two short low lateral shoots per species at early
actual leader emergence, with twelve genuine individual leaf seats.
Ordinary source only; no native or artistic approval."""
import argparse,ast,hashlib,json,shutil
from pathlib import Path
p=argparse.ArgumentParser()
for n in 'previous','previous-manifest','output','manifest':p.add_argument('--'+n,required=True,type=Path)
a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'plant_graph.py';s=f.read_text()
old='''   k+=1
 return cfg,axes,sites

def metric_graph_proof'''
new='''   k+=1
 # A genuinely ramifying young tree/shrub should not wait for the distant
 # adult crown. Two smaller lateral shoots occupy the early open sectors
 # between existing real woody branch directions, and mature continuously.
 # They are not a decorative leaf cluster, and they do not replace an old
 # graph axis, source leaf, seasonal actor or prior mature scaffold.
 short=((.083,4.82,.215,.135,19),(.122,1.93,.260,.190,22)) if rho else (
        (.079,5.12,.196,.103,18),(.121,1.72,.213,.132,19))
 for j,(u,phi,length,rise,span) in enumerate(short):
  a=new_branch(cfg,axes,u,phi,length,rise,span)
  a=replace(a,radii=[r*.52 for r in a.radii])
  a._living_parent_support=(extent(axes[0]).at(u)[2],axes[0].radii[0],extent(axes[0]).length,axes[0].end)
  axes.append(a);path=extent(a)
  for n,v in enumerate((.37,.49,.61,.73,.86,.985)):
   pt,t,_=path.at(v);birth=reach_frame(a,v)+1
   az=(phi+n*2.399963229728653+.11*math.sin(k*2.7))%TAU
   fade=420+((k*17)%100)
   sites.append(dict(axis=a.id,point=pt,tangent=t,station=v,birth=birth,flower=False,
      variant=(j*3+n*3)%8,phase=((k*23+19)%79)/79,interim=True,
      fade_start=fade,fade_end=fade+49,recovery_node=True,individual_upper=True,
      real_leaf_azimuth=az,real_leaf_sequence=k,ascending_lateral=True,early_ramification=True))
   k+=1
 return cfg,axes,sites

def metric_graph_proof'''
assert old in s;s=s.replace(old,new,1);s=s.replace('len(axes)==len(old)+5 and len(sites)==len(oldsites)+12+36','len(axes)==len(old)+7 and len(sites)==len(oldsites)+12+48',1).replace('added_individual_leaf_sites=36','added_individual_leaf_sites=48',1)
ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('V268R3g1 low-crest age-sized juvenile root collars','V268R3h genuine early ramification, low-crest age-sized juvenile root collars').replace('Young-V268R3g1.blend','Young-V268R3h.blend');ast.parse(s);f.write_text(s)
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Source-only two additional early woody axes and 12 genuine individual leaves per species, on actual exposed host ring. Native optical and raw triangle gates pending.'),indent=2,sort_keys=True)+'\n')
