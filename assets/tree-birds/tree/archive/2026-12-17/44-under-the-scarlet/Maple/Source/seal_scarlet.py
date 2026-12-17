"""Package only the exact editable and source checks; rendering media remain separate."""
from pathlib import Path
import json,hashlib,sys
r,j=map(Path,sys.argv[1:]);C=r/'checks';M=r/'SHA256SUMS';m=r/'Maple-Under-the-Scarlet.blend';read=lambda f:json.loads((C/f).read_text())
H=lambda f:hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
assert not M.exists() and not j.exists() and not (r/'README.md').exists()
p='1f5be5c356d74f451015cd70989f145d77b9161ab8c043fc9020de8841458f78';h=H(m)
v,s,l,g,o=map(read,('archive.json','native-shelter.json','unchanged-lineage.json','lifecycle-readback.json','autumn-optics.json'))
assert h==v['archive_sha256']==s['editable_sha256']==l['editable_sha256']==g['editable_sha256'] and p==s['parent_sha256']==l['parent_sha256']
assert s['weathered_litter_mat_untouched'] and s['historical_datablock_lamina_untouched'] and len(s['native_object_slot_binding_exact'])==19 and sum(x['exact_station_count']for x in s['exact_registered_leaf_station_attributes'].values())==49633
assert l['original_camera_count']==72 and l['original_objects_geometry_and_existing_animation_exact'] and g['mature_phone_camera_matrix_max_delta']==0.
q={(x['frame'],x['optic']):x for x in o['matched_pairs']}
assert all(x['before']['source_sha256']==p and x['after']['source_sha256']==h and x['original_framing_exact']for x in q.values())
assert all(k in q for k in ((812,'orchard'),(2957,'orchard'),(2972,'orchard'),(2972,'phone'),(2897,'orchard'),(3004,'orchard')))
controls=[q[(f,'orchard')] for f in (2897,3004)]
assert all(x['fraction_over_threshold_4']<=.0005 for x in controls)
assert q[(812,'orchard')]['changed_pixels_over_threshold_4']>20
(C/'portable-privacy.json').write_text(json.dumps(dict(editable_sha256=h,decoded_native_sha256=v['native_uncompressed_sha256'],native_host_paths_found=0,contains_review_media=False),indent=2)+'\n')
og=q[(2972,'orchard')];pg=q[(2972,'phone')]
table='\n'.join('| %s | %s | %.2f |'%(k.title(),x['frame'],x['root_ring_diameter_mm']) for k,x in g['ages_and_four_adult_seasons'].items())
summer_winter='The summer and bare-winter controls match pixel-for-pixel.'if all(x['pixel_arrays_exact']for x in controls)else 'Both offseason controls stay within the recorded near-zero optical comparison tolerance.'
(r/'README.md').write_text(f"""# Maple | Under the Scarlet

The same maple keeps its scarlet upper branches. Interior leaves linger in olive and amber before catching up. Their shelter estimate is derived from the original leaf seats and original sun direction, so the appearance follows a leaf, not a screen mask. This supplements the existing leaf veins and branch colour; it does not change the original lighting, foliage shape, geometry, wind, leaf/fruit release clocks or the dry litter material.

The paint update runs on the 19 live leaf prototypes whose existing geometry modifier substitutes the evaluated lamina, leaving their separate historical mesh fallback untouched. The change is visible in a younger autumn (f812) and the mature colour turn (f2957 and f2972). In native matched f2972 stills, **{og['previously_red_now_gold_or_olive_px']:,}** previously red orchard pixels and **{pg['previously_red_now_gold_or_olive_px']:,}** previously red portrait pixels read gold or olive; **{og['previously_red_still_red_px']:,}** and **{pg['previously_red_still_red_px']:,}** retain red. These are fixed camera-region hue bands, not counts of leaves. {summer_winter} The final stored source frame f3120 already enters the next original colour onset; the new gate there is below 5% of its cap. This is sampled native Blender proof, not a new continuous film or a live device test.

Native readback reverified **49,633** original leaf-station assignments. The independent stored lineage retains **{l['original_mesh_data_for_objects']:,}** original mesh objects, **{l['original_animation_keys']:,}** earlier animation keys, **{l['original_geometry_graph_count']}** original node-group topologies, and **72** cameras. Same root, two original source strips, and fixed mature portrait framing:

| State | Native source frame | Inner basal ring diameter (mm) |
|---|---:|---:|
{table}

A [daily in situ Japanese-maple study](https://pmc.ncbi.nlm.nih.gov/articles/PMC10608717/) documents sequential pigment changes, and a [Japanese-maple pigment study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8955597/) compares green, partially red and red leaves during autumn. A [study of companion species Acer japonicum](https://pmc.ncbi.nlm.nih.gov/articles/PMC9650427/) describes differences between exposed and inner foliage. These inform the artistic distinction; the proxy is not a calibrated light or ecological simulation.

Parent: [In Its Own Time on Anuxeve main](https://github.com/GrapseeAgency/the-mystrious-chat-app/commit/fadde8e7721ccdb5539ad62667614dfafbe3fe0c), SHA-256 {p}. New exact editable SHA-256 {h}. [Native fields](checks/native-shelter.json) · [Matched optics](checks/autumn-optics.json) · [Same-root lifecycle](checks/lifecycle-readback.json) · [Original lineage](checks/unchanged-lineage.json) · [Reproduce](Source/REPRODUCE.md) · [Checksums](SHA256SUMS).
""",encoding='utf8')
private=tuple(b'/'+k+b'/' for k in (b'workspace',b'home/agent',b'dev/shm',b'tmp',b'mnt/data',b'Users',b'var/tmp'))+(b'lib'+b'file_',b'ccar'+b'env_')
files=sorted(x for x in r.rglob('*')if x.is_file());assert all(x.suffix in ('.blend','.json','.py','.md')for x in files)
for x in files:
 if x.suffix!='.blend':assert not any(z in x.read_bytes()for z in private),x.name
with M.open('x')as f:f.write(''.join(f'{H(x)}  {x.relative_to(r).as_posix()}\n'for x in files))
rows=[]
for x in sorted(files+[M]):
 b=x.stat().st_size;k=hashlib.sha1(('blob '+str(b)+'\0').encode())
 with x.open('rb')as q:
  for e in iter(lambda:q.read(1024*1024),b''):k.update(e)
 rows.append(dict(path=x.relative_to(r).as_posix(),bytes=b,sha256=H(x),git_blob=k.hexdigest()))
R=dict(members=len(rows),bytes=sum(x['bytes']for x in rows),manifest_sha256=H(M),editable_sha256=h,decoded_sha256=v['native_uncompressed_sha256'],parent_commit='fadde8e7721ccdb5539ad62667614dfafbe3fe0c',parent_sha256=p,contains_review_media=False,files=rows)
with j.open('x')as f:json.dump(R,f,indent=2,ensure_ascii=False);f.write('\n')
print('SCARLET SEALED',R['members'],R['bytes'],R['manifest_sha256'],H(j),[x for x in rows if x['path'].endswith('.blend')],flush=True)
