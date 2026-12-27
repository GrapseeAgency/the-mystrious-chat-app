"""Separate V2 actual mature terminal woody support-taper candidate.
Actual native leaf/flower donor basal tube often 100–270× an almost
needle-thin terminal material station. Preserve existing woody centerline,
branch parent, all organ origin trajectories, source key dates, upper
scaffold, roots and seasons. Strengthen only last two already existing
wood rings where native near-tip organ mismatch is measured and actual
proximal supporting wood permits it. No blanket radius inflation, new
buds/branches or donor changes. Focal output is source geometry only;
all-age actual full wood/organ surface checks and native proof required.
"""
from pathlib import Path
import json,hashlib,sys,math,collections,functools
import numpy as np
assert len(sys.argv)==3
base=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
root=base/'structural-realism';folder=root/'actual-mature-organ-wood-seat-study'
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(p.read_text())
src=folder/'actual-mature-terminal-donor-support-attempt1'/(slug+'-actual-mature-terminal-donor-support.json')
assert sha(src)=={'jac':'06e88f39bb830304204b28778dec1de08453fbe81107af5e4150bc7c574439b5','silk':'4a8ec2ae027e58acad26c3f85a34dd024f7e57ddb077d7d35ba78745a1bcbf60'}[slug]
s=read(src)
neg=folder/'actual-terminal-distal-focal-contacts-attempt1'/(slug+'-actual-focal-contacts.json')
assert sha(neg)=={'jac':'08ddbe4ff2895bee8e45f71d10477d708ff227b9461c60f9b282dd240cb3d6c9','silk':'7714a5e272715b2d7988488cf9a25227bc4bfc4c26e49a4564bf570101b5cef5'}[slug]
prior_false=read(neg);assert prior_false['actual_failure_count']>0
unrelated_hold={204}if slug=='silk'else set()
assert not unrelated_hold or any(set(r.get('axis_pair',[]))=={201,204}for r in prior_false['actual_failure_rows'])
auth=base/('cerrado-jacaranda-study/v3-structural-native-author-attempt1/cerrado-jacaranda-native-v3-living-junctions.author.json'if slug=='jac'else'persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json')
archive=root/'persian-jacaranda-reviewed-v4-v3'/('jacaranda-v3-offline-precompute-attempt1'if slug=='jac'else'persian-v4-offline-precompute-attempt1')/'corrected-native-ring-arrays.npz'
top=root/'native-upper-cambium-source-study'/('jacaranda-v33-actual-all-wood-topology.json'if slug=='jac'else'persian-v42-actual-all-wood-topology.json')
assert sha(auth)==('965c6144f57c91de20395476b50e6e3a07f470dcbe6ba601ec972a36c0ca1220'if slug=='jac'else'0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe')and sha(archive)==s['source_native_ring_archive_sha256']and sha(top)=={'jac':'7114b3ff5f75fc2ac8e777d45c41264d2b7d64fbc5a2a96cc7e29ce9167e53c7','silk':'9eb04381698ae9d77e3b241c13f561ec4a3150abf37616cb672593e6ee857b4b'}[slug]
a=read(auth);W=a['stable_axis_history'];T=read(top);assert T['source_master_sha256']==s['source_master_sha256']
assert all(W[i]['id']==i for i in range(len(W)))
children=collections.Counter(w['parent']for w in W)
depth={}
for w in W:depth[w['id']]=0 if w['id']==0 else depth[w['parent']]+1
handoff=s['actual_exact_existing_source_mature_owner_handoff_frame'];assert handoff==(474 if slug=='jac'else 451)
def sample(d,v,f):
 j=int(np.searchsorted(d,f,side='right'))
 if j==0:return v[0].astype('f8')
 if j==len(d):return v[-1].astype('f8')
 u=(f-d[j-1])/float(d[j]-d[j-1]);return v[j-1].astype('f8')*(1-u)+v[j].astype('f8')*u
def radius(r):
 c=r.mean(1);return np.linalg.norm(r-c[:,None,:],axis=2).max(1)
