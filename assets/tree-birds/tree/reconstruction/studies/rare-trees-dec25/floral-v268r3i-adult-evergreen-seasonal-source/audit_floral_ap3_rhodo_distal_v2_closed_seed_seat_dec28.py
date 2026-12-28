"""Distinct complete-closed-host seed basal-ray support only.
Only non-rigid changed ring-face bands plus immediate two ring neighbors,
original seed/leader bud source and actual native-order leaf contacts around
their AABBs. No broad foliage replay or native.
"""
import hashlib,json,sys,math,ast,types,random,struct
from pathlib import Path
from collections import defaultdict
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
E=D/'ap3-integrated-engine-source';MPath=D/'prepared-floral-r3ap3-complete-integrated-artist-source-hashes.json'
assert sha(MPath)=='c4e2edf969f467873c8c213e0363ceeef1ad92daafa48b54beb6520a6253396d'
m=json.loads(MPath.read_text());assert all(sha(E/n)==h for n,h in m['prepared_source_sha256'].items())
direct=D/'floral-ap3-rhodo-distal-v2-direct-mount-continuity-dec28-proof.json';leaf=D/'floral-ap3-rhodo-distal-v2-moved-leaf-finite-contact-dec28-proof.json'
assert sha(direct)=='03e637e251c289e238853c00b91ee1936a6c97119f90947f981f2dc404e57a0c'and json.loads(direct.read_text())['pass_direct']
assert sha(leaf)=='b537116737ae9acc5a361e05be24420156b1ac2621332d415d15287f96afd0b2'and json.loads(leaf.read_text())['pass_finite']
sys.path.insert(0,str(E))
from plant_graph import graph,length_fraction,along
from vascular_skin_final import Skin
from animation_plan import scale_rows,evaluated_scalar_rows
from floral_ap3_rhodo_juvenile_distal_internode_cogrowth_v2_dec28 import source,START
from floral_ap3_exact_source_contact_bvh_dec28 import hits as finite_hits
P=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py';assert sha(P)=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7'
tree=ast.parse(P.read_text());names={'qt_normal','matrix','tris','mesh_tri','bounded_gap','ray_inside'};nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in names];assert {n.name for n in nodes}==names
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(P)+' exact prior local predicates','exec'))
MARGIN=3e-6
cfg,axes,sites=graph('rhododendron-arboreum');skin=Skin(cfg,axes,'rhododendron-arboreum');old=skin.positions(115);new,station,meta=source(skin,old,115);old=np.asarray(old);new=np.asarray(new);delta=new-old
def phash(a):return hashlib.sha256(b''.join(struct.pack('<fff',*x)for x in a)).hexdigest()
assert phash(old)=='b906784d772b6c700a1474d1583cef8214777fc37c2495bd307d9245f533d44c'
S=(E/'organs.py').read_text();assert S.count('from mathutils import Vector')==1
org=types.ModuleType('direct_actual_main_organs')
exec(compile(S.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),str(E/'organs.py'),'exec'),org.__dict__)
class Mats(dict):
 def __missing__(self,k):self[k]=len(self);return self[k]
M=Mats();rng=random.Random(cfg['seed']+503)
g=org.Geo();S0=.026;org.tube(g,[(0,0,0),(0,0,S0*.5),(0,0,S0)],[.0021,.0016,.001],M['twig_rho'],7)
for k in range(3):org.leaf(g,True,(0,0,S0*(k+1)/3),k*2.399963,.037+.012*k,.012,.006,.05+.10*k,rng,M,True)
q,t=along(axes[0].points,.0125);w=evaluated_scalar_rows(scale_rows([(1,.88),(35,1),(102,.77),(151,.00001),(720,.00001)]),115)
def rot(t):
 t=np.asarray(t);t=t/np.linalg.norm(t)
 return matrix(np.array((1+t[2],-t[1],t[0],0.)))

from plant_graph import depth_fraction
from floral_ap3_juvenile_root_transition_dec28 import transition
held=D/'floral-ap3-rhodo-distal-v2-local-wood-meristem-dec28-proof.json'
assert sha(held)=='489d0f83cd29c95e9639c35539f590bd00f4b5db33e5082071480b34655180b7'
h=json.loads(held.read_text());assert not h['pass_local']and h['main_meristem']['pass_direct'] and not h['seed']['pass_direct']
seed0=w*np.asarray(g.v)@rot(t).T+q
assert phash(seed0)==h['seed']['old_world_sha256']==h['seed']['candidate_world_sha256']
basal=cfg['base_radius']*depth_fraction(axes[0],115)
a=transition(skin,old.tolist(),115,basal);b=transition(skin,new.tolist(),115,basal)
assert a.faces==b.faces
results=[]
for d in(0,1):
 T0=mesh_tri(a.points,a.faces,d)[1];T1=mesh_tri(b.points,b.faces,d)[1]
 for ray in ((1.,.012,.003),(.113,1.,.008),(-.913,.321,.017)):
  a0=[ray_inside(seed0[j],T0,ray)for j in range(7)]
  a1=[ray_inside(seed0[j],T1,ray)for j in range(7)]
  results.append(dict(diagonal=d,ray=ray,old_inside=sum(x[0]for x in a0),new_inside=sum(x[0]for x in a1),old_first_exit_m=[x[1]for x in a0],new_first_exit_m=[x[1]for x in a1],actual_closed_wood_triangle_count=len(T0),pass_existing_seed_all_seats=all(x[0]for x in a0+a1)))
  print('FULL CLOSED SEED RAYS',d,ray,results[-1]['old_inside'],results[-1]['new_inside'],flush=True)
o=D/'floral-ap3-rhodo-distal-v2-closed-seed-seat-dec28-proof.json';assert not o.exists()
receipt=dict(scope='distinct actual closed full host wood vectorized seed basal rays, no broad narrow pairs/native invocation',old_limited_ray_hold_sha256=sha(held),audit_sha256=sha(Path(__file__)),seed_mesh_world_sha256=phash(seed0),rays=results,pass_seed=all(x['pass_existing_seed_all_seats']for x in results),no_previous_failure_erasure=True,native_acceptance=False)
o.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print('SEED',receipt['pass_seed'],sha(o),flush=True)
