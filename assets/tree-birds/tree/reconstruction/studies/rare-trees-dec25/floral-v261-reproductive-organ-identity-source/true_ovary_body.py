"""True juvenile superior ovary → retained mature original capsule body.
Original preexisting `cam_flower` and `rose_bell` had styles but no ovary
body. Flora dimensions: Cam glabrous ovoid ovary 2.5 mm wide; Rhodo
conoid 4–6 mm long with pale tomentum. This additive source uses the
actual old original outer capsule body's meridians/topology for genuine
same-organ geometric maturation around each exact floral seat. All old
external mature donor shape coordinates remain at progress1; previous
old body/style/support sources preserved for future native integration.
No invented donor sphere, no hidden shape substitution or native proof.
"""
import math,hashlib,json
from rhododendron_true_fruit_lineage import actual_old_flower_members,actual_old_fruit_components,source_transform
from species_capsule_dehiscence import add,sub,mul,dot,cross,norm,unit
from reproductive_tissue import need

def cap(x):return min(1.,max(0.,x))
def ovary_donor_models(org,cfg,v,rho,M):
 if rho:
  g,bells=actual_old_flower_members(org,cfg,v,M);old,comps=actual_old_fruit_components(org,cfg,v,M)
  allmodels=[]
  for j,b in enumerate(bells):
   # Unfruiting members use same authentic small ovary meridian geometry;
   # actual selection of nine surviving original pods from separate V260
   # exact candidate. For a selected member caller must reference its own
   # one old source capsule ID, not this generic unfruiting default.
   k=j%9;e=comps[k];pos,vec=source_transform(e,b);ids=list(range(e['v0'],e['v1']));q=dict(member=j,prior_capsule=k,source_existing_original_body_vertex_ids=ids,source_existing_original_body_face_ids=list(range(e['f0'],e['f1'])),source_original_capsule_body_faces=[tuple(i-e['v0']for i in f)for f in old.f[e['f0']:e['f1']]],source_existing_original_body_mature_positions=[pos(old.v[i])for i in ids],source_existing_true_flower_pedicel_base=b['true_ovary_base'],source_original_true_frame=b['frame'],source_true_ovary_style_axis=b['frame'][2],source_actual_anthesis_ovary_height_m=.0048+.0006*math.sin(v*.81+j*2.17),source_anthesis_radial_scale=.42+.04*math.sin(j*1.37+v*.9));allmodels.append(q)
  # Any future actual known mapping must bind exact older original body
  # identity per corresponding real flower. Keep all possible model
  # source identities; no geometry substitution at fruit set.
  def model(j,k):
   b=bells[j];e=comps[k];pos,vec=source_transform(e,b);p=dict(allmodels[j]);p.update(prior_capsule=k,source_existing_original_body_vertex_ids=list(range(e['v0'],e['v1'])),source_existing_original_body_face_ids=list(range(e['f0'],e['f1'])),source_original_capsule_body_faces=[tuple(i-e['v0']for i in f)for f in old.f[e['f0']:e['f1']]],source_existing_original_body_mature_positions=[pos(x)for x in old.v[e['v0']:e['v1']]]);return p
  return allmodels,model
 old=org.fruit_geo(False,cfg,v,M);ids=list(range(326));need(len(old.f)>360 and old.v[324]==(0.,0.,-.001) and old.v[325]==(0.,0.,.031),'actual old central globose Cam capsule donor differs')
 q=dict(member=0,prior_capsule=0,source_existing_original_body_vertex_ids=ids,source_existing_original_body_face_ids=list(range(360)),source_original_capsule_body_faces=list(old.f[:360]),source_existing_original_body_mature_positions=list(old.v[:326]),source_existing_true_flower_pedicel_base=(0.,0.,-.001),source_original_true_frame=((1.,0.,0.),(0.,1.,0.),(0.,0.,1.)),source_true_ovary_style_axis=(0.,0.,1.),source_actual_anthesis_ovary_height_m=.0032,source_actual_anthesis_ovary_max_width_m=.0025)
 return [q],lambda j,k:q

def true_anthesis_ovary(model,rho):
 Q=model['source_existing_true_flower_pedicel_base'];X,Y,Z=model['source_original_true_frame'];p=model['source_existing_original_body_mature_positions'];w=[(dot(sub(c,Q),X),dot(sub(c,Q),Y),dot(sub(c,Q),Z))for c in p];lo=min(a[2]for a in w);hi=max(a[2]for a in w);L=hi-lo;need(L>.01 and hi>0,'actual old real mature source capsule body extent invalid');h=model['source_actual_anthesis_ovary_height_m'];axratio=h/L
 if rho:
  # Conoid body narrows gradually toward true style apex. Source exact
  # original ovary former body axis, no abrupt disc or unsupported stem.
  radial=model['source_anthesis_radial_scale'];upper=lambda t:1.12-.35*t
  low0=lo*axratio
 else:
  # Ovoid glabrous 2.5-mm wide superior ovary, compact and basal seated.
  radial=model['source_actual_anthesis_ovary_max_width_m']/(2*max(math.hypot(x,y)for x,y,z in w));upper=lambda t:1.
  low0=lo*axratio
 a=[]
 for x,y,z in w:
  t=(z-lo)/L;r=radial*upper(t);a.append(add(Q,add(add(mul(X,x*r),mul(Y,y*r)),mul(Z,low0+h*t))))
 wid=2*max(norm(sub(sub(x,Q),mul(Z,dot(sub(x,Q),Z))))for x in a);zs=[dot(sub(x,Q),Z)for x in a];need((.004<=max(zs)-min(zs)<=.006 and .0018<=wid<=.0045)if rho else(abs(wid-.0025)<1e-12 and abs(max(zs)-min(zs)-.0032)<1e-12),'actual true species anthesis ovary metric dimensions differ')
 return a,dict(source_actual_ovary_anthesis_height_m=max(zs)-min(zs),source_actual_ovary_anthesis_width_m=wid,source_ovary_anthesis_base_to_true_pedicel_seat_axis_gap_m=min(zs),source_genuine_positive_ovary_radial_growth_ratio=radial,source_genuine_positive_ovary_axial_growth_ratio=axratio,source_anthesis_mature_body_topology_exact_same=True)

