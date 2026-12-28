"""Create separate reviewed-source candidate author and independent reopen.
No native launch; preserve original matched camera, native 1um world gate,
runtime and source receipts. Distinct source not an old draft retry."""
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
Q='floral-ap3-rhodo-distal-v2-native-composed-source-dec28-proof.json';QH='07940ade3f06808a48bc9ac7a49c404670a63d68813a86d79f1ecca0f2a86658'
q=json.loads(read(Q,QH));root=q['new_root_raw_sha256'];oldroot='716faa250747e7f420c8841ed0704d04b197270064f287de9321e559146bbb3a'
importline='from floral_ap3_rhodo_native_order_double_readback_dec28 import exact_expected,verify_actual_obj,PROOF,PROOF_SHA'
newimport='''from floral_ap3_rhodo_distal_v2_native_f115_source_dec28 import composition,expected as distal_expected,verify_actual_obj,FIT,MOVED,phash,fhash
from floral_ap3_rhodo_juvenile_distal_internode_cogrowth_v2_dec28 import source as cogrowth_source
PROOF=Path(__file__).resolve().parent/%r;PROOF_SHA=%r
def check_expected(expected):
 assert sha(PROOF)==PROOF_SHA
 d=json.loads(PROOF.read_text());by={x['name']:x for x in d['actual_compound_actor_geometry']}
 assert set(expected)==set(by) and len(expected)==17
 for n,x in expected.items():
  y=by[n];assert phash(x['points'])==y['raw_f32_hash'] and fhash(x['faces'])==y['faces_sha256'] and len(x['points'])==y['vertex_count'] and len(x['faces'])==y['face_count'],n
'''%(Q,QH)
a=read('ap3_dec28_rhodo_native_order_artist_author.py','b9edf0cf11281761ad03976c8ca785ffb20bed13f313d3c99a85dd5c118ef3c8')
a=rep(a,importline,newimport);a=rep(a,'candidate=transition(skin,basepoints,FRAME,basal);points=candidate.points;faces=candidate.faces','changed,station_shift,meta=cogrowth_source(skin,basepoints,FRAME)\ncandidate=transition(skin,changed,FRAME,basal);points=candidate.points;faces=candidate.faces')
a=rep(a,oldroot,root)
a=rep(a,"loc=V(s['point'])+V(off)","loc=V(s['point'])+V(off)+V(station_shift(s['axis'],s['station']))")
# Main actual cap shift derived from pinned independently reproduced source;
# source original seed/main RNG and local shapes unchanged.
a=rep(a,"meristem=obj('Exact source advancing apical vegetative bud',mer.mesh(bpy,'Exact source meristem',materials),leafc,q)","meristem=obj('Exact source advancing apical vegetative bud',mer.mesh(bpy,'Exact source meristem',materials),leafc,V(q)+V(json.loads((Path(__file__).resolve().parent/'floral-ap3-rhodo-distal-v2-local-wood-meristem-dec28-proof.json').read_text())['actual_main_meristem_cap_shift']))")
a=rep(a,"root_candidate,tip_data=compose_grade_and_tips(skin,basepoints,FRAME,basal,native_organs,M)","root_candidate,tip_data,_,cap_shift=composition(skin,basepoints,FRAME,basal,native_organs,M)")
a=rep(a,"expected=exact_expected(args.engine,skin,basepoints,tracks,sites,M,basal)","expected_root,expected=distal_expected(args.engine,skin,basepoints,tracks,sites,M,basal);assert expected_root.points==candidate.points and expected_root.faces==candidate.faces\ncheck_expected(expected)")
start=a.index('# Reconstruct the original AP3 source camera');end=a.index("d=bpy.data.cameras.new",start)
a=a[:start]+'''# Exact independently verified previous real camera, not a refit.
extra_receipts=[]
for i,o in native_tips.items():extra_receipts.append(verify_actual_obj(o,'tip-'+str(i),expected))
for i in sorted(MOVED|set(QUALIFIED_LEAVES)):
 k=next(r['kind']for r in active if r['site']==i)
 extra_receipts.append(verify_actual_obj(scene.objects['Exact visible source %s %04d'%(k,i)],'leaf-'+str(i),expected))
extra_receipts.append(verify_actual_obj(seed,'seed',expected))
extra_receipts.append(verify_actual_obj(meristem,'main-meristem',expected))
assert len(extra_receipts)==17
fit=FIT;'''+a[end:]
a=rep(a,'-AP3-dec28-native-order-f115-artist-specimen.blend','-AP3-dec28-distal-v2-f115-artist-specimen.blend')
a=rep(a,'actual rooted f115 AP3 Dec28 distinct composition of qualified grade, V2 living tips and original low-sky leaf flex; freshly reconstructed original AP3 camera; native author only','distinct real juvenile distal internode co-growth V2 in exact prior matched camera; native author only')
a=a.replace('original_AP3_camera_reconstructed_from_unmodified_source_actors','exact_previous_matched_camera_preserved')
A=save('ap3_dec28_rhodo_distal_v2_artist_author.py',a)
v=read('ap3_dec28_rhodo_native_order_artist_reopen.py','b8d2dc22d7ef37f31cba7667be44dff7345c82829eb7b21227127d4213e12a96')
v=rep(v,importline,newimport)
v=rep(v,'candidate=transition(skin,base,FRAME,basal);raw=candidate.points','changed,station_shift,meta=cogrowth_source(skin,base,FRAME)\ncandidate=transition(skin,changed,FRAME,basal);raw=candidate.points')
v=rep(v,oldroot,root)
v=rep(v,"loc=Vector(s['point'])+Vector(offset)","loc=Vector(s['point'])+Vector(offset)+Vector(station_shift(s['axis'],s['station']))")
v=rep(v,"root2,tip_data=compose_grade_and_tips(skin,base,FRAME,basal,native_organs,M);assert root2.points==raw and root2.faces==candidate.faces","root2,tip_data,_,cap_shift=composition(skin,base,FRAME,basal,native_organs,M);assert root2.points==raw and root2.faces==candidate.faces")
v=rep(v,"double_expected=exact_expected(a.engine,skin,base,tracks,sites,M,basal)","expected_root,double_expected=distal_expected(a.engine,skin,base,tracks,sites,M,basal);assert expected_root.points==raw and expected_root.faces==candidate.faces\ncheck_expected(double_expected)")
v=rep(v,"for i in QUALIFIED_LEAVES:extra.append(verify_actual_obj(scene.objects['Exact visible source upper %04d'%i],'leaf-'+str(i),double_expected))\nassert extra==ar['actual_qualified_new_actor_native_source_readback'] and len(extra)==5","""for i in sorted(MOVED|set(QUALIFIED_LEAVES)):
 k=next(r['kind']for r in rr if r['site']==i)
 extra.append(verify_actual_obj(scene.objects['Exact visible source %s %04d'%(k,i)],'leaf-'+str(i),double_expected))
extra.append(verify_actual_obj(scene.objects['Exact source initial juvenile true leaves'],'seed',double_expected))
extra.append(verify_actual_obj(scene.objects['Exact source advancing apical vegetative bud'],'main-meristem',double_expected))
assert extra==ar['actual_qualified_new_actor_native_source_readback'] and len(extra)==17""")
start=v.index('# Original source AP3 camera independently');end=v.index('assert cam.data.lens',start)
v=v[:start]+'''# Exact previous matched camera independently read back, no new fit.
cam=scene.camera;fit=json.loads(cam['actual_f115_comparable_portrait_fit']);assert fit==FIT==ar['actual_f115_artist_portrait_fit']
'''+v[end:]
v=v.replace('original_AP3_camera_reconstructed_from_unmodified_source_actors','exact_previous_matched_camera_preserved')
V=save('ap3_dec28_rhodo_distal_v2_artist_reopen.py',v)
oldc='ap3-dec28-rhodo-native-order-candidate-source-contract.json'
c=json.loads(read(oldc,'d76e6c6bbad638ba4ff4b5380acf2a2e4a20869aa3f76d554a11121c0110d447'))
c['actual_composed_source_proof_sha256']=QH;c['kind']='distinct actual f115 juvenile distal V2 co-growth compact native source; exact local source and fixed prior matched camera'
newfiles=[A,V,D/Q,D/'floral_ap3_rhodo_distal_v2_native_f115_source_dec28.py',D/'audit_floral_ap3_rhodo_distal_v2_native_compose_dec28.py',D/'floral_ap3_rhodo_juvenile_distal_internode_cogrowth_v2_dec28.py',D/'audit_floral_ap3_rhodo_distal_v2_local_wood_meristem_dec28.py',D/'audit_floral_ap3_rhodo_distal_v2_closed_seed_seat_dec28.py',D/'floral-ap3-rhodo-distal-v2-local-wood-meristem-dec28-proof.json',D/'floral-ap3-rhodo-distal-v2-closed-seed-seat-dec28-proof.json',D/'floral-ap3-rhodo-distal-v2-direct-mount-continuity-dec28-proof.json',D/'floral-ap3-rhodo-distal-v2-moved-leaf-finite-contact-dec28-proof.json',D/Path(__file__).name]
for p in newfiles:c['compact_source_sha256'][p.name]=sha(p)
C=D/'ap3-dec28-rhodo-distal-v2-candidate-source-contract.json';assert not C.exists();C.write_text(json.dumps(c,indent=2,sort_keys=True)+'\n')
# New guard retains actual original Cam-runtime prerequisites and adds
# the actual successful previous Rhodo author/reopen exact native source.
oldg='guard_floral_dec28_rhodo_native_order_cold_native.py'
s=read(oldg,'aeb974bec40b8716126735e369f3e76de3319c501590f7706ae0de661f7b68af')
for x,y in ((oldc,C.name),('d76e6c6bbad638ba4ff4b5380acf2a2e4a20869aa3f76d554a11121c0110d447',sha(C)),('floral-ap3-rhodo-native-order-composed-source-proof.json',Q),('f5b854bc5fde177bd1b5a822609fb634d0aeea80d59df45ee371b6a98b4c9368',QH),('ap3_dec28_rhodo_native_order_artist_author.py',A.name),('ap3_dec28_rhodo_native_order_artist_reopen.py',V.name),(oldroot,root)):
 s=rep(s,x,y)
