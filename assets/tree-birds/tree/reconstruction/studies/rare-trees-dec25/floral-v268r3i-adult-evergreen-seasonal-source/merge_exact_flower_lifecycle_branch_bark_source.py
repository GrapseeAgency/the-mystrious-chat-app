"""Exact additive integration of accepted source components: adult
reproductive/leaf life, juvenile true measured collar, and physical bark
shells. Preserve every distinct component's source geometry/hash."""
import argparse,ast,hashlib,json,pathlib,shutil,re
p=argparse.ArgumentParser()
for k in ('adult','adult-manifest','juvenile','juvenile-manifest','bark','bark-manifest','output','manifest'):p.add_argument('--'+k,type=pathlib.Path,required=True)
p.add_argument('--revision',required=True);a=p.parse_args()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
plans=[]
for e,m in ((a.adult,a.adult_manifest),(a.juvenile,a.juvenile_manifest),(a.bark,a.bark_manifest)):
 d=json.loads(m.read_text());assert all(sha(e/n)==h for n,h in d['prepared_source_sha256'].items());plans.append(d)
a.output.mkdir(exist_ok=False)
for n in plans[0]['prepared_source_sha256']:shutil.copyfile(a.adult/n,a.output/n)
assert sha(a.adult/'plant_graph.py')==sha(a.juvenile/'plant_graph.py')
shutil.copyfile(a.juvenile/'vascular_skin_final.py',a.output/'vascular_skin_final.py')
shutil.copyfile(a.bark/'physical_bark_flakes.py',a.output/'physical_bark_flakes.py')
def function(s,n):
 t=next(x for x in ast.parse(s).body if isinstance(x,ast.FunctionDef)and x.name==n);return ''.join(s.splitlines(keepends=True)[t.lineno-1:t.end_lineno])
f=a.output/'native_anatomy.py';s=f.read_text();old=function(s,'make_connected_wood');new=function((a.bark/'native_anatomy.py').read_text(),'make_connected_wood');assert s.count(old)==1;s=s.replace(old,new,1);f.write_text(s)
f=a.output/'author.py';s=f.read_text()
old='stage("materials_ready",materials=len(materials))'
b=(a.bark/'author.py').read_text();mat=next(x for x in b.splitlines()if x.startswith('material("actual_species_bark_flake"'))
assert s.count(old)==1;s=s.replace(old,mat+'\n'+old)
old="core=make_connected_wood(bpy,skin,materials,M['rho_bark' if rho else 'cam_bark'],obj,wood,stage)"
new=next(x for x in b.splitlines()if x.startswith('core=make_connected_wood('));assert s.count(old)==1;s=s.replace(old,new)
old='"seasonal_tip_renewal.py"))';new='"seasonal_tip_renewal.py","physical_bark_flakes.py"))';assert s.count(old)==1;s=s.replace(old,new)
old='"seasonal_tip_renewal.py","author.py")';new='"seasonal_tip_renewal.py","physical_bark_flakes.py","author.py")';assert s.count(old)==1;s=s.replace(old,new)
s=s.replace('scene["revision"]="Fresh ','scene["revision"]="Fresh '+a.revision+' integrated true measured branch, physical bark and distinct adult seasonal life, continued from ',1);s=re.sub(r'Young-V268R3[a-zA-Z0-9]+\.blend','Young-'+a.revision+'.blend',s);f.write_text(s)
for f in a.output.glob('*.py'):compile(f.read_text(),str(f),'exec')
a.manifest.write_text(json.dumps(dict(adult_manifest_sha256=sha(a.adult_manifest),juvenile_manifest_sha256=sha(a.juvenile_manifest),bark_manifest_sha256=sha(a.bark_manifest),prepared_source_sha256={f.name:sha(f)for f in sorted(a.output.glob('*.py'))},scope='Exact additive separately reviewed source anatomy, actual physical bark and adult lifecycle components. Native/optical pending.'),indent=2,sort_keys=True)+'\n')
