"""True new adult leaf petioles must be narrower than their real living
young twig. Correct only actual petiole ring radii, exact ring centers,
leaf blade mesh, topology, material, source seats, and tissue clocks."""
import argparse,hashlib,json,pathlib,shutil,re
p=argparse.ArgumentParser()
for k in ('previous','previous-manifest','output','manifest'):p.add_argument('--'+k,type=pathlib.Path,required=True)
p.add_argument('--revision',required=True);a=p.parse_args()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'organs.py';s=f.read_text();s+='''
def supported_new_individual_leaf_geo(rho,cfg,variant,M,host_radius):
 """Actual 3×6 petiole tube rings, not a whole blade rescale. The mature
 branchlet host radius supports a proportionate newly grown petiole and
 the basal center is unchanged; remaining blade/venation exact."""
 g=upper_individual_leaf_geo(rho,cfg,variant,M);assert len(g.leaf_pivots)==1 and len(g.v)>18
 limit=host_radius*.72
 for k in range(3):
  ids=range(k*6,(k+1)*6);pts=[V(g.v[i])for i in ids]
  center=V(tuple(sum(v[j]for v in pts)/6 for j in range(3)))
  maximum=max((q-center).length for q in pts);factor=min(1.,limit/maximum)
  for i,q in zip(ids,pts):g.v[i]=tuple(center+(q-center)*factor)
 g.fixed_renewal=True
 return g
'''
f.write_text(s)
f=a.output/'author.py';s=f.read_text()
s=s.replace('capsule_dehiscence_geo,second_year_branchlet_geo','capsule_dehiscence_geo,second_year_branchlet_geo,supported_new_individual_leaf_geo',1)
old='SECOND=[];SECOND_SOURCE=[];SECOND_LEAF=[]';new='SECOND=[];SECOND_SOURCE=[];SECOND_LEAF={}';assert s.count(old)==1;s=s.replace(old,new)
old=""" g=upper_individual_leaf_geo(rho,cfg,j,M);g.fixed_renewal=True
 SECOND_LEAF.append(g.mesh(bpy,slug+" | actual second annual new fixed leaf %d"%j,materials))"""
new=""" for member,host_r in enumerate((.00125*.76+.0009*.24,.0009*.45+.00062*.55)):
  g=supported_new_individual_leaf_geo(rho,cfg,j,M,host_r)
  SECOND_LEAF[j,member]=g.mesh(bpy,slug+" | actual second annual physically supported fixed leaf %d-%d"%(j,member),materials)"""
assert s.count(old)==1;s=s.replace(old,new)
old='SECOND_LEAF[v],leafc,wind,seat';new='SECOND_LEAF[v,j],leafc,wind,seat';assert s.count(old)==1;s=s.replace(old,new)
old="""adult_tip_extensions=[];adult_tip_leaves=[];adult_tip_donors=[]
for j in range(8):
 g=upper_individual_leaf_geo(rho,cfg,j,M);g.fixed_renewal=True
 adult_tip_donors.append(g.mesh(bpy,slug+" | actual adult new individual fixed leaf %d"%j,materials))"""
new='adult_tip_extensions=[];adult_tip_leaves=[]';assert s.count(old)==1;s=s.replace(old,new)
old='  leafob=mesh_link("Adult true new branch tip leaf %04d-%02d"%(branch.id,j),adult_tip_donors[m[\'variant\']],leafc,o)'
new="""  # Exact leaf blade donor, independently proportioned finite petiole
  # rings to actual mature new branchlet radius and same physical seat.
  g=supported_new_individual_leaf_geo(rho,cfg,m['variant'],M,m['radius']*.96)
  donor=g.mesh(bpy,slug+" | actual supported adult tip fixed leaf %04d-%02d"%(branch.id,j),materials)
  leafob=mesh_link("Adult true new branch tip leaf %04d-%02d"%(branch.id,j),donor,leafc,o)"""
assert s.count(old)==1;s=s.replace(old,new)
s=s.replace('scene["revision"]="Fresh ','scene["revision"]="Fresh '+a.revision+' actual new leaf petiole-to-host proportions, continued from ',1);s=re.sub(r'Young-V268R3[a-zA-Z0-9]+\.blend','Young-'+a.revision+'.blend',s);f.write_text(s)
for f in a.output.glob('*.py'):compile(f.read_text(),str(f),'exec')
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Actual adult new leaf petiole support physical ratio, exact leaf blade and source stations/clocks retained; native/art pending.'),indent=2,sort_keys=True)+'\n')
