"""Distinct new terminal V3 author/independent reopen. Source only, no launch."""
import hashlib,json,ast
from pathlib import Path
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(n,h):
 p=D/n;assert sha(p)==h;return p.read_text()
def save(n,s):
 p=D/n;assert not p.exists();compile(s,str(p),'exec');p.write_text(s);return p
def rep(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
oldq='floral-ap3-rhodo-distal-v2-native-composed-source-dec28-proof.json';oldh='07940ade3f06808a48bc9ac7a49c404670a63d68813a86d79f1ecca0f2a86658'
Q='floral-ap3-rhodo-terminal-v3-native-composed-source-dec28-proof.json';QH='c0fd8e74b178c890ec99df1daf2a4dd9ef903cbca0c9bbf71c4342f5ae4a0f77'
q=json.loads(read(Q,QH));assert len(q['actual_compound_actor_geometry'])==20 and q['previous_17_source_rows_exactly_regenerated']
olda='ap3_dec28_rhodo_distal_v2_artist_author.py';oldv='ap3_dec28_rhodo_distal_v2_artist_reopen.py'
for p in (D/olda,D/oldv):assert p.is_file()
# Exact prior source closure supplies the actual prior ordinary file pins.
cl=D/'floral-ap3-rhodo-distal-v2-cold-native-source-closure-dec28.json';assert sha(cl)=='57969a2f8947571292b4b9aac5d855c6774bf5cedb0c7e9cf1f64353524e6383'
pins={x['path']:x['sha256']for x in json.loads(cl.read_text())['members']}
def common(s):
 s=rep(s,'from floral_ap3_rhodo_distal_v2_native_f115_source_dec28 import composition,expected as distal_expected,verify_actual_obj,FIT,MOVED,phash,fhash','from floral_ap3_rhodo_terminal_v3_native_f115_source_dec28 import composition,expected as distal_expected,verify_actual_obj,FIT,MOVED,phash,fhash,TERMINAL_IDS,apply_terminal')
 s=rep(s,oldq,Q);s=rep(s,oldh,QH)
 s=rep(s,'len(expected)==17','len(expected)==20')
 s=rep(s,'sorted(MOVED|set(QUALIFIED_LEAVES))','sorted(MOVED|set(QUALIFIED_LEAVES)|TERMINAL_IDS)')
 return s
a=common(read(olda,pins[olda]))
a=rep(a,'specific=i if i in upper_map or i in fol_map or i in QUALIFIED_LEAVES else None','specific=i if i in upper_map or i in fol_map or i in QUALIFIED_LEAVES or i in TERMINAL_IDS else None')
a=rep(a,"  roll=s['real_leaf_azimuth']if k=='upper'else","  if i in TERMINAL_IDS:apply_terminal(g,i,s,w,FRAME)\n  roll=s['real_leaf_azimuth']if k=='upper'else")
a=rep(a,'len(extra_receipts)==17','len(extra_receipts)==20')
a=rep(a,'-AP3-dec28-distal-v2-f115-artist-specimen.blend','-AP3-dec28-terminal-v3-f115-artist-specimen.blend')
a=rep(a,'distinct real juvenile distal internode co-growth V2 in exact prior matched camera; native author only','distinct real juvenile terminal V3 preformed leaf unfolding plus V2 co-growth in exact prior matched camera; native author only')
A=save('ap3_dec28_rhodo_terminal_v3_artist_author.py',a)
v=common(read(oldv,pins[oldv]))
v=rep(v,'specific=i if i in upper or i in fol or i in QUALIFIED_LEAVES else None','specific=i if i in upper or i in fol or i in QUALIFIED_LEAVES or i in TERMINAL_IDS else None')
v=rep(v,'  donors[key]=g','  if i in TERMINAL_IDS:apply_terminal(g,i,s,w,FRAME)\n  donors[key]=g')
v=rep(v,'len(extra)==17','len(extra)==20')
V=save('ap3_dec28_rhodo_terminal_v3_artist_reopen.py',v)
oldc='ap3-dec28-rhodo-distal-v2-candidate-source-contract.json';oldch=pins[oldc]
c=json.loads(read(oldc,oldch));c['actual_composed_source_proof_sha256']=QH;c['kind']='distinct actual terminal V3 preformed blade corrected source, V2 co-growth/central support preserved, exact previous matched camera'
newfiles=[A,V,D/Q,D/'floral_ap3_rhodo_terminal_v3_native_f115_source_dec28.py',D/'audit_floral_ap3_rhodo_terminal_v3_native_compose_dec28.py',D/'floral_ap3_rhodo_terminal_preformed_blade_unfold_dec28.py',D/'audit_floral_ap3_rhodo_terminal_preformed_blade_unfold_dec28.py',D/'floral-ap3-rhodo-terminal-preformed-blade-unfold-dec28-proof.json',Path(__file__)]
for p in newfiles:c['compact_source_sha256'][p.name]=sha(p)
C=D/'ap3-dec28-rhodo-terminal-v3-candidate-source-contract.json';assert not C.exists();C.write_text(json.dumps(c,indent=2,sort_keys=True)+'\n')
oldg='guard_floral_dec28_rhodo_distal_v2_cold_native.py';s=read(oldg,pins[oldg])
for a,b in ((oldc,C.name),(oldch,sha(C)),(oldq,Q),(oldh,QH),(olda,A.name),(oldv,V.name)):
 s=rep(s,a,b)
s=rep(s,"len(q['actual_compound_actor_geometry'])==17","len(q['actual_compound_actor_geometry'])==20 and q['previous_17_source_rows_exactly_regenerated']")
s=rep(s,'if len(rows)!=17','if len(rows)!=20')
s=s.replace('ROOT_COORDINATED_FLORAL_DEC28_RHODO_DISTAL_V2_AUTHOR_ONLY','ROOT_COORDINATED_FLORAL_DEC28_RHODO_TERMINAL_V3_AUTHOR_ONLY').replace('ROOT_COORDINATED_FLORAL_DEC28_RHODO_DISTAL_V2_REOPEN_ONLY','ROOT_COORDINATED_FLORAL_DEC28_RHODO_TERMINAL_V3_REOPEN_ONLY')
s=s.replace('distinct Dec28 Rhodo distal V2 co-growth compact author; no lifecycle master','distinct Dec28 Rhodo terminal V3 preformed compact author; no lifecycle master').replace('distinct Dec28 Rhodo distal V2 co-growth independent reopen; no art acceptance','distinct Dec28 Rhodo terminal V3 preformed independent reopen; no art acceptance').replace('-AP3-dec28-distal-v2-f115-artist-specimen.blend','-AP3-dec28-terminal-v3-f115-artist-specimen.blend').replace('SEALED_DEC28_RHODO_DISTAL_V2_COLD','SEALED_DEC28_RHODO_TERMINAL_V3_COLD')
# Actual current V2 prior master/stock, not old unsuccessful draft;
# reuse source-only custody verifier from exact previous V2 optical guard.
s=rep(s,"old=D/'guard_floral_dec28_rhodo_native_order_undenoised_draft.py';pin(old,'1f3f212cc75d6ff3b31f73c347cb512e85c076ee901c47aefd4a60a003430391')","old=D/'guard_floral_dec28_rhodo_distal_v2_undenoised_draft.py';pin(old,'76b7c057220eeafb85a3d52f61fd06672fb7d0eb0f922d477ee7cd0d17328ea1')")
for a,b in (('ap3-dec28-rhodo-native-order-cold-native-author-v1','ap3-dec28-rhodo-distal-v2-cold-native-author-v1'),('ap3-dec28-rhodo-native-order-cold-native-author-v1-state','ap3-dec28-rhodo-distal-v2-cold-native-author-v1-state'),('ap3-dec28-rhodo-native-order-cold-native-reopen-v1','ap3-dec28-rhodo-distal-v2-cold-native-reopen-v1'),('ap3-dec28-rhodo-native-order-cold-native-reopen-v1-state','ap3-dec28-rhodo-distal-v2-cold-native-reopen-v1-state'),('rhododendron-arboreum-AP3-dec28-native-order-f115-artist-specimen.blend','rhododendron-arboreum-AP3-dec28-distal-v2-f115-artist-specimen.blend')):
 # Longer state path contains old base; replace exact quoted path only.
 s=rep(s,repr(a),repr(b))
G=save('guard_floral_dec28_rhodo_terminal_v3_cold_native.py',s)
cl=D/'floral-ap3-rhodo-terminal-v3-cold-native-source-closure-dec28.json';assert not cl.exists()
members=[A,V,C,G,D/Q,D/'floral_ap3_rhodo_terminal_v3_native_f115_source_dec28.py',D/'audit_floral_ap3_rhodo_terminal_v3_native_compose_dec28.py',Path(__file__)]
cl.write_text(json.dumps(dict(scope='distinct actual V3 preformed existing terminal foliage source and exact previous V2 matched camera, prior 17+3 actor checks; no native or full optical/lifecycle acceptance',members=[dict(path=p.name,sha256=sha(p),size_bytes=p.stat().st_size)for p in members]),indent=2,sort_keys=True)+'\n')
for p in members+[cl]:print(p.name,sha(p),p.stat().st_size)
