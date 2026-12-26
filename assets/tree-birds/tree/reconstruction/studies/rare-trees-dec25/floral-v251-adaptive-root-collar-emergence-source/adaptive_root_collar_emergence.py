"""V251 genuine age-adaptive exposed root collar throat progression.
Actual source adult trunk broadening overtakes the original fixed first
root ring. Reparameterize only real existing near-root collar ring tissue
along its own original horizontal root course, as much as measured
physical parent-opening overlap requires. Smooth monotone fade to fixed
distal roots, exact original root-ring grade clearance and cross-sectional
shape, original trunk/axes/crown/old support positions untouched.
No arbitrary root inflation or hidden surface. Native-free source model.
"""
import bisect,math
def mean(v):
 r=list(v);return tuple(sum(x[j]for x in r)/len(r)for j in range(3))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def norm(a):return math.sqrt(dot(a,a))
def unit(a):
 n=norm(a);return tuple(x/n for x in a)if n>1e-12 else (0.,0.,0.)
def smooth(x):
 x=max(0.,min(1.,x));return x*x*(3.-2.*x)
def advance_root_ring_tissue(source,skin,roots,grade,params):
 out=dict(source);rows=[]
 for aid,data in sorted(roots.items()):
  n=skin.plans[aid]['n'];ring_idx=data['all_original_root_rings'];rings=[[source[i]for i in vs]for vs in ring_idx];centers=[mean(q)for q in rings]
  parent=[source[i]for i in data['original_parent_opening_vertices']]
  direction=unit(sub(centers[1],centers[0]));base=dict(root=aid)
  if norm(direction)<.5:
   rows.append(dict(**base,source_actual_developing_tiny_root_no_initialized_distinct_tissue=True,source_applied_root_throat_advance_m=0.,source_actual_grade_clearance_max_error_m=0.,source_original_terminal_coordinates_exact=True));continue
  # Exact actual existing horizontal course and per-ring original spacing;
  # zero-length collapsed future rings remain source-native.
  S=[0.]
  for a,b in zip(centers,centers[1:]):S.append(S[-1]+math.hypot(a[0]-b[0],a[1]-b[1]))
  pmax=max(dot(v,direction)for v in parent);qmin=min(dot(v,direction)for v in rings[0])
  radius=sum(norm(sub(v,centers[0]))for v in rings[0])/n
  margin=max(.00045,min(.0018,radius*.035));gap=qmin-pmax
  def center_xy(s):
   if s>=S[-1]:return centers[-1][:2]
   j=max(0,min(len(S)-2,bisect.bisect_right(S,s)-1))
   t=(s-S[j])/(S[j+1]-S[j])if S[j+1]>S[j]else 0.
   return tuple(centers[j][k]*(1-t)+centers[j+1][k]*t for k in (0,1))
  def translated(p,delta):
   x,y=p[0]+delta[0],p[1]+delta[1]
   # Same actual grade-relative tissue at old vs new horizontal root course.
   # Not sinking an exposed root tip to make a crease disappear.
   z=p[2]+grade.low(x,y)-grade.low(p[0],p[1]);return (x,y,z)
  def margin_at(s):
   x,y=center_xy(s);d=(x-centers[0][0],y-centers[0][1])
   return min(dot(translated(p,d),direction)for p in rings[0])-pmax
  if gap>=margin:
   rows.append(dict(**base,source_actual_original_first_root_ring_gap_m=gap,source_required_new_gap_m=margin,source_actual_candidate_first_root_ring_gap_m=gap,source_applied_root_throat_advance_m=0.,source_actual_grade_clearance_max_error_m=0.,source_original_terminal_coordinates_exact=True,source_original_body_ring_order_monotone=True));continue
  # Never advance past true existing root course or into an unformed ring.
  # Need enough downstream spacing to fade the collar shift with strictly
  # positive derivative; no invented extension.
  maxs=S[-1]*params['max_existing_course_fraction']
  # Locate actual crossing along the already-authored root course. Scan
  # before bisection so slight true curvature does not assume monotonic
  # gap for the entire distal/root path.
  lo=0.;hi=None
  for k in range(1,25):
   s=maxs*k/24
   if s>0 and margin_at(s)>=margin:hi=s;break
   lo=s
  if hi is None:
   rows.append(dict(**base,source_actual_original_first_root_ring_gap_m=gap,source_required_new_gap_m=margin,source_actual_candidate_first_root_ring_gap_m=gap,source_applied_root_throat_advance_m=0.,source_actual_no_feasible_sufficient_existing_near_root_course=True,source_original_terminal_coordinates_exact=True,source_actual_grade_clearance_max_error_m=0.));continue
  for _ in range(35):
   mid=(lo+hi)*.5
   if margin_at(mid)>=margin:hi=mid
   else:lo=mid
  delta=hi;ends=[s for s in S if s>=max(delta*params['minimum_monotone_fade_ratio'],S[-1]*.12)]
  if not ends:
   rows.append(dict(**base,source_actual_original_first_root_ring_gap_m=gap,source_required_new_gap_m=margin,source_actual_candidate_first_root_ring_gap_m=gap,source_applied_root_throat_advance_m=0.,source_actual_no_feasible_sufficient_existing_near_root_course=True,source_original_terminal_coordinates_exact=True,source_actual_grade_clearance_max_error_m=0.));continue
  end=min(ends);newS=[s+delta*(1-smooth(s/end))if s<end else s for s in S]
  assert newS[-1]==S[-1] and all(b>=a-1e-12 for a,b in zip(newS,newS[1:]))and delta/end<=1/params['minimum_monotone_fade_ratio']
  err=0.;moved=0
  for k,(s,t)in enumerate(zip(S,newS)):
   if t==s:continue
   x,y=center_xy(t);d=(x-centers[k][0],y-centers[k][1])
   for i,p in zip(ring_idx[k],rings[k]):
    q=translated(p,d);out[i]=q;err=max(err,abs((q[2]-grade.low(q[0],q[1]))-(p[2]-grade.low(p[0],p[1]))));moved+=1
  newgap=min(dot(out[i],direction)for i in ring_idx[0])-pmax
  assert newgap>=margin-1e-10 and err<1e-10 and all(out[i]==source[i]for i in ring_idx[-1])
  rows.append(dict(**base,source_actual_original_first_root_ring_gap_m=gap,source_required_new_gap_m=margin,source_actual_candidate_first_root_ring_gap_m=newgap,source_applied_root_throat_advance_m=delta,source_existing_root_course_fade_end_m=end,source_actual_total_root_course_m=S[-1],source_actual_grade_clearance_max_error_m=err,source_original_terminal_coordinates_exact=True,source_new_root_near_collar_vertex_count=moved,source_original_body_ring_order_monotone=True))
 return out,rows
def source_root_ring_map(skin,model):
 lookup={tuple(d):i for i,d in enumerate(skin.descriptors)};out={}
 for aid,doc in model['mixed_groups'].items():
  n=skin.plans[aid]['n'];rings=[[lookup[(aid,k,j)]for j in range(n)]for k in range(len(skin.plans[aid]['us']))]
  parent=sorted({i for vs in doc['parent_anchors']for i in vs})
  out[aid]=dict(all_original_root_rings=rings,original_parent_opening_vertices=parent)
 return out
