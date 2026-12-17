"""Seal only exact editable source and Blender evidence receipts, never the review photos."""
from pathlib import Path
import hashlib,json,sys
r,receipt=map(Path,sys.argv[1:]);C=r/'checks';man=r/'SHA256SUMS';m=r/'Maple-Threads-Before-the-Wind.blend'
H=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
j=lambda p:json.loads((C/p).read_text())
assert not (r/'README.md').exists() and not man.exists() and not receipt.exists()
a,s,q,w,x=map(j,('archive.json','native-wing-rib.json','lifecycle-readback.json','unchanged-lineage.json','matched-optics.json'));s0='8543e4de4adbb2b559628827b6fc8df01462bcbbcb1c9945f9cf4a6e4c9704c3';h=H(m)
assert h==a['archive_sha256']==s['editable_sha256']==q['editable_sha256']==w['editable_sha256']
assert s0==w['parent_sha256']==s['parent_sha256'] and s['clock_phase_checks']==2160 and s['exact_no_tint_release_and_landing_checks']==720 and len(s['exact_wings'])==90
assert w['original_camera_count']==72 and w['original_geometry_graph_count']==115 and q['mature_phone_camera_matrix_max_delta']==0.
p=x['native_matched_poses'];assert set(p)=={'fresh','fresh_oblique','ripening','flight'} and x['role']=='after'
assert p['ripening']['exact_pixel_match'] and p['flight']['exact_pixel_match']
for f,b in p.items():assert b['before']['source_sha256']==s0 and b['after']['source_sha256']==h
(C/'portable-privacy.json').write_text(json.dumps(dict(editable_sha256=h,decoded_sha256=a['native_uncompressed_sha256'],native_host_paths_found=0,contains_review_media=False),indent=2)+'\n')
table='\n'.join('| %s | %s | %.2f |'%(k.title(),x['frame'],x['root_ring_diameter_mm'])for k,x in q['ages_and_four_adult_seasons'].items())
(r/'README.md').write_text(f"""# Maple | Threads Before the Wind

The small raised ridge of a growing samara now takes some of its colour from the living membrane beside it, so it doesn't read like a separate dry edge attached to fresh tissue. As each existing wing hardens, its original dry rib returns. The membrane, nutlet, veins and surface relief remain as originally modelled. This is an optical detail of one same Japanese maple, not a new fruit count, motion, or an exact field reconstruction.

The native edit retains the existing growth dates, folded shape, pedicel attachment, wind and all flight/landing paths. Readback checked all **90** existing wing halves over **four** native yearly starts and confirmed **720** no-tint release and touchdown checks. Fixed authored close-ups reproduce a change in **{p['fresh']['within_fruit_crop_above_five_rgb_px']:,}** pixels inside the matched fruit region and **{p['fresh_oblique']['within_fruit_crop_above_five_rgb_px']:,}** in the original oblique view. The ripe still and the in-flight still rendered **pixel-identically**. These counts measure the sampled images, not the number of organs.

Same root and two original source strips, with all **{w['original_mesh_data_for_objects']:,}** existing mesh objects, **{w['original_animation_keys']:,}** existing animation keys, and **72** cameras reverified. The previously published autumn pigment remains intact.

| State | Original native source frame | Root ring diameter (mm) |
|---|---:|---:|
{table}

[Oregon State University Landscape Plants](https://landscapeplants.oregonstate.edu/plants/acer-palmatum) records paired Japanese maple fruit ripening in early fall; the [Royal Horticultural Society](https://www.rhs.org.uk/plants/225/acer-palmatum/details) describes naturally variable red or green winged fruits. This visual treatment follows the colours already authored on the same tree.

[Published Under the Scarlet baseline](https://github.com/GrapseeAgency/the-mystrious-chat-app/commit/9651710f2bfd3d97660fbe8a6a27b410e61a8e65) SHA-256 {s0}. Exact new editable {h}. [Native fruit](checks/native-wing-rib.json) · [Matched optics](checks/matched-optics.json) · [Same tree and seasons](checks/lifecycle-readback.json) · [Lineage](checks/unchanged-lineage.json) · [Reproduce](Source/REPRODUCE.md). Sampled native Blender evidence, not continuous motion revalidation or an installed phone test.
""",encoding='utf8')
private=tuple(b'/'+z+b'/' for z in (b'workspace',b'home/agent',b'dev/shm',b'tmp',b'mnt/data',b'Users',b'var/tmp'))+(b'lib'+b'file_',b'ccar'+b'env_')
files=sorted(p for p in r.rglob('*')if p.is_file());assert all(p.suffix in ('.blend','.py','.md','.json')for p in files)
for p in files:
 if p!=m:assert not any(v in p.read_bytes()for v in private),p.name
with man.open('x')as f:f.write(''.join(f'{H(p)}  {p.relative_to(r).as_posix()}\n'for p in files))
rows=[]
for p in sorted(files+[man]):
 N=p.stat().st_size;g=hashlib.sha1(('blob '+str(N)+'\0').encode())
 with p.open('rb')as z:
  for b in iter(lambda:z.read(1048576),b''):g.update(b)
 rows.append(dict(path=p.relative_to(r).as_posix(),bytes=N,sha256=H(p),git_blob=g.hexdigest()))
report=dict(members=len(rows),bytes=sum(x['bytes']for x in rows),manifest_sha256=H(man),editable_sha256=h,decoded_sha256=a['native_uncompressed_sha256'],
            parent_commit='9651710f2bfd3d97660fbe8a6a27b410e61a8e65',parent_sha256=s0,contains_review_media=False,files=rows)
with receipt.open('x')as f:json.dump(report,f,indent=2,ensure_ascii=False);f.write('\n')
print('SEALED WING TISSUE',report['members'],report['bytes'],H(man),H(receipt),[q for q in rows if q['path'].endswith('.blend')],flush=True)
