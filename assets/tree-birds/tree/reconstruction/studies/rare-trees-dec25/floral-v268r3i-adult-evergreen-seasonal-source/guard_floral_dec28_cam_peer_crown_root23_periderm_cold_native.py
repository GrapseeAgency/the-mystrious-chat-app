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
C=D/'ap3-dec28-camellia-peer-crown-root23-periderm-candidate-source-contract.json'
Q=D/'floral-ap3-camellia-root-transition-dec28-source-proof.json'
B=D/'ap3-rooted-f115-camellia-native-author-v1/artist-specimen-receipt.json'
S=D/'floral_dec28_cold_native_supervisor.py'
OLD=D.parent/'floral-pair-engine-v2.3-root-ribs'/'guard_native_author.py'
A=D/'ap3_dec28_camellia_peer_crown_root23_periderm_artist_author.py'
V=D/'ap3_dec28_camellia_peer_crown_root23_periderm_artist_reopen.py'
N=Path('/usr/bin/blender')
M_SHA='c4e2edf969f467873c8c213e0363ceeef1ad92daafa48b54beb6520a6253396d'
C_SHA='5e905b7e9269b3674b106cd9845cd4fc9acf19c5224b17591c151192c8d267fb'
Q_SHA='8699fdfbcfd6bef34b121f322581930baf3737b06278e55ec95544a0f5a0b041'
B_SHA='4640f7eebc0e1e71f2a1789efcf7f0a24426363fe19196f15827ccb456915682'
S_SHA='ef2fbe083e137e25ee0ba791cdfc88244c0735a2d64cfac0eaac2f51ff749899'
OLD_SHA='02e282fe77bd2e1321302e12dced1269819c5563d9867119e5cd8ca4dbed2b60'
N_SHA='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
ORIGINAL_ROOT_RAW='dbca6865f7fbf5aaecd0a77792e4dfae14f8d84bb38d136963eaa4454dcc9f6a'
PREVIOUS_DUAL_RAW='3948a7ffe7636692231848875950c498be9bc5712ea32e7f77f14caeca6ce316'
PREVIOUS_COMPACT_RAW='e3ed0939b69489d52054a924c3bf00b139b3838e36e77a0ae4b15acff2805227'
RAW='4b0769210e478e1d959bc0924f046a0c1587f78f6241c728a4aed9a85e3c9638'
ORIGINAL_ROOT_FACES='6b24a792bf6beb2331dce9a38ded5b5522c1446f7a0704f3d056da7e5605a268'
FACES='b7153c70f11090ff98615be2abd964c14aa4178c94bca142274b5b376773c08e'
SPECIES='camellia-japonica'
CQ=D/'floral-ap3-camellia-left-rest-pointed-apex-composed-dec28-proof.json'
CQ_SHA='500c1ab8ae389fc570abd5d2db553591dc320cb50187a864cca456942af771fb'
DQ=D/'floral-ap3-camellia-dual-root-left-apex-composed-dec28-proof.json'
DQ_SHA='ecdef93a8bfed73495093628912c788b96f4d8bf06c926bc1c9dd9b49fc8c868'
AQ=D/'floral-ap3-camellia-dual-root-attribute-source-dec28-proof.json'
AQ_SHA='9967c5e50c11c08fc392755337f3eda804bcf08bba498be068d0a08e09f634e7'
KQ=D/'floral-ap3-camellia-compact-crown-composed-dec28-proof.json'
KQ_SHA='bc46191abf567c377483cd4b04b6e34bed9ce7aeca879533df2dc9283e4fb8a7'
PQ=D/'floral-ap3-camellia-peer-limited-crown-composed-dec28-proof.json'
PQ_SHA='dd0a925d16fe0c430c43cf3beccc3632238e97b4498d64f40d2cc4eeb5f76f97'
PL=D/'floral-ap3-camellia-upper-leader-peer-limited-moved-organs-dec28-proof.json'
PL_SHA='256cd5b6425fb00dcfa14f11c793347e8cd887b55b1a3a4c779ea471e179a59c'
NEW_RAW='9104b743f05d31ad7007890adbaf2f42460cf5d3f20b4188c17c864f83921cf9'
NEW_FACES='ced79c5a8519e623c4fc750ea5fab275e59c64fa0929b6187070749f388f9988'
NP=D/'floral-ap3-camellia-peer-crown-root23-composed-v2-dec28-proof.json';NP_SHA='cd022c2edb99bcafa89ce4fdac57583f84e41e3ebbe99400f0e3d2662d9b76a3'
NA=D/'floral-ap3-camellia-root23-attribute-source-dec28-proof.json';NA_SHA='b46c4c5b36a8b0dbdff90ec0ec57b3c17130bc647c1e37ac20b810bc55929fe7'
NM=D/'floral-ap3-camellia-living-periderm-surface-dec28-proof.json';NM_SHA='6d8797fecf55df8b986aae1fad8f9495263e5499b5d47a024b098d93d3d8ae43'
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
 need(c['actual_cam_dual_root_source_proof_sha256']==DQ_SHA and c['actual_cam_dual_root_attribute_source_proof_sha256']==AQ_SHA and dq['pass_compose'] and dq['actual_raw_sha256']==PREVIOUS_DUAL_RAW and dq['actual_faces_sha256']==FACES and dq['topology']==dict(connected=True,edges=71483,euler=2,faces=35865,vertices=35620) and dq['actual_all_foliage_actors']==55 and dq['minimum_basal_actor_box_gap_m']>3e-6 and aq['pass_attributes'] and aq['old_six_attribute_arrays_exact'] and aq['restored_bole_tissue_birth'] and len(aq['restored_bole_tissue_birth'])==21,'actual reviewed dual-root source and attribute scope')
 pin(KQ,KQ_SHA);kq=json.loads(KQ.read_text())
 need(c['actual_cam_compact_crown_source_proof_sha256']==KQ_SHA and kq['pass_compose'] and kq['actual_raw_sha256']==PREVIOUS_COMPACT_RAW and kq['actual_faces_sha256']==FACES and kq['actual_original_actors']==55 and kq['actual_world_changed_from_prior_native']==24 and len(kq['actual_actor_geometry'])==56,'actual qualified complete compact-crown source')
 pin(PQ,PQ_SHA);pin(PL,PL_SHA);pq=json.loads(PQ.read_text());pl=json.loads(PL.read_text())
 need(c['actual_cam_peer_limited_crown_source_proof_sha256']==PQ_SHA and c['actual_cam_peer_limited_local_proof_sha256']==PL_SHA and pq['pass_compose'] and pl['pass_local'] and pq['actual_raw_sha256']==RAW and pq['actual_faces_sha256']==FACES and len(pq['actual_actor_geometry'])==56 and len(pl['actual_moved_actors'])==35,'actual complete peer-limited candidate source')
 for p,h in ((NP,NP_SHA),(NA,NA_SHA),(NM,NM_SHA)):pin(p,h)
 np=json.loads(NP.read_text());na=json.loads(NA.read_text());nm=json.loads(NM.read_text());need(c['actual_cam_root23_source_proof_sha256']==NP_SHA and c['actual_cam_root23_attribute_source_proof_sha256']==NA_SHA and c['actual_cam_periderm_source_proof_sha256']==NM_SHA and np['pass_source'] and np['actual_raw_sha256']==NEW_RAW and np['actual_faces_sha256']==NEW_FACES and np['actual_other_coordinate_faces_exact']==35769 and np['actual_min_actor_gap'][1]>.003 and na['pass_attributes'] and na['new_bole_rows']==27 and na['old_six_attribute_arrays_exact'] and nm['static_source_only'],'actual new physical root and existing field material source')
 return b
