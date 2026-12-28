"""Distinct actual root23-derived Cam coherent f115 native author/stock.
Exactly prior verified master, existing source and security/resource guard.
No launch on import or alternate network/runtime route. Root only.
"""
import argparse,fcntl,hashlib,importlib.util,json,shutil
from pathlib import Path
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source'
N=Path('/usr/bin/blender');N_SHA='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
S=D/'floral_dec28_cold_native_supervisor.py';S_SHA='ef2fbe083e137e25ee0ba791cdfc88244c0735a2d64cfac0eaac2f51ff749899'
P=D/'guard_floral_dec28_cam_peer_crown_root23_periderm_cold_native.py';P_SHA='ad6b27a207f3c043e8b4daff40e1d49718942bcc6b378c5684d118382d31e9ec'
C=D/'ap3-dec28-camellia-coherent-f115-world-source-contract.json';C_SHA='6ba9f07dea580deb159f0d898794fbabfc7cd4e2060b0a84691880d82bdd060b'
A=D/'ap3_dec28_camellia_coherent_f115_world_artist.py'
O=D/'ap3-dec28-cam-peer-crown-root23-periderm-author-v1';R=D/'ap3-dec28-cam-peer-crown-root23-periderm-reopen-v1'
I=O/'camellia-japonica-AP3-dec28-peer-crown-root23-periderm-f115-artist-specimen.blend'
PA=O/'artist-specimen-receipt.json';PR=R/'artist-specimen-reopen-receipt.json'
AG=D/'ap3-dec28-cam-peer-crown-root23-periderm-author-v1-state'/'artist-author-guard.json'
RG=D/'ap3-dec28-cam-peer-crown-root23-periderm-reopen-v1-state'/'artist-reopen-guard.json'
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pin(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact source/runtime mismatch '+str(p))
def module(name,p):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def resource(q,g,mode):
 h=q['guard_proof'];k=h['guard']
 return h['rc']==0 and 0<h['seconds']<g.WALL[mode] and h['peak_rss_kib']<g.RSS and h['min_host_kib']>=g.FLOOR and len(set(k['cpus']))==2 and k['as_bytes']==g.AS and k['file_bytes']==g.FILE and k['blocked_syscalls']==21 and k['socket_eperm_proofs']==3
def check():
 for p,h in ((N,N_SHA),(S,S_SHA),(P,P_SHA),(C,C_SHA)):pin(p,h)
 c=json.loads(C.read_text());g=module('actual_coherent_f115_supervisor',S);prior=module('actual_previous_root23_guard',P)
 need(g.NATIVE==N and g.NATIVE_SHA==N_SHA and g.AS==6*1024**3 and g.FILE==96*1024**2 and g.RSS==2800*1024 and g.FLOOR==4608*1024 and g.WALL=={'author':240,'reopen':150} and g.RAW==8*1024**2,'unchanged old security/resource profile')
 base=prior.check();custody=(prior.prior_cam(g),prior.prior_dual(g),prior.prior_compact(g),prior.prior_peer(g))
 for p,key in ((I,'prior_native_sha256'),(PA,'prior_author_sha256'),(PR,'prior_reopen_sha256'),(AG,'prior_author_guard_sha256'),(RG,'prior_reopen_guard_sha256')):pin(p,c[key])
 aa,rr,ag,rg=[json.loads(q.read_text())for q in (PA,PR,AG,RG)]
 need(prior.same_scope(aa,base)and prior.same_scope(rr,base)and rr['actual_cam_native_dual_root_attributes_exact']and aa['actual_raw_wood_sha256']==rr['actual_raw_wood_sha256']==c['prior_raw_sha256'] and aa['actual_cam_changed_native_source_readback']==rr['actual_cam_changed_native_source_readback'],'exact previous root23 independently reopened source')
 need(aa['sha256']==rr['sha256']==ag['native_sha256']==rg['native_sha256']==c['prior_native_sha256'] and ag['native_receipt_sha256']==rg['native_receipt_sha256']==c['prior_author_sha256']and rg['native_reopen_sha256']==c['prior_reopen_sha256']and resource(ag,g,'author')and resource(rg,g,'reopen'),'exact previous native/resource custody')
 for n,h in c['source_files_sha256'].items():pin(D/n,h)
 q=json.loads((D/'floral-ap3-camellia-coherent-young-stage-f115-v4-dec28-proof.json').read_text())
 need(q['pass_local']and q['actual_original_actor_count']==57 and all(t['pass_local']for t in q['checks'])and q['actual_new_wood_sha256']==c['new_raw_sha256']and q['actual_old_wood_sha256']==c['prior_raw_sha256']and q['actual_faces_sha256']==c['new_faces_sha256'],'actual exact qualified complete f115 source')
 return c,g,custody,q
def scope(r,c,q):
 by={x['name']:x for x in q['actual_actor_world_rows']};rows=r['actual_actor_rows']
 return (r['species']=='camellia-japonica'and r['source_frame']==115 and r['not_whole_tree_master']and r['not_animated_lifecycle']and r['source_proof_sha256']==c['new_source_proof_sha256']and r['source_contract_sha256']==C_SHA and r['prior_native_sha256']==c['prior_native_sha256']and r['prior_author_sha256']==c['prior_author_sha256']and r['prior_reopen_sha256']==c['prior_reopen_sha256']and r['raw_wood_sha256']==c['new_raw_sha256']and r['raw_faces_sha256']==c['new_faces_sha256']and len(rows)==57 and {x['name']for x in rows}==set(by)and all(x['source_world_sha256']==by[x['name']]['candidate']and x['exact_faces_sha256']==by[x['name']]['faces_sha256']and 0<=x.get('actual_new_world_error_m',x.get('actual_world_error_m',99))<=1e-6 for x in rows)and len(r['actual_unchanged_fields_sha256'])==58 and r['actual_unchanged_scene']['camera']['lens']==43 and r['actual_unchanged_scene']['camera']['sensor_height']==24 and r['actual_unchanged_scene']['camera']['resolution']==[384,682])
def main():
 p=argparse.ArgumentParser();p.add_argument('--mode',choices=('author','reopen'),required=True);p.add_argument('--permit',required=True)
 for k in ('output','state'):p.add_argument('--'+k,type=Path,required=True)
 for k in ('input','receipt','author-guard'):p.add_argument('--'+k,type=Path)
 for k in ('input-sha256','receipt-sha256','author-guard-sha256'):p.add_argument('--'+k)
 a=p.parse_args();need(a.permit==('ROOT_COORDINATED_FLORAL_DEC28_CAM_COHERENT_F115_AUTHOR_ONLY'if a.mode=='author'else 'ROOT_COORDINATED_FLORAL_DEC28_CAM_COHERENT_F115_REOPEN_ONLY'),'distinct one-shot root-coordinated permit')
 out=a.output.absolute();state=a.state.absolute();need(out.parent.resolve()==D and state.parent.resolve()==D and out!=state and not out.exists()and not state.exists()and not out.is_symlink()and not state.is_symlink(),'fresh disjoint output/state only')
 c,g,prior,q=check()
 with open('/tmp/anuxeve-native.lock','a')as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(g.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=400*1024**2,'unchanged old host/disk floor')
  c2,_,prior2,q2=check();need(c2==c and prior2==prior and q2==q,'source custody unchanged')
  state.mkdir(mode=0o700)
  cmd=[str(N),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(A),'--','--mode',a.mode,'--prior-author',str(PA),'--prior-author-sha256',c['prior_author_sha256'],'--prior-reopen',str(PR),'--prior-reopen-sha256',c['prior_reopen_sha256'],'--contract',str(C),'--contract-sha256',C_SHA]
  if a.mode=='author':
   need(not any((a.input,a.receipt,a.author_guard,a.input_sha256,a.receipt_sha256,a.author_guard_sha256)),'fixed qualified root23 input only')
   cmd+=['--input',str(I),'--input-sha256',c['prior_native_sha256'],'--output',str(out)]
  else:
   need(all((a.input,a.receipt,a.author_guard,a.input_sha256,a.receipt_sha256,a.author_guard_sha256)),'exact new author binding')
   for x,h in ((a.input,a.input_sha256),(a.receipt,a.receipt_sha256),(a.author_guard,a.author_guard_sha256)):pin(x,h)
   ar=json.loads(a.receipt.read_text());ag=json.loads(a.author_guard.read_text())
   need(scope(ar,c,q)and ar['sha256']==ag['native_sha256']==a.input_sha256 and ag['native_receipt_sha256']==a.receipt_sha256 and ag['source_contract_sha256']==C_SHA and ag['scope']=='distinct coherent Cam f115 author; no lifecycle or art acceptance'and resource(ag,g,'author'),'exact new coherent author custody')
   cmd+=['--input',str(a.input),'--input-sha256',a.input_sha256,'--receipt',str(a.receipt),'--receipt-sha256',a.receipt_sha256]
  try:r,proof=g.run(cmd,a.mode,state)
  finally:
   c3,_,prior3,q3=check();need(c3==c and prior3==prior and q3==q,'prior immutable source/runtime retained')
  need(scope(r,c,q),'actual coherent native readback scope')
  result=dict(species='camellia-japonica',source_proof_sha256=c['new_source_proof_sha256'],source_contract_sha256=C_SHA,native_runtime_sha256=N_SHA,previous_native_sha256=c['prior_native_sha256'],guard_proof=proof)
  if a.mode=='author':
   f=out/'camellia-japonica-AP3-dec28-coherent-f115-artist-specimen.blend';rr=out/'artist-specimen-receipt.json'
   need(set(x.name for x in out.iterdir())=={f.name,rr.name}and 0<f.stat().st_size<g.FILE and json.loads(rr.read_text())==r and r['sha256']==sha(f)and r['size_bytes']==f.stat().st_size,'new source binary exact bytes')
   result.update(native_sha256=sha(f),native_receipt_sha256=sha(rr),scope='distinct coherent Cam f115 author; no lifecycle or art acceptance')
  else:
   for x,h in ((a.input,a.input_sha256),(a.receipt,a.receipt_sha256),(a.author_guard,a.author_guard_sha256)):pin(x,h)
   need(r['sha256']==a.input_sha256 and r['actual_author_receipt_sha256']==a.receipt_sha256 and r['actual_unchanged_fields_sha256']==ar['actual_unchanged_fields_sha256']and r['actual_unchanged_scene']==ar['actual_unchanged_scene']and r['actual_periderm']==ar['actual_periderm'],'independent actual field/scene readback identity')
   out.mkdir(mode=0o700);rr=out/'artist-specimen-reopen-receipt.json';rr.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
   result.update(native_sha256=a.input_sha256,native_receipt_sha256=a.receipt_sha256,native_reopen_sha256=sha(rr),scope='distinct coherent Cam f115 independent stock; no art acceptance')
  rec=state/('artist-author-guard.json'if a.mode=='author'else 'artist-reopen-guard.json');rec.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
  print('SEALED_DEC28_CAM_COHERENT_F115_NATIVE '+json.dumps(result),flush=True)
if __name__=='__main__':main()
