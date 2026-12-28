"""Actual archived mature leaf actors -> prospective species-specific seasonal
event plan. Does not retime juvenile source age, alter any existing geometry
or claim historical native actions. Persistent physical identities replace
old per-key random retention and seasonal whole-leaf shrink. Native falling
trajectory, petiole release, bud unfolding and substrate contacts separate.
"""
from pathlib import Path
import hashlib,json,sys
import numpy as np
D=Path(__file__).resolve().parent;R=D.parent.parent
PINS={
 'silk':('persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json','0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe','persian-silk-tree/v3-1-fruit-binding-source/author_living_crown_v3_1.py','6f0d0302f57f6b675b2390539594602a06234c1c8ab4dc1799d83aae2e8b034d','persian-silk-tree/specimen.json','33ab9d24ab8fcbfc092c5dd90f73427e82f6cca03d02cd85b7dd24c75d473b67',3081),
 'jac':('cerrado-jacaranda-study/v2-publish-source/cerrado-jacaranda-native-v2-dry-living-crown.author.json','539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3','cerrado-jacaranda-study/v2-additive-source/author_jacaranda_dry_crown_v2_reviewed.py','ba9a30cdb3608ae7326e04d6a557226fe68ada3536e5058cc2b485ca0994a5f2','cerrado-jacaranda-study/specimen.json','03dfda00ed5fc1269b7255455e7bd1b78a3453370a2580f85f0e4a139c2620b3',6128)}
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):
 p=R/p;assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p.read_bytes()
def unit(s):return int.from_bytes(hashlib.sha256(s.encode()).digest()[:8],'big')/2**64
def sm(x):
 t=np.clip(x,0,1);return t*t*(3-2*t)
def stable_site(species,a):
 return f'{species}|axis{a["axis"]}|station{a["station"]:.12g}'
def stable_actor(species,a):return stable_site(species,a)+'|'+a['name']
def event(s,act,cohort):
 site=stable_site(s,act);actor=stable_actor(s,act);z=unit(site+'|season');u=unit(actor+'|local');ret=unit(site+'|subsequent');j=2*(u-.5)
 if s=='silk':
  # Exact old source temperate cool-season window 637..674, following
  # late spring return 752..791, with existing ±10/7 site heterogeneity.
  d=20*(z-.5);r=14*(ret-.5);shed=637+d+37*u;open0=752+r+j;full=791+r+j
  return [shed,open0,full,-1,-1,-1]
 # Old original first dry frame 462 was already nearly bare, old dry
 # bloom rise 461..493; distribute previous mature cohort shedding after
 # last unchanged age451, before its old peak bloom. Wet flush 550..601
 # and second dry 723..765; retained original 14% and additive 17% stable
 # per-source cohort, not new empirical percentage.
 d=17*z-8;r=13*ret-6
 first_shed=-1 if cohort else 452+24*z+j
 first_open=-1 if cohort else 550+d+j
 first_full=-1 if cohort else 601+d+j
 shed2=723+d+42*u;open2=812+r+j;full2=839+r+j
 return [first_shed,first_open,first_full,shed2,open2,full2]
def phase(ev,f):
 # Returns actual organ generation (0 original, 1/2 replacement), attached
 # gate and new-source unfolding progress. Mature existing lamina never
 # shrinks. A detached organ must be independently animated on its rigid
 # body and cannot be represented by a shrinking attached source.
 g=0;attached=True;op=1.
 for i in range(0,6,3):
  drop,start,full=ev[i:i+3]
  if drop<0:continue
  if f>=drop:
   if f<start:attached=False;op=0.;g=int(i/3);break
   g=int(i/3)+1;attached=True;op=float(sm((f-start)/(full-start)))
 return g,attached,op
