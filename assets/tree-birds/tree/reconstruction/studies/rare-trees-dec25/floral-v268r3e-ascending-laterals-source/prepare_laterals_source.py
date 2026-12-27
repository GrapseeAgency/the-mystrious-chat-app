"""Two real persistent narrow juvenile lateral shoots per species, added after
all prior graph IDs. Source changes are not native visual acceptance."""
import argparse,ast,hashlib,json,shutil
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--previous',type=Path,required=True);p.add_argument('--previous-manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
M=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in M['prepared_source_sha256'].items())
a.output.mkdir(exist_ok=False)
for n in M['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'plant_graph.py';s=f.read_text()
old='''   k+=1
 return cfg,axes,sites

def metric_graph_proof'''
new='''   k+=1
 # Two additional persistent young laterals, between previous three low
 # permanent shoots and old upper scaffolds. Add only new graph IDs.
 # Tree Rhodo is narrower and upward-arching; Camellia keeps a denser
 # low, outward-growing shrub/small-tree habit.
 specs2=((.150,3.05,.235,.255,19),(.210,1.07,.335,.285,22)) if rho else (
         (.158,1.93,.240,.150,18),(.223,4.25,.290,.175,21))
 for j,(u,phi,length,rise,span) in enumerate(specs2):
  a=new_branch(cfg,axes,u,phi,length,rise,span)
  # A real narrow early branch axis, not an equal-sized re-run of the old
  # three laterals. Reduce every radial section but preserve its course.
  a=replace(a,radii=[r*.68 for r in a.radii])
  r=extent(axes[0]).at(u)[2]
  a._living_parent_support=(r,axes[0].radii[0],extent(axes[0]).length,axes[0].end)
  axes.append(a);path=extent(a)
  for n,v in enumerate((.25,.43,.63,.82,.985)):
   pt,t,_=path.at(v);birth=reach_frame(a,v)+1
   az=(phi+n*2.399963229728653+.11*math.sin(k*2.7))%TAU
   fade=440+((k*19)%91)
   sites.append(dict(axis=a.id,point=pt,tangent=t,station=v,birth=birth,
      flower=False,variant=(j*3+n*2)%8,phase=((k*23+19)%79)/79,
      interim=True,fade_start=fade,fade_end=fade+49,recovery_node=True,
      individual_upper=True,real_leaf_azimuth=az,real_leaf_sequence=k,
      ascending_lateral=True))
   k+=1
 return cfg,axes,sites

def metric_graph_proof'''
assert old in s;s=s.replace(old,new,1)
s=s.replace('len(axes)==len(old)+3 and len(sites)==len(oldsites)+12+26','len(axes)==len(old)+5 and len(sites)==len(oldsites)+12+36',1).replace('added_individual_leaf_sites=26','added_individual_leaf_sites=36',1)
# Laterals use existing species .46 radius containment and existing raw-ring
# mounts. Existing adult graph and prior leaf sites are a literal prefix.
ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('V268R3d woodland understory','V268R3e ascending narrow juvenile laterals, woodland understory').replace('Young-V268R3d.blend','Young-V268R3e.blend')
ast.parse(s);f.write_text(s)
manifest={'previous_manifest_sha256':sha(a.previous_manifest),'previous_source_sha256':M['prepared_source_sha256'],'prepared_source_sha256':{n:sha(a.output/n) for n in M['prepared_source_sha256']},'scope':'Two additional woody lateral axes and ten genuine individual leaf sites per species. Source only; prior native art still pending.'}
a.manifest.write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
