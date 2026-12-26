"""Stage only existing exact native old Jac V33 scale/visibility FCurve
source rows, using actual authorized local master, matching older exact
already independently replayed plan source fingerprints. Avoid repeated
whole Blender source decoding in each future small pure changed-window
check. Additive readable source chunks, no native or original mutations.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
assert len(sys.argv)==3
B=Path(sys.argv[1]);out=Path(sys.argv[2]);root=B/'structural-realism';folder=root/'actual-seasonal-organ-continuity-study'
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def hs(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
plan=folder/'actual-jac-late-leaf-cohort-plan-attempt1/jac.json';oldproof=folder/'actual-jac-late-leaf-complete-source-attempt1/receipt.json'
assert sha(oldproof)=='e6a9ee0f1828c525e8e7012d765531164c8b9d941fb5c61a88b821ee2b1d25e8'
a=json.loads(plan.read_text());r=json.loads(oldproof.read_text());assert r['exact_actual_source_cohort_plan_sha256']==sha(plan)and r['actual_existing_source_leaf_actors']==a['actual_leaf_actors']==6128
src=folder/'audit_actual_seasonal_organ_continuity_v2.py';assert sha(src)=='14e9b9dd091cd207c50400ba3993054d4364b24373b4310988262f9928a2a622'
t=src.read_text();mark='\nowner={}';assert t.count(mark)==1
N={'__name__':'exact_actual_native_source_only'};sys.argv=[str(src),str(B),'jac'];exec(compile(t.split(mark)[0],src.name,'exec'),N)
assert a['source_master_sha256']==N['N']['M']and a['source_author_sha256']==N['N']['A']
raw=N['raw'];by=N['by'];val=N['val'];iv=N['iv'];seq=N['seq'];O=N['O'];AD=N['AD'];AC=N['AC'];FC=N['FC'];objs=N['objs'];W=N['W'];au=N['au']
assert out.parent.is_dir()and not out.exists()and not out.is_symlink();out.mkdir(mode=0o700)
def keys(o):
 ac=by[val(by[val(o,O,'*adt')],AD,'*action')];ke={};all=[]
 for f in seq(val(ac,AC,'curves'),FC):
  b=by[val(f,FC,'*rna_path')];p=raw[b['off']:b['off']+b['length']].split(b'\0',1)[0].decode();j=iv(f,FC,'array_index');n=iv(f,FC,'totvert');q=by[val(f,FC,'*bezt')];assert q['length']==72*n
  v=np.ndarray((n,2),dtype='<f4',buffer=raw,offset=q['off']+12,strides=(72,4)).copy();ipo=np.ndarray((n,),dtype='u1',buffer=raw,offset=q['off']+48,strides=(72,)).copy()
  assert np.all(np.diff(v[:,0])>0.)
  all.append([p,j,n,hd(v),hd(ipo)])
  if p in ('scale','hide_render','hide_viewport'):
   assert np.all(ipo==(1 if p=='scale'else 0));ke[p,j]=v
 return ke,hs(sorted(all))
def write(path,data):
 with path.open('x',encoding='utf-8')as f:json.dump(data,f,ensure_ascii=False,separators=(',',':'))
owners=[]
for w in W:
 k,d=keys(objs[w['native_object']]);sc=[k['scale',j].tolist() if ('scale',j)in k else [[1.,1.]]for j in range(3)]
 assert sc[0]==sc[1]==sc[2]and np.array_equal(k['hide_render',0],k['hide_viewport',0])
 owners.append(dict(axis=w['id'],actor=w['native_object'],actual_native_source_channel_sha256=d,actual_scale_xyz_keys=sc,actual_hidden_gate_constant_keys=k['hide_render',0].tolist()))
owner=out/'actual-old-owner-source-curves.json';write(owner,dict(source_master_sha256=a['source_master_sha256'],source_author_sha256=a['source_author_sha256'],actual_owner_native_curve_rows=owners));owners_sha=sha(owner)
print('Actual native source owner rows sealed',owners_sha,flush=True)
cp=[]
for lo in range(0,6128,512):
 hi=min(6127,lo+511);rows=[]
 for j in range(lo,hi+1):
  r=a['actual_each_existing_leaf_site_plan'][j];w=au['leaf_anchor_witnesses'][j];assert (r['actor'],r['axis'],r['station'])==(w['name'],w['axis'],w['station'])
  o=objs[w['name']];assert val(o,O,'*parent')==objs[W[w['axis']]['native_object']]['addr']
  k,d=keys(o);s=[k['scale',j]for j in range(3)];g=k['hide_render',0];assert np.array_equal(g,k['hide_viewport',0])and d==r['exact_old_native_actor_action_sha256']and [hd(x)for x in s]==r['exact_old_scale_xyz_keys_sha256']and hd(g)==r['exact_old_visibility_constant_key_sha256']
  rows.append(dict(actor_ordinal=j,actor=w['name'],axis=w['axis'],station=w['station'],actual_native_original_actor_action_sha256=d,actual_old_scale_xyz_keys=[x.tolist()for x in s],actual_old_hidden_gate_constant_keys=g.tolist()))
 x=out/('old-source-leaves-%04d-%04d.json'%(lo,hi));write(x,dict(scope='Actual extracted exact original native leaf scale/gate keys. Not altered geometry or a new source motion.',source_master_sha256=a['source_master_sha256'],source_author_sha256=a['source_author_sha256'],exact_previous_actual_source_plan_sha256=sha(plan),exact_actual_old_owner_source_curve_sha256=owners_sha,actual_existing_leaf_actor_ordinals=[lo,hi],actual_existing_leaf_source_rows=rows))
 cp.append(dict(range=[lo,hi],path=x.name,sha256=sha(x),bytes=x.stat().st_size));print('Actual old source native leaf keys sealed',lo,hi,cp[-1]['sha256'],flush=True)
assert len(cp)==12
write(out/'actual-native-old-leaf-source-input-extraction-receipt.json',dict(scope='Actual original native source exact all existing actor scale/gate input rows staged readable for future independent changed-only source trajectory proofs. All 6128 old native actor fingerprints and old XYZ FCurve/gate bytes matched previous actual native source plan. No existing source change.',source_master_sha256=a['source_master_sha256'],source_author_sha256=a['source_author_sha256'],exact_actual_previous_source_plan_sha256=sha(plan),exact_previous_complete_source_proof_sha256=sha(oldproof),actual_owner_source_curve_sha256=owners_sha,actual_all_actor_inputs_match_old_native_fingerprints=True,actual_all_6128_leaf_actor_input_rows_sealed=True,actual_exact_chunk_members=cp))
print('Actual exact old all native leaf source inputs complete',sha(out/'actual-native-old-leaf-source-input-extraction-receipt.json'),flush=True)