def station(r,t):
 v=t*(len(r)-1);j=min(len(r)-2,int(v));return r[j]*(1-v+j)+r[j+1]*(v-j)
def station_radius(r,t):
 q=station(r,t);return float(np.max(np.linalg.norm(q-q.mean(0),axis=1)))
def smooth(x):x=float(np.clip(x,0.,1.));return x*x*(3-2*x)
def target(x,weight):
 a=x.astype('f8');c=a.mean(1);v=a-c[:,None,:];r=np.linalg.norm(v,axis=2).max(1);assert len(r)>=5
 if r[-3]<.00025 or min(r[-2:])<=1.e-8:return x.copy()
 # Preserve already existing first through third-from-end rings.
 # At most a modest geometric fraction of actual supporting proximal
 # tissue, never pretend a 3mm leaf donor needs a 3mm terminal twig.
 low=max(r[-2],min(.00075,.62*r[-3]))
 # A real small woody terminal scar is finite but remains much narrower
 # than its own near-tip preceding living cross-section.
 tip=max(r[-1],min(.00050,.48*low))
 goals=np.array([low,tip])
 out=a.copy()
 # Original V1 inflated near-coincident terminal rings independently,
 # creating actual self contacts. Build both existing final ring
 # contours in the same true plane of the preceding living segment.
 # Their real native centers remain unchanged: no new leaf or bloom
 # material-station movement, no arbitrary axial extension.
 endgap=float(np.linalg.norm(c[-1]-c[-2]));support=c[-2]-c[-3];length=np.linalg.norm(support)
 aligned=endgap<.00005 and length>.00025 and np.all(goals>r[-2:])and weight>0.
 if aligned:
  tangent=support/length
  profile=v[-3]-np.outer(v[-3]@tangent,tangent)
  rad=float(np.linalg.norm(profile,axis=1).max());assert rad>0.
  orientation=float(np.sum(np.cross(profile,np.roll(profile,-1,axis=0))@tangent))
  if orientation<=0:return x.copy()
  profile=profile/rad
  want=r[-2:]+(goals-r[-2:])*weight
  # Nested same orientation/plane radii, preserve source ordering.
  if not want[0]>want[1]:return x.copy()
  out[-2:]=c[-2:,None,:]+want[:,None,None]*profile[None,:,:]
 else:
  for j,k in enumerate((-2,-1)):
   r0=r[k];want=r0+(goals[j]-r0)*weight
   if want>r0:out[k]=c[k]+v[k]*(want/r0)
 out=out.astype('f4')
 assert np.array_equal(out[:-2],x[:-2])and np.max(np.abs(out.astype('f8').mean(1)-c))<3.e-7
 return out
@functools.lru_cache(maxsize=24)
def idx(n,k,fan):
 fs=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j)for i in range(n-1)for j in range(k)]
 fs.extend([tuple(range(k-1,-1,-1)),tuple((n-1)*k+j for j in range(k))])
 l=np.asarray([j for x in fs for j in x],dtype='i4');o=np.r_[np.int32(0),np.cumsum([len(x)for x in fs],dtype='i4')].astype('i4')
 q=T['actual_native_topology_shape_groups'][f'{n}x{k}'];assert hd(l)==q['actual_corner_sha256']and hd(o)==q['actual_offsets_sha256']
 out=[]
 for f in fs:
  q=f if fan==0 else f[1:]+f[:1]
  out.extend((q[0],q[j],q[j+1])for j in range(1,len(q)-1))
 return np.asarray(out,dtype='i4')