def actor_scope(r):
 q=json.loads(PQ.read_text());by={x['name']:x for x in q['actual_actor_geometry']};rows=r['actual_cam_changed_native_source_readback']
 return r['actual_cam_peer_limited_crown_source_proof_sha256']==PQ_SHA and r['actual_cam_compact_crown_source_proof_sha256']==KQ_SHA and r['actual_cam_dual_root_source_proof_sha256']==DQ_SHA and r['actual_cam_dual_root_attribute_source_proof_sha256']==AQ_SHA and r['actual_cam_composed_source_proof_sha256']==CQ_SHA and len(rows)==56 and {x['name']for x in rows}==set(by) and all(x['independent_source_world_f32_sha256']==by[x['name']]['raw_f32_hash'] and x['actual_native_faces_sha256']==by[x['name']]['faces_sha256'] and x['actual_vertex_count']==by[x['name']]['vertex_count'] and x['actual_face_count']==by[x['name']]['face_count'] and 0<=x['actual_max_native_source_world_error_m']<=1e-6 for x in rows)
def same_scope(r,b):
 return (r['species']==SPECIES and r['source_frame']==115
     and r['source_manifest_sha256']==M_SHA and r['artist_source_contract_sha256']==C_SHA
     and r['actual_raw_wood_sha256']==NEW_RAW and r['actual_raw_faces_sha256']==NEW_FACES and r['actual_cam_root23_source_proof_sha256']==NP_SHA and r['actual_cam_root23_attribute_source_proof_sha256']==NA_SHA and r['actual_cam_periderm_source_proof_sha256']==NM_SHA and len(r['actual_cam_native_periderm_readback'])==3
     and r['not_whole_tree_master'] and r['not_animated_lifecycle']
     and r['actual_f115_artist_portrait_fit']==b['actual_f115_artist_portrait_fit'] and actor_scope(r))
