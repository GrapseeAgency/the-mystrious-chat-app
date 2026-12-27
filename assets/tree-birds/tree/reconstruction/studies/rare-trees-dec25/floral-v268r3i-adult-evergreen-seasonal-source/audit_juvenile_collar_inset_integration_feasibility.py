"""Exact candidate compact topology/field/clock feasibility, 3 source dates.
No native author or full metric-cache producer. See independent contact proof.
"""
import json,hashlib,sys,struct,math
from pathlib import Path
from juvenile_collar_inset_candidate import COLLARS,HELD,SAMPLED_FRAMES,topology,topology_proof,apply_points,apply_point_field
A=Path(__file__).parent;E=A/'ap3-integrated-engine-source';sys.path.insert(0,str(E))
from plant_graph import graph,reach_frame,source_mounted_tracks
from vascular_skin_final import Skin
from juvenile_emergence_surface import emergence_fields
from camellia_wood_surface import camellia_collar_fields
from animation_plan import scale_rows,branch_rows,upper_individual_leaf_rows,pioneer_rows,foliage_rows
def sha(x):return hashlib.sha256(x).hexdigest()
def js(x):return sha(json.dumps(x,sort_keys=True,separators=(',',':')).encode())
def xyz32(x):return sha(b''.join(struct.pack('<fff',*v)for v in x))
fixture=A/'ap3-collar-inset-f115-feasibility.json';proof=A/'ap3-collar-inset-juvenile-dates-proof.json'
F=json.loads(fixture.read_text());P=json.loads(proof.read_text())
def run(slug):
 cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug);N=len(skin.descriptors)
 old={'faces_sha256':js(skin.faces),'descriptors_sha256':js(skin.descriptors),'site_records_sha256':js(sites),'axis_records_sha256':js([vars(a)for a in axes])}
 plan=topology(skin);top=topology_proof(plan)
 sample=next(s for s in P['species']if s['species']==slug);assert set(COLLARS[slug])==set(sample['sampled_pass_axes'])
 cands={q['axis']:q['candidate']for s in F['species']if s['species']==slug for q in s['candidates']}
 for i,v in COLLARS[slug].items():
  c=cands[i];assert tuple(c[k]for k in ('fz','fa','center'))==v
 # Original full graph records preserve every site birth, phase, allocation,
 # station and original axis arc, not only the currently visible actors.
 tracks=source_mounted_tracks(skin,axes,sites,slug,SAMPLED_FRAMES)
 clock=hashlib.sha256()
 visible=[]
 for i,s in enumerate(sites):
  kind='upper'if s.get('individual_upper')else 'pioneer'if s.get('interim')else 'foliage'
  rows=scale_rows(upper_individual_leaf_rows(s)if kind=='upper'else pioneer_rows(s)if kind=='pioneer'else foliage_rows(s))
  # The original upper/pioneer/evergreen leaf scale clock is keyed identically
  # for every original station; the full graph records cover additional organ
  # birth/flower/fruit data, and exact AP3 animation modules are separately pinned.
  clock.update(json.dumps((i,kind,rows),separators=(',',':')).encode());clock.update(b'\n')
 for i in skin.plans:
  clock.update(json.dumps(('axis',i,branch_rows(axes[i])),separators=(',',':')).encode());clock.update(b'\n')
 # Point fields from actual compact author; interpolate only parent skin.
 birth=[float(reach_frame(axes[i],skin.plans[i]['us'][k]))for i,k,j in skin.descriptors]
 w,born,distal,_=emergence_fields(skin)
 fields={'source_axis_id':([i for i,k,j in skin.descriptors],'SOURCE_AXIS_ID'),'living_tissue_birth':(birth,'FLOAT'),'juvenile_emerging_collar':(w,'FLOAT'),'juvenile_branch_birth':(born,'FLOAT'),'juvenile_distal_tissue':(distal,'FLOAT')}
 if slug.startswith('cam'):
  c,t,_=camellia_collar_fields(skin);fields.update(cam_collar_tissue=(c,'FLOAT'),cam_bark_axis_tangent=(t,'FLOAT_VECTOR'))
 field_sha={}
 for name,(oldf,kind) in fields.items():
  newf=apply_point_field(plan,oldf,kind);assert newf[:N]==oldf and len(newf)==top['vertices']
  field_sha[name]=dict(old_sha256=js(oldf),exact_old_prefix_sha256=js(newf[:N]),new_sha256=js(newf))
 rows=[]
 for date in SAMPLED_FRAMES:
  raw=skin.positions(date);new=apply_points(plan,raw,date)
  assert new[:N]==raw
  if date==115:
   for i,r in plan['replacements'].items():
    before=cands[i]['new_coordinates'];after=[new[j]for j in r[3]]
    assert max(math.dist(a,b)for a,b in zip(before,after))<1e-12
    # The saved candidate local faces use new index base N separately.
    remap={N+k:r[3][k]for k in range(len(r[3]))}
    local=[tuple(remap.get(j,j)for j in f)for f in cands[i]['new_faces']];assert local==r[0]
  owner_rows=[[i,dict(q)[date]]for i,q in sorted(tracks.items())]
  rows.append(dict(frame=date,original_raw_f32_sha256=xyz32(raw),identical_old_prefix_sha256=xyz32(new[:N]),new_raw_f32_sha256=xyz32(new),original_owner_track_sha256=js(owner_rows),unchanged_owner_track_sha256=js(owner_rows),original_owner_count=len(owner_rows),added_skin_vertices=len(new)-N))
 assert old=={'faces_sha256':js(skin.faces),'descriptors_sha256':js(skin.descriptors),'site_records_sha256':js(sites),'axis_records_sha256':js([vars(a)for a in axes])}
 return dict(species=slug,accepted_sample_only=list(COLLARS[slug]),excluded_held=list(HELD.get(slug,())),original=old,actual_old_axis_and_leaf_scale_clock_sha256=clock.hexdigest(),all_original_sites=len(sites),original_graph_and_actor_source_sha256={n:sha((E/n).read_bytes())for n in ('plant_graph.py','legacy_plant_graph.py','prior_plant_graph.py','animation_plan.py','organs.py','vascular_skin_final.py')},new_topology=top,new_topology_sha256=js(plan['faces']),removed_original_mixed_faces=plan['removed_old_faces'],field_hashes=field_sha,rows=rows)
if __name__=='__main__':
 print(json.dumps(dict(scope='Three sampled AP3 geometry dates. Candidate compact topology and field interpolation feasibility, not integrated, native, continuous or lifecycle acceptance. Old actor source untouched; original source owner tracks used unmodified with exact old vertex prefix.',contact_proof_sha256=sha(proof.read_bytes()),exact_f115_candidate_sha256=sha(fixture.read_bytes()),candidate_module_sha256=sha((A/'juvenile_collar_inset_candidate.py').read_bytes()),species=[run(s)for s in COLLARS]),indent=2,sort_keys=True))