def local_health(a,b):
 n,k=a.shape[:2];x=a.astype('f8').reshape(-1,3);y=b.astype('f8').reshape(-1,3);m=np.any(x!=y,axis=1)
 q=[];norm=[];nested=[];already=0;new_deg=0
 c=a.astype('f8').mean(1);d=b.astype('f8').mean(1);t=c[-2]-c[-3];length=np.linalg.norm(t)
 aligned=False
 if np.linalg.norm(c[-1]-c[-2])<.00005 and length>.00025 and np.any(b[-2:]!=a[-2:]):
  t/=length;vv=b[-2:].astype('f8')-d[-2:,None,:]
  if np.max(np.abs(vv@t))<5.e-7:
   radii=np.linalg.norm(vv,axis=2).max(1)
   if radii[0]>radii[1]>0:
    # Actual target two radial contours nested with same material
    # vertex ordering, equal radial normalized profiles within f32.
    err=float(np.max(np.linalg.norm(vv[0]/radii[0]-vv[1]/radii[1],axis=1)))
    aligned=err<.015
 for fan in(0,1):
  ids=idx(n,k,fan);ids=ids[np.any(m[ids],axis=1)]
  x0=x[ids];y0=y[ids];p=np.cross(x0[:,1]-x0[:,0],x0[:,2]-x0[:,0]);r=np.cross(y0[:,1]-y0[:,0],y0[:,2]-y0[:,0]);la=np.linalg.norm(p,axis=1);lb=np.linalg.norm(r,axis=1)
  old=la>1.e-18;new=lb>1.e-18;already+=int(np.sum(~old));new_deg+=int(np.sum(old&~new))
  if np.any(old&new):
   q.append(float(np.min(lb[old&new]/la[old&new])))
   annulus=(np.min(ids//k,axis=1)>=n-2)&aligned
   ordinary=old&new&~annulus
   if np.any(ordinary):norm.append(float(np.min(np.sum(p[ordinary]*r[ordinary],axis=1)/(la[ordinary]*lb[ordinary]))))
   if np.any(annulus&new):
    # Real source old micro-fold normals are not a valid anatomical
    # direction target. Require new annulus and terminal cap normals
    # to face actual outward preceding-wood tangent; never tolerate
    # reversed new faces or loss of positive area.
    cc=annulus&new;nested.append(float(np.min((r[cc]@t)/lb[cc])))
 return min(q,default=1.),min(norm,default=1.),min(nested,default=1.),already,new_deg,aligned
out=[];rejected=[];actual_touched=0;zero_existing=0;allrows=[]
with np.load(archive,allow_pickle=False)as z:
 for row in s['actual_terminal_axis_worst_near_tip_support_rows']:
  i=row['axis'];f=row['frame'];w=W[i];assert i>6 and not children[i] and depth[i]>=3 and row['station']>=.9
  d=z['axis_%04d_dates'%i];v=z['axis_%04d_rings'%i];x=sample(d,v,f);r=radius(x)
  # Actual severe unsupported donor root, not cosmetic broad twigs.
  # Only near-zero endpoint or actual small distal support is eligible.
  if row['actual_donor_to_wood_radial_extent_ratio']<5 or row['actual_wood_station_max_radial_extent_m']>.00020 or r[-3]<.00025:continue
  if i in unrelated_hold:
   rejected.append(dict(axis=i,actual_source_focal_frame=f,reason='preserved exact old source after actual previously observed unrelated neighboring wood contact'));continue
  # Source exact actual late phase has identity owner for f>=handoff.
  if f<handoff:continue
  start=max(338,int(w['born'])+2)
  if start>=handoff-6:start=handoff-6
  y=v.copy();bad=False;min_area=1.;min_norm=1.;min_nested=1.;aligned_count=0;deg=0;patch=[]
  for j,date in enumerate(d):
   if date<=start:continue
   weight=smooth((int(date)-start)/(handoff-start));q=target(v[j],weight)
   if np.array_equal(q,v[j]):continue
   ar,no,nn,a0,nd,aligned=local_health(v[j],q)
   min_area=min(min_area,ar);min_norm=min(min_norm,no);min_nested=min(min_nested,nn);aligned_count+=int(aligned);deg+=a0
   # Preserve every already positive triangle and reject acute
   # triangle normal reversal, including side surfaces adjacent to a
   # previously collapsed source distal centerline segment.
   if ar<.55 or no<.5 or nn<=.02 or nd:
    bad=True;break
   y[j]=q
   patch.append(dict(source_stored_native_key_index=j,source_frame=int(date),actual_original_full_key_sha256=hd(v[j]),actual_candidate_full_key_sha256=hd(q),actual_target_last_two_rings_float32_xyz_m=q[-2:].tolist()))
  if bad or not patch:
   rejected.append(dict(axis=i,actual_source_focal_frame=f,reason='actual local touched triangle health/degeneracy or no eligible source keys',actual_minimum_touched_triangle_area_ratio=min_area,actual_minimum_touched_normal_cosine=min_norm,actual_minimum_aligned_outward_annulus_cosine=min_nested));continue
  yy=sample(d,y,f);old=station_radius(x,row['station']);new=station_radius(yy,row['station']);ratio0=row['actual_base_root_radial_extent_m']/old;ratio1=row['actual_base_root_radial_extent_m']/new
  assert abs(old-row['actual_wood_station_max_radial_extent_m'])<1.e-9
  if new<old+.00004 or ratio1>ratio0*.80:
   rejected.append(dict(axis=i,actual_source_focal_frame=f,reason='actual distal support gain insufficient',actual_old_candidate_radius_m=[old,new]));continue
  assert np.array_equal(v[d<=start],y[d<=start])and np.array_equal(v[:,:-2],y[:,:-2])and np.max(np.abs(v.astype('f8').mean(2)-y.astype('f8').mean(2)))<3.e-7
  # Every existing source material station centerline is retained, so
  # all original actual organ locations remain on the same centers.
  out.append(dict(axis=i,native_actor=w['native_object'],actual_original_full_key_payload_sha256=hd(v),actual_candidate_full_key_payload_sha256=hd(y),actual_source_stored_growth_ramp_frames=[start,handoff],actual_changed_stored_keys=len(patch),actual_source_minimum_touched_triangle_area_ratio=min_area,actual_source_minimum_non_annulus_touched_triangle_normal_cosine=min_norm,actual_source_minimum_aligned_outward_annulus_cosine=min_nested,actual_source_aligned_near_coincident_ring_closure_keys=aligned_count,actual_preexisting_degenerate_touched_triangles=deg,actual_all_old_other_rings_and_material_centerlines_retained=True,actual_native_patch_rows=patch))
  actual_touched+=len(patch);zero_existing+=deg
  allrows.append(dict(axis=i,actual_organ_actor=row['actor'],actual_source_focal_frame=f,actual_organ_station=row['station'],actual_old_candidate_station_wood_radius_m=[old,new],actual_old_candidate_donor_to_wood_radius_ratio=[ratio0,ratio1],actual_source_existing_last_segment_length_m=float(np.linalg.norm(x[-1].mean(0)-x[-2].mean(0))),actual_candidate_last_segment_length_m=float(np.linalg.norm(yy[-1].mean(0)-yy[-2].mean(0))),actual_old_candidate_last_ring_radii_m=[radius(x)[-2:].tolist(),radius(yy)[-2:].tolist()]))
assert len(out)>0
result=dict(scope='Actual V2 exact-source modest distal wood support and nested terminal closure candidate, independently derived from genuine mature native donor-root/wood mismatch. Existing shape/centerline/owner/season retained. Native old organ donor geometries unchanged: even where wood support improves, donor width remains disproportionate in some cases; not a full seat or optics claim. No author before actual all-age contacts, compatible geometry and organ checks.',source_master_sha256=s['source_master_sha256'],source_author_sha256=s['source_author_sha256'],source_exact_native_mature_organ_support_census_sha256=sha(src),source_prior_actual_v1_focal_contact_negative_sha256=sha(neg),actual_v1_unrelated_contact_axis_held_original=sorted(unrelated_hold),source_exact_original_ring_archive_sha256=sha(archive),source_exact_native_topology_sha256=sha(top),species_slug=slug,actual_eligible_selected_axis_count=len(out),actual_touched_stored_key_count=actual_touched,actual_preexisting_degenerate_touched_triangles=zero_existing,actual_local_source_candidate_axis_rows=out,actual_rejected_sources=rejected,actual_focal_old_candidate_organ_support_rows=allrows,actual_all_native_other_axis_topology_and_material_station_centers_retained=True,actual_all_full_physical_and_visual_checks_pending=True)
print(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(',',':')))
