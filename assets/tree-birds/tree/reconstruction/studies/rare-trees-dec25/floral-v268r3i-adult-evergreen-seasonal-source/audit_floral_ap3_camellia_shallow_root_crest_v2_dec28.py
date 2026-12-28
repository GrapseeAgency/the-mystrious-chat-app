"""Actual Camellia existing source grade root shoulder local qualification.
Preserve old parent hole, root distal, ground and organ source clocks.
No native, full lifecycle or whole tree acceptance."""
import ast,hashlib,json,sys,math,struct
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source'
P=D/'audit_floral_ap3_juvenile_root_transition_dec28.py';assert hashlib.sha256(P.read_bytes()).hexdigest()=='28ddba0803fc8eec27664d7d8c4f8fd72c440661aebd19c7ba08df785ce1a8b6'
m=D/'prepared-floral-r3ap3-complete-integrated-artist-source-hashes.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(m)=='c4e2edf969f467873c8c213e0363ceeef1ad92daafa48b54beb6520a6253396d';assert all(sha(E/n)==h for n,h in json.loads(m.read_text())['prepared_source_sha256'].items())
sys.path.insert(0,str(E));from plant_graph import graph,depth_fraction
from vascular_skin_final import Skin
from floral_ap3_juvenile_root_transition_dec28 import transition,topology
from floral_ap3_camellia_shallow_root_crest_v2_dec28 import shallow_crest
tree=ast.parse(P.read_text());names={'triangles','tri_contact','patch_contact','poshash','facehash','exposed_metrics'};nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in names];assert {n.name for n in nodes}==names
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(P)+' exact prior strict contact predicates','exec'))
prior=D/'floral-ap3-camellia-root-transition-dec28-source-proof.json';assert sha(prior)=='8699fdfbcfd6bef34b121f322581930baf3737b06278e55ec95544a0f5a0b041'
oldproof=json.loads(prior.read_text());base_native=D/'ap3-dec28-cam-cold-native-author-v1/artist-specimen-receipt.json';assert sha(base_native)=='360ae912d758409a6a3f11c1000b4b751ec2fdcc7173838fe2a413bc3188ed65'
cfg,axes,sites=graph('camellia-japonica');skin=Skin(cfg,axes,'camellia-japonica');raw=skin.positions(115);basal=cfg['base_radius']*depth_fraction(axes[0],115)
old=transition(skin,raw,115,basal);new,metrics=shallow_crest(skin,raw,115,basal)
assert poshash(old.points)==json.loads(base_native.read_text())['actual_raw_wood_sha256'] and facehash(old.faces)==json.loads(base_native.read_text())['actual_raw_faces_sha256']
assert old.faces==new.faces and topology(old)==topology(new)
modified={i for i,(a,b)in enumerate(zip(old.points,new.points))if a!=b}
orig_changed=[j for j in modified if j<len(raw)]
assert all(skin.descriptors[j][0]==4 and skin.descriptors[j][2]not in(4,5,6)for j in orig_changed)
assert all(skin.descriptors[j][0]in(4,6)and skin.descriptors[j][1]==0 for j in orig_changed)
assert all(old.points[j][:2]==new.points[j][:2]for j in modified)
rows=[]
for i in (4,):
 ids={j for j in orig_changed if skin.descriptors[j][0]==i}
 # Append band points include original endpoints a/b and t; same
 # transition topology, exact source ring ancestry preserved.
 ids|={len(raw)+j for j,(a,b,t)in enumerate(old.new_point_sources)if skin.descriptors[a][0]==i and len(raw)+j in modified}
 # All actual adjacent welded collar/strip faces touching changed root
 # vertex. Other root patch remains part of true candidate body.
 patchidx=[j for j,f in enumerate(new.faces)if any(v in ids for v in f)]
 field=[new.faces[j]for j in patchidx];outside=[(j,f)for j,f in enumerate(new.faces)if j not in set(patchidx)]
 checks=[]
 for d in (0,1):
  b=patch_contact(old.points,field,outside,d);a=patch_contact(new.points,field,outside,d)
  extra=set(a['outside_face_contact_ids'])-set(b['outside_face_contact_ids'])
  ids2=[v for f in field for v in triangles(f,d)];A=np.asarray(old.points)[ids2];B=np.asarray(new.points)[ids2]
  n0=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);n1=np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0]);valid=np.linalg.norm(n0,axis=1)>1e-13
  flips=int(np.sum(valid&(np.einsum('ij,ij->i',n0,n1)<=0)));collapse=int(np.sum(valid&(np.linalg.norm(n1,axis=1)<1e-13)))
  checks.append(dict(diagonal=d,old=b,new=a,new_outside_face_ids=sorted(extra),new_normal_reversals=flips,new_collapses=collapse,old_exposed=exposed_metrics(old.points,field,skin,d),new_exposed=exposed_metrics(new.points,field,skin,d),pass_local=not extra and a['self_contacts']<=b['self_contacts']and flips==0 and collapse==0))
  print('ROOT',i,d,checks[-1]['pass_local'],len(extra),flips,collapse,flush=True)
 v=[r for r in metrics if r['axis']==i]
 rows.append(dict(axis=i,actual_changed_vertices=len(ids),actual_changed_faces=len(patchidx),old_first_ring_crest_m=max(r['original_grade_height_m']for r in v),new_first_ring_crest_m=max(r['new_grade_height_m']for r in v),checks=checks))
receipt=dict(scope='actual Camellia f115 root4 fan-protected V2 shallow crest source correction of prior native-reopened grade source; not visual/full lifecycle acceptance',previous_native_author_receipt_sha256=sha(base_native),previous_root_source_proof_sha256=sha(prior),audit_sha256=sha(Path(__file__)),source_sha256=sha(D/'floral_ap3_camellia_shallow_root_crest_v2_dec28.py'),baseline_raw_sha256=poshash(old.points),new_raw_sha256=poshash(new.points),new_faces_sha256=facehash(new.faces),topology=topology(new),actual_changed_vertices=len(modified),original_parent_hole_and_distal_vertices_unchanged=True,unchanged_organ_source_tracks=True,root_rows=rows,pass_local=all(x['pass_local']for r in rows for x in r['checks']),native_acceptance=False,botanical_basis=['https://landscapeplants.oregonstate.edu/plants/camellia-japonica','https://ucanr.edu/blog/real-dirt/article/camellias-brighten-winter-garden'])
o=D/'floral-ap3-camellia-shallow-root-crest-v2-dec28-proof.json';assert not o.exists();o.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print('CAM ROOT',receipt['pass_local'],sha(o))
