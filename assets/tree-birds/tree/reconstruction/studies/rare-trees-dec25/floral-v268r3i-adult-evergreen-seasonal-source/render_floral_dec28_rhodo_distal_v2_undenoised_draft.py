"""One honest un-denoised geometry scout on a actual independently reopened juvenile Rhodo distal V2 candidate.
No denoiser substitution, source save, camera/scale/light change or quality claim.
"""
import bpy,argparse,hashlib,json,sys,struct
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('input','receipt','output','artist-contract'):p.add_argument('--'+k,type=Path,required=True)
for k in ('input-sha256','receipt-sha256','artist-contract-sha256'):p.add_argument('--'+k,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert a.input_sha256=='b2e46008224fa07f04d21eb6ade5b2bbcaf427b57941805f2df83aa32103e260','only actual verified expressive Rhodo candidate; not the failed Cam optic'
assert not a.output.exists() and sha(a.input)==a.input_sha256 and sha(a.receipt)==a.receipt_sha256 and sha(a.artist_contract)==a.artist_contract_sha256
artist_contract=json.loads(a.artist_contract.read_text());assert a.artist_contract_sha256=='e71033314975acc9e97c33a7a154890f853433d9563a599b9dff63b284e57a22' and artist_contract['actual_composed_source_proof_sha256']=='07940ade3f06808a48bc9ac7a49c404670a63d68813a86d79f1ecca0f2a86658' # renderer independently pinned by separate optic guard; unchanged author contract
r=json.loads(a.receipt.read_text());assert r['sha256']==a.input_sha256 and r['source_frame']==115 and r['not_whole_tree_master'] and r['artist_source_contract_sha256']==a.artist_contract_sha256
bpy.ops.wm.open_mainfile(filepath=str(a.input));s=bpy.context.scene
assert s.frame_current==115 and s['not_whole_tree_master'] and s['source_manifest_sha256']==r['source_manifest_sha256'] and s['artist_source_contract_sha256']==a.artist_contract_sha256
assert s.camera and s.camera.data.lens==43 and s.camera.data.sensor_height==24 and (s.render.resolution_x,s.render.resolution_y)==(384,682)
fit=json.loads(s.camera['actual_f115_comparable_portrait_fit'])
assert fit==r['actual_f115_artist_portrait_fit']
assert fit['location']==[1.0699567794799805,-3.410613775253296,1.337092399597168] and fit['target']==[0.01563059166073799,0.21626803278923035,0.7044966220855713]
assert s.render.engine=='CYCLES' and s.cycles.device=='CPU' and s.cycles.samples==24
assert s.cycles.use_denoising,'explicitly distinct draft only'
# OIDN is unavailable in this pinned new runtime; disable only offline path.
# Fail closed rather than change artist compositing if an actual denoise node exists.
assert not (s.use_nodes and s.node_tree and any(n.bl_idname=='CompositorNodeDenoise' for n in s.node_tree.nodes))
s.cycles.use_denoising=False
assert not s.cycles.use_denoising
a.output.mkdir(parents=True,exist_ok=False);target=a.output/(r['species']+'-AP3-f115-DISTAL-V2-UNDENOISED-DRAFT.png')
s.render.filepath=str(target);s.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True)
assert target.is_file() and target.stat().st_size>1000 and target.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n'
assert struct.unpack('>II',target.read_bytes()[16:24])==(384,682)
assert sha(a.input)==a.input_sha256
receipt={'species':r['species'],'source_frame':115,'artist_source_contract_sha256':a.artist_contract_sha256,'native_source_sha256':a.input_sha256,'native_receipt_sha256':a.receipt_sha256,'pixel_sha256':sha(target),'pixel_bytes':target.stat().st_size,'dimensions':[384,682],'source_camera_fit':fit,'not_full_lifecycle_master':True,'optical_review_pending':True,'draft_undenoised':True,'samples':24,'identical_denoised_optic_claim':False}
(a.output/'artist-draft-optic-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print('NATIVE_AP3_RHODO_DISTAL_V2_ARTIST_OPTIC_DRAFT_RENDERED',json.dumps(receipt),flush=True)
