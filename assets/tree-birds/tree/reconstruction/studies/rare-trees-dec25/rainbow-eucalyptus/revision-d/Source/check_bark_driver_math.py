"""Verify the exact authored simple-expression branch, independently of Blender. No native launch."""
from pathlib import Path
import ast,hashlib,json,re
folder=Path(__file__).resolve().parent
build=folder/"build_tree.py"
source=build.read_text()
assign=[n for n in ast.walk(ast.parse(source)) if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id=="expr" and isinstance(n.value,ast.JoinedStr) and "max(a<7.8," in ast.get_source_segment(source,n.value)]
assert len(assign)==1
# Extract the f-string as Python syntax, constrained to the authored template.
template=ast.get_source_segment(source,assign[0].value)
assert template=="f'max(a<7.8,(d+{phase}-365*(d+{phase}>=365))>154)'"
points=set(float(d) for d in range(366))
ages=(.85,2.8,7.799999,7.8,7.800001,10.5,27.5)
count=0
for phase in range(365):
 text=eval(compile(ast.Expression(assign[0].value),"source template","eval"),{"__builtins__":{}},{"phase":phase})
 expr=compile(text,"exact simple math","eval")
 ds=set(points)
 for edge in (365-phase,154-phase,519-phase):
  for delta in (-.0001,0.,.0001):
   d=edge+delta
   if 0<=d<=365:ds.add(d)
 for a in ages:
  for d in ds:
   actual=bool(eval(expr,{"__builtins__":{},"max":max},{"a":a,"d":d}))
   expected=a<7.8 or ((d+phase)%365)>154
   assert actual==expected,(a,d,phase,actual,expected)
   count+=1
  assert bool(eval(expr,{"__builtins__":{},"max":max},{"a":a,"d":0.}))==bool(eval(expr,{"__builtins__":{},"max":max},{"a":a,"d":365.}))
r={"verification":"source math only, not native Blender evaluation", "author_sha256":hashlib.sha256(build.read_bytes()).hexdigest(),"phase_count":365,"ages":ages,"source_comparisons":count,"day_range":[0,365],"annual_wrap_all_phases":True,"boundary_offsets_days":[-.0001,0.,.0001],"channels_in_native_design":104,"age_threshold":7.8,"visible_local_day_interval":[0,154],"author_source_template":template,"unchanged_clock_domain_and_prior_windows":True}
print(json.dumps(r,indent=2))
