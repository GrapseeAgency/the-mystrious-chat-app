"""One honest un-denoised geometry scout on a distinct future Cam candidate.
No denoiser substitution, source save, camera/scale/light change or quality claim.
"""
import bpy,argparse,hashlib,json,sys,struct
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('input','receipt','output','artist-contract'):p.add_argument('--'+k,type=Path,required=True)
for k in ('input-sha256','receipt-sha256','artist-contract-sha256'):p.add_argument('--'+k,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert a.input_sha256!='2d7e1faa6427c98f8f7b5e9d210e7621b583635d47c8b181f86e02e38abbbdcb','failed native optic remains closed; not a retry'
assert not a.output.exists() and sha(a.input)==a.input_sha256 and sha(a.receipt)==a.receipt_sha256 and sha(a.artist_contract)==a.artist_contract_sha256
artist_contract=json.loads(a.artist_contract.read_text());assert artist_contract['compact_source_sha256'][Path(__file__).name]==sha(Path(__file__))
r=json.loads(a.receipt.read_text());assert r['sha256']==a.input_sha256 and r['source_frame']==115 and r['not_whole_tree_master'] and r['artist_source_contract_sha256']==a.artist_contract_sha256
bpy.ops.wm.open_mainfile(filepath=str(a.input));s=bpy.context.scene
assert s.frame_current==115 and s['not_whole_tree_master'] and s['source_manifest_sha256']==r['source_manifest_sha256'] and s['artist_source_contract_sha256']==a.artist_contract_sha256
assert s.camera and s.camera.data.lens==43 and s.camera.data.sensor_height==24 and (s.render.resolution_x,s.render.resolution_y)==(384,682)
fit=json.loads(s.camera['actual_f115_comparable_portrait_fit'])
assert fit==r['actual_f115_artist_portrait_fit']
assert fit['location']==[0.861125111579895,-2.699949026107788,0.9590566158294678] and fit['target']==[0.052897002547979355,0.08035542070865631,0.47411972284317017]
assert s.render.engine=='CYCLES' and s.cycles.device=='CPU' and s.cycles.samples==24
assert s.cycles.use_denoising,'explicitly distinct draft only'
# OIDN is unavailable in this pinned new runtime; disable only offline path.
# Fail closed rather than change artist compositing if an actual denoise node exists.
assert not (s.use_nodes and s.node_tree and any(n.bl_idname=='CompositorNodeDenoise' for n in s.node_tree.nodes))
s.cycles.use_denoising=False
assert not s.cycles.use_denoising
a.output.mkdir(parents=True,exist_ok=False);target=a.output/(r['species']+'-AP3-f115-UNDENOISED-DRAFT.png')
s.render.filepath=str(target);s.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True)
assert target.is_file() and target.stat().st_size>1000 and target.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n'
assert struct.unpack('>II',target.read_bytes()[16:24])==(384,682)
assert sha(a.input)==a.input_sha256
receipt={'species':r['species'],'source_frame':115,'artist_source_contract_sha256':a.artist_contract_sha256,'native_source_sha256':a.input_sha256,'native_receipt_sha256':a.receipt_sha256,'pixel_sha256':sha(target),'pixel_bytes':target.stat().st_size,'dimensions':[384,682],'source_camera_fit':fit,'not_full_lifecycle_master':True,'optical_review_pending':True,'draft_undenoised':True,'samples':24,'identical_denoised_optic_claim':False}
(a.output/'artist-draft-optic-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print('NATIVE_AP3_ARTIST_OPTIC_DRAFT_RENDERED',json.dumps(receipt),flush=True)
