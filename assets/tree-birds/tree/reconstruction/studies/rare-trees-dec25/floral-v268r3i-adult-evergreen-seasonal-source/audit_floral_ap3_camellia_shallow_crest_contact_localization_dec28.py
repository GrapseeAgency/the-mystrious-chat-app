"""Exact actual held Cam upper root crest source contact localization,
not a rerun of broad outside-contact audit and no geometry changes."""
import ast,hashlib,json,sys,math,struct
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
held=D/'floral-ap3-camellia-shallow-root-crest-dec28-proof.json';assert sha(held)=='c74414d3203060213ef4bbfc392d7e0f51e102e9202eeeeb3ef28d3361019f1b'
q=json.loads(held.read_text());assert not q['pass_local']
sys.path.insert(0,str(E));from plant_graph import graph,depth_fraction
from vascular_skin_final import Skin
from floral_ap3_juvenile_root_transition_dec28 import transition
from floral_ap3_camellia_shallow_root_crest_dec28 import shallow_crest
P=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';assert sha(P)=='28ddba0803fc8eec27664d7d8c4f8fd72c440661aebd19c7ba08df785ce1a8b6'
names={'triangles','tri_contact','poshash'};nodes=[x for x in ast.parse(P.read_text()).body if isinstance(x,ast.FunctionDef)and x.name in names];assert len(nodes)==3
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(P)+' exact held strict triangle predicate','exec'))
cfg,axes,sites=graph('camellia-japonica');skin=Skin(cfg,axes,'camellia-japonica');raw=skin.positions(115);basal=cfg['base_radius']*depth_fraction(axes[0],115)
a=transition(skin,raw,115,basal);b,metrics=shallow_crest(skin,raw,115,basal)
assert poshash(a.points)==q['baseline_raw_sha256']and poshash(b.points)==q['new_raw_sha256']and a.faces==b.faces
A=np.asarray(a.points);B=np.asarray(b.points);F=a.faces;changed={j for j,(x,y)in enumerate(zip(a.points,b.points))if x!=y}
def desc(i):
 if i<len(raw):return ['raw',*skin.descriptors[i]]
 j,k,t=a.new_point_sources[i-len(raw)]
 return ['insert',*skin.descriptors[j],*skin.descriptors[k],t]
def face(j):
 f=F[j];return dict(face=j,vertices=list(f),descriptors=[desc(x)for x in f],old_center=A[list(f)].mean(0).tolist(),new_center=B[list(f)].mean(0).tolist())
rows=[]
for axis in (4,6):
 ids={j for j in changed if (j<len(raw)and skin.descriptors[j][0]==axis)or(j>=len(raw)and skin.descriptors[a.new_point_sources[j-len(raw)][0]][0]==axis)}
 patch=[j for j,f in enumerate(F)if any(v in ids for v in f)]
 # Only known actual held self patch for root4 and exact detected outside
 # face33011 for root6, not all unchanged skin.
 other=patch if axis==4 else [33011]
 for d in (0,1):
  new=[];old=[]
  for j in patch:
   for k in other:
    if j==k or (axis==4 and k<j):continue
    for x in triangles(F[j],d):
     for y in triangles(F[k],d):
      if set(x)&set(y):continue
      for points,target in ((A,old),(B,new)):
       u=points[list(x)];v=points[list(y)]
       if np.any(u.max(0)<v.min(0)-1e-10)or np.any(u.min(0)>v.max(0)+1e-10):continue
       if tri_contact(u,v):target.append((j,k,x,y))
  extra=[x for x in new if x not in old]
  rows.append(dict(axis=axis,diagonal=d,actual_old_pair_count=len(old),actual_new_pair_count=len(new),actual_extra=[dict(first=face(j),second=face(k),first_triangle=list(x),second_triangle=list(y))for j,k,x,y in extra]))
  print('CAM COLLAR CONTACT',axis,d,[(x[0],x[1])for x in extra],flush=True)
o=D/'floral-ap3-camellia-shallow-crest-contact-localization-dec28-proof.json';assert not o.exists();o.write_text(json.dumps(dict(scope='actual two held Cam root collar local contact localization only; no source change/native',held_proof_sha256=sha(held),audit_sha256=sha(Path(__file__)),rows=rows,native_acceptance=False),indent=2,sort_keys=True)+'\n');print(sha(o),flush=True)