def main(out):
 assert not out.exists();out.mkdir();allres={}
 for s,p in PINS.items():
  old=json.loads(read(p[0],p[1]));artist=read(p[2],p[3]);spec=json.loads(read(p[4],p[5]));orig=read('author_native_tree.py','7fa6aea85a77d03c1e3a31a2ee1fb62489fa7381c3a58ddd4e65281a4c747837')
  actors=old['leaf_anchor_witnesses'];axes={a['id']:a for a in old['stable_axis_history']};assert len(actors)==p[-1]and len({a['name']for a in actors})==len(actors)
  assert old['physical_pose_frames'][0]==1 and 451 in old['physical_pose_frames']and old['physical_pose_frames'][-1]==840
  # Explicit source roles: original juvenile root source and all early wood
  # first emergence <= f175 are protected; no mature regrowth on abandoned
  # seedling leaves. Very conservative adult-only scope. Exact current donor
  # action amplitude still must be retrieved before native application.
  admitted=[(i,a)for i,a in enumerate(actors)if a['axis']!=0 and axes[a['axis']]['born']>175]
  for i,a in admitted:assert 0<a['station']<=1.000001 and a['first']>=axes[a['axis']]['born']-1
  if s=='jac':
   # Retention old source cohorts selected stably by actual material site.
   # Both opposite partners preferentially share a retained material site.
   oldids=[(i,a)for i,a in admitted if a['name'].startswith('Leaf ')]
   newids=[(i,a)for i,a in admitted if not a['name'].startswith('Leaf ')]
   cohort=set()
   for ls,ratio in((oldids,.14),(newids,.17)):
    sitegroups={}
    for i,a in ls:sitegroups.setdefault(stable_site(s,a),[]).append((i,a))
    eligible=sorted(sitegroups,key=lambda v:unit(v+'|retained original'))[:round(ratio*len(sitegroups))]
    cohort.update(i for x in eligible for i,a in sitegroups[x])
  else:cohort=set()
  E=np.asarray([event(s,a,i in cohort)for i,a in admitted],dtype='f8');ix=np.asarray([i for i,a in admitted],dtype='i4')
  assert np.all(E[:,0]<E[:,1])or s=='jac'
  for e in E:
   for off in(0,3):
    if e[off]>=0:assert 451<e[off]<e[off+1]<e[off+2] and np.isfinite(e[off:off+3]).all()
  # Sample every quarter source frame, not calendar days. Verify only new
  # leaf cohort expansion monotone; original mature leaf stays size1, no
  # duplicate attached generations at any actual material identity.
  t=np.arange(451.,841.,.25);summary=[];maxloss=0;last=None
  for f in t:
   attached=np.ones(len(E),dtype=bool);g=np.zeros(len(E),dtype='i1');op=np.ones(len(E))
   for j in(0,3):
    valid=E[:,j]>=0;change=valid&(f>=E[:,j]);shed=change&(f<E[:,j+1]);reborn=change&~shed
    attached[shed]=False;g[shed]=j//3;op[shed]=0
    attached[reborn]=True;g[reborn]=j//3+1;op[reborn]=sm((f-E[reborn,j+1])/(E[reborn,j+2]-E[reborn,j+1]))
   assert np.all((op>=0)&(op<=1))and np.all(op[~attached]==0)and np.all(op[attached&(g==0)]==1)
   if last is not None:maxloss=max(maxloss,int(np.count_nonzero(last&~attached)))
   last=attached
   if f.is_integer()and (int(f) in old['physical_pose_frames']or f in(451,476,493,520,550,600,650,674,700,752,765,791,798,812,839,840)):
    summary.append(dict(frame=f,actual_attached_count=int(attached.sum()),original_attached=int(np.count_nonzero(attached&(g==0))),replacement_attached=int(np.count_nonzero(attached&(g>0))),relative_open_lamina_area_proxy=float(np.mean(op**2)),actual_mature_attached_not_scaled_down=True))
  # Geometry-free operator is derived on exact identities. Keep a deterministic
  # replayable ordinary JSON recipe, local event arrays only.
  arc=out/(s+'-event-plan.npz');np.savez_compressed(arc,source_actor_index=ix,source_station_event_frames=E)
  allres[s]=dict(species=spec['taxon'],scope=spec['taxon_status'],source_hashes={p[0]:p[1],p[2]:p[3],p[4]:p[5],'author_native_tree.py':'7fa6aea85a77d03c1e3a31a2ee1fb62489fa7381c3a58ddd4e65281a4c747837'},source_original_actor_count=len(actors),admitted_actual_adult_actor_count=len(admitted),source_protected_juvenile_or_early_axis_count=len(actors)-len(admitted),stable_first_dry_retained_count=len(cohort),source_existing_leaf_actors_added=0,actual_source_event_sha256=hashlib.sha256(E.tobytes()).hexdigest(),actual_source_actor_indices_sha256=hashlib.sha256(ix.tobytes()).hexdigest(),actual_source_event_file_sha256=sha(arc),quarter_frame_max_attached_shedding_count=maxloss,actual_old_age_and_clock_keys_preserved=old['physical_pose_frames'],source_quarter_frame_aggregate_rows=summary)
  if s=='jac':assert b'if f<550:vis*=.14+.86*(r.random()<.14)'in orig and b'early=r.random()<.17' in artist
  else:assert b'vis*=1-.999*window(f,637.' in orig and b'vis*=1-.999*L.window(f,637+d,674+d,752+ret,791+ret)'in artist
 result=dict(scope='Actual existing species mature leaf identities and original artist seasonal frame envelopes -> prospective stable abscission/new leaf event source. No re-timing young growth, no new leaf count or actual native event path. Existing full leaf must retain actual f451 donor scale and actual actor local anatomical role; new generation expands only after physical emergence. Source actors with near-zero old mature action must remain protected even if listed. Old mature exact source scale, per-organ branch material seat, petiole release/fall/terrain, native movement and final render still required. Provisional Jac identity explicit. Frame coordinate is artistic, not biological days/month equivalence.',
 source_biological_refs={'silk':['https://landscapeplants.oregonstate.edu/plants/albizia-julibrissin (late spring foliage, green frost drop, summer flowers)','https://woodyplants.cals.cornell.edu/plant/318 (no fall color, green leaves killed by frost)','https://www.srs.fs.usda.gov/pubs/gtr/gtr_srs119.pdf#page=27 (mature legume pod winters, seed release)'],'jac':['https://revistas.ufpr.br/revsbau/article/view/90109 (2023 field monitoring 20 Cuiaba plants; bud Sep-Oct, anthesis Sep-Nov, new leaf peak Nov, old fruits year-round; climate-linked)','https://www.infoteca.cnptia.embrapa.br/infoteca/bitstream/doc/1164063/1/Potencial-uso-arvores-nativas-2024.pdf#page=50 (Cerrado flowering Sep-Oct, ripening and seeds Aug-Sep following year; no universal calendar)']},separate_fruit_requirement='Silk same fruit shell rises green then dry; prior single shell source retained. Jac prior retained capsules may coexist with new green cohort on actual separate existing seats. Field observation old capsules throughout year; prevent duplicate same-site overlapping shells or compressed new fruit ripeness at bloom. No native fruit clock changes yet.',species=allres)
 rec=out/'actual-seasonal-cohort-event-plan-receipt.json';rec.write_text(json.dumps(result,indent=2)+'\n');print(sha(rec),[(s,x['admitted_actual_adult_actor_count'],x['stable_first_dry_retained_count'],x['quarter_frame_max_attached_shedding_count'])for s,x in allres.items()])
if __name__=='__main__':main(Path(sys.argv[1]))
