"""New root-coordinated compact AP3-Dec28 Cam source author/reopen.
Distinct installed Blender 4.3.2 ELF. Exact historical security/resource core
preserved; no network, no cap loosening, no retries or old native recovery claim.
Only this candidate and actual source proof, fresh output, independent reopen.
"""
import argparse,fcntl,hashlib,importlib.util,json,shutil
from pathlib import Path
D=Path(__file__).resolve().parent
E=D/'ap3-integrated-engine-source'
M=D/'prepared-floral-r3ap3-complete-integrated-artist-source-hashes.json'
C=D/'ap3-dec28-camellia-dual-root-left-apex-candidate-source-contract.json'
Q=D/'floral-ap3-camellia-root-transition-dec28-source-proof.json'
B=D/'ap3-rooted-f115-camellia-native-author-v1/artist-specimen-receipt.json'
S=D/'floral_dec28_cold_native_supervisor.py'
OLD=D.parent/'floral-pair-engine-v2.3-root-ribs'/'guard_native_author.py'
A=D/'ap3_dec28_camellia_dual_root_left_apex_artist_author.py'
V=D/'ap3_dec28_camellia_dual_root_left_apex_artist_reopen.py'
N=Path('/usr/bin/blender')
M_SHA='c4e2edf969f467873c8c213e0363ceeef1ad92daafa48b54beb6520a6253396d'
C_SHA='e9b8318fc1b6943e4638eb0f16d4c7e06f5c1695d2c8662505d757ce92d35f64'
Q_SHA='8699fdfbcfd6bef34b121f322581930baf3737b06278e55ec95544a0f5a0b041'
B_SHA='4640f7eebc0e1e71f2a1789efcf7f0a24426363fe19196f15827ccb456915682'
S_SHA='ef2fbe083e137e25ee0ba791cdfc88244c0735a2d64cfac0eaac2f51ff749899'
OLD_SHA='02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60'
N_SHA='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
ORIGINAL_ROOT_RAW='dbca6865f7fbf5aaecd0a77792e4dfae14f8d84bb38d136963eaa4454dcc9f6a'
RAW='3948a7ffe7636692231848875950c498be9bc5712ea32e7f77f14caeca6ce316'
ORIGINAL_ROOT_FACES='6b24a792bf6beb2331dce9a38ded5b5522c1446f7a0704f3d056da7e5605a268'
FACES='b7153c70f11090ff98615be2abd964c14aa4178c94bca142274b5b376773c08e'
SPECIES='camellia-japonica'
CQ=D/'floral-ap3-camellia-left-rest-pointed-apex-composed-dec28-proof.json'
CQ_SHA='500c1ab8ae389fc570abd5d2db553591dc320cb50187a864cca456942af771fb'
DQ=D/'floral-ap3-camellia-dual-root-left-apex-composed-dec28-proof.json'
DQ_SHA='ecdef93a8bfed73495093628912c788b96f4d8bf06c926bc1c9dd9b49fc8c868'
AQ=D/'floral-ap3-camellia-dual-root-attribute-source-dec28-proof.json'
AQ_SHA='9967c5e50c11c08fc392755337f3eda804bcf08bba498be068d0a08e09f634e7'
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pin(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact reviewed source/runtime mismatch '+str(p))
def check():
 for p,h in ((M,M_SHA),(C,C_SHA),(Q,Q_SHA),(B,B_SHA),(S,S_SHA),(OLD,OLD_SHA),(N,N_SHA)):pin(p,h)
 m=json.loads(M.read_text());c=json.loads(C.read_text());q=json.loads(Q.read_text());b=json.loads(B.read_text())
 need(c['AP_engine_manifest_sha256']==M_SHA and c['actual_candidate_proof_sha256']==Q_SHA and c['baseline_native_author_receipt_sha256']==B_SHA,'exact source lineage')
 need(q['species']==b['species']==SPECIES and q['pass_local'] and q['strength']==1. and not c['native_optical_acceptance'],'actual source scope')
 f=next(r for r in q['rows']if r['frame']==115)
 need(f['original_raw_sha256']==b['actual_raw_wood_sha256'] and f['new_raw_sha256']==ORIGINAL_ROOT_RAW and f['new_faces_sha256']==ORIGINAL_ROOT_FACES and f['topology']==dict(connected=True,edges=71450,euler=2,faces=35853,vertices=35599),'exact independently reproduced actual source geometry')
 need(all(v['pass_contact']for r in q['rows']for x in r['roots']for v in x['checks']),'no local source contact regression')
 need(set(m['prepared_source_sha256'])=={p.name for p in E.glob('*.py')},'exact complete engine roster')
 for n,h in m['prepared_source_sha256'].items():pin(E/n,h)
 for n,h in m['support_sha256'].items():pin(D/n,h)
 for n,h in c['compact_source_sha256'].items():pin(D/n,h)
 pin(CQ,CQ_SHA);cq=json.loads(CQ.read_text())
 need(c['actual_cam_composed_source_proof_sha256']==CQ_SHA and cq['pass_compose'] and cq['actual_root_raw_sha256']==ORIGINAL_ROOT_RAW and len(cq['actual_actor_geometry'])==6,'actual qualified Cam left/apex source composition')
 pin(DQ,DQ_SHA);pin(AQ,AQ_SHA);dq=json.loads(DQ.read_text());aq=json.loads(AQ.read_text())
 need(c['actual_cam_dual_root_source_proof_sha256']==DQ_SHA and c['actual_cam_dual_root_attribute_source_proof_sha256']==AQ_SHA and dq['pass_compose'] and dq['actual_raw_sha256']==RAW and dq['actual_faces_sha256']==FACES and dq['topology']==dict(connected=True,edges=71483,euler=2,faces=35865,vertices=35620) and dq['actual_all_foliage_actors']==55 and dq['minimum_basal_actor_box_gap_m']>3e-6 and aq['pass_attributes'] and aq['old_six_attribute_arrays_exact'] and aq['restored_bole_tissue_birth'] and len(aq['restored_bole_tissue_birth'])==21,'actual reviewed dual-root source and attribute scope')
 return b
def actor_scope(r):
 q=json.loads(CQ.read_text());by={x['name']:x for x in q['actual_actor_geometry']};rows=r['actual_cam_changed_native_source_readback']
 return r['actual_cam_dual_root_source_proof_sha256']==DQ_SHA and r['actual_cam_dual_root_attribute_source_proof_sha256']==AQ_SHA and r['actual_cam_composed_source_proof_sha256']==CQ_SHA and len(rows)==6 and {x['name']for x in rows}==set(by) and all(x['independent_source_world_f32_sha256']==by[x['name']]['raw_f32_hash'] and x['actual_native_faces_sha256']==by[x['name']]['faces_sha256'] and x['actual_vertex_count']==by[x['name']]['vertex_count'] and x['actual_face_count']==by[x['name']]['face_count'] and 0<=x['actual_max_native_source_world_error_m']<=1e-6 for x in rows)
def same_scope(r,b):
 return (r['species']==SPECIES and r['source_frame']==115
     and r['source_manifest_sha256']==M_SHA and r['artist_source_contract_sha256']==C_SHA
     and r['actual_raw_wood_sha256']==RAW and r['actual_raw_faces_sha256']==FACES
     and r['not_whole_tree_master'] and r['not_animated_lifecycle']
     and r['actual_f115_artist_portrait_fit']==b['actual_f115_artist_portrait_fit'] and actor_scope(r))
def prior_cam(g):
 import types
 p=D/'guard_floral_dec28_rhodo_native_order_cold_native.py';pin(p,'aeb974bec40b8716126735e369f3e76de3319c501590f7706ae0de661f7b68af')
 spec=importlib.util.spec_from_file_location('previous_actual_cam_runtime_custody',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 O=D/'ap3-dec28-cam-cold-native-author-v1';S0=D/'ap3-dec28-cam-cold-native-author-v1-state';T=D/'ap3-dec28-cam-cold-native-reopen-v1';U=D/'ap3-dec28-cam-cold-native-reopen-v1-state'
 a=types.SimpleNamespace(cam_input=O/'camellia-japonica-AP3-dec28-root-transition-f115-artist-specimen.blend',cam_author_receipt=O/'artist-specimen-receipt.json',cam_reopen_receipt=T/'artist-specimen-reopen-receipt.json',cam_author_guard=S0/'artist-author-guard.json',cam_reopen_guard=U/'artist-reopen-guard.json',cam_author_guard_sha256='81e16bf718c61d5750ff5c1ad3f8f6a4853e4e9608a3bea19a77e81968d60ded',cam_reopen_guard_sha256='36c0c18239cb7264eb5370a9e667d237f9787685dda102b91c2ec67a5ab513aa')
 return m.cam_proof(a,g)
def main():
 p=argparse.ArgumentParser();p.add_argument('--mode',choices=('author','reopen'),required=True);p.add_argument('--permit',required=True)
 for k in ('output','state'):p.add_argument('--'+k,type=Path,required=True)
 for k in ('input','receipt','author-guard'):p.add_argument('--'+k,type=Path)
 for k in ('input-sha256','receipt-sha256','author-guard-sha256'):p.add_argument('--'+k)
 a=p.parse_args()
 need(a.permit==('ROOT_COORDINATED_FLORAL_DEC28_CAM_DUAL_ROOT_LEFT_APEX_AUTHOR_ONLY'if a.mode=='author'else 'ROOT_COORDINATED_FLORAL_DEC28_CAM_DUAL_ROOT_LEFT_APEX_REOPEN_ONLY'),'one separate root permission')
 out=a.output.absolute();state=a.state.absolute()
 need(out.parent.resolve()==D and state.parent.resolve()==D and out!=state and not out.exists() and not state.exists() and not out.is_symlink() and not state.is_symlink(),'fresh disjoint candidate output/state required')
 b=check()
 spec=importlib.util.spec_from_file_location('dec28_cold_native_supervisor',S);g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
 need(g.NATIVE==N and g.NATIVE_SHA==N_SHA and g.AS==6*1024**3 and g.FILE==96*1024**2 and g.RSS==2800*1024 and g.FLOOR==4608*1024 and g.WALL=={'author':240,'reopen':150}and g.RAW==8*1024**2,'unchanged historical security/resource bounds')
 prior=prior_cam(g)
 with open('/tmp/anuxeve-native.lock','a')as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(g.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=400*1024**2,'unchanged host/disk preflight floor')
  check();need(prior_cam(g)==prior,'previous actual Cam runtime proof unchanged');state.mkdir(mode=0o700)
  cmd=[str(N),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17']
  common=['--','--engine',str(E),'--manifest',str(M),'--manifest-sha256',M_SHA,'--artist-contract',str(C),'--artist-contract-sha256',C_SHA,'--root-proof',str(Q),'--baseline-proof',str(B)]
  if a.mode=='author':
   need(not any((a.input,a.receipt,a.author_guard,a.input_sha256,a.receipt_sha256,a.author_guard_sha256)),'fresh cold author only')
   cmd+=['--python',str(A)]+common+['--species',SPECIES,'--output',str(out)]
  else:
   need(all((a.input,a.receipt,a.author_guard,a.input_sha256,a.receipt_sha256,a.author_guard_sha256)),'exact new cold author binding')
   for x,h in ((a.input,a.input_sha256),(a.receipt,a.receipt_sha256),(a.author_guard,a.author_guard_sha256)):pin(x,h)
   r=json.loads(a.receipt.read_text());ag=json.loads(a.author_guard.read_text())
   need(same_scope(r,b)and r['sha256']==ag['native_sha256']==a.input_sha256 and ag['native_receipt_sha256']==a.receipt_sha256 and ag['scope']=='distinct Dec28 Cam dual-root left rest pointed apex compact author; no lifecycle master' and ag['native_runtime_sha256']==N_SHA and ag['source_manifest_sha256']==M_SHA and ag['artist_source_contract_sha256']==C_SHA and ag['candidate_source_proof_sha256']==Q_SHA,'new cold author authenticity')
   cmd+=['--python',str(V)]+common+['--input',str(a.input),'--input-sha256',a.input_sha256,'--receipt',str(a.receipt),'--receipt-sha256',a.receipt_sha256]
  try:r,proof=g.run(cmd,a.mode,state)
  finally:check();need(prior_cam(g)==prior,'previous actual Cam runtime proof unchanged')
  need(same_scope(r,b),'actual independent candidate readback mismatch')
  d=dict(species=SPECIES,source_manifest_sha256=M_SHA,artist_source_contract_sha256=C_SHA,candidate_source_proof_sha256=Q_SHA,baseline_native_author_receipt_sha256=B_SHA,native_runtime_sha256=N_SHA,guard_proof=proof)
  if a.mode=='author':
   f=out/(SPECIES+'-AP3-dec28-dual-root-left-apex-f115-artist-specimen.blend');rr=out/'artist-specimen-receipt.json'
   need(set(x.name for x in out.iterdir())=={f.name,rr.name}and 0<f.stat().st_size<g.FILE and json.loads(rr.read_text())==r and r['sha256']==sha(f)and r['size_bytes']==f.stat().st_size,'actual new native author bytes')
   need(r['actual_visible_source_site_count']==55 and r['actual_upper_count']==41 and r['root_transition_source_proof_sha256']==Q_SHA and r['baseline_native_author_receipt_sha256']==B_SHA,'unchanged living source actor scope')
   d.update(native_sha256=sha(f),native_receipt_sha256=sha(rr),scope='distinct Dec28 Cam dual-root left rest pointed apex compact author; no lifecycle master')
  else:
   for x,h in ((a.input,a.input_sha256),(a.receipt,a.receipt_sha256),(a.author_guard,a.author_guard_sha256)):pin(x,h)
   need(r['sha256']==a.input_sha256 and r['actual_cam_native_dual_root_attributes_exact'] and len(r['actual_source_site_ids'])==55 and r['actual_cam_changed_native_source_readback']==json.loads(a.receipt.read_text())['actual_cam_changed_native_source_readback'],'independent exact actor/native scope')
   out.mkdir(mode=0o700);rr=out/'artist-specimen-reopen-receipt.json';rr.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
   d.update(native_sha256=a.input_sha256,native_receipt_sha256=a.receipt_sha256,native_reopen_sha256=sha(rr),scope='distinct Dec28 Cam dual-root left rest pointed apex independent reopen; no art acceptance')
  rec=state/('artist-author-guard.json'if a.mode=='author'else 'artist-reopen-guard.json')
  rec.write_text(json.dumps(d,indent=2,sort_keys=True)+'\n')
  print('SEALED_DEC28_CAM_DUAL_ROOT_LEFT_APEX_COLD '+json.dumps(d),flush=True)
if __name__=='__main__':main()
