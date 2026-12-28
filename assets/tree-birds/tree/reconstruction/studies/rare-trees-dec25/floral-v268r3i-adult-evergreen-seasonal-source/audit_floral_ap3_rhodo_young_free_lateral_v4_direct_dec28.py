"""Actual prior V2/V3 source versus distinct two young lateral free-shaft V4.
Direct ring/collar, dormant extent, local self-pairs and existing mount
displacement. No broad whole-tree contact, native or full-life claims."""
import ast,hashlib,json,math,sys,struct
from pathlib import Path
from collections import defaultdict
import numpy as np
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=D/'prepared-floral-r3ap3-complete-integrated-artist-source-hashes.json';assert sha(m)=='c4e2edf969f467873c8c213e0363ceeef1ad92daafa48b54beb6520a6253396d';assert all(sha(E/n)==h for n,h in json.loads(m.read_text())['prepared_source_sha256'].items())
sys.path.insert(0,str(E))
from plant_graph import graph,length_fraction
from vascular_skin_final import Skin
from floral_ap3_rhodo_juvenile_distal_internode_cogrowth_v2_dec28 import source as prior_source
from floral_ap3_rhodo_young_free_lateral_internodes_v4_dec28 import source,TARGETS
from floral_ap3_exact_source_contact_bvh_dec28 import hits as finite_hits
P=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py';assert sha(P)=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7'
nodes=[x for x in ast.parse(P.read_text()).body if isinstance(x,ast.FunctionDef)and x.name in {'tris','mesh_tri','bounded_gap'}];assert len(nodes)==3
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(P)+' exact local predicate source','exec'))
MARGIN=3e-6
cfg,axes,sites=graph('rhododendron-arboreum');skin=Skin(cfg,axes,'rhododendron-arboreum');raw=skin.positions(115)
a,owner0,_=prior_source(skin,raw,115);b,owner1,meta=source(skin,raw,115);a=np.asarray(a);b=np.asarray(b);d=b-a
F=skin.faces;r=defaultdict(list);inc=defaultdict(set)
for j,(i,k,col)in enumerate(skin.descriptors):r[i,k].append(j)
for j,f in enumerate(F):
 for v in f:
  i,k,c=skin.descriptors[v];inc[i,k].add(j)
assert all(a[j].tolist()==b[j].tolist()for j,(i,k,c)in enumerate(skin.descriptors)if i not in TARGETS or k<=1)
proof=[]
for i in TARGETS:
 ks=sorted(k for ii,k in r if ii==i);cap=next(k for k,u in enumerate(skin.plans[i]['us'])if u>=length_fraction(axes[i],115))
 ids=[v for k in range(cap,len(ks))for v in r[i,k]];capmotion=d[r[i,cap][0]];rigid=float(np.max(np.linalg.norm(d[ids]-capmotion,axis=1)))
 def centers(P):return np.asarray([P[r[i,k]].mean(0)for k in ks])
 C0=centers(a);C1=centers(b)
 oldlen=float(np.linalg.norm(np.diff(C0,axis=0),axis=1).sum());newlen=float(np.linalg.norm(np.diff(C1,axis=0),axis=1).sum())
 oldv=np.diff(C0,axis=0);newv=np.diff(C1,axis=0);norm=np.sum(oldv*oldv,axis=1);valid=norm>1e-20
 forward=float((np.sum(oldv*newv,axis=1)[valid]/norm[valid]).min())
 local=[]
 for j,f in enumerate(F):
  if skin.face_axis[j]==i and np.ptp(d[list(f)],axis=0).max()>1e-12:local.append(j)
 neighbors=set()
 for j in local:
  for v in F[j]:
   aa,kk,c=skin.descriptors[v]
   for k in range(max(0,kk-2),kk+3):neighbors.update(inc[aa,k])
 neighbors=sorted(neighbors)
 rr=[]
 for diag in (0,1):
  def pairs(P):
   A=mesh_tri(P,[F[j]for j in local],diag);B=mesh_tri(P,[F[j]for j in neighbors],diag)
   q,n,_=finite_hits(A,B,bounded_gap,MARGIN);p=set()
   for x,y in q:
    u=local[x];v=neighbors[y]
    if u==v or set(F[u])&set(F[v]):continue
    p.add(tuple(sorted((u,v))))
   return p,n
  p0,n0=pairs(a);p1,n1=pairs(b)
  idx=[t for j in local for t in tris(F[j],diag)];A=a[idx];B=b[idx]
  u=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);v=np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0]);valid=np.linalg.norm(u,axis=1)>1e-12
  flips=int(np.sum(valid&(np.einsum('ij,ij->i',u,v)<=0)));collapse=int(np.sum(valid&(np.linalg.norm(v,axis=1)<=1e-12)))
  rr.append(dict(diagonal=diag,old_self_pairs=len(p0),new_self_pairs=len(p1),new_pair_ids=[list(x)for x in sorted(p1-p0)],actual_pair_tests=n0+n1,new_normal_reversals=flips,new_collapses=collapse,pass_local=not(p1-p0)and flips==collapse==0))
 proof.append(dict(axis=i,old_current_arc_length_m=oldlen,new_current_arc_length_m=newlen,actual_cap_displacement_m=float(np.linalg.norm(capmotion)),actual_dormant_common_error_m=rigid,minimum_forward_ratio=forward,original_proximal_two_rings_exact=True,actual_nonrigid_changed_faces=len(local),actual_local_neighbor_faces=len(neighbors),checks=rr,pass_axis=rigid<1e-12 and forward>0 and all(x['pass_local']for x in rr)))
 print('LATERAL',i,oldlen,newlen,rr,flush=True)
