"""Exact source-only real Jac V33 late leaf motion probe and correction.
Read actual existing native owner/leaf FCurve geometry and gates; verify
independent earlier V33 source decline and crop receipts via preflight.
Retain old native source and first decline; new bounded leaf scale/gates
only in f702–774 and f798–840, no native execution or visual claim.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
assert len(sys.argv)==2
base=Path(sys.argv[1]);root=base/'structural-realism';folder=root/'actual-seasonal-organ-continuity-study'
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def hs(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
src=folder/'audit_actual_seasonal_organ_continuity_v2.py';assert sha(src)=='14e9b9dd091cd207c50400ba3993054d4364b24373b4310988262f9928a2a622'
census=folder/'actual-seasonal-census-v2-attempt1/jac.json';assert sha(census)=='30a36330eeb50364ae39e883975a10b098a766c250b7d623fbeff3651cb8d890'
ce=json.loads(census.read_text())
kpath=folder/'jac_late_season_leaf_motion_kernel_v2.py';assert sha(kpath)=='2eb38f88b36bcf3d8c6272869f729be7c887e605a5f5c1e311436ff5a2704088'
K={};exec(compile(kpath.read_bytes(),kpath.name,'exec'),K)
t=src.read_text();mark='\nowner={}';assert t.count(mark)==1
N={'__name__':'exact_original_native_leaf_source_input'};sys.argv=[str(src),str(base),'jac'];exec(compile(t.split(mark)[0],src.name,'exec'),N)
assert ce['source_master_sha256']==N['N']['M'] and ce['source_author_sha256']==N['N']['A']
F=np.arange(1.,840.01,.5);I=(F%1==0);W=N['W'];au=N['au'];objs=N['objs'];val=N['val'];O=N['O'];action=N['action'];vis=N['vis']
rows=[];owner={}
for w in W:
 c,k,h=action(objs[w['native_object']],('scale','hide_render','hide_viewport'))
 g=[K['lerp'](k['scale',j][0],F)if ('scale',j)in k else np.ones(len(F))for j in range(3)];assert np.array_equal(g[0],g[1])and np.array_equal(g[0],g[2])
 v=K['step'](k['hide_render',0][0],F)<.5;assert np.array_equal(v,K['step'](k['hide_viewport',0][0],F)<.5)
 owner[w['id']]=(g[0],v)
for w in au['leaf_anchor_witnesses']:
 o=objs[w['name']];assert val(o,O,'*parent')==objs[W[w['axis']]['native_object']]['addr']
 c,k,h=action(o,('scale','hide_render','hide_viewport'))
 sc=[k['scale',j][0].astype('f4')for j in range(3)]
 assert all(np.all(k['scale',j][1]==1)for j in range(3))and np.array_equal(k['hide_render',0][0],k['hide_viewport',0][0])and np.all(k['hide_render',0][1]==0)
 rows.append(dict(name=w['name'],axis=w['axis'],station=w['station'],first=w['first'],scale=sc,gate=k['hide_render',0][0].astype('f4'),native_action_sha256=h))
assert len(rows)==6128
print('Actual 6128 native actor inputs',flush=True,file=sys.stderr)
P=K['plan'](rows)
print('Actual all 6128 existing leaf site plans',flush=True,file=sys.stderr)
out=dict(scope='Actual exact original V33 source-derived late cohort schedule, only plan stage. Full exact changed half-date replay and original outside-source knot identity still required in bounded independent chunks. No native or visual claim.',source_master_sha256=ce['source_master_sha256'],source_author_sha256=ce['source_author_sha256'],exact_source_native_census_sha256=sha(census),exact_late_leaf_kernel_sha256=sha(kpath),actual_leaf_actors=len(rows),actual_source_changed_windows=[[702,774],[798,840]],actual_each_existing_leaf_site_plan=[dict(actor=r['name'],axis=r['axis'],station=r['station'],exact_old_native_actor_action_sha256=r['native_action_sha256'],exact_old_scale_xyz_keys_sha256=[hd(k)for k in r['scale']],exact_old_visibility_constant_key_sha256=hd(r['gate']),actual_two_existing_site_plan=P[r['name']])for r in rows])
print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
