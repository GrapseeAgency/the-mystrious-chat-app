"""Pure exact authored f365 source census; not stock Blender evaluation."""
import sys,hashlib,json,struct,collections
from pathlib import Path
D=Path(__file__).resolve().parent.parent/'floral-pair-engine-v2.3-root-ribs'
assert hashlib.sha256((D/'animation_plan.py').read_bytes()).hexdigest()=='fc293e1b68f762e33c1858392e818bc5fa1189a261d63db7f5db1850da6f0fe7'
assert hashlib.sha256((D/'plant_graph.py').read_bytes()).hexdigest()=='9a022a41639ca4fc48871733633434bb4b4b14f56fdd2ad83e577b1bfabb788e'
sys.path.insert(0,str(D))
from plant_graph import graph
from animation_plan import flower_open_rows,flower_rows,scale_rows,visibility_rows
def sample(rows,f,step=False):
 if f<=rows[0][0]:return rows[0][1]
 for (a,x),(b,y) in zip(rows,rows[1:]):
  if a<=f<b:return x if step else x+(y-x)*(f-a)/(b-a)
 return rows[-1][1]
_,axes,sites=graph('rhododendron-arboreum')
f=365;groups=collections.defaultdict(list)
for i,s in enumerate(sites):
 if not s['flower']:continue
 frac=sample(flower_open_rows(s,True),f);visible=not bool(sample(visibility_rows(scale_rows(flower_rows(s,True)[1])),f,True))
 key=(s['variant'],struct.pack('<f',frac).hex());groups[key].append(dict(site=i,source_visible=visible))
rows=[dict(mesh_variant=k[0],source_fraction_float32_hex=k[1],sites=v,visible_instances=sum(int(q['source_visible']) for q in v)) for k,v in sorted(groups.items())]
result=dict(scope='Source-only census. Actual Blender evaluation and geometry equality must be checked during a separately authorized distinct native candidate. No native render or measured RSS reduction.',frame=f,flower_sites=sum(len(x['sites']) for x in rows),visible=sum(x['visible_instances'] for x in rows),hidden=sum(len(x['sites'])-x['visible_instances'] for x in rows),exact_source_mesh_fraction_groups=len(rows),source_visible_groups=sum(x['visible_instances']>0 for x in rows),no_open_fraction_quantization=True,groups=rows)
assert (result['flower_sites'],result['visible'],result['hidden'],result['exact_source_mesh_fraction_groups'],result['source_visible_groups'])==(524,186,338,90,82)
print(json.dumps(result,indent=2))
