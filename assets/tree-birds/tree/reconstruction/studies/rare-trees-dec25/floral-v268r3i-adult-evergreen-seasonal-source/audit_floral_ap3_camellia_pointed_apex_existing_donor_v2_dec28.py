"""Actual old Camellia main meristem donor reshaped in-place with real
pointed terminal morphology and 3 existing leaf primordia. Source support
and internal shell clearance only, no native/full life claim."""
import ast,hashlib,json,random,math,types,sys,copy,struct
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=D/'prepared-floral-r3ap3-complete-integrated-artist-source-hashes.json';assert sha(m)=='c4e2edf969f467873c8c213e0363ceeef1ad92daafa48b54beb6520a6253396d';assert all(sha(E/n)==h for n,h in json.loads(m.read_text())['prepared_source_sha256'].items())
sys.path.insert(0,str(E));from plant_graph import graph,along,length_fraction,depth_fraction
from vascular_skin_final import Skin
from animation_plan import scale_rows,evaluated_scalar_rows
from floral_ap3_juvenile_root_transition_dec28 import transition
from floral_ap3_camellia_pointed_apex_existing_donor_v2_dec28 import pose,reshape
from floral_ap3_exact_source_contact_bvh_dec28 import hits as finite_hits
P=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py';assert sha(P)=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7'
names={'qt_normal','matrix','tris','mesh_tri','bounded_gap','ray_inside'};nodes=[n for n in ast.parse(P.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names];assert {n.name for n in nodes}==names
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(P)+' exact direct predicates','exec'))
MARGIN=3e-6
held=D/'floral-ap3-camellia-pointed-apex-existing-donor-dec28-proof.json';assert sha(held)=='848f7ea40535b5e1b8ea3597f024abeacc31605308618aef3bf5dd92df3d908b' and not json.loads(held.read_text())['pass_direct']
org=types.ModuleType('cam_actual_apex_source_double');s=(E/'organs.py').read_text();assert s.count('from mathutils import Vector')==1
exec(compile(s.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),str(E/'organs.py'),'exec'),org.__dict__)
class Mats(dict):
 def __missing__(self,k):self[k]=len(self);return self[k]
M=Mats();cfg,axes,sites=graph('camellia-japonica');skin=Skin(cfg,axes,'camellia-japonica');raw=skin.positions(115);root=transition(skin,raw,115,cfg['base_radius']*depth_fraction(axes[0],115))
def phash(p):return hashlib.sha256(b''.join(struct.pack('<fff',*v)for v in p)).hexdigest()
A=D/'ap3-dec28-cam-cold-native-author-v1/artist-specimen-receipt.json';assert sha(A)=='360ae912d758409a6a3f11c1000b4b751ec2fdcc7173838fe2a413bc3188ed65';assert phash(root.points)==json.loads(A.read_text())['actual_raw_wood_sha256']
rng=random.Random(cfg['seed']+503);seed=org.Geo();S0=.026;org.tube(seed,[(0,0,0),(0,0,S0*.5),(0,0,S0)],[.0021,.0016,.001],M['twig_cam'],7)
for k in range(3):org.leaf(seed,False,(0,0,S0*(k+1)/3),k*2.399963,.037+.012*k,.022,.006,.05+.10*k,rng,M,True)
g=org.Geo();org.ellipsoid(g,(0,0,.012),(.0055,.0050,.013),M['leaf_new'],10,7)
for k in range(3):org.leaf(g,False,(0,0,.006+k*.002),k*2.399963,.018+.003*k,.007,.002,rng.uniform(.8,1.1),rng,M,True)
new=copy.deepcopy(g);p=pose(skin,raw,115);meta=reshape(new,p)
assert g.f==new.f and g.mi==new.mi and g.leaf_pivots==new.leaf_pivots and len(g.v)==len(new.v)
def rot(t):
 t=np.asarray(t);t=t/np.linalg.norm(t);return matrix(np.array((1+t[2],-t[1],t[0],0.)))
