"""Root-only new Dec28 Rhodo compact source author/reopen, strictly after
actual Cam installed-runtime author and independent reopen. Same original
native security/resource supervisor, fresh files, exact source lineage.
No network, cap change, retry or lost native recovery claim."""
import argparse,fcntl,hashlib,importlib.util,json,shutil
from pathlib import Path
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source'
M=D/'prepared-floral-r3ap3-complete-integrated-artist-source-hashes.json'
C=D/'ap3-dec28-rhodo-terminal-v3-candidate-source-contract.json'
Q=D/'floral-ap3-rhodo-terminal-v3-native-composed-source-dec28-proof.json'
S=D/'floral_dec28_cold_native_supervisor.py'
CAM=D/'guard_floral_dec28_cam_root_transition_cold_native.py'
A=D/'ap3_dec28_rhodo_terminal_v3_artist_author.py';V=D/'ap3_dec28_rhodo_terminal_v3_artist_reopen.py'
N=Path('/usr/bin/blender')
M_SHA='c4e2edf969f467873c8c213e0363ceeef1ad92daafa48b54beb6520a6253396d'
C_SHA='43709aa9dfd070d34eb83cc743123eb472952076261504fad48e2c093a4c367b'
Q_SHA='c0fd8e74b178c890ec99df1daf2a4dd9ef903cbca0c9bbf71c4342f5ae4a0f77'
S_SHA='ef2fbe083e137e25ee0ba791cdfc88244c0735a2d64cfac0eaac2f51ff749899'
CAM_SHA='2b6280669ea4bdf76af0e130330fccb32d787418dcbc4ba57a115c3d18251f87'
N_SHA='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
RAW='1cfd9197f0d29f6759a408cd713df9108db7559aebecbf6840eadee14238bd99'
FACES='6a22d11a42f32ecfc8b0d0eab00c2a223338dde5523056d495653d96aedf2315'
SPECIES='rhododendron-arboreum'
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pin(p,h):need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact reviewed source/runtime mismatch '+str(p))
def load(p,n):
 spec=importlib.util.spec_from_file_location(n,p);g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g);return g
def check():
 for p,h in ((M,M_SHA),(C,C_SHA),(Q,Q_SHA),(S,S_SHA),(CAM,CAM_SHA),(N,N_SHA)):pin(p,h)
 m=json.loads(M.read_text());c=json.loads(C.read_text());q=json.loads(Q.read_text())
 need(c['AP_engine_manifest_sha256']==M_SHA and c['actual_composed_source_proof_sha256']==Q_SHA and c['requires_actual_Cam_installed_runtime_author_and_reopen'] and c['maximum_native_source_world_error_m']==1e-6 and c['exact_source_double_clearance_margin_m']==3e-6,'exact composed source contract')
 need(not q['native_or_continuous_acceptance'] and q['new_root_raw_sha256']==RAW and q['new_root_faces_sha256']==FACES and q['new_root_topology']==dict(connected=True,edges=75798,euler=2,faces=38118,vertices=37682),'actual qualified composed source geometry')
 need(len(q['actual_compound_actor_geometry'])==20 and q['previous_17_source_rows_exactly_regenerated'] and q['exact_previous_matched_camera']['lens_mm']==43,'actual distinct source world arrays and matched camera')
 need(set(m['prepared_source_sha256'])=={p.name for p in E.glob('*.py')},'exact complete engine roster')
 for n,h in m['prepared_source_sha256'].items():pin(E/n,h)
 for n,h in m['support_sha256'].items():pin(D/n,h)
 for n,h in c['compact_source_sha256'].items():pin(D/n,h)
 return q
def resource_ok(r,mode,g):
 p=r['guard_proof'];q=p['guard']
 return p['rc']==0 and 0<p['seconds']<g.WALL[mode] and p['peak_rss_kib']<g.RSS and p['min_host_kib']>=g.FLOOR and len(set(q['cpus']))==2 and q['as_bytes']==g.AS and q['file_bytes']==g.FILE and q['blocked_syscalls']==21 and q['socket_eperm_proofs']==3