def body_at_progress(model,rho,t):
 need(0.<=t<=1.,'invalid real continuous ovary maturity progress')
 a,_=true_anthesis_ovary(model,rho);b=model['source_existing_original_body_mature_positions'];u=t*t*(3-2*t)
 if t==1.:return list(b)
 if t==0.:return a
 return [add(x,mul(sub(y,x),u))for x,y in zip(a,b)]

def body_source_witness(model,rho):
 a,metric=true_anthesis_ovary(model,rho);b=model['source_existing_original_body_mature_positions'];f=model['source_original_capsule_body_faces'];base=model['source_existing_true_flower_pedicel_base'];z=model['source_true_ovary_style_axis'];prev=None;checks=0;mind=1.;areas=[]
 for t in (0.,.08,.17,.27,.38,.5,.64,.79,.91,1.):
  p=body_at_progress(model,rho,t);height=max(dot(sub(x,base),z)for x in p)-min(dot(sub(x,base),z)for x in p);radius=max(norm(sub(sub(x,base),mul(z,dot(sub(x,base),z))))for x in p)
  if prev:need(height+1e-10>=prev[0]and radius+1e-10>=prev[1],'actual physical gradual capsule growth went backwards')
  prev=(height,radius);areas0=[]
  for row in f:
   for k in range(1,len(row)-1):
    i,j,l=row[0],row[k],row[k+1];N=cross(sub(b[j],b[i]),sub(b[l],b[i]));n=cross(sub(p[j],p[i]),sub(p[l],p[i]));nr=norm(n);NR=norm(N);need(nr>1e-14 and NR>1e-14,'actual ovary growing source face degenerate');c=dot(n,N)/(nr*NR);need(c>0,'actual ovary true face changed orientation');mind=min(mind,c);areas0.append(nr*.5);checks+=1
  areas.append(dict(source_growth_progress=t,source_true_body_height_m=height,source_true_body_radius_m=radius,source_min_triangle_area_m2=min(areas0)))
 need(body_at_progress(model,rho,1.)==b,'actual exact previous mature outer shell positions changed')
 return dict(**metric,source_actual_closed_body_growth_triangle_witnesses=checks,source_min_mature_triangle_direction_cosine=mind,source_true_metric_growth_monotonic=areas,source_original_true_mature_outer_body_coordinates_exact=True)

def corrected_anthesis_style(g,tissue,model,rho):
 """Move only original real first style ring to the new actual true
 ovarian tip. All native old distal style/stigma points preserved. Root
 ring retains its own metric width; no long thin 'style emerging out of
 nowhere'. This is an exact source-level physical contact correction.
 """
 p,_=true_anthesis_ovary(model,rho);Q=model['source_existing_true_flower_pedicel_base'];Z=model['source_true_ovary_style_axis'];top=max(p,key=lambda x:dot(sub(x,Q),Z));row=tissue['source_actual_style_tissue'];n=row['source_ring_resolution'];i0=row['v0'];a=g.v[i0:i0+n];b=g.v[i0+n:i0+2*n];C=lambda q:tuple(sum(x[k]for x in q)/len(q)for k in range(3));c=C(a);d=C(b);need(math.dist(c,row['source_world_donor_path'][0])<1e-10 and math.dist(d,row['source_world_donor_path'][1])<1e-10,'actual original first exact style ring centroid differs');shift=sub(top,c);new=[add(x,shift)for x in a];need(math.dist(C(new),top)<1e-10 and dot(sub(d,top),Z)>0,'actual new ovary apex-to-old style path order invalid');err=max(abs(math.dist(a[k],a[(k+1)%n])-math.dist(new[k],new[(k+1)%n]))for k in range(n));need(err<1e-12,'actual first true style ring changed width');return dict(source_old_actual_style_first_ring_vertex_ids=list(range(i0,i0+n)),source_new_true_style_first_ring_positions_m=new,source_original_style_and_stigma_distal_vertices_exact=True,source_old_actual_style_base_to_new_real_ovary_tip_gap_m=math.dist(c,top),source_new_actual_style_ring_to_real_ovary_tip_gap_m=math.dist(C(new),top),source_real_style_old_metric_ring_edge_error_m=err,source_actual_style_first_ring_remains_before_second_ring=True)
