"""Seal exact source owner offset plan from actual-source-bound pure proof.
The existing visible curves/shoot seats remain original source IDs. Exact
body shape-key offsets are shared only if exactly identical. Pure JSON;
no native, binary transfer or actual success claim.
"""
import argparse,hashlib,json,pathlib,math
D=pathlib.Path(__file__).resolve().parent
PINS={'camellia-japonica':('camellia-v24731-coupled-collar-proof-compact.json','b5737f8233aacd89a90755d68dd66a532e04a49cb5128513cccaff9c391df86d'),
'rhododendron-arboreum':('rhododendron-v24731-coupled-collar-proof-compact.json','c526fda4008800ad415cb51120668aea33da4b9a20707e96a1c4e3a8ff9cdd37')}
canon=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'))
digest=lambda v:hashlib.sha256(canon(v).encode()).hexdigest()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def seal(slug):
 name,h=PINS[slug];source=D/name;assert sha(source)==h;proof=json.loads(source.read_text())
 axis_rows=proof['source_owner_translation_exact_body_key_tracks']
 expected_axes=122 if slug.startswith('cam')else 206
 expected_curves=65 if slug.startswith('cam')else 145
 expected_sites=79 if slug.startswith('cam')else 83
 assert proof['species']==slug and len(axis_rows)==proof['source_existing_visible_actors_needing_true_owner_translation_axes']==expected_axes and proof['source_actual_visible_minor_curves_needing_original_owner_translation']==expected_curves and proof['source_actual_visible_original_shoot_sites_needing_owner_translation']==expected_sites
 # Last source age is already mature. Values below 1e-12 represent
 # arithmetic residual of the original exact metric source anchor;
 # canonical zero prevents spurious nonzero mature translations.
 groups={};axes={};sites={};curves=[]
 frames=None
 for row in axis_rows:
  aid=row['source_axis'];assert aid not in axes
  raw=row['body_shape_key_frames'];track=[(f,tuple(0. if abs(v)<1e-12 else v for v in p))for f,p in raw]
  fs=[f for f,p in track];assert fs==sorted(set(fs)) and fs[0]==1 and fs[-1]==720
  if frames is None:frames=fs
  assert frames==fs and all(p==(0.,0.,0.)for f,p in track if f>=365)
  assert max(math.dist(p,q)for (f,p),(g,q)in zip(raw,track))<2e-12
  token=digest(track)
  if token not in groups:groups[token]={'rows':track,'source_axis_ids':[]}
  assert groups[token]['rows']==track;groups[token]['source_axis_ids'].append(aid);axes[aid]=token
  if row['actual_original_visible_minor_curve']:curves.append(aid)
  for i in row['actual_original_visible_site_ids']:
   assert i not in sites;sites[i]=dict(source_axis=aid,owner_track_sha256=token)
 assert len(curves)==expected_curves and len(sites)==expected_sites
 return dict(species=slug,scope='Source-only true owner translation for existing visible original actors. All native curve control points/local shoot seats, old branch/leaf/flower clocks, original adult exact final world poses preserved. Independent native physical readback still required.',source_coupled_radial_proof_sha256=h,exact_original_body_shape_frame_keys=frames,source_original_owner_axis_groups=groups,source_original_visible_minor_curve_axis_ids=curves,source_original_visible_owner_axes=axes,source_original_visible_shoot_site_ids=sites,source_exact_mature_zero_translation=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--species',choices=tuple(PINS),required=True);p.add_argument('--output',required=True);a=p.parse_args()
 path=pathlib.Path(a.output);assert not path.exists();doc=seal(a.species)
 with path.open('x')as f:f.write(canon(doc)+'\n')
 print(a.species,'exact source owner axis ledger',len(doc['source_original_owner_axis_groups']),'unique real shape translation groups',path.stat().st_size,sha(path))