def cam_proof(a,g):
 cam=load(CAM,'actual_cam_cold_guard_proof');base=cam.check()
 for x,h in ((a.cam_author_guard,a.cam_author_guard_sha256),(a.cam_reopen_guard,a.cam_reopen_guard_sha256)):pin(x,h)
 ag=json.loads(a.cam_author_guard.read_text());rg=json.loads(a.cam_reopen_guard.read_text())
 need(ag['scope']=='new Dec28 compact installed-runtime author; not lifecycle master' and rg['scope']=='new Dec28 compact installed-runtime independent read-only reopen; no art acceptance' and ag['native_runtime_sha256']==rg['native_runtime_sha256']==N_SHA and ag['native_sha256']==rg['native_sha256'] and ag['native_receipt_sha256']==rg['native_receipt_sha256'],'actual Cam installed-runtime new author and independent reopen prerequisite')
 for p,h in ((a.cam_input,ag['native_sha256']),(a.cam_author_receipt,ag['native_receipt_sha256']),(a.cam_reopen_receipt,rg['native_reopen_sha256'])):pin(p,h)
 aa=json.loads(a.cam_author_receipt.read_text());rr=json.loads(a.cam_reopen_receipt.read_text())
 need(cam.same_scope(aa,base)and cam.same_scope(rr,base)and aa['sha256']==rr['sha256']==ag['native_sha256'] and ag['candidate_source_proof_sha256']==rg['candidate_source_proof_sha256']==cam.Q_SHA and len(rr['actual_source_site_ids'])==55,'actual independently completed Cam raw native and exact source scope')
 need(resource_ok(ag,'author',g)and resource_ok(rg,'reopen',g)and rr['actual_pose_max_error_m']<2e-6 and rr['actual_root_grade_packed_readback_max_height_error_m']<=.00005 and rr['actual_root_grade_green_readback_max_error']<=.0005,'actual successful Cam runtime/independent physical readback')
 return dict(cam_native_sha256=ag['native_sha256'],cam_author_guard_sha256=a.cam_author_guard_sha256,cam_reopen_guard_sha256=a.cam_reopen_guard_sha256,cam_native_reopen_receipt_sha256=rg['native_reopen_sha256'])
def valid_actor_rows(r,q):
 by={a['name']:a for a in q['actual_compound_actor_geometry']}
 rows=r['actual_qualified_new_actor_native_source_readback']
 if len(rows)!=20 or {x['name']for x in rows}!=set(by):return False
 for z in rows:
  a=by[z['name']]
  if not (z['independent_source_world_f32_sha256']==a['raw_f32_hash'] and z['actual_native_faces_sha256']==a['faces_sha256'] and z['actual_face_count']==a['face_count'] and z['actual_vertex_count']==a['vertex_count'] and 0<=z['actual_max_native_source_world_error_m']<=1e-6):return False
 return True
def same_scope(r,q):
 return r['species']==SPECIES and r['source_frame']==115 and r['source_manifest_sha256']==M_SHA and r['artist_source_contract_sha256']==C_SHA and r['composed_source_proof_sha256']==Q_SHA and r['actual_raw_wood_sha256']==RAW and r['actual_raw_faces_sha256']==FACES and r['not_whole_tree_master']and r['not_animated_lifecycle']and r['exact_previous_matched_camera_preserved']and not r['historical_native_recovery_claim']and r['actual_f115_artist_portrait_fit']['lens_mm']==43 and r['actual_f115_artist_portrait_fit']['sensor_height_mm']==24 and r['actual_f115_artist_portrait_fit']['resolution']==[384,682]and r['actual_f115_artist_portrait_fit']==q['exact_previous_matched_camera'] and valid_actor_rows(r,q)
def prior_rhodo():
 import types
 old=D/'guard_floral_dec28_rhodo_distal_v2_undenoised_draft.py';pin(old,'76b7c057220eeafb85a3d52f61fd06672fb7d0eb0f922d477ee7cd0d17328ea1')
 o=load(old,'prior_actual_rhodo_distinct_native_custody');g=o.load_guard();outer=o.load_outer()
 A=D/'ap3-dec28-rhodo-distal-v2-cold-native-author-v1';S=D/'ap3-dec28-rhodo-distal-v2-cold-native-author-v1-state';T=D/'ap3-dec28-rhodo-distal-v2-cold-native-reopen-v1';U=D/'ap3-dec28-rhodo-distal-v2-cold-native-reopen-v1-state'
 args=types.SimpleNamespace(input=A/'rhododendron-arboreum-AP3-dec28-distal-v2-f115-artist-specimen.blend',author_receipt=A/'artist-specimen-receipt.json',author_guard=S/'artist-author-guard.json',stock_receipt=T/'artist-specimen-reopen-receipt.json',stock_guard=U/'artist-reopen-guard.json')
 r=o.custody(args,g,outer)
 need(r['actual_f115_artist_portrait_fit']==json.loads(Q.read_text())['exact_previous_matched_camera'],'actual fixed prior Rhodo camera')
 return r['sha256']
