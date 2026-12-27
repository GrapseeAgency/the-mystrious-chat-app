"""Each new reproductive branchlet leaf expands from actual fixed petiole
and matures with existing true evergreen local maturity field."""
import argparse,hashlib,json,pathlib,shutil,re
p=argparse.ArgumentParser()
for k in ('previous','previous-manifest','output','manifest'):p.add_argument('--'+k,type=pathlib.Path,required=True)
p.add_argument('--revision',required=True);a=p.parse_args()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'author.py';s=f.read_text()
s=s.replace('SECOND=[];SECOND_SOURCE=[]','SECOND=[];SECOND_SOURCE=[];SECOND_LEAF=[]',1)
old=' SECOND.append(g.mesh(bpy,slug+" | true second-year postflower branchlet %d"%j,materials));SECOND_SOURCE.append((tip,tangent,leaves))'
new=old+'''
 g=upper_individual_leaf_geo(rho,cfg,j,M);g.fixed_renewal=True
 SECOND_LEAF.append(g.mesh(bpy,slug+" | actual second annual new fixed leaf %d"%j,materials))'''
assert s.count(old)==1;s=s.replace(old,new)
s=s.replace('"%04d-%02d"%(i,j),UPPER[v]','"%04d-%02d"%(i,j),SECOND_LEAF[v]') if False else s
old='ln=mesh_link("Second annual separate new leaf %04d-%02d"%(i,j),UPPER[v],leafc,wind,seat)'
new='ln=mesh_link("Second annual separate new leaf %04d-%02d"%(i,j),SECOND_LEAF[v],leafc,wind,seat)'
assert s.count(old)==1;s=s.replace(old,new)
old="scale_keys(ln,annual['leaf']);second_year_leaves.append(ln)";new="fixed_renewal_keys(ln,annual['leaf']);second_year_leaves.append(ln)";assert s.count(old)==1;s=s.replace(old,new)
s=s.replace('scene["revision"]="Fresh ','scene["revision"]="Fresh '+a.revision+' fixed individual second annual leaf maturity, continued from ',1);s=re.sub(r'Young-V268R3[a-zA-Z0-9]+\.blend','Young-'+a.revision+'.blend',s)
f.write_text(s)
for f in a.output.glob('*.py'):compile(f.read_text(),str(f),'exec')
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='True fixed petiole growth and mature color for distinct annual new reproductive shoot leaves, original first cycle intact. Native/optic pending.'),indent=2,sort_keys=True)+'\n')
