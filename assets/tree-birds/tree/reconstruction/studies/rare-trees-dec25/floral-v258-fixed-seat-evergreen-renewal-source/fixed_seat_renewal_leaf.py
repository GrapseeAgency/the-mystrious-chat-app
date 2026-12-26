"""Same real old three-leaf spring flush donor, exact mature geometry,
species shape/petiole/midrib/veins/old twig identity. Old source scales
whole NEW donor about station origin, moving its petiole seats many cm
along a fully developed adult twig. New source keeps each original
petiole insertion fixed and grows the true existing tissue around the
seat, using independent longitudinal expansion and gentle folding.
No extra leaf/old body or other clocks. Root native future only.
"""
import math,hashlib,json
from animation_plan import renewal_rows,scale_rows
from apical_node_plan import sample_curve
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,k):return tuple(x*k for x in a)
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(v):return math.sqrt(dot(v,v))
def unit(v):return mul(v,1/norm(v))
def clamp(x):return max(0.,min(1.,x))
def smooth(x):x=clamp(x);return x*x*(3-2*x)
def avg(v):return tuple(sum(p[i]for p in v)/len(v)for i in range(3))
def dig(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def local_progress(global_progress,j,variant,rho):
 if global_progress<=.00001:return 0.
 if global_progress>=1:return 1.
 t=clamp((global_progress-.00001)/.99999)
 # Existing three alternate terminal renewal leaves are independent.
 # Same site first leaf starts on original first spring date; other real
 # leaves open modestly later, no site-level biological date change.
 d=(0.,.021,.048)[j] if rho else (0.,.014,.036)[j]
 d*=.94+.06*math.sin(variant+j)
 finish=1.0 if j==2 else (.94 if j==0 else .977)
 return clamp((t-d)/(finish-d))

def real_prior_leaf_seats(org,cfg,variant,rho,M):
 mature,S=org.foliage_geo(rho,cfg,variant,M,False);new,Snew=org.foliage_geo(rho,cfg,variant,M,True)
 assert new.leaf_count==3 and len(new.leaf_ranges)==3 and not new.folded_v
 own=set();pr=[]
 for j,r in enumerate(new.leaf_ranges):
  vi=r['first_vertex'];ve=r['last_vertex'];fi=r['first_face'];fe=r['last_face'];ids=set(range(vi,ve));assert not own.intersection(ids);own.update(ids);assert all(set(new.f[k])<=ids for k in range(fi,fe))
  o=r['pivot'];x=unit(r['blade_direction']);z=unit(r['blade_normal']);y=unit(cross(z,x));assert abs(dot(x,z))<1e-8
  # Exact existing tube() first 3 six-point basal/mid/distal petiole rings,
  # source blade/vein geometry follows those original points.
  base=avg(new.v[vi:vi+6]);center=avg(new.v[vi+12:vi+18]);assert math.dist(base,o)<1e-10 and 0<o[2]<S
  rmax=max(math.hypot(p[0]-o[0],p[1]-o[1])for p in new.v[vi:vi+6]);Lp=dot(sub(center,o),x);assert .005<Lp<.022
  # The original mature central shoot is a true eight-sided native tube.
  # Cross-section radius interpolated from the same actual existing wood
  # at this physical station. Conservative inscribed radius includes ring facets.
  nodes=(0.,S*.32,S*.68,S);radii=(.0048 if rho else .0038,.0035,.0025,.0021)
  for (a,b),(u,v) in zip(zip(nodes,nodes[1:]),zip(radii,radii[1:])):
   if a<=o[2]<=b:rad=u+(v-u)*(o[2]-a)/(b-a);break
  else:raise RuntimeError('actual previous mature twig station missing')
  seat=rad*math.cos(math.pi/8);assert rmax<seat
  pr.append(dict(j=j,source_original_actual_leaf_range=r,source_true_fixed_petiole_base_m=o,source_true_parent_existing_mature_central_twig_end_m=S,source_original_donor_renewal_station_axis_end_m=Snew,source_existing_mature_twig_conservative_inscribed_radius_m=seat,source_real_leaf_base_ring_radial_extent_m=rmax,source_original_actual_petiole_distance_m=Lp,source_original_petiole_ring_center_m=center,source_actual_basis=(x,y,z)))
 assert own==set(range(len(new.v)))
 return mature,new,pr

def growing_leaf_vertices(mesh,leaf,t,rho):
 r=leaf['source_original_actual_leaf_range'];vi=r['first_vertex'];ve=r['last_vertex'];o=leaf['source_true_fixed_petiole_base_m'];X,Y,Z=leaf['source_actual_basis'];Lp=leaf['source_original_actual_petiole_distance_m'];L=r['blade_length_m'];W=r['blade_width_m']
 if t>=1.:return mesh.v[vi:ve]
 # True leaf tiniest initial scale only. Actual seat center remains exact
 # despite its own growing petiole; no global drifting station/owner.
 t=max(.00001,t);pt=.20+.80*t**.72;bs=t;ws=t*(.24+.76*math.sqrt(t));depth=max(.055,t**.63);fold=(.84 if rho else .96)*(1-smooth(t))
 res=[]
 for k,p in enumerate(mesh.v[vi:ve]):
  q=sub(p,o);x=dot(q,X);y=dot(q,Y);z=dot(q,Z)
  if k<18:
   # Old true six-point petiole rings. That base cap stays fixed around
   # original plant socket, actual petiole elongates from the seat.
   u=x*pt;v=y*max(.16,t**.65);w=z*max(.16,t**.65)
  else:
   u=Lp*pt+(x-Lp)*bs;v=y*ws;w=z*depth
   # Triangular, globally orientation-preserving differentiable map.
   # Both sides rise gently toward a narrow unfolding midrib, with no
   # sign reversal, face-normal flip from fold-axis crossing or collapsed
   # transverse geometry. The exact original blade and veins use one map.
   zlong=clamp((x-Lp)/L);a=math.tan(fold)*smooth(zlong*4.5);eps=max(.000001,W*ws*.045)
   w+=a*(math.sqrt(v*v+eps*eps)-eps)
  res.append(add(o,add(mul(X,u),add(mul(Y,v),mul(Z,w)))))
 assert math.dist(avg(res[:6]),o)<1e-10
 return res

def corrected_full_renewal_vertices(new,leaves,progress,rho,variant):
 out=[]
 for leaf in leaves:out.extend(growing_leaf_vertices(new,leaf,local_progress(progress,leaf['j'],variant,rho),rho))
 assert len(out)==len(new.v)
 return out

def leaf_visibility_and_maturity(site,rho,variant,leaf):
 # Source old renewal actor always uses the original leaf_new material.
 # Now the exact real young leaf can mature gradually after its own
 # emergence; old adult evergreen blades at this site remain intact.
 rows=scale_rows(renewal_rows(site,rho));first=next(f for f,x in rows if x>.00001);full=next(f for f,x in rows if x>=1.);j=leaf['j'];start=next(f for f in range(first,full+1)if local_progress(sample_curve(rows,f),j,variant,rho)>.00001);finish=next(f for f in range(start,full+1)if local_progress(sample_curve(rows,f),j,variant,rho)>=1.);end=min(720,finish+(42 if rho else 34)+j*3)
 assert first<=start<=finish<=full<end
 return dict(source_original_global_first_flush_frame=first,source_actual_existing_independent_leaf_visible_frame=start,source_actual_independent_leaf_full_size_frame=finish,source_real_young_to_adult_tissue_maturation_finished=end,source_initial_original_leaf_new_material=True,source_native_future_face_visibility_required_prebirth=True,source_exact_parent_mature_twig_already_present=True,source_future_material_maturation_factor_track=[(1,0.),(start,0.),(finish,.66),(end,1.),(720,1.)])

def old_native_source_seat_at_scale(leaf,scale):return mul(leaf['source_true_fixed_petiole_base_m'],scale)

def source_map_differential(leaf,t,rho,p,petiole):
 # Analytic/Jacobian expected orientation of the actual continuous
 # local leaf map, not the unscaled original adult face normal.
 X,Y,Z=leaf['source_actual_basis'];o=leaf['source_true_fixed_petiole_base_m'];Lp=leaf['source_original_actual_petiole_distance_m'];r=leaf['source_original_actual_leaf_range'];L=r['blade_length_m'];W=r['blade_width_m']
 if t>=1.:return lambda v:v,1.
 t=max(.00001,t);pt=.20+.80*t**.72;r0=max(.16,t**.65);bs=t;ws=t*(.24+.76*math.sqrt(t));depth=max(.055,t**.63);fold=(.84 if rho else .96)*(1-smooth(t))
 if petiole:
  def jac(v):return add(mul(X,dot(v,X)*pt),add(mul(Y,dot(v,Y)*r0),mul(Z,dot(v,Z)*r0)))
  return jac,pt*r0*r0
 v0=sub(p,o);x=dot(v0,X);y=dot(v0,Y);vv=y*ws;eps=max(.000001,W*ws*.045);root=math.hypot(vv,eps);u=clamp((x-Lp)/L*4.5);a=math.tan(fold)*smooth(u);ax=(math.tan(fold)*6*u*(1-u)*4.5/L)if 0<u<1 else 0.
 zx=ax*(root-eps);zy=a*vv*ws/root
 def jac(v):
  xx,yy,zz=dot(v,X),dot(v,Y),dot(v,Z)
  return add(mul(X,xx*bs),add(mul(Y,yy*ws),mul(Z,xx*zx+yy*zy+zz*depth)))
 return jac,bs*ws*depth

def local_triangle_shape_witness(new,leaves,rho,variant):
 out=[];owner={i:x for x in leaves for i in range(x['source_original_actual_leaf_range']['first_vertex'],x['source_original_actual_leaf_range']['last_vertex'])}
 for t in (.16,.32,.52,.75,.93,1.):
  vv=corrected_full_renewal_vertices(new,leaves,t,rho,variant);checks=0.;olddeg=0;delta=0.;minratio=1e10;mindot=1.;minjac=1.;det=1.
  for f in new.f:
   for j in range(1,len(f)-1):
    ix=f[0],f[j],f[j+1];a,b,c=(new.v[i]for i in ix);p,q,r=(vv[i]for i in ix);N=cross(sub(b,a),sub(c,a));Q=cross(sub(q,p),sub(r,p));ar=norm(N);aq=norm(Q)
    if ar<1e-15:olddeg+=1;continue
    # Growing real leaves are physically small, so raw area ratios
    # legitimately fall steeply. Require no newly zero area and strong
    # orientation preservation against original old source tissue.
    assert aq>ar*1e-6, (t,aq/ar)
    leaf=owner[ix[0]];assert all(owner[k] is leaf for k in ix);p0=avg((a,b,c));jmap,d0=source_map_differential(leaf,local_progress(t,leaf['j'],variant,rho),rho,p0,all(k<leaf['source_original_actual_leaf_range']['first_vertex']+18 for k in ix));JN=cross(jmap(sub(b,a)),jmap(sub(c,a)));jv=norm(JN);assert jv>0 and d0>0
    minratio=min(minratio,aq/ar);mindot=min(mindot,dot(N,Q)/(ar*aq));minjac=min(minjac,dot(JN,Q)/(jv*aq));det=min(det,d0);checks+=1
  # Full source endpoint every actual vertex exact, never replacement.
  if t==1.:assert vv==new.v
  assert minjac>.65 and det>0, (t,minjac,det)
  out.append(dict(global_existing_growth_fraction=t,source_true_existing_leaf_mesh_triangle_checks=int(checks),source_legacy_degenerate_faces_excluded=olddeg,source_min_area_ratio_despite_real_early_growth=minratio,source_min_original_adult_normal_cosine_not_inversion_measure=mindot,source_min_true_expected_positive_map_triangle_orientation_cosine=minjac,source_min_positive_continuous_leaf_map_jacobian_determinant=det))
 return out