def prior_cam(g):
 import types
 p=D/'guard_floral_dec28_rhodo_native_order_cold_native.py';pin(p,'aeb974bec40b8716126735e369f3e76de3319c501590f7706ae0de661f7b68af')
 spec=importlib.util.spec_from_file_location('previous_actual_cam_runtime_custody',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 O=D/'ap3-dec28-cam-cold-native-author-v1';S0=D/'ap3-dec28-cam-cold-native-author-v1-state';T=D/'ap3-dec28-cam-cold-native-reopen-v1';U=D/'ap3-dec28-cam-cold-native-reopen-v1-state'
 a=types.SimpleNamespace(cam_input=O/'camellia-japonica-AP3-dec28-root-transition-f115-artist-specimen.blend',cam_author_receipt=O/'artist-specimen-receipt.json',cam_reopen_receipt=T/'artist-specimen-reopen-receipt.json',cam_author_guard=S0/'artist-author-guard.json',cam_reopen_guard=U/'artist-reopen-guard.json',cam_author_guard_sha256='81e16bf718c61d5750ff5c1ad3f8f6a4853e4e9608a3bea19a77e81968d60ded',cam_reopen_guard_sha256='36c0c18239cb7264eb5370a9e667d237f9787685dda102b91c2ec67a5ab513aa')
 return m.cam_proof(a,g)
def prior_dual(g):
 p=D/'guard_floral_dec28_cam_dual_root_left_apex_cold_native.py';pin(p,'1e14ade72164d9150554c0ef8f7fcafdff3f141adf1dc11748bd00c9e73b5064')
 spec=importlib.util.spec_from_file_location('actual_previous_dual',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);base=m.check()
 O=D/'ap3-dec28-cam-dual-root-left-apex-cold-native-author-v1';S0=D/'ap3-dec28-cam-dual-root-left-apex-cold-native-author-v1-state';R=D/'ap3-dec28-cam-dual-root-left-apex-cold-native-reopen-v1';T=D/'ap3-dec28-cam-dual-root-left-apex-cold-native-reopen-v1-state'
 files=(O/'camellia-japonica-AP3-dec28-dual-root-left-apex-f115-artist-specimen.blend',O/'artist-specimen-receipt.json',S0/'artist-author-guard.json',R/'artist-specimen-reopen-receipt.json',T/'artist-reopen-guard.json')
 hashes=('04f750e575ffaca243f84d6214f6388243091f11b582164f72d2f1afea19bed6','8e65a30d8ddf9410133ddef1a998aaeedeca0d3e714dade6289762ebb542e559','29b6b8d5343804b3d9fedfb6b965d84f61161b54a531695126076bf55c6c8c58','c4049d730fb0df5488957f591305ff12d2921a0b6a3c8d44d34b08d7a2ead4d7','e579db677dd38229da2dd488a88331ac8b415aef64d64b80076857b23bb805b5')
 for f,h in zip(files,hashes):pin(f,h)
 aa,ag,rr,rg=[json.loads(f.read_text())for f in files[1:]]
 need(m.same_scope(aa,base)and m.same_scope(rr,base)and rr['actual_cam_native_dual_root_attributes_exact']and aa['actual_cam_changed_native_source_readback']==rr['actual_cam_changed_native_source_readback'],'previous actual Cam dual-root exact source/actor/attribute proof')
 need(aa['sha256']==rr['sha256']==ag['native_sha256']==rg['native_sha256']==hashes[0]and ag['native_receipt_sha256']==rg['native_receipt_sha256']==hashes[1]and rg['native_reopen_sha256']==hashes[3],'previous actual Cam native receipt lineage')
 for q,mode in ((ag,'author'),(rg,'reopen')):
  a=q['guard_proof'];h=a['guard'];need(a['rc']==0 and 0<a['seconds']<g.WALL[mode]and a['peak_rss_kib']<g.RSS and a['min_host_kib']>=g.FLOOR and len(set(h['cpus']))==2 and h['as_bytes']==g.AS and h['file_bytes']==g.FILE and h['blocked_syscalls']==21 and h['socket_eperm_proofs']==3,'previous actual Cam prior native resource custody')
 F=D/'ap3-dec28-cam-dual-root-undenoised-draft-v1';U=D/'ap3-dec28-cam-dual-root-undenoised-draft-v1-state'
 files2=(F/'artist-draft-optic-receipt.json',F/'camellia-japonica-AP3-f115-UNDENOISED-DRAFT.png',U/'artist-optical-guard.json')
 hashes2=('42b263fc7a171c62ece1f4247aa7af58f68cc38fc0b8ebaac0e1ef1a0a2a8a60','94b22e3ee16185bca82d0e89a2a1ff5e4d94ea6d858804e12c35274bf43d1611','dbecce03c9fbed62b1e3722c86dd0712d8719f1a17c0c58e619c755a5dc9d9a6')
 for f,h in zip(files2,hashes2):pin(f,h)
 dr=json.loads(files2[0].read_text());dg=json.loads(files2[2].read_text())
 need(dr['native_source_sha256']==hashes[0]and dg['native_source_sha256']==hashes[0]and dr['pixel_sha256']==hashes2[1]and dg['pixel_sha256']==hashes2[1]and dg['optic_receipt_sha256']==hashes2[0]and dr['draft_undenoised']and dr['optical_review_pending'],'preserved actual prior technically rendered, artist-rejected draft')
 return dict(native=hashes,prior_artist_rejected_draft=hashes2)
def prior_compact(g):
 p=D/'guard_floral_dec28_cam_compact_crown_cold_native.py';pin(p,'7b2fd4937c99c1838de3a6bc512085156422bd384857ce021e7bd490bda70df9')
 spec=importlib.util.spec_from_file_location('actual_previous_compact',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);base=m.check()
 O=D/'ap3-dec28-cam-compact-crown-cold-native-author-v1';S0=D/'ap3-dec28-cam-compact-crown-cold-native-author-v1-state';R=D/'ap3-dec28-cam-compact-crown-cold-native-reopen-v1';T=D/'ap3-dec28-cam-compact-crown-cold-native-reopen-v1-state'
 f=(O/'camellia-japonica-AP3-dec28-compact-crown-f115-artist-specimen.blend',O/'artist-specimen-receipt.json',S0/'artist-author-guard.json',R/'artist-specimen-reopen-receipt.json',T/'artist-reopen-guard.json')
 h=('e14c1f410e39d66799b7601b637bb06fa19b75dd5726a1a761345cc0959841a9','402e8a8bf15665506d5a23b1b1d8ae672a1a0a7861023dda435847043e7e1628','725fec4746126a05a9243aa49e74d124d66a629fe2826e94817a0251d9b74de1','1a7ea397439a64ce6f06d4a7d5e8653a8684e66032b2ada5967c40a3d5cb11e7','860655c6e17c38b95ce11fa72b358d78c67ba8025a16b600af16db48fd3b94ac')
 for x,y in zip(f,h):pin(x,y)
 aa,ag,rr,rg=[json.loads(x.read_text())for x in f[1:]]
 need(m.same_scope(aa,base)and m.same_scope(rr,base)and rr['actual_cam_native_dual_root_attributes_exact']and aa['actual_cam_changed_native_source_readback']==rr['actual_cam_changed_native_source_readback'],'previous actual compact native/56 actor readback')
 need(aa['sha256']==rr['sha256']==ag['native_sha256']==rg['native_sha256']==h[0]and ag['native_receipt_sha256']==rg['native_receipt_sha256']==h[1]and rg['native_reopen_sha256']==h[3],'previous actual compact native lineage')
 for q,mode in ((ag,'author'),(rg,'reopen')):
  a=q['guard_proof'];z=a['guard'];need(a['rc']==0 and 0<a['seconds']<g.WALL[mode]and a['peak_rss_kib']<g.RSS and a['min_host_kib']>=g.FLOOR and len(set(z['cpus']))==2 and z['as_bytes']==g.AS and z['file_bytes']==g.FILE and z['blocked_syscalls']==21 and z['socket_eperm_proofs']==3,'previous actual compact original resource custody')
 F=D/'ap3-dec28-cam-compact-crown-undenoised-draft-v1';U=D/'ap3-dec28-cam-compact-crown-undenoised-draft-v1-state'
 f2=(F/'artist-draft-optic-receipt.json',F/'camellia-japonica-AP3-f115-UNDENOISED-DRAFT.png',U/'artist-optical-guard.json');h2=('e010ad93987bc69cdfab33e286360a23aa68859594c95ae0dfe6bd546fd58362','335d373e90c875f656536c8d7fc6b3beaabf626e9dcadeb4472aa3abdfdbd025','2a2d33653dd097cd0fc47f72f2511e74b1862252bf34f0e359fd03e92bd9a1b7')
 for x,y in zip(f2,h2):pin(x,y)
 dr=json.loads(f2[0].read_text());dg=json.loads(f2[2].read_text())
 need(dr['native_source_sha256']==h[0]and dg['native_source_sha256']==h[0]and dr['pixel_sha256']==h2[1]and dg['pixel_sha256']==h2[1]and dg['optic_receipt_sha256']==h2[0]and dr['draft_undenoised']and dr['optical_review_pending'],'preserve previous actual artist-rejected draft')
 return dict(native=h,prior_artist_rejected_draft=h2)
def prior_peer(g):
 p=D/'guard_floral_dec28_cam_peer_limited_crown_cold_native.py';pin(p,'3dade9b8303de26ef2da56599669d2a6f18362f5d3d601bf4d28232b69e7ae74')
 spec=importlib.util.spec_from_file_location('actual_previous_peer',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);base=m.check()
 O=D/'ap3-dec28-cam-peer-limited-crown-cold-native-author-v1';S0=D/'ap3-dec28-cam-peer-limited-crown-cold-native-author-v1-state';R=D/'ap3-dec28-cam-peer-limited-crown-cold-native-reopen-v1';T=D/'ap3-dec28-cam-peer-limited-crown-cold-native-reopen-v1-state'
 f=(O/'camellia-japonica-AP3-dec28-peer-limited-crown-f115-artist-specimen.blend',O/'artist-specimen-receipt.json',S0/'artist-author-guard.json',R/'artist-specimen-reopen-receipt.json',T/'artist-reopen-guard.json')
 h=('eb994d42c36ebe3d5dc2a3e75e8feb52fdcadef18ff3da165f6afb26f5db24ff','fcbc25872fe908bfbb2526f9ce110bfb46e7be0cdfc8f4fe2e32f1a3e2e707db','0dcbf78715ca136f13bfa2d40d14aeef4792654431f4945583548dbb918548c6','f7a09094966cfbfdc4e53defd000ee220e866b7296b50b2a7e6ea8faca4536f2','3397fc7341bdb3b65e8122eefe476cd56aee954ec7a352041f5cd851805d5e17')
 for x,y in zip(f,h):pin(x,y)
 aa,ag,rr,rg=[json.loads(x.read_text())for x in f[1:]]
 need(m.same_scope(aa,base)and m.same_scope(rr,base)and rr['actual_cam_native_dual_root_attributes_exact']and aa['actual_cam_changed_native_source_readback']==rr['actual_cam_changed_native_source_readback'],'previous actual peer native/56 actor readback')
 need(aa['sha256']==rr['sha256']==ag['native_sha256']==rg['native_sha256']==h[0]and ag['native_receipt_sha256']==rg['native_receipt_sha256']==h[1]and rg['native_reopen_sha256']==h[3],'previous actual peer native lineage')
 for q,mode in ((ag,'author'),(rg,'reopen')):
  a=q['guard_proof'];z=a['guard'];need(a['rc']==0 and 0<a['seconds']<g.WALL[mode]and a['peak_rss_kib']<g.RSS and a['min_host_kib']>=g.FLOOR and len(set(z['cpus']))==2 and z['as_bytes']==g.AS and z['file_bytes']==g.FILE and z['blocked_syscalls']==21 and z['socket_eperm_proofs']==3,'previous actual peer original resource custody')
 F=D/'ap3-dec28-cam-peer-limited-crown-undenoised-draft-v1';U=D/'ap3-dec28-cam-peer-limited-crown-undenoised-draft-v1-state'
 f2=(F/'artist-draft-optic-receipt.json',F/'camellia-japonica-AP3-f115-UNDENOISED-DRAFT.png',U/'artist-optical-guard.json');h2=('47c8d4fa172afd6acfadd4e7ff6d4766fd450cc7759f7c5e3fc43253ce5beca3','c39270bc78d876c053fc1e65c350ca4171398e56b1f5920b5cadb4d98412cada','7e646d6d72978b3b92857d6cfae2ad0f0335822c0cd8287684bafbd8798f4138')
 for x,y in zip(f2,h2):pin(x,y)
 dr=json.loads(f2[0].read_text());dg=json.loads(f2[2].read_text())
 need(dr['native_source_sha256']==h[0]and dg['native_source_sha256']==h[0]and dr['pixel_sha256']==h2[1]and dg['pixel_sha256']==h2[1]and dg['optic_receipt_sha256']==h2[0]and dr['draft_undenoised']and dr['optical_review_pending'],'preserve previous actual artist-rejected draft')
 return dict(native=h,prior_artist_rejected_draft=h2)
def main():
 p=argparse.ArgumentParser();p.add_argument('--mode',choices=('author','reopen'),required=True);p.add_argument('--permit',required=True)
 for k in ('output','state'):p.add_argument('--'+k,type=Path,required=True)
 for k in ('input','receipt','author-guard'):p.add_argument('--'+k,type=Path)
 for k in ('input-sha256','receipt-sha256','author-guard-sha256'):p.add_argument('--'+k)
 a=p.parse_args()
 need(a.permit==('ROOT_COORDINATED_FLORAL_DEC28_CAM_PEER_CROWN_ROOT23_PERIDERM_AUTHOR_ONLY'if a.mode=='author'else 'ROOT_COORDINATED_FLORAL_DEC28_CAM_PEER_CROWN_ROOT23_PERIDERM_REOPEN_ONLY'),'one separate root permission')
 out=a.output.absolute();state=a.state.absolute()
 need(out.parent.resolve()==D and state.parent.resolve()==D and out!=state and not out.exists() and not state.exists() and not out.is_symlink() and not state.is_symlink(),'fresh disjoint candidate output/state required')
 b=check()
 spec=importlib.util.spec_from_file_location('dec28_cold_native_supervisor',S);g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
 need(g.NATIVE==N and g.NATIVE_SHA==N_SHA and g.AS==6*1024**3 and g.FILE==96*1024**2 and g.RSS==2800*1024 and g.FLOOR==4608*1024 and g.WALL=={'author':240,'reopen':150}and g.RAW==8*1024**2,'unchanged historical security/resource bounds')
 prior=prior_cam(g);prior2=prior_dual(g);prior3=prior_compact(g);prior4=prior_peer(g)
 with open('/tmp/anuxeve-native.lock','a')as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
  need(g.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=400*1024**2,'unchanged host/disk preflight floor')
  check();need(prior_cam(g)==prior and prior_dual(g)==prior2 and prior_compact(g)==prior3 and prior_peer(g)==prior4,'previous actual Cam runtime and dual-root custody unchanged');state.mkdir(mode=0o700)
  cmd=[str(N),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17']
  common=['--','--engine',str(E),'--manifest',str(M),'--manifest-sha256',M_SHA,'--artist-contract',str(C),'--artist-contract-sha256',C_SHA,'--root-proof',str(Q),'--baseline-proof',str(B)]
  if a.mode=='author':
   need(not any((a.input,a.receipt,a.author_guard,a.input_sha256,a.receipt_sha256,a.author_guard_sha256)),'fresh cold author only')
   cmd+=['--python',str(A)]+common+['--species',SPECIES,'--output',str(out)]
  else:
   need(all((a.input,a.receipt,a.author_guard,a.input_sha256,a.receipt_sha256,a.author_guard_sha256)),'exact new cold author binding')
   for x,h in ((a.input,a.input_sha256),(a.receipt,a.receipt_sha256),(a.author_guard,a.author_guard_sha256)):pin(x,h)
   r=json.loads(a.receipt.read_text());ag=json.loads(a.author_guard.read_text())
   need(same_scope(r,b)and r['sha256']==ag['native_sha256']==a.input_sha256 and ag['native_receipt_sha256']==a.receipt_sha256 and ag['scope']=='distinct Dec28 Cam peer crown root23 periderm author; no lifecycle master' and ag['native_runtime_sha256']==N_SHA and ag['source_manifest_sha256']==M_SHA and ag['artist_source_contract_sha256']==C_SHA and ag['candidate_source_proof_sha256']==Q_SHA,'new cold author authenticity')
   cmd+=['--python',str(V)]+common+['--input',str(a.input),'--input-sha256',a.input_sha256,'--receipt',str(a.receipt),'--receipt-sha256',a.receipt_sha256]
  try:r,proof=g.run(cmd,a.mode,state)
  finally:check();need(prior_cam(g)==prior and prior_dual(g)==prior2 and prior_compact(g)==prior3 and prior_peer(g)==prior4,'previous actual Cam runtime and dual-root custody unchanged')
  need(same_scope(r,b),'actual independent candidate readback mismatch')
  d=dict(species=SPECIES,source_manifest_sha256=M_SHA,artist_source_contract_sha256=C_SHA,candidate_source_proof_sha256=Q_SHA,baseline_native_author_receipt_sha256=B_SHA,native_runtime_sha256=N_SHA,guard_proof=proof)
  if a.mode=='author':
   f=out/(SPECIES+'-AP3-dec28-peer-crown-root23-periderm-f115-artist-specimen.blend');rr=out/'artist-specimen-receipt.json'
   need(set(x.name for x in out.iterdir())=={f.name,rr.name}and 0<f.stat().st_size<g.FILE and json.loads(rr.read_text())==r and r['sha256']==sha(f)and r['size_bytes']==f.stat().st_size,'actual new native author bytes')
   need(r['actual_visible_source_site_count']==55 and r['actual_upper_count']==41 and r['root_transition_source_proof_sha256']==Q_SHA and r['baseline_native_author_receipt_sha256']==B_SHA,'unchanged living source actor scope')
   d.update(native_sha256=sha(f),native_receipt_sha256=sha(rr),scope='distinct Dec28 Cam peer crown root23 periderm author; no lifecycle master')
  else:
   for x,h in ((a.input,a.input_sha256),(a.receipt,a.receipt_sha256),(a.author_guard,a.author_guard_sha256)):pin(x,h)
   need(r['sha256']==a.input_sha256 and r['actual_cam_native_dual_root_attributes_exact'] and len(r['actual_source_site_ids'])==55 and r['actual_cam_changed_native_source_readback']==json.loads(a.receipt.read_text())['actual_cam_changed_native_source_readback'],'independent exact actor/native scope')
   out.mkdir(mode=0o700);rr=out/'artist-specimen-reopen-receipt.json';rr.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
   d.update(native_sha256=a.input_sha256,native_receipt_sha256=a.receipt_sha256,native_reopen_sha256=sha(rr),scope='distinct Dec28 Cam peer crown root23 periderm independent reopen; no art acceptance')
  rec=state/('artist-author-guard.json'if a.mode=='author'else 'artist-reopen-guard.json')
  rec.write_text(json.dumps(d,indent=2,sort_keys=True)+'\n')
  print('SEALED_DEC28_CAM_PEER_CROWN_ROOT23_PERIDERM_COLD '+json.dumps(d),flush=True)
if __name__=='__main__':main()
