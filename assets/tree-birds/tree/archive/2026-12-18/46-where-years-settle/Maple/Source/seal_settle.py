"""Seal the source-only edition with native age and exact protected optics receipts."""
import json,hashlib,sys
from pathlib import Path
r,receipt=map(Path,sys.argv[1:]);M=r/'SHA256SUMS';C=r/'checks';m=r/'Maple-Where-Years-Settle.blend'
r0=lambda k:json.loads((C/k).read_text())
H=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert not M.exists() and not receipt.exists() and not (r/'README.md').exists()
base='d206151efa2dda24c0ddd7b582854d541d3d1a5ede8923d30545058c9d2fb77f';h=H(m)
a,z,l,t,o=map(r0,('archive.json','settled-age-readback.json','lifecycle-readback.json','unchanged-lineage.json','matched-optics.json'))
assert a['archive_sha256']==z['editable_sha256']==l['editable_sha256']==t['editable_sha256']==h
assert t['parent_sha256']==z['parent_sha256']==base and z['physical_litter_group_preserved'] and z['retained_actors']==12 and z['unchanged_dormant_prototypes']==19
assert t['original_objects_geometry_and_existing_animation_exact'] and t['original_camera_count']==72 and t['original_geometry_graph_count']==116 and l['mature_phone_camera_matrix_max_delta']==0.
p=o['matched_views'];assert o['role']=='after'and set(p)=={'winter-orchard','winter-detail','winter-phone','young-winter','summer-control'}
assert p['summer-control']['exact_pixels'] and all(v['before']['master_sha256']==base and v['after']['master_sha256']==h for v in p.values())
assert z['native_ages']['3004']['landed']==16017 and z['native_ages']['3004']['eligible_weathered']>1000
(C/'portable-privacy.json').write_text(json.dumps(dict(editable_sha256=h,native_uncompressed_sha256=a['native_uncompressed_sha256'],native_host_paths_found=0,contains_review_media=False),indent=2)+'\n')
table='\n'.join('| %s | %s | %.2f |'%(k.title(),q['frame'],q['root_ring_diameter_mm'])for k,q in l['ages_and_four_adult_seasons'].items())
(r/'README.md').write_text(f"""# Maple | Where Years Settle

Old maple blades break at their thin margins before their stronger ribs. This edition adds that ragged edge to the same already-fallen leaves, so patches of grass show through the winter litter while the fresh paper remains whole. It follows the original landed days, shelter and vein map instead of repainting the whole floor. The original stored meshes, leaf counts, landing and release tracks, weathered footprint, annual lighting, and living canopy are untouched.

Native Blender matching found **{p['winter-orchard']['changed_rgb_over_4']:,}** changed pixels in the winter orchard ground, **{p['winter-detail']['changed_rgb_over_4']:,}** in a fixed ground inspection view, and **{p['winter-phone']['changed_rgb_over_4']:,}** in the original portrait. The younger winter comparison changes **{p['young-winter']['changed_rgb_over_4']:,}** pixels on its own ground; the mature summer image is pixel-identical. These are camera pixel counts, not a census of tears, leaves, or microbes. No new leaf or terrain geometry was saved.

Reopen read **{z['point_time_observations']:,}** native point/date observations, with **16,017** inherited landed leaves at the mature winter sample. The original dormant drying clock also makes the 1,796 tiny inherited summer remnants in the sampled scene bypass the new treatment exactly. The early-age surface is exact until its old timing qualifies. The same two source strips, **{t['original_mesh_data_for_objects']:,}** original mesh objects, **{t['original_animation_keys']:,}** existing keys, original **{t['original_geometry_graph_count']}** node groups and **72** cameras are unchanged. The same tree still measures:

| State | Original source frame | Root ring diameter (mm) |
|---|---:|---:|
{table}

[Field hyperspectral work on naturally decomposing litter](https://www.mdpi.com/2072-4292/14/2/370) reports changes within leaf surfaces as they weather; [temperate forest gap and understorey field experiments](https://www.iae.cas.cn/fem/lwzz/202306/W020230701706934919671.pdf#page=5) observe leaf fragmentation during breakdown. This selective edge treatment is an artistic biological cue, not a measured decomposition rate. Native sampled proof does not establish continuous film playback or device behaviour.

[Published Threads Before the Wind parent](https://github.com/GrapseeAgency/the-mystrious-chat-app/commit/f2f81faea8b959cba54d63a1c2e81107a5a75a88), SHA-256 {base}. Exact new editable SHA-256 {h}. [Readback](checks/settled-age-readback.json) · [Matched fixed views](checks/matched-optics.json) · [Same-tree lifecycle](checks/lifecycle-readback.json) · [Exact original lineage](checks/unchanged-lineage.json) · [Reproduce](Source/REPRODUCE.md).
""",encoding='utf8')
private=tuple(b'/'+k+b'/'for k in (b'workspace',b'home/agent',b'dev/shm',b'tmp',b'mnt/data',b'Users',b'var/tmp'))+(b'lib'+b'file_',b'ccar'+b'env_')
files=sorted(q for q in r.rglob('*')if q.is_file());assert all(q.suffix in ('.blend','.py','.json','.md')for q in files)
for q in files:
 if q!=m:assert not any(v in q.read_bytes()for v in private),q.name
with M.open('x')as f:f.write(''.join(f'{H(q)}  {q.relative_to(r).as_posix()}\n'for q in files))
rows=[]
for q in sorted(files+[M]):
 N=q.stat().st_size;g=hashlib.sha1(('blob '+str(N)+'\0').encode())
 with q.open('rb')as p:
  for b in iter(lambda:p.read(1048576),b''):g.update(b)
 rows.append(dict(path=q.relative_to(r).as_posix(),bytes=N,sha256=H(q),git_blob=g.hexdigest()))
j=dict(members=len(rows),bytes=sum(q['bytes']for q in rows),manifest_sha256=H(M),editable_sha256=h,decoded_sha256=a['native_uncompressed_sha256'],
       parent_commit='f2f81faea8b959cba54d63a1c2e81107a5a75a88',parent_sha256=base,contains_review_media=False,files=rows)
with receipt.open('x')as f:json.dump(j,f,ensure_ascii=False,indent=2);f.write('\n')
print('SEALED YEARS SETTLE',j['members'],j['bytes'],H(M),H(receipt),[q for q in rows if q['path'].endswith('.blend')],flush=True)
