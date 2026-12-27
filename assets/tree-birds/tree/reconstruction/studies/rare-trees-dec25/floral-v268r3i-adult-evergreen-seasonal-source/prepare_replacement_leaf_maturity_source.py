"""New adult fixed-petiole replacement leaf cohort matures from soft spring
green to normal evergreen foliage as actual individual blade growth completes.
Original H3 young donor material remains exact at absent native attribute."""
import argparse,ast,hashlib,json,shutil
from pathlib import Path
p=argparse.ArgumentParser()
for n in 'previous','previous-manifest','output','manifest':p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'native_anatomy.py';s=f.read_text()
old="""l.new(add.outputs[0],p.inputs['Position']);l.new(inp.outputs['Geometry'],p.inputs['Geometry']);l.new(p.outputs['Geometry'],out.inputs['Geometry'])
 return group,sock.identifier"""
new="""l.new(add.outputs[0],p.inputs['Position']);l.new(inp.outputs['Geometry'],p.inputs['Geometry'])
 # Actual spring leaf matures alongside its independent real petiole
 # expansion. No global material age and no reset of retained old leaves.
 onset=n.new('ShaderNodeMath');onset.operation='SUBTRACT';onset.inputs[1].default_value=.35;l.new(inp.outputs['Renewal growth'],onset.inputs[0])
 frac=n.new('ShaderNodeMath');frac.operation='DIVIDE';frac.use_clamp=True;frac.inputs[1].default_value=.65;l.new(onset.outputs[0],frac.inputs[0])
 store=n.new('GeometryNodeStoreNamedAttribute');store.data_type='FLOAT';store.domain='POINT';store.inputs['Name'].default_value='native_leaf_maturity'
 l.new(p.outputs['Geometry'],store.inputs['Geometry']);l.new(frac.outputs[0],store.inputs['Value']);l.new(store.outputs['Geometry'],out.inputs['Geometry'])
 return group,sock.identifier"""
assert s.count(old)==1;s=s.replace(old,new,1);ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text();old="""seasonal_material_colour('rho_capsule','native_capsule_maturity','687a49',.85,True)""";new="""seasonal_material_colour('leaf_new','native_leaf_maturity','315637' if rho else '21492c',.78)
seasonal_material_colour('rho_capsule','native_capsule_maturity','687a49',.85,True)""";assert s.count(old)==1;s=s.replace(old,new,1)
s=s.replace('V268R3i51 exact native-timed release query','V268R3i52 actual spring leaf maturation, exact native-timed release query').replace('Young-V268R3i51.blend','Young-V268R3i52.blend');ast.parse(s);f.write_text(s)
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Source-only actual new individual leaf maturation material field, zero on H3/juvenile absent field, original geometry and clocks unchanged.'),indent=2,sort_keys=True)+'\n')