A=D/'ap3-dec28-rhodo-terminal-v3-cold-native-author-v1/artist-specimen-receipt.json';assert sha(A)=='a4eb060c2a91665753aaf283bd4914183b4838abd056092669587bd89fd126bb'
mounts=[]
for x in json.loads(A.read_text())['actual_visible_source_actors']:
 i=x['axis'];j=x['site'];st=sites[j]['station']
 if i not in TARGETS:continue
 d0=np.asarray(owner0(i,st));d1=np.asarray(owner1(i,st));move=d1-d0
 us=skin.plans[i]['us'];complete=[k for k in range(len(us))if len(r[i,k])==skin.plans[i]['n']]
 lo=max((k for k in complete if us[k]<=st),default=min(complete));hi=min((k for k in complete if us[k]>=st),default=max(complete));t=(st-us[lo])/(us[hi]-us[lo])if hi!=lo else 0.
 true=(1-t)*d[r[i,lo]].mean(0)+t*d[r[i,hi]].mean(0);err=float(np.linalg.norm(move-true))
 mounts.append(dict(site=j,axis=i,old_owner=x['location'],new_owner=(np.asarray(x['location'])+move).tolist(),original_native_scale=x['scale'],actual_mount_displacement_m=float(np.linalg.norm(move)),actual_complete_ring_error_m=err,pass_mount=err<1e-12))
def phash(P):return hashlib.sha256(b''.join(struct.pack('<fff',*x)for x in P)).hexdigest()
receipt=dict(scope='actual two existing young Rhodo free-lateral V4 local geometry; V2/V3 source outside target axes exact; no broad source contacts/native/full-life acceptance',previous_actual_V3_author_receipt_sha256=sha(A),source_sha256=sha(D/'floral_ap3_rhodo_young_free_lateral_internodes_v4_dec28.py'),audit_sha256=sha(Path(__file__)),previous_raw_sha256=phash(a),new_raw_sha256=phash(b),actual_axis_rows=proof,actual_existing_mounts=mounts,metadata=meta,pass_direct=all(x['pass_axis']for x in proof)and all(x['pass_mount']for x in mounts),native_acceptance=False)
o=D/'floral-ap3-rhodo-young-free-lateral-v4-direct-dec28-proof.json';assert not o.exists();o.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print('V4',receipt['pass_direct'],sha(o),len(mounts),flush=True)