s=rep(s,"need(q['pass_composed']and not q['native_or_continuous_acceptance']","need(not q['native_or_continuous_acceptance']")
s=rep(s,"need(q['verified_transform_order']=='wind@host@roll' and q['prior_native_failure_preserved'] and len(q['checks'])==30 and all(not x['contact_pairs']for x in q['checks']),'actual changed actor coexistence source')","need(len(q['actual_compound_actor_geometry'])==17 and q['exact_previous_matched_camera']['lens_mm']==43,'actual distinct source world arrays and matched camera')")
s=rep(s,"if len(rows)!=5 or {x['name']for x in rows}!={'tip-3448','tip-3449','leaf-4650','leaf-4671','leaf-4683'}:return False","if len(rows)!=17 or {x['name']for x in rows}!=set(by):return False")
s=rep(s,"and valid_actor_rows(r,q)","and r['actual_f115_artist_portrait_fit']==q['exact_previous_matched_camera'] and valid_actor_rows(r,q)")
s=s.replace('ROOT_COORDINATED_FLORAL_DEC28_RHODO_NATIVE_ORDER_AUTHOR_ONLY','ROOT_COORDINATED_FLORAL_DEC28_RHODO_DISTAL_V2_AUTHOR_ONLY').replace('ROOT_COORDINATED_FLORAL_DEC28_RHODO_NATIVE_ORDER_REOPEN_ONLY','ROOT_COORDINATED_FLORAL_DEC28_RHODO_DISTAL_V2_REOPEN_ONLY')
s=s.replace('distinct Dec28 Rhodo corrected native-order compact author; no lifecycle master','distinct Dec28 Rhodo distal V2 co-growth compact author; no lifecycle master').replace('distinct Dec28 Rhodo corrected native-order independent reopen; no art acceptance','distinct Dec28 Rhodo distal V2 co-growth independent reopen; no art acceptance').replace('-AP3-dec28-native-order-f115-artist-specimen.blend','-AP3-dec28-distal-v2-f115-artist-specimen.blend').replace('SEALED_DEC28_RHODO_NATIVE_ORDER_COLD','SEALED_DEC28_RHODO_DISTAL_V2_COLD')
# Bind old actual source and independent native stock through prior exact
# root-reviewed optic custody verifier. No render is invoked.
extra='''def prior_rhodo():
 import types
 old=D/'guard_floral_dec28_rhodo_native_order_undenoised_draft.py';pin(old,'1f3f212cc75d6ff3b31f73c347cb512e85c076ee901c47aefd4a60a003430391')
 o=load(old,'prior_actual_rhodo_distinct_native_custody');g=o.load_guard();outer=o.load_outer()
 A=D/'ap3-dec28-rhodo-native-order-cold-native-author-v1';S=D/'ap3-dec28-rhodo-native-order-cold-native-author-v1-state';T=D/'ap3-dec28-rhodo-native-order-cold-native-reopen-v1';U=D/'ap3-dec28-rhodo-native-order-cold-native-reopen-v1-state'
 args=types.SimpleNamespace(input=A/'rhododendron-arboreum-AP3-dec28-native-order-f115-artist-specimen.blend',author_receipt=A/'artist-specimen-receipt.json',author_guard=S/'artist-author-guard.json',stock_receipt=T/'artist-specimen-reopen-receipt.json',stock_guard=U/'artist-reopen-guard.json')
 r=o.custody(args,g,outer)
 need(r['actual_f115_artist_portrait_fit']==json.loads(Q.read_text())['exact_previous_matched_camera'],'actual fixed prior Rhodo camera')
 return r['sha256']
'''
s=rep(s,'def main():',extra+'def main():')
s=rep(s,"cp=cam_proof(a,g)","cp=cam_proof(a,g);prior=prior_rhodo()")
s=rep(s,"check();need(cam_proof(a,g)==cp,'Cam independent runtime proof unchanged');state.mkdir(mode=0o700)","check();need(cam_proof(a,g)==cp and prior_rhodo()==prior,'Cam/Rhodo independent runtime proof unchanged');state.mkdir(mode=0o700)")
s=rep(s,"finally:check();need(cam_proof(a,g)==cp,'Cam actual runtime proof unchanged')","finally:check();need(cam_proof(a,g)==cp and prior_rhodo()==prior,'Cam/Rhodo actual runtime proof unchanged')")
s=s.replace('original_AP3_camera_reconstructed_from_unmodified_source_actors','exact_previous_matched_camera_preserved')
G=save('guard_floral_dec28_rhodo_distal_v2_cold_native.py',s)
closure=D/'floral-ap3-rhodo-distal-v2-cold-native-source-closure-dec28.json';assert not closure.exists()
members=[A,V,C,G,D/Q,D/'floral_ap3_rhodo_distal_v2_native_f115_source_dec28.py',D/'audit_floral_ap3_rhodo_distal_v2_native_compose_dec28.py',Path(__file__)]
closure.write_text(json.dumps(dict(scope='distinct actual f115 juvenile V2 local qualified source and exact previous matched camera author/reopen; no native invocation or whole-life/optics acceptance',members=[dict(path=p.name,sha256=sha(p),size_bytes=p.stat().st_size)for p in members]),indent=2,sort_keys=True)+'\n')
for p in members+[closure]:print(p.name,sha(p),p.stat().st_size)
