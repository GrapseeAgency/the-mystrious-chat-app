"""Localized real old evergreen leaf turnover, not whole crown color
reversal. Exact previous original mature source foliage donor, native
twigs and old growth retained. Select only oldest source cohort with
its own genuine new renewal; one true old proximal leaf after new
flush establishes. Source age rank illustrative compressed seasons,
not measured species universal annual shedding percentages.
"""
import math,hashlib,json
from animation_plan import scale_rows,renewal_rows,foliage_rows,smooth_rows
from apical_node_plan import sample_curve
from fixed_seat_renewal_leaf import real_prior_leaf_seats,leaf_visibility_and_maturity
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,k):return tuple(x*k for x in a)
def norm(v):return math.sqrt(dot(v,v))
def unit(v):return mul(v,1/norm(v))
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def avg(ps):return tuple(sum(p[i]for p in ps)/len(ps)for i in range(3))
def clamp(x):return max(0.,min(1.,x))
def smooth(x):x=clamp(x);return x*x*(3-2*x)
def dig(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def source_target_sites(sites,rho):
 eligible=[(i,s)for i,s in enumerate(sites)if not s.get('juvenile',False)and not s.get('interim',False)and s['phase']<.42]
 # Older, already-established original tissue only. Rhodo species
 # research describes >one-season leaves; keep a more conservative
 # earliest fifth of actual renewal cohort than Cam's earliest quartile.
 # These are artistic plant age ranks, not botanical absolute fractions.
 sort=sorted(eligible,key=lambda q:(q[1]['birth'],q[0]));n=len(sort)//(5 if rho else 4);chosen=sort[:n];assert n>0 and max(s['birth']for i,s in chosen)<=min(s['birth']for i,s in sort[n:])
 return eligible,chosen

def actual_old_proximal_leaf(org,cfg,v,rho,M):
 mature,new,renew=real_prior_leaf_seats(org,cfg,v,rho,M);central=[(i,r)for i,r in enumerate(mature.leaf_ranges)if math.hypot(r['pivot'][0],r['pivot'][1])<1e-8]
 assert len(central)>=8;leaf,q=min(central,key=lambda r:r[1]['pivot'][2]);assert leaf==0
 # Exactly one true mature oldest central blade, petiole, midrib and
 # vein group from actual original donor. No other original wood or
 # foliage vertices/faces selected or moved.
 v0=q['first_vertex'];end=q['last_vertex'];fi=q['first_face'];fe=q['last_face'];ids=set(range(v0,end));other=set(j for i,f in enumerate(mature.f)if not fi<=i<fe for j in f)
 assert not ids.intersection(other) and all(set(f)<=ids for f in mature.f[fi:fe])
 o=q['pivot'];X=unit(q['blade_direction']);Z=unit(q['blade_normal']);Y=unit(cross(Z,X));c=avg(mature.v[v0+12:v0+18]);Lp=dot(sub(c,o),X);assert math.dist(avg(mature.v[v0:v0+6]),o)<1e-10 and Lp>0.
 source_mats={M['leaf_dark'],M['leaf_green'],M['leaf_deep']};midx=next(mature.mi[i]for i in range(fi,fe)if mature.mi[i]in source_mats);mname=next(k for k,i in M.items()if i==midx)
 return mature,new,renew,dict(leaf_id=leaf,source_original_old_leaf_range=q,source_original_old_leaf_actual_base=o,source_actual_old_leaf_basis=(X,Y,Z),source_original_old_leaf_petiole_length_m=Lp,source_original_old_leaf_upper_material_name=mname,source_old_true_leaf_faces_count=fe-fi,source_all_other_original_twig_and_other_leaf_faces_untouched=True)

def age_shape(mature,old,rho,v,t):
 assert 0<=t<=1
 q=old['source_original_old_leaf_range'];v0=q['first_vertex'];ve=q['last_vertex'];o=old['source_original_old_leaf_actual_base'];X,Y,Z=old['source_actual_old_leaf_basis'];Lp=old['source_original_old_leaf_petiole_length_m'];L=q['blade_length_m'];W=q['blade_width_m']
 out=[]
 for i,p in enumerate(mature.v):
  if i<v0+18 or i>=ve or t==0.:out.append(p);continue
  loc=sub(p,o);x=dot(loc,X);y=dot(loc,Y);z=dot(loc,Z);u=clamp((x-Lp)/L);s=smooth(u)
  # Gradual actual long evergreen blade loss of turgor, minimal cupping;
  # existing entire real base and petiole remain exactly in old shape.
  # Map triangular/positive Jacobian, all old vein geometry shares it.
  dy=(1-.035*t*s)*y;lift=-t*(.0085 if rho else .0062)*s+t*.0013*s*(2*y/W)**2
  out.append(add(o,add(mul(X,x),add(mul(Y,dy),mul(Z,z+lift)))))
 assert out[:v0+18]==mature.v[:v0+18] and out[ve:]==mature.v[ve:]
 return out
def shape_quality(mature,old,rho,v):
 q=old['source_original_old_leaf_range'];faces=mature.f[q['first_face']:q['last_face']];rs=[];nd=[];mx=0.;n=0
 for t in (.0,.2,.4,.6,.8,1.):
  ps=age_shape(mature,old,rho,v,t);mx=max(mx,max(math.dist(a,b)for a,b in zip(mature.v,ps)))
  for f in faces:
   for j in range(1,len(f)-1):
    a,b,c=(mature.v[i]for i in(f[0],f[j],f[j+1]));p,d,e=(ps[i]for i in(f[0],f[j],f[j+1]));z=cross(sub(b,a),sub(c,a));w=cross(sub(d,p),sub(e,p));ar=norm(z);ar2=norm(w)
    if ar<1e-15:continue
    assert ar2>1e-15;rs.append(ar2/ar);nd.append(dot(z,w)/(ar*ar2));n+=1
 assert min(rs)>.8 and min(nd)>.75 and mx<.012,(min(rs),min(nd),mx)
 return dict(source_true_local_old_leaf_triangle_checks=n,source_old_leaf_gentle_wilt_max_vertex_metric_m=mx,source_min_noncollapsed_triangle_area_ratio=min(rs),source_min_orientation_cosine_preserved=min(nd),source_original_all_nonselected_old_leaf_and_wood_points_exact=True)

def turnover_calendar(s,rho,v,renew):
 x=[leaf_visibility_and_maturity(s,rho,v,j)for j in renew];start=x[0]['source_original_global_first_flush_frame'];full=max(a['source_actual_independent_leaf_full_size_frame']for a in x)
 # Cam oldest leaf senesces alongside spring renewal, drops only after
 # all its genuine new leaf blades establish. Rhodo older evergreen
 # blade overlaps longer into summer. Exact original film seasonal
 # source anchors, no direct claim of months/natural absolute age.
 pale=(start+15+round(7*s['phase']))if not rho else(full+12+round(15*s['phase']))
 drop=(full+7+round(12*s['phase']))if not rho else(full+38+round(30*s['phase']))
 assert start<pale<drop<=630 and drop>=full+7
 old=scale_rows(foliage_rows(s));assert sample_curve(old,pale)==sample_curve(old,drop)==sample_curve(old,720)==1.
 age=smooth_rows([(1,0),(pale,0),(drop-6,.76),(drop,1),(720,1)],step=2);wilt=smooth_rows([(1,0),(pale+4,0),(drop-3,.80),(drop,1),(720,1)],step=2)
 return dict(source_existing_true_renewal_first_frame=start,source_all_three_actual_renewal_leaves_full_frame=full,source_real_old_mature_leaf_senescence_begin=pale,source_real_single_old_leaf_physical_abscission_frame=drop,source_own_true_renewal_established_before_abscission=True,source_old_original_whole_foliage_scale_and_existing_twig_unchanged=True,source_slow_old_leaf_yellow_brown_material_age_keys=age,source_old_leaf_gentle_real_wilt_pose_keys=wilt,source_actual_old_true_leaf_face_owner_handoff_at_exact_world_pose_required=True,source_actual_fallen_true_old_leaf_ground_contact_future_required=True)
