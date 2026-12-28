"""Materialize corrected independent native-semantic source readback candidate.
Preserve actual geometry/owner transforms; previous real failure remains closed.
No Blender invocation. Keep 1um native and 3um source gate exact."""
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
oldq='floral-ap3-rhodo-dec28-composed-artist-source-proof.json'
newq='floral-ap3-rhodo-native-order-composed-source-proof.json'
oldh='8c6f4e711be9cf4d70b820113dc568bbada5ef635ee4e3f5f88617f1652b6480'
newh='f5b854bc5fde177bd1b5a822609fb634d0aeea80d59df45ee371b6a98b4c9368'
q=json.loads(read(newq,newh));assert q['pass_composed'] and q['verified_transform_order']=='wind@host@roll' and len(q['checks'])==30
oldbridge='floral_ap3_rhodo_native_double_readback_dec28'
bridge='floral_ap3_rhodo_native_order_double_readback_dec28'
s=read(oldbridge+'.py','1991af8ef1e4146f6ba32ca2aef1abc9741142cb4da7afa976abc199c57a2f3b')
s=rep(s,oldq,newq);s=rep(s,oldh,newh)
s=rep(s,"exec(compile(ast.Module(body=nodes,type_ignores=[]),str(pred)+' exact independent source transform functions','exec'),ns)","""# Correct actual Blender world semantics: delta rotation pre-multiplies base.
 # The old source predicted the failed native-vs-source error within 26.4nm.
 # Requalified both triangles and all visible donor contacts at this order.
 rot=next(n for n in nodes if n.name=='rotation')
 code=ast.unparse(rot);assert code.count('matrix(host) @ matrix(wind)')==1
 nodes=[ast.parse(code.replace('matrix(host) @ matrix(wind)','matrix(wind) @ matrix(host)')).body[0]if n.name=='rotation'else n for n in nodes]
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(pred)+' exact corrected independent source transform functions','exec'),ns)""")
B=save(bridge+'.py',s)
members=[B]
oldauthor='ap3_dec28_rhodo_composed_artist_author.py';oldreopen='ap3_dec28_rhodo_composed_artist_reopen.py'
for name,h,new in ((oldauthor,'f30b1251a62237f103f7688ccfcb61068474f3e54a66e2ac839fab36d2413ac2','ap3_dec28_rhodo_native_order_artist_author.py'),(oldreopen,'065f65feac98ced51f5444f6e3c75b0eccf04ab505a104aa5e345af38e606a6f','ap3_dec28_rhodo_native_order_artist_reopen.py')):
 s=read(name,h);s=rep(s,oldbridge,bridge)
 if name==oldauthor:s=rep(s,'-AP3-dec28-composed-f115-artist-specimen.blend','-AP3-dec28-native-order-f115-artist-specimen.blend')
 members.append(save(new,s))
oldc='ap3-dec28-rhodo-composed-candidate-source-contract.json'
newc='ap3-dec28-rhodo-native-order-candidate-source-contract.json'
oldch='413024389a7b8db59608b404521ee3b7d707a748e194b46672b150a19d1e1461'
c=json.loads(read(oldc,oldch));c['actual_composed_source_proof_sha256']=newh
c['kind']='distinct corrected native-semantic independent source readback; actual source requalified, prior failure preserved'
for n in (oldbridge+'.py',oldauthor,oldreopen,oldq):del c['compact_source_sha256'][n]
extra=['audit_floral_ap3_rhodo_native_delta_order_dec28.py','floral-ap3-rhodo-native-delta-order-dec28-proof.json','audit_floral_ap3_rhodo_native_order_actual_tip_leaf_dec28.py','floral-ap3-rhodo-native-order-v2-tip-leaf-source-proof.json','audit_floral_ap3_rhodo_native_order_composed_source_dec28.py',newq,Path(__file__).name]
for p in members+[D/n for n in extra]:c['compact_source_sha256'][p.name]=sha(p)
c['previous_failed_native_log_sha256']='3ca2585640752f69e4bc734f1fb99faf39cec3444f89193b0af4f72329b470cd'
C=D/newc;assert not C.exists();C.write_text(json.dumps(c,indent=2,sort_keys=True)+'\n');members.append(C)
oldg='guard_floral_dec28_rhodo_composed_cold_native.py';newg='guard_floral_dec28_rhodo_native_order_cold_native.py'
t=read(oldg,'a77d738c432cad3f329ed80127d7754d97313b5ea3d437939104dda8c0350ea7');s=t
for a,b in ((oldq,newq),(oldh,newh),(oldc,newc),(oldch,sha(C)),(oldauthor,members[1].name),(oldreopen,members[2].name),('ROOT_COORDINATED_FLORAL_DEC28_RHODO_COMPOSED_AUTHOR_ONLY','ROOT_COORDINATED_FLORAL_DEC28_RHODO_NATIVE_ORDER_AUTHOR_ONLY'),('ROOT_COORDINATED_FLORAL_DEC28_RHODO_COMPOSED_REOPEN_ONLY','ROOT_COORDINATED_FLORAL_DEC28_RHODO_NATIVE_ORDER_REOPEN_ONLY')):
 s=rep(s,a,b)
s=s.replace('new Dec28 Rhodo compact installed-runtime author; no lifecycle master','distinct Dec28 Rhodo corrected native-order compact author; no lifecycle master')
s=rep(s,'new Dec28 Rhodo compact independent read-only installed-runtime reopen; no art acceptance','distinct Dec28 Rhodo corrected native-order independent reopen; no art acceptance')
s=rep(s,'-AP3-dec28-composed-f115-artist-specimen.blend','-AP3-dec28-native-order-f115-artist-specimen.blend')
s=rep(s,'SEALED_DEC28_RHODO_COMPOSED_COLD','SEALED_DEC28_RHODO_NATIVE_ORDER_COLD')
s=rep(s,"need(len(q['checks'])==30","need(q['verified_transform_order']=='wind@host@roll' and q['prior_native_failure_preserved'] and len(q['checks'])==30")
for n in ('resource_ok','cam_proof','valid_actor_rows','same_scope'):
 def f(x):return ast.dump(next(z for z in ast.parse(x).body if isinstance(z,ast.FunctionDef)and z.name==n))
 assert f(s)==f(t),n
G=save(newg,s);members.append(G)
closure=D/'floral-dec28-rhodo-native-order-candidate-source-closure.json';assert not closure.exists()
closure.write_text(json.dumps(dict(scope='corrected independent native source qualification, no native execution; previously failed path unchanged',members=[dict(path=p.name,sha256=sha(p),size_bytes=p.stat().st_size)for p in members+[D/n for n in extra]]),indent=2,sort_keys=True)+'\n')
print(closure.name,sha(closure),closure.stat().st_size)
for p in members:print(p.name,sha(p),p.stat().st_size)
