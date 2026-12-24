"""Pure Python source/parameter verification only. Never imports or invokes Blender."""
from pathlib import Path
import ast,hashlib,json,math,random,sys,types
W=Path(__file__).resolve().parent;root=W.parent/'neutral-factory-ui-v1'
p=root/'persian-silk-tree-native-v1-neutral-ui.blend';a=p.with_suffix('.author.json')
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(p)=='a94f438b07a973c348087347268a35e6f1f525c4e4750b00e6bee9b236688e5d'
assert sha(a)=='87be691c0d69f432b433b86895383626e5a9bd63ac95cd5b6292deef6f9331be'
assert sha(root/'neutral-factory-ui-proof.json')=='e69d44f0662caefc91963fefc9d18da0c753ef4bcf6c6b6ced3897344deb0a60'
receipt=root/'native-neutral-reopen.json'
assert sha(receipt)=='44e7cba16a12b22388fb1c9198192e17e58a988ebe3ea58c6be228c456c7ff90'
r=json.loads(receipt.read_text());assert r['native_master_sha256']==sha(p)and len(r['true_native_sample_frames'])==8
source=W/'author_living_crown_v3.py';recipe=W/'existing_axis_recipe.py'
assert sha(source)=='3fd4f5f17e9207f00551c0c6d6a521ce95a77c8a334e8d4a2ba56eea93c87785'
assert sha(recipe)=='0999c0eec3a67692f1c2524d82e8e902e8b95a735484e32b2dd68ec3cfb2ea81'
tree=ast.parse(source.read_text());compile(tree,str(source),'exec');compile(recipe.read_text(),str(recipe),'exec')
def dotted(n):
 if isinstance(n,ast.Name):return n.id
 if isinstance(n,ast.Attribute):return dotted(n.value)+'.'+n.attr
 return ''
ops=[dotted(x.func)for x in ast.walk(tree)if isinstance(x,ast.Call)and dotted(x.func).startswith('bpy.ops.')]
assert ops==['bpy.ops.wm.save_as_mainfile'],ops
# Pure double-precision numerical vector, deliberately not a fake native
# renderer. Only the frozen mathematical recipe is evaluated here.
class V:
 def __init__(self,a=(0.,0.,0.)):self.x,self.y,self.z=map(float,a)
 def __iter__(self):return iter((self.x,self.y,self.z))
 def __getitem__(self,k):return tuple(self)[k]
 def __add__(self,v):return V((self.x+v.x,self.y+v.y,self.z+v.z))
 def __sub__(self,v):return V((self.x-v.x,self.y-v.y,self.z-v.z))
 def __mul__(self,t):return V((self.x*t,self.y*t,self.z*t))
 __rmul__=__mul__
 @property
 def length(self):return math.sqrt(sum(x*x for x in self))
m=types.ModuleType('mathutils');m.Vector=V;sys.modules['mathutils']=m
L=types.ModuleType('pure_recipe_only');exec(compile(recipe.read_text(),str(recipe),'exec'),L.__dict__)
A=json.loads(a.read_text());old=list(L.axes)
assert len(old)==len(A['stable_axis_history'])==461
maximum=0.
for ar,w in zip(old,A['stable_axis_history']):
 assert ar.n==w['id']and (ar.par.n if ar.par else None)==w['parent']and abs(ar.t-w['parent_station'])<1.e-10
 maximum=max(maximum,(ar.point_quiet(1,1.)-V(w['wood_mature_axis_tip'])).length)
assert maximum<2.e-6
pure=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in ('radius','oldrad')]
g={'L':L,'exp':math.exp};exec(compile(ast.Module(body=pure,type_ignores=[]),'taper-planning-only','exec'),g)
f=30;age=L.age(f);old_d=2000*g['oldrad'](old[0],0,age);new_d=2000*g['radius'](old[0],0,age)
assert new_d<.25*old_d
rng=random.Random(719651);extra=[]
for ar in old:
 if ar.root or ar.depth not in (3,4)or ar.b<.41 or ar.point_quiet(.90,1.).z<3.65:continue
 if not (ar.n%4==1 if ar.depth==4 else ar.n%3==1):continue
 t=min(.64+.24*rng.random(),.93*ar.e(1.));ang=ar.a+(-1 if ar.n%2 else 1)*rng.uniform(.45,1.2)
 d=V((math.cos(ang),math.sin(ang),0))*rng.uniform(.18,.38)+V((0,0,1))*rng.uniform(.07,.24)
 v=L.make(ar,t,d,min(.96,ar.b+rng.uniform(.055,.092)),rng.uniform(.10,.16),rng.uniform(.0024,.0056),.015);extra.append(v)
oldleaf={};oldflower={}
for w in A['leaf_anchor_witnesses']:oldleaf.setdefault(w['axis'],[]).append(w['station'])
for w in A['flower_anchor_witnesses']:oldflower.setdefault(w['axis'],[]).append(w['station'])
nl=nf=0
for ar in old+extra:
 if ar.root or ar.depth<3 or ar.b<.38 or ar.point_quiet(.90,1.).z<3.45:continue
 sites=(.24,.43,.64,.85,.98)if ar in extra else ((.43,.65,.88)if ar.depth==3 else (.21,.36,.59,.79))
 for j,t in enumerate(sites):
  if t>ar.e(1.)-.005 or any(abs(t-k)<.058 for k in oldleaf.get(ar.n,[]))or (ar.n*17+j*7)%13==0:continue
  w=random.Random(809511+ar.n*419+j*71)
  if ar.point_quiet(t,1.).z<3.86 and w.random()<.22:continue
  assert 0<t<ar.e(1.);nl+=1
for ar in old+extra:
 if ar.root or ar.depth<3 or ar.b<.41:continue
 w=random.Random(112677+ar.n*83);v=ar.point_quiet(1.,1.)
 if v.z<4.04:continue
 patch=.5+.5*math.sin(ar.a*2.7+v.x*.80+v.z*.45);count=3 if ar in extra else (2 if ar.depth>=4 else 1)
 if w.random()>.58+.36*patch:continue
 for j,t0 in enumerate((.66,.77,.91)[:count]):
  t=t0*ar.e(1.)
  if any(abs(t-k)<.048 for k in oldflower.get(ar.n,[])):continue
  assert 0<t<ar.e(1.);nf+=1
assert len(extra)==115 and nl==1772 and nf==830
result=dict(revision='New V3 source-only correction (not lost V2 recovery)',author_sha256=sha(source),dependency_sha256=sha(recipe),
 neutral_v1_master_sha256=sha(p),neutral_v1_author_receipt_sha256=sha(a),neutral_v1_independent_native_reopen_sha256=sha(receipt),
 original_recorded_native_axis_ids_matched=len(old),maximum_pure_double_vs_prior_native_recorded_maturity_tip_m=maximum,
 planned_f30_nominal_old_base_diameter_mm=old_d,planned_f30_nominal_corrected_base_diameter_mm=new_d,
 planned_additive_woody_laterals=len(extra),planned_additive_seated_compound_fronds=nl,planned_additive_real_flowerheads=nf,
 added_leaf_flower_stations_mathematically_within_elongated_material=True,
 static_native_operator_calls=ops,syntactic_compile_checks=True,
 scope='Source-only double-math planning and static AST checks. Prior exact V1 native receipt verified. These are not a stock evaluated V3 surface, visual, botanical accuracy or app claim. Fresh V3 native author/save, reopen, attachment and matched Cycles scout remain necessary.')
print(json.dumps(result,ensure_ascii=False,indent=2))
