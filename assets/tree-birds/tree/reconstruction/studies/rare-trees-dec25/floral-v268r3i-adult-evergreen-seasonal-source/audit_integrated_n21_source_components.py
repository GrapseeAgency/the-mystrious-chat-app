"""Exact component source merge provenance, not rendering. Every metric,
adult tissue, bark and new leaf donor module remains ordinary exact."""
import argparse,ast,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('adult','juvenile','bark','candidate','output'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def block(s,name):
 t=next(v for v in ast.parse(s).body if isinstance(v,ast.FunctionDef)and v.name==name);return ''.join(s.splitlines(keepends=True)[t.lineno-1:t.end_lineno])
groups={'adult':('organs.py','animation_plan.py','seasonal_tip_renewal.py','surface_floor.py','root_refinement.py','bark_refinement.py'),
'juvenile':('plant_graph.py','vascular_skin_final.py'),'bark':('physical_bark_flakes.py',)}
rows={}
for kind,names in groups.items():
 base=getattr(a,kind);rows[kind]={}
 for n in names:
  h=sha(base/n);assert sha(a.candidate/n)==h;rows[kind][n]=h
# Every independent actual adult native organ GN function is byte-exact;
# only wood author adapter changes (bark + pure source cache).
old=(a.adult/'native_anatomy.py').read_text();new=(a.candidate/'native_anatomy.py').read_text()
funcs=[t.name for t in ast.parse(old).body if isinstance(t,ast.FunctionDef)and t.name!='make_connected_wood']
for n in funcs:assert block(old,n)==block(new,n)
a.output.write_text(json.dumps(dict(scope='Exact ordinary component source identity; adult native nodes and all source geometry preserved. Native art/stock separate.',component_module_hashes=rows,unchanged_adult_native_functions=funcs),indent=2,sort_keys=True)+'\n')
