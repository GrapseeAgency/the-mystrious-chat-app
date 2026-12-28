"""Actual changed V2 wood strip local self pairs and original central organs.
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
F=skin.faces;by=defaultdict(set);nonrigid=[]
for j,f in enumerate(F):
 ds=delta[list(f)]
 if np.ptp(ds,axis=0).max()>1e-12:nonrigid.append(j)
 for v in f:
  i,k,c=skin.descriptors[v];by[i,k].add(j)
proof=[]
for i in START:
 changed=[j for j in nonrigid if skin.face_axis[j]==i]
 assert changed
 local=set()
 for j in changed:
  for v in F[j]:
   ax,k,c=skin.descriptors[v]
   for z in range(max(0,k-2),k+3):local.update(by[ax,z])
 local=sorted(local)
 # All actual nonrigid faces included; attached collars included whenever
 # they have vertices in the exact neighboring ring bands.
 def pair(P,d):
  A=mesh_tri(P,[F[k]for k in changed],d);B=mesh_tri(P,[F[k]for k in local],d)
  p,n,b=finite_hits(A,B,bounded_gap,MARGIN)
  q=set()
  for k,l in p:
   x,y=changed[k],local[l]
   if x==y or set(F[x])&set(F[y]):continue
   q.add(tuple(sorted((x,y))))
  return q,n,b
 for d in (0,1):
  a,n0,b0=pair(old,d);b,n1,b1=pair(new,d)
  extra=b-a
  proof.append(dict(axis=i,diagonal=d,actual_nonrigid_band_faces=len(changed),actual_immediate_ring_neighbors=len(local),old_nonadjacent_contact_pairs=len(a),new_nonadjacent_contact_pairs=len(b),new_pairs=[list(x)for x in sorted(extra)],actual_pair_tests=n0+n1,borderline_scalar=b0+b1,pass_local_no_new_pair=not extra))
  print('WOOD',i,d,len(a),len(b),len(extra),flush=True)
# Exact original source donor seed and meristem, using isolated original
# RNG order. No new leaf generation; move the old main meristem as a
# rigid donor with actual advancing cap, preserving original axis tangent.
S=(E/'organs.py').read_text();assert S.count('from mathutils import Vector')==1
org=types.ModuleType('direct_actual_main_organs')
exec(compile(S.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),str(E/'organs.py'),'exec'),org.__dict__)
class Mats(dict):
 def __missing__(self,k):self[k]=len(self);return self[k]
M=Mats();rng=random.Random(cfg['seed']+503)
g=org.Geo();S0=.026;org.tube(g,[(0,0,0),(0,0,S0*.5),(0,0,S0)],[.0021,.0016,.001],M['twig_rho'],7)
for k in range(3):org.leaf(g,True,(0,0,S0*(k+1)/3),k*2.399963,.037+.012*k,.012,.006,.05+.10*k,rng,M,True)
q,t=along(axes[0].points,.0125);w=evaluated_scalar_rows(scale_rows([(1,.88),(35,1),(102,.77),(151,.00001),(720,.00001)]),115)
mer=org.Geo();org.ellipsoid(mer,(0,0,.012),(.0055,.0050,.013),M['leaf_new'],10,7)
for k in range(3):org.leaf(mer,True,(0,0,.006+k*.002),k*2.399963,.018+.003*k,.0045,.002,rng.uniform(.8,1.1),rng,M,True)
front=length_fraction(axes[0],115);qm,tm=along(axes[0].points,front)
wm=evaluated_scalar_rows(scale_rows([(1,.72),(65,1),(axes[0].end-6,1),(axes[0].end+4,.00001),(720,.00001)]),115)
def rot(t):
 t=np.asarray(t);t=t/np.linalg.norm(t)
 return matrix(np.array((1+t[2],-t[1],t[0],0.)))
# Cap translation is the common rigid shift at first dormant ring;
# the source station interpolation at front is not the actual cap.
k=min(k for k,u in enumerate(skin.plans[0]['us'])if u>=front)
ids=[v for v,(a0,k0,c0)in enumerate(skin.descriptors)if a0==0 and k0==k]
capshift=delta[ids[0]]
assert np.max(np.linalg.norm(delta[ids]-capshift,axis=1))<1e-12
seed0=w*np.asarray(g.v)@rot(t).T+q;seed1=seed0.copy()
mer0=wm*np.asarray(mer.v)@rot(tm).T+qm;mer1=mer0+capshift
# Actual local host candidate faces selected around donor AABBs.
# Count direct own tissue contacts and ray seats, not all leaf shell pairs.
def own_faces(P,pts):
 p=np.asarray(pts);lo=p.min(0)-.003;hi=p.max(0)+.003
 return [j for j,f in enumerate(F)if skin.face_axis[j]==0 and np.all(P[list(f)].max(0)>=lo)and np.all(P[list(f)].min(0)<=hi)]
def support(name,g,p0,p1,baseids,ray):
 out=[]
 for d in(0,1):
  rr=[]
  for P,points in ((old,p0),(new,p1)):
   ids=own_faces(P,points)
   B=mesh_tri(P,[F[j]for j in ids],d);A=mesh_tri(points,g.f,d);pairs,n,b=finite_hits(A,B,bounded_gap,MARGIN)
   seats=[ray_inside(points[j],B[1],ray)for j in baseids]
   rr.append(dict(actual_host_faces=len(ids),actual_contact_pairs=len(pairs),actual_pair_tests=n,base_vertices_inside=sum(x[0]for x in seats),base_vertices=len(baseids),first_exit_m=[float(x[1])if x[1] is not None else None for x in seats]))
  out.append(dict(diagonal=d,baseline=rr[0],candidate=rr[1],pass_direct=rr[1]['actual_contact_pairs']>0 and rr[1]['base_vertices_inside']>=rr[0]['base_vertices_inside'] and rr[1]['base_vertices_inside']>0))
 return dict(name=name,old_world_sha256=phash(p0),candidate_world_sha256=phash(p1),checks=out,pass_direct=all(x['pass_direct']for x in out))
# Seed basal finite 7-vertex collar; for central meristem old actual
# ellipsoid bottom+first row (11 points), original source geometry.
seed=support('old-source-initial-seed',g,seed0,seed1,list(range(7)),np.array((1.,.012,.003)))
main=support('old-source-advancing-main-meristem',mer,mer0,mer1,list(range(11)),np.asarray(tm)+np.array((.003173,.002183,.000973)))
print('ORGAN',seed['pass_direct'],main['pass_direct'],[(x['baseline']['base_vertices_inside'],x['candidate']['base_vertices_inside'],x['candidate']['actual_contact_pairs'])for x in main['checks']],flush=True)
receipt=dict(scope='actual f115 V2 local nonrigid changed wood band self-clearance and exact source original central seed/main meristem host support, no broad contacts/native',direct_proof_sha256=sha(direct),moved_leaf_proof_sha256=sha(leaf),audit_sha256=sha(Path(__file__)),source_sha256=sha(D/'floral_ap3_rhodo_juvenile_distal_internode_cogrowth_v2_dec28.py'),old_raw_sha256=phash(old),new_raw_sha256=phash(new),actual_local_wood_pairs=proof,seed=seed,main_meristem=main,actual_main_meristem_cap_shift=capshift.tolist(),original_seed_location=list(q),original_main_meristem_location=list(qm),candidate_main_meristem_location=(np.asarray(qm)+capshift).tolist(),pass_local=all(x['pass_local_no_new_pair']for x in proof)and seed['pass_direct']and main['pass_direct'],full_lifecycle_or_native_acceptance=False)
o=D/'floral-ap3-rhodo-distal-v2-local-wood-meristem-dec28-proof.json';assert not o.exists();o.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print('LOCAL',receipt['pass_local'],sha(o),flush=True)
