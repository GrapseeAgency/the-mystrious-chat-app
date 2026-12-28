"""Actual Cam native-reopened current source left branch five existing
oval leaves, exact original native actor baselines, local contact only."""
import hashlib,json,sys,copy
from pathlib import Path
D=Path(__file__).resolve().parent
P0=D/'audit_floral_ap3_camellia_existing_crown_rest_measure_dec28.py'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
measure=D/'floral-ap3-camellia-existing-crown-rest-measure-dec28.json';assert sha(measure)=='fa0a636ef9c1e8d2e83ca7d0909642339ca9c5423baf5a15c5972f1feb2fed29'
s=P0.read_text();prefix=s[:s.index('rows=[]')];exec(compile(prefix,str(P0)+' exact source anatomy and pose','exec'))
from juvenile_foliage_spacing import JUVENILE_FOLIAGE_SPACING,flex_foliage_member
from camellia_crown_orientation import camellia_crown_roll,cluster_signature
from plant_graph import depth_fraction
from floral_ap3_juvenile_root_transition_dec28 import transition
from floral_ap3_camellia_existing_left_leaf_rest_dec28 import apply,SITES
from floral_ap3_exact_source_contact_bvh_dec28 import hits as finite_hits
MARGIN=3e-6
# Prior original scalar exact triangle separation and actual source arrays.
tree=ast.parse(P.read_text());nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in {'mesh_tri','bounded_gap'}];assert len(nodes)==2
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(P)+' actual triangle predicate','exec'))
raw=skin.positions(115);root=transition(skin,raw,115,cfg['base_radius']*depth_fraction(axes[0],115))
face_axis=[skin.face_axis[j]for j,f in enumerate(skin.faces)for _ in root.replacements.get(j,(f,))]
assert hashlib.sha256(b''.join(__import__('struct').pack('<fff',*x)for x in root.points)).hexdigest()==r['actual_raw_wood_sha256']
fol=JUVENILE_FOLIAGE_SPACING.get(slug,{})
rows=[];metrics=[]
for i,st in enumerate(sites):
 k,clock,w,hidden=source_rows(st)
 if hidden:continue
 assert i in by
 v=st['variant'];g=org.juvenile_upper_leaf_geo(False,cfg,v,M)if k=='upper'else org.pioneer_geo(False,cfg,v,M)if k=='pioneer'else org.adult_annual_foliage_geo(False,cfg,v,M)[0]
 if i in upper:_,pitch,roll=upper[i];flex_upper_blade(g,pitch,roll)
 if i in fol:
  for member,pitch,roll in fol[i]:flex_foliage_member(g,False,member,pitch,roll)
 roll=st['real_leaf_azimuth']if k=='upper'else camellia_crown_roll(st,cluster_signature(g))if k=='foliage'else 0.
 R=rotation(st,roll);off=dict(tracks[i])[115]if i in tracks else(0.,0.,0.);loc=np.asarray(st['point'])+np.asarray(off)
 assert np.linalg.norm(loc-by[i]['location'])<2e-6
 old=w*np.asarray(g.v)@R.T+loc;new=old
 if i in SITES:
  v2=copy.deepcopy(g);apply(v2,i,st,w,115);new=w*np.asarray(v2.v)@R.T+loc
  assert v2.v[:18]==g.v[:18]and v2.f==g.f
  a0=area(g,old);a1=area(v2,new);metrics.append(dict(site=i,scale=w,old=a0,new=a1,upward_area_ratio=a1['actual_upward_projection_m2']/max(1e-18,a0['actual_upward_projection_m2']),petiole_and_clock_exact=True))
 rows.append(dict(id=i,axis=st['axis'],faces=g.f,old=old,new=new))
assert len(rows)==55 and len(metrics)==5
def bbox(A,B):return not(np.any(A[4].max(0)<B[3].min(0)-MARGIN)or np.any(A[3].min(0)>B[4].max(0)+MARGIN))
checks=[]
for d in(0,1):
 W=mesh_tri(root.points,root.faces,d);cache={x['id']:[mesh_tri(x['old'],x['faces'],d),mesh_tri(x['new'],x['faces'],d)]for x in rows}
 for x in rows:
  if x['id']not in SITES:continue
  A,B=cache[x['id']];c0,n0,_=finite_hits(A,W,bounded_gap,MARGIN);c1,n1,_=finite_hits(B,W,bounded_gap,MARGIN)
  foreign0={p for p in c0 if face_axis[p[1]]!=x['axis']};foreign1={p for p in c1 if face_axis[p[1]]!=x['axis']}
  neighbors={};tests=0
  for y in rows:
   if y['id']==x['id']:continue
   U,V=cache[y['id']]
   if not(bbox(A,U)or bbox(B,V)):continue
   p0,m0,_=finite_hits(A,U,bounded_gap,MARGIN)if bbox(A,U)else(set(),0,0)
   p1,m1,_=finite_hits(B,V,bounded_gap,MARGIN)if bbox(B,V)else(set(),0,0)
   tests+=m0+m1;neighbors[str(y['id'])]=dict(old=len(p0),new=len(p1),added=len(p1-p0))
  ok=not(c1-c0)and not(foreign1-foreign0)and all(not z['added']for z in neighbors.values())and bool(c1)
  checks.append(dict(site=x['id'],diagonal=d,old_wood_pairs=len(c0),new_wood_pairs=len(c1),new_wood_pairs_added=len(c1-c0),new_foreign_pairs=len(foreign1-foreign0),neighbors=neighbors,actual_wood_pair_tests=n0+n1,actual_neighbor_pair_tests=tests,pass_local=ok))
  print('CAM LEAF',d,x['id'],ok,len(c0),len(c1),[(k,v['added'])for k,v in neighbors.items()if v['added']],flush=True)
passed={j for j in SITES if all(x['pass_local']for x in checks if x['site']==j)and next(x['upward_area_ratio']for x in metrics if x['site']==j)>1.02}
receipt=dict(scope='actual Camellia f115 existing alternate left branch leaf rest shape local source only; previous root crest held untouched, no native/full lifecycle',actual_prior_native_author_receipt_sha256=sha(A if isinstance(A,Path)else D/'ap3-dec28-cam-cold-native-author-v1/artist-specimen-receipt.json'),measurement_sha256=sha(measure),source_sha256=sha(D/'floral_ap3_camellia_existing_left_leaf_rest_dec28.py'),audit_sha256=sha(Path(__file__)),actual_original_actor_count=len(rows),actual_source_metrics=metrics,checks=checks,qualified_existing_site_ids=sorted(passed),pass_all_local=passed==set(SITES),native_acceptance=False)
o=D/'floral-ap3-camellia-existing-left-leaf-rest-dec28-proof.json';assert not o.exists();o.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print('CAM LEAF',sorted(passed),sha(o),flush=True)
