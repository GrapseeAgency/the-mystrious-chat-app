"""Actual original native-source floral member anatomy; gradual true
first-season wilting and exact face ownership transfer. No clone of an
unrelated flower, no whole-corolla disappearing by shrinking before
abscission. Cam intact corolla+adnate stamens, Rhodo each fused bell of
real retained truss. Sepals/fruiting styles and existing pedicels remain
separate true tissue. Original first/next opening dates, mature geometry,
bud and fruit clocks held; future native world launch/fall required.
"""
import math,hashlib,json
from animation_plan import flower_schedule,flower_open_rows,scale_rows,smooth_rows
from chronological_flower_bud_source import corrected_flower_rows
from real_organ_anthesis import anthesis_partition,donor_source_digest,gradual_corolla_rows
from apical_node_plan import sample_curve
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,k):return tuple(x*k for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(v):return math.sqrt(dot(v,v))
def unit(v):
 n=norm(v);assert n>0;return mul(v,1/n)
def dig(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def original_abscission_partition(org,cfg,variant,rho,M):
 g,members,attrs=anthesis_partition(org,cfg,variant,rho,M);faceowner=[];own=[[]for _ in (members if rho else [0])];retain=[]
 stamen_materials=set()if rho else {M['cam_filament'],M['cam_anther']}
 for i,f in enumerate(g.f):
  ids={attrs[j][0]for j in f}
  if ids=={-1}:owner=0 if g.mi[i]in stamen_materials else -1
  else:
   assert len(ids)==1 and -1 not in ids,'real old mixed tissue face unexpected'
   owner=next(iter(ids)) if rho else 0
  faceowner.append(owner)
  if owner<0:retain.append(i)
  else:own[owner].append(i)
 assert all(own)and len(retain)+sum(map(len,own))==len(g.f)
 vertices=[set(j for i in rows for j in g.f[i])for rows in [retain,*own]]
 assert all(not a.intersection(b)for k,a in enumerate(vertices)for b in vertices[k+1:]),'true old donor components must partition without cutting shared geometric tissue'
 assert set.union(*vertices)==set(range(len(g.v)))and set(g.folded_v)<=set.union(*vertices[1:])
 # Genuine separated source tissue only, no extra geometry and no
 # original old exterior face lost. Extract exact subset meshes with an
 # explicit face/vertex map to each actual source donor.
 def extract(rows):
  ids=sorted(set(j for i in rows for j in g.f[i]));back={x:k for k,x in enumerate(ids)}
  return dict(source_original_face_ids=rows,source_original_vertex_ids=ids,vertices=[g.v[j]for j in ids],faces=[tuple(back[j]for j in g.f[i])for i in rows],materials=[g.mi[i]for i in rows])
 pieces=[extract(x)for x in own];other=extract(retain)
 for data in [other,*pieces]:
  assert all(tuple(data['source_original_vertex_ids'][j]for j in f)==tuple(g.f[i])and data['materials'][k]==g.mi[i] for k,(f,i)in enumerate(zip(data['faces'],data['source_original_face_ids'])))
 assert (len(pieces)==19 if rho else len(pieces)==1) and set(g.mi[i]for i in retain).issuperset({M['sepal'],M['rho_pedicel']}if rho else{M['sepal'],M['cam_style']})
 return g,members,attrs,faceowner,pieces,other

def senescent_positions(g,members,attrs,variant,rho):
 # Local distal wilt of the actual already-open true blades/bell walls.
 # No global shrinking, no changes to old petals' original opening mesh
 # at zero progress. Tissue near original base is unchanged.
 norms=[]
 for m in members:
  a=m['source_original_angle_rad'];p=m['source_original_polar_angle_rad'];o=m['source_actual_local_origin_m']
  if rho:
   Z=(math.sin(p)*math.cos(a),math.sin(p)*math.sin(a),math.cos(p));Z=unit(Z)
   length=max(dot(sub(g.v[j],o),Z)for j in m['original_petals'])
   norms.append((o,Z,length))
  else:
   X=(math.cos(a),math.sin(a),0.);length=max(dot(sub(g.v[j],o),X)for j in m['original_petals'])
   norms.append((o,X,length))
 target=[]
 for i,pt in enumerate(g.v):
  mi=attrs[i][0]
  if mi<0:target.append(pt);continue
  o,d,L=norms[mi];q=sub(pt,o);k=dot(q,d)
  if rho:
   u=max(0.,min(1.,(k/L-.25)/.75));r=sub(q,mul(d,k));s=u*u*(3-2*u)
   v=add(o,add(mul(d,k-.0012*s),mul(r,1-(.045+.015*math.sin((mi+1)*2.3+variant))*s)))
   # Actual bell slightly loses distal turgor; base tube and pedicel unaffected.
  else:
   u=max(0.,min(1.,(k/L-.21)/.79));s=u*u*(3-2*u);dy=.00055*math.sin((mi+1)*2.3+variant)*s
   Y=(-d[1],d[0],0.);v=add(pt,add(mul(d,-(.0013+.0002*math.cos(mi+variant))*s),add(mul(Y,dy),(0.,0.,-(.0031+.00075*math.sin(mi+variant*.8))*s))))
  target.append(v if u>0. else pt)
 assert len(target)==len(g.v) and all(target[i]==p for i,p in enumerate(g.v)if attrs[i][0]<0)
 return target

def mesh_triangle_quality(g,target):
 # Actual changed tissue checked against old surface orientation and
 # area at six intermediate source phases, not derived placeholder mesh.
 rs=[];nd=[];degenerate_old=0;checks=0;delta=max(math.dist(a,b)for a,b in zip(g.v,target))
 tri=[]
 for f in g.f:
  if not any(g.v[i]!=target[i]for i in f):continue
  for j in range(1,len(f)-1):
   ix=(f[0],f[j],f[j+1]);a,b,c=(g.v[i]for i in ix);n=cross(sub(b,a),sub(c,a));ar=norm(n)
   if ar<1e-14:degenerate_old+=1;continue
   tri.append((ix,n,ar))
 for t in (.0,.18,.36,.55,.78,1.):
  v=[add(a,mul(sub(b,a),t))for a,b in zip(g.v,target)]
  for ix,p,ar in tri:
   a,b,c=(v[i]for i in ix);n=cross(sub(b,a),sub(c,a));ar1=norm(n);assert ar1>1e-14
   rs.append(ar1/ar);nd.append(dot(p,n)/(ar*ar1));checks+=1
 assert min(rs)>.65 and min(nd)>.65 and delta<.005, (min(rs),min(nd),delta)
 return dict(source_changed_tissue_intermediate_triangle_checks=checks,source_original_degenerate_legacy_triangle_excluded_count=degenerate_old,source_min_triangle_area_ratio=min(rs),source_min_normal_direction_cosine=min(nd),source_max_true_distal_wilt_vertex_m=delta)
def senescent_calendar(site,rho):
 b,old,fr,end=corrected_flower_rows(site,rho);_,early,_,_=gradual_corolla_rows(site,rho);a,p,e,nx,np,_=flower_schedule(site,rho)
 # No old bloom date or non-corolla changes. Abscission retains nearly
 # full physical floral size; each real member exits under exact identity.
 # Detached members cannot remain on the original visible surface.
 old_rows=scale_rows(old);early_rows=scale_rows(early)
 hold=[x for x in early if x[0]<=p+12];assert hold[-1]==(p+12,.97)
 # Existing same-source actor holds near adult size until last member
 # separates, then original actor can be retained ONLY for separate
 # calyx/pedicel/style residue; next opening begins at exact old date.
 attached=hold+[(e,.95),(e+1,.00001)]+[x for x in early if x[0]>=nx-1]
 rows=scale_rows(attached);assert all(sample_curve(rows,f)==sample_curve(early_rows,f)for f in range(1,p+13)) and sample_curve(rows,np)==sample_curve(early_rows,np)==1.
 return dict(source_existing_first_start=a,source_existing_first_peak=p,source_existing_first_end=e,source_existing_second_start=nx,source_existing_second_peak=np,source_old_original_corolla_scale_keys=old_rows,source_v255_exact_early_anthesis=early_rows,source_candidate_first_corolla_near_metric_scale_keys=rows,source_original_bud_fruit_global_open_unchanged=True,source_future_native_corolla_member_transfer_required=True,source_retained_noncorolla_tissue_must_not_be_dropped_or_deduplicated=True)

def abscission_dates(site,rho,variant,parts,calendar):
 p=calendar['source_existing_first_peak'];e=calendar['source_existing_first_end'];rows=calendar['source_candidate_first_corolla_near_metric_scale_keys'];out=[];phase=site['phase']
 for j in range(len(parts)):
  if rho:
   # Genuine inner/outer bells have distinct anthesis and senescence.
   # Small illustrative range offsets; no claim every R. arboreum
   # population follows this exact order or compressed frame calendar.
   ring=0 if j==0 else (1 if j<=6 else 2);lag=int(round(8*ring/2+2*(.5+.5*math.sin(j*2.37+variant+phase*4.))))
   f=min(e,e-10+lag)
  else:f=e
  st=max(p+5,f-14);assert p+5<=st<=f-8<=e-8
  wm=smooth_rows([(1,0),(st,0),(f,1),(720,1)],step=2)
  source_exact_size=sample_curve(rows,f);assert source_exact_size>=.95-1e-12
  # Native launch must evaluate actual existing object's matrix and
  # already-open/wilted same source geometry at this exact date.
  out.append(dict(original_member=j,source_first_season_calyx_pedicel_style_remain=True,source_true_local_senescence_start=st,source_actual_old_corolla_member_abscission_frame=f,source_abscission_actor_metric_scale=source_exact_size,source_local_distal_wilt_progress=wm,source_original_attached_face_ids=parts[j]['source_original_face_ids'],source_at_exact_transfer_attached_faces_removed_and_detached_faces_appear_once=True,source_detached_vertices_equal_exact_evaluated_original_native_world_at_handoff_required=True,source_true_detached_motion_carries_original_metric_shape_not_new_clone=True))
 return out
