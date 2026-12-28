"""Single actual f115 composed grade/two living buds/three qualified existing
leaf source test. Select just these interacting actors; do not repeat previous
all-original actor scans. No native or full lifecycle claim."""
import hashlib,json,sys,copy
from pathlib import Path
D=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
P=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py'
assert sha(P)=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7'
from floral_ap3_rhodo_dec28_qualified_artist_candidate import compose_grade_and_tips,apply_existing_leaf,QUALIFIED_LEAVES
rootproof=D/'floral-ap3-rhodo-root-transition-dec28-source-proof.json'
tipproof=D/'floral-ap3-rhodo-native-order-v2-tip-leaf-source-proof.json'
assert sha(rootproof)=='0554a628815576f75e6f8a684110d640745f926a11c27e6cf05249ee6d9476b6'
assert sha(tipproof)=='862167e9f33de45b66d468b841edb0579f75079a28c3ed4841c8345d535036ca'
rp=json.loads(rootproof.read_text());tp=json.loads(tipproof.read_text())
assert rp['pass_local'] and set(tp['actual_qualified_site_ids'])==set(QUALIFIED_LEAVES) and all(x['pass_local_support_clearance']for q in tp['actual_v2_tip_rows']for x in q['checks'])
# Exact prior input/predicates; stop before all54 donor generation.
s=P.read_text();prefix=s[:s.index('visible=[];cache={}')]
assert prefix.count('matrix(host)@matrix(wind)')==1
prefix=prefix.replace('matrix(host)@matrix(wind)','matrix(wind)@matrix(host)')
exec(compile(prefix,str(P)+' exact source graph/pose/predicate input','exec'))
from plant_graph import depth_fraction
from floral_ap3_juvenile_root_transition_dec28 import topology
root,tips=compose_grade_and_tips(skin,raw,115,cfg['base_radius']*depth_fraction(axes[0],115),org,M)
q=next(r for r in rp['rows']if r['frame']==115)
def phash(v):return hashlib.sha256(b''.join(struct.pack('<fff',*x)for x in v)).hexdigest()
def fhash(v):return hashlib.sha256(json.dumps(v,separators=(',',':')).encode()).hexdigest()
assert phash(root.points)==q['new_raw_sha256'] and fhash(root.faces)==q['new_faces_sha256'] and topology(root)==q['topology']
objects=[]
for i,tip in tips.items():objects.append(dict(name='tip-'+str(i),points=tip['points'],faces=tip['faces']))
for i in QUALIFIED_LEAVES:
 site=sites[i];kind,rows,w,hidden=source_rows(site);assert kind=='upper' and not hidden
 variant=site['variant'];g=org.juvenile_upper_leaf_geo(True,cfg,variant,M)
 # Qualified IDs disjoint from prior selected flex sites, so their
 # original donor is exactly the AP3 base geometry from the input proof.
 assert i not in JUVENILE_ARRANGEMENT.get(slug,{})
 apply_existing_leaf(g,i,variant,115)
 off=dict(tracks[i])[115]if i in tracks else (0.,0.,0.);loc=np.asarray(site['point'])+np.asarray(off)
 world=w*np.asarray(g.v)@rotation(site,site['real_leaf_azimuth']).T+loc
 objects.append(dict(name='leaf-'+str(i),points=world,faces=g.f))
# All original wood body vertices unchanged except new root strip inserts.
changed=[f for old in root.removed_face_ids for f in root.replacements[old]]
objects.append(dict(name='grade-patch',points=root.points,faces=changed))
checks=[]
for diag in(0,1):
 meshes=[]
 for ob in objects:meshes.append((ob['name'],mesh_tri(ob['points'],ob['faces'],diag)))
 for j,(name,m) in enumerate(meshes):
  for other,k in meshes[:j]:
   c,n=hits(m,k);checks.append(dict(diagonal=diag,a=name,b=other,contact_pairs=len(c),actual_pair_tests=n))
print('actual composed checks',len(checks),[(x['a'],x['b'],x['contact_pairs'])for x in checks if x['contact_pairs']],flush=True)
receipt=dict(kind='actual AP3 Rhodo composed f115 source interaction only; all previous local proofs pinned',source_manifest_sha256=sha(a.manifest),root_source_proof_sha256=sha(rootproof),tip_and_existing_leaf_source_proof_sha256=sha(tipproof),candidate_source_sha256=sha(D/'floral_ap3_rhodo_dec28_qualified_artist_candidate.py'),audit_source_sha256=sha(Path(__file__)),old_original_raw_prefix_exact=root.points[:len(raw)]==raw,new_root_raw_sha256=phash(root.points),new_root_faces_sha256=fhash(root.faces),new_root_topology=topology(root),actual_compound_actor_geometry=[dict(name=o['name'],vertex_count=len(o['points']),face_count=len(o['faces']),raw_f32_hash=phash(o['points']),faces_sha256=fhash(o['faces']))for o in objects],pass_composed=all(not x['contact_pairs']for x in checks),checks=checks,native_or_continuous_acceptance=False,verified_transform_order='wind@host@roll',prior_native_failure_preserved=True)
a.output.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print('PASS'if receipt['pass_composed']else'HELD',sha(a.output),flush=True)
