"""Provisional Jacaranda V2 pure parameter and offline SDNA source evidence; no Blender import."""
from pathlib import Path
import ast,hashlib,json,math,random,re,struct,sys,types
import zstandard as z
W=Path(__file__).resolve().parent;root=W.parent/'neutral-factory-ui-v1';base=W.parent.parent
src=W/'author_jacaranda_dry_crown_v2_reviewed.py';recipe=W/'existing_jacaranda_axis_recipe.py'
p=root/'cerrado-jacaranda-study-native-v1-neutral-ui.blend';a=p.with_suffix('.author.json')
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(src)=='ba9a30cdb3608ae7326e04d6a557226fe68ada3536e5058cc2b485ca0994a5f2'
assert sha(recipe)=='299ade3512f8feb4ea442fdfa70622acfec783b91bcda327a5cebd273f2834f5'
assert sha(p)=='20df01f19937da3f24ee899e1fc1fb472fb65b0c14dc31c586d9d5c7a8d77189'
assert sha(a)=='7b84302f48d67bde2a4e713bfe05ed8ca85fd80610c46363c4c1894d9a14d69c'
assert sha(root/'neutral-factory-ui-proof.json')=='a26af949e217d3433e370a8d2e944312371a322b2153f11c3307f25fe715d7ce'
nr=root/'neutral-reopen-guarded-v1'/'native-neutral-reopen.json'
if not nr.is_file():nr=root/'native-neutral-reopen.json'
assert sha(nr)=='1c12d889ec67d1f43340bf928512b4959c76ce76109d4caaa15bebfaa705d322'
R=json.loads(nr.read_text());A=json.loads(a.read_text())
assert R['native_master_sha256']==A['sha256']==sha(p)and A['species']=='Jacaranda cuspidifolia Mart.'and 'Provisional' in A['status']
assert len(R['true_native_sample_frames'])==8
tree=ast.parse(src.read_text());compile(tree,str(src),'exec');compile(recipe.read_text(),str(recipe),'exec')
def dot(n):
 if isinstance(n,ast.Name):return n.id
 if isinstance(n,ast.Attribute):return dot(n.value)+'.'+n.attr
 return ''
ops=[dot(n.func)for n in ast.walk(tree)if isinstance(n,ast.Call)and dot(n.func).startswith('bpy.ops.')]
assert ops==['bpy.ops.wm.save_as_mainfile']
# Exact verified previous binary neutral scene, pure parser only.
h=base/'neutral_factory_ui.py';assert sha(h)=='61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d'
defs=[v for v in ast.parse(h.read_text()).body if isinstance(v,ast.FunctionDef)and v.name in ('blocks','dnabytes','sdna','seek_unpack')]
assert len(defs)==4;exec(compile(ast.Module(body=defs,type_ignores=[]),'pure-sdna-parser','exec'),globals())
raw,frames=seek_unpack(p.read_bytes());B=blocks(raw);dna=dnabytes(raw,B);types0=sdna(dna);T={v['type']:v for v in types0}
ID,OB,ME=T['ID'],T['Object'],T['Mesh']
assert ID['sdna_size']==ID['sum']==208 and OB['sdna_size']==OB['sum']==1160 and ME['sdna_size']==ME['sum']==1712
name=ID['fields']['name[66]']['offset'];data=OB['fields']['*data']['offset'];typ=OB['fields']['type']['offset'];key=ME['fields']['*key']['offset']
def idname(b,prefix):
 x=bytes(raw[b['off']+name:b['off']+name+66]).split(b'\0',1)[0];assert x[:2]==prefix;return x[2:].decode('utf-8')
meshes={b['addr']:(idname(b,b'ME'),struct.unpack_from('<Q',raw,b['off']+key)[0])for b in B if b['index']==ME['index'] and b['code']==b'ME\0\0'}
objects={idname(b,b'OB'):(struct.unpack_from('<h',raw,b['off']+typ)[0],struct.unpack_from('<Q',raw,b['off']+data)[0])for b in B if b['index']==OB['index']and b['code']==b'OB\0\0'}
def mesh(name):
 t,ptr=objects[name];assert t==1 and ptr in meshes;return meshes[ptr]
leaf={mesh(w['name'])for w in A['leaf_anchor_witnesses']};assert all(k==0 for m,k in leaf)
flower={mesh(w['name'])[0]for w in A['flower_anchor_witnesses']}
pairs={}
for w in A['fruit_anchor_witnesses']:
 q=pairs.setdefault(w['axis'],{});tag='dry'if w['dry']else'green';assert tag not in q;q[tag]=mesh(w['name'])[0]
assert len(pairs)==118 and all(set(v)=={'green','dry'}for v in pairs.values())
from collections import Counter
caps=Counter((v['green'],v['dry'])for v in pairs.values())
# Pure source math QA only; double arithmetic independently implements
# the frozen original mathematical recipe without a Blender import.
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
L=types.ModuleType('pure_axis_recipe');exec(compile(recipe.read_text(),str(recipe),'exec'),L.__dict__)
old=list(L.axes);assert len(old)==len(A['stable_axis_history'])==593
maximum=0.
for ar,w in zip(old,A['stable_axis_history']):
 assert ar.n==w['id']and (ar.par.n if ar.par else None)==w['parent']and abs(ar.t-w['parent_station'])<1.e-10
 maximum=max(maximum,(ar.point_quiet(1,1.)-V(w['wood_mature_axis_tip'])).length)