def main():
 p=argparse.ArgumentParser();p.add_argument('--mode',choices=('author','reopen'),required=True);p.add_argument('--permit',required=True)
 for n in ('output','state','cam-input','cam-author-receipt','cam-reopen-receipt','cam-author-guard','cam-reopen-guard'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('cam-author-guard-sha256','cam-reopen-guard-sha256'):p.add_argument('--'+n,required=True)
 for n in ('input','receipt','author-guard'):p.add_argument('--'+n,type=Path)
 for n in ('input-sha256','receipt-sha256','author-guard-sha256'):p.add_argument('--'+n)
 a=p.parse_args()
 need(a.permit==('ROOT_COORDINATED_FLORAL_DEC28_RHODO_TERMINAL_V3_AUTHOR_ONLY'if a.mode=='author'else 'ROOT_COORDINATED_FLORAL_DEC28_RHODO_TERMINAL_V3_REOPEN_ONLY'),'single root scope permit')
 out=a.output.absolute();state=a.state.absolute()
 need(out.parent.resolve()==D and state.parent.resolve()==D and out!=state and not out.exists()and not state.exists()and not out.is_symlink()and not state.is_symlink(),'fresh disjoint candidate output/state')
 q=check();g=load(S,'actual_dec28_cold_supervisor')
 need(g.NATIVE==N and g.NATIVE_SHA==N_SHA and g.AS==6*1024**3 and g.FILE==96*1024**2 and g.RSS==2800*1024 and g.FLOOR==4608*1024 and g.WALL=={'author':240,'reopen':150}and g.RAW==8*1024**2,'unchanged historical security/resource bounds')
 cp=cam_proof(a,g);prior=prior_rhodo()
 with open('/tmp/anuxeve-native.lock','a')as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(g.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=400*1024**2,'unchanged root native host/disk floor')
  check();need(cam_proof(a,g)==cp and prior_rhodo()==prior,'Cam/Rhodo independent runtime proof unchanged');state.mkdir(mode=0o700)
  common=['--','--engine',str(E),'--manifest',str(M),'--manifest-sha256',M_SHA,'--artist-contract',str(C),'--artist-contract-sha256',C_SHA]
  cmd=[str(N),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17']
  if a.mode=='author':
   need(not any((a.input,a.receipt,a.author_guard,a.input_sha256,a.receipt_sha256,a.author_guard_sha256)),'fresh cold author only')
   cmd+=['--python',str(A)]+common+['--species',SPECIES,'--output',str(out)]
  else:
   need(all((a.input,a.receipt,a.author_guard,a.input_sha256,a.receipt_sha256,a.author_guard_sha256)),'exact new Rhodo author binding')
   for x,h in ((a.input,a.input_sha256),(a.receipt,a.receipt_sha256),(a.author_guard,a.author_guard_sha256)):pin(x,h)
   before=json.loads(a.receipt.read_text());ag=json.loads(a.author_guard.read_text())
   need(same_scope(before,q)and before['sha256']==ag['native_sha256']==a.input_sha256 and ag['native_receipt_sha256']==a.receipt_sha256 and ag['native_runtime_sha256']==N_SHA and ag['scope']=='distinct Dec28 Rhodo terminal V3 preformed compact author; no lifecycle master' and ag['Cam_installed_runtime_prerequisite']==cp and ag['composed_source_proof_sha256']==Q_SHA,'actual new Rhodo author source identity')
   cmd+=['--python',str(V)]+common+['--input',str(a.input),'--input-sha256',a.input_sha256,'--receipt',str(a.receipt),'--receipt-sha256',a.receipt_sha256]
  try:r,proof=g.run(cmd,a.mode,state)
  finally:check();need(cam_proof(a,g)==cp and prior_rhodo()==prior,'Cam/Rhodo actual runtime proof unchanged')
  need(same_scope(r,q),'actual candidate native source world/camera readback')
  d=dict(species=SPECIES,source_manifest_sha256=M_SHA,artist_source_contract_sha256=C_SHA,composed_source_proof_sha256=Q_SHA,native_runtime_sha256=N_SHA,Cam_installed_runtime_prerequisite=cp,guard_proof=proof)
  if a.mode=='author':
   f=out/(SPECIES+'-AP3-dec28-terminal-v3-f115-artist-specimen.blend');rr=out/'artist-specimen-receipt.json'
   need(set(x.name for x in out.iterdir())=={f.name,rr.name}and 0<f.stat().st_size<g.FILE and json.loads(rr.read_text())==r and r['sha256']==sha(f)and r['size_bytes']==f.stat().st_size,'native author bytes')
   need(r['actual_visible_source_site_count']==54 and r['actual_upper_count']==41,'exact original actor scope')
   d.update(native_sha256=sha(f),native_receipt_sha256=sha(rr),scope='distinct Dec28 Rhodo terminal V3 preformed compact author; no lifecycle master')
  else:
   for x,h in ((a.input,a.input_sha256),(a.receipt,a.receipt_sha256),(a.author_guard,a.author_guard_sha256)):pin(x,h)
   need(r['sha256']==a.input_sha256 and len(r['actual_source_site_ids'])==54 and r['actual_qualified_new_actor_native_source_readback']==before['actual_qualified_new_actor_native_source_readback']and r['actual_f115_artist_portrait_fit']==before['actual_f115_artist_portrait_fit'],'actual independent native camera/actor scope')
   out.mkdir(mode=0o700);rr=out/'artist-specimen-reopen-receipt.json';rr.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
   d.update(native_sha256=a.input_sha256,native_receipt_sha256=a.receipt_sha256,native_reopen_sha256=sha(rr),scope='distinct Dec28 Rhodo terminal V3 preformed independent reopen; no art acceptance')
  rec=state/('artist-author-guard.json'if a.mode=='author'else 'artist-reopen-guard.json');rec.write_text(json.dumps(d,indent=2,sort_keys=True)+'\n');print('SEALED_DEC28_RHODO_TERMINAL_V3_COLD '+json.dumps(d),flush=True)
if __name__=='__main__':main()