w=evaluated_scalar_rows(scale_rows([(1,.72),(65,1),(axes[0].end-6,1),(axes[0].end+4,.00001),(720,.00001)]),115)
q,t=along(axes[0].points,length_fraction(axes[0],115));oldw=w*np.asarray(g.v)@rot(t).T+q;neww=w*np.asarray(new.v)@rot(p['tangent']).T+p['center']
rows=[]
for d in (0,1):
 W=mesh_tri(root.points,root.faces,d);A1=mesh_tri(neww,new.f,d)
 neck=[ray_inside(neww[j],W[1],np.asarray(p['tangent'])+np.array((.003173,.002183,.000973)))for j in meta['neck_ring']]
 basefaces=[f for f in new.f if all(j<meta['core_vertices']for j in f)];core=mesh_tri(new.v,basefaces,d)
 leafrows=[]
 for leaf in meta['leaves']:
  lo,hi=leaf['lo'],leaf['hi'];base=np.asarray(new.v[lo:lo+6]).mean(0)
  ray=base-np.array((0.,0.,base[2]));ray=ray/np.linalg.norm(ray)+np.array((.003173,.002183,.000973))
  base_inside=[ray_inside(new.v[j],core[1],ray)for j in leaf['base']]
  # Exclude the intended petiole/body support; lamina must not
  # intersect actual pointed core or any other primordium shell.
  faces=[f for f in new.f if all(lo<=j<hi for j in f)and min(f)>=lo+18]
  L=mesh_tri(new.v,faces,d);c,n,_=finite_hits(L,core,bounded_gap,MARGIN)
  others=[]
  for other in meta['leaves']:
   if other['lo']==lo:continue
   fs=[f for f in new.f if all(other['lo']<=j<other['hi']for j in f)and min(f)>=other['lo']+18]
   B=mesh_tri(new.v,fs,d);a,b,_=finite_hits(L,B,bounded_gap,MARGIN);others.append(dict(other=other['lo'],contacts=len(a),pair_tests=b))
  leafrows.append(dict(vertex_start=lo,petiole_base_inside=sum(v[0]for v in base_inside),lamina_core_contacts=len(c),lamina_core_pair_tests=n,other_shell=others))
 rows.append(dict(diagonal=d,finite_neck_vertices_inside=sum(x[0]for x in neck),neck_first_exit_m=[x[1]for x in neck],leaf_rows=leafrows,pass_direct=sum(x[0]for x in neck)==len(meta['neck_ring'])and all(x['petiole_base_inside']==6 and not x['lamina_core_contacts']and all(not y['contacts']for y in x['other_shell'])for x in leafrows)))
 print('CAM APEX',d,rows[-1]['pass_direct'],rows[-1]['finite_neck_vertices_inside'],[(x['petiole_base_inside'],x['lamina_core_contacts'],[y['contacts']for y in x['other_shell']])for x in leafrows],flush=True)
receipt=dict(scope='actual Cam V2 existing central vegetative apex with measured petiole separation; local neck/leaf support/internal shell only; no native or full-life acceptance',previous_internal_hold_sha256=sha(held),previous_native_author_receipt_sha256=sha(A if isinstance(A,Path)else D/'ap3-dec28-cam-cold-native-author-v1/artist-specimen-receipt.json'),source_sha256=sha(D/'floral_ap3_camellia_pointed_apex_existing_donor_v2_dec28.py'),audit_sha256=sha(Path(__file__)),actual_original_world_sha256=phash(oldw),actual_new_world_sha256=phash(neww),actual_pose=p,metadata=meta,original_actor_clock_scale=w,original_leaf_faces_material_roles_exact=True,checks=rows,pass_direct=all(x['pass_direct']for x in rows),native_acceptance=False,botanical_basis=['https://dendro.cnre.vt.edu/dendrology/syllabus/factsheet.cfm?ID=486','https://mro.massey.ac.nz/server/api/core/bitstreams/7cb9f026-9776-4cdd-b702-151b4c2acdc1/content'])
o=D/'floral-ap3-camellia-pointed-apex-existing-donor-v2-dec28-proof.json';assert not o.exists();o.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print('CAM APEX',receipt['pass_direct'],sha(o),flush=True)