assert maximum<2.e-6
pured=[v for v in tree.body if isinstance(v,ast.FunctionDef)and v.name in ('radius','oldrad')]
g={'L':L,'exp':math.exp};exec(compile(ast.Module(body=pured,type_ignores=[]),'pure-radius','exec'),g)
old_d=2000*g['oldrad'](old[0],0,L.age(30));new_d=2000*g['radius'](old[0],0,L.age(30));assert new_d<.25*old_d
rng=random.Random(719651);extra=[]
for ar in old:
 if ar.root or ar.depth not in (3,4)or ar.b<.41 or ar.point_quiet(.90,1.).z<4.45:continue
 if not (ar.n%3==1 if ar.depth==4 else ar.n%2==1):continue
 t=min(.64+.24*rng.random(),.93*ar.e(1.));ang=ar.a+(-1 if ar.n%2 else 1)*rng.uniform(.45,1.2)
 d=V((math.cos(ang),math.sin(ang),0))*rng.uniform(.24,.47)+V((0,0,1))*rng.uniform(.10,.31)
 extra.append(L.make(ar,t,d,min(.96,ar.b+rng.uniform(.055,.092)),rng.uniform(.10,.16),rng.uniform(.0024,.0056),.015))
ls={};fs={}
for w in A['leaf_anchor_witnesses']:ls.setdefault(w['axis'],[]).append(w['station'])
for w in A['flower_anchor_witnesses']:fs.setdefault(w['axis'],[]).append(w['station'])
nl=nf=0
for ar in old+extra:
 if ar.root or ar.depth<3 or ar.b<.38 or ar.point_quiet(.90,1.).z<4.25:continue
 if ar in extra:sites=(.26,.46,.67,.89)
 elif ar.depth==3:sites=(.43,.65)
 elif ar.n%3!=0:sites=(.23,.39,.59)
 else:continue
 for j,t in enumerate(sites):
  if t>ar.e(1.)-.005 or any(abs(t-k)<.055 for k in ls.get(ar.n,[]))or (ar.n*17+j*7)%19==0:continue
  assert 0<t<ar.e(1.);nl+=2
for ar in old+extra:
 if ar.root or ar.depth<3 or ar.b<.41:continue
 r=random.Random(632177+ar.n*101);v=ar.point_quiet(1,1.)
 if v.z<4.55:continue
 patch=.5+.5*math.sin(ar.a*2.1+v.x*.72+v.z*.51);count=4 if ar in extra else(3 if ar.depth>=4 else 2)
 if r.random()>.68+.30*patch:continue
 for j,t0 in enumerate((.56,.68,.81,.94)[:count]):
  t=t0*ar.e(1.)
  if any(abs(t-k)<.043 for k in fs.get(ar.n,[])):continue
  assert 0<t<ar.e(1.);nf+=1
assert len(extra)==209 and nl==3306 and nf==1919
result=dict(taxon=A['species'],identity_status=A['status'],source_master_sha256=sha(p),source_author_receipt_sha256=sha(a),
 neutral_independent_native_reopen_sha256=sha(nr),v2_author_sha256=sha(src),dependency_sha256=sha(recipe),
 prior_sdna_sha256=hashlib.sha256(dna).hexdigest(),original_axis_record_count=len(old),pure_double_maturity_tip_max_error_m=maximum,
 f30_nominal_old_base_diameter_mm=old_d,f30_nominal_corrected_base_diameter_mm=new_d,
 proposed_new_branchlets=len(extra),proposed_new_opposite_compound_leaf_instances=nl,proposed_new_real_tubular_panicles=nf,
 all_new_organ_planned_stations_within_grown_axial_material=True,original_leaf_pointer_witnesses=len(A['leaf_anchor_witnesses']),
 original_leaf_actual_meshes=sorted(m for m,k in leaf),all_existing_leaf_meshes_have_no_shape_key_data_pointer=True,
 original_panicle_pointer_witnesses=len(A['flower_anchor_witnesses']),original_native_panicle_meshes=sorted(flower),
 original_capsule_pointer_witnesses=len(A['fruit_anchor_witnesses']),original_verified_capsule_axis_pairs=len(pairs),
 extant_original_woody_capsule_pairs=[dict(green_mesh=k[0],dry_mesh=k[1],count=v)for k,v in sorted(caps.items())],
 static_native_operator_calls=ops,
 source_scope='Pure source parameter math and independently decoded prior native Object→Mesh references, not a V2 native run or final biology/realism claim. The authentic V1 scout identified a chopped front, sparse violet crown and rectangular soil edge; V2 addresses those without asserting a confirmed photo taxon. New stock save, reopen and matched visual evaluation are still required.')
print(json.dumps(result,ensure_ascii=False,indent=2))
