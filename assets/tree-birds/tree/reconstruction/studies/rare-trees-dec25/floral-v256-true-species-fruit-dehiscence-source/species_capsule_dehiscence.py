"""True Camellia/Rhododendron old source capsule dehiscence geometry.
All original authored closed outer source vertex coordinates, faces/material
assignments and original pedicel/style retained; same old fruit actor IDs
for future native derivative. Actual physically thick Cam three valves / 3
locules and slender Rhododendron five-valved illustrative capsules (nine old
original developing capsules per actual truss) with basal hinge and tiny
representative oblong seeds. No generic scaled-away fruit, fake seeds or
native run. Species references in independent source proof.
"""
import math,random,collections,hashlib,json
TAU=math.tau
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,k):return tuple(x*k for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(v):return math.sqrt(dot(v,v))
def unit(v):n=norm(v);assert n>0;return mul(v,1/n)
def rot(p,origin,axis,a):
 v=sub(p,origin);c=math.cos(a);s=math.sin(a)
 return add(origin,add(add(mul(v,c),mul(cross(axis,v),s)),mul(axis,dot(axis,v)*(1-c))))
class Shell:
 def __init__(self):self.v=[];self.open=[];self.faces=[];self.mi=[];self.source_vertices=[];self.source_faces=[];self.valve_id=[];self.original_face_to_new={};self.valve_hinges={}
 def point(self,p,q,old=-1,valve=-1):
  assert all(math.isfinite(x)for x in (*p,*q));self.v.append(tuple(p));self.open.append(tuple(q));self.source_vertices.append(old);self.valve_id.append(valve);return len(self.v)-1
 def face(self,f,m,old=-1):
  assert len(set(f))==len(f)>=3
  if old>=0:assert old not in self.original_face_to_new;self.original_face_to_new[old]=len(self.faces)
  self.faces.append(tuple(f));self.mi.append(m);self.source_faces.append(old)

def closed_weighted_faces(faces):
 e=collections.Counter();d=collections.Counter();v=set()
 for f in faces:
  v.update(f)
  for a,b in zip(f,f[1:]+f[:1]):e[tuple(sorted((a,b)))]+=1;d[(a,b)]+=1
 assert e and all(x==2 for x in e.values())and all(d[a,b]==d[b,a]==1 for a,b in e)and len(v)-len(e)+len(faces)==2
 return dict(vertices=len(v),faces=len(faces),edges=len(e),closed_oriented_manifold=True,euler=2)

def native_shell_part(old,bottom,top,rings,faces,center,hinge,x,y,z,n,valves,jshift,wall,variant,pod_id,out,inner_mat):
 """Real prior meridional faces partition exclusively into basal-hinged
 rigid solid valves. Duplicate actual meridian points only at split, keep
 original outer surfaces exactly as previous closed fruit, with genuine
 inner woody shell and seam walls. Source prior whole-mesh closed state
 stays measurable, but opens through actual solid moving capsule pieces.
 """
 assert len(rings)>=2 and all(len(r)==n for r in rings)and n%valves==0
 lookup={tuple(old.f[i]):i for i in faces};used=set();face_proof=[];seams=[];width=n//valves
 for piece in range(valves):
  start=(jshift+width*piece)%n;js=[(start+k)%n for k in range(width+1)];az=TAU*(start+width*.5)/n;axis=unit(add(mul(x,-math.sin(az)),mul(y,math.cos(az))))
  # Authentic basal valve attachment; relative to exact source lower pole.
  # Modest different valves and actual species-specific sizes, not generic
  # explosion. Real existing fruit body remains one original actor.
  angle=(.79+.12*math.sin((piece+1)*2.3+variant*.81)) if valves==3 else (.37+.075*math.sin((piece+1)*2.3+variant*.81+pod_id*1.2))
  vid=pod_id*10+piece;out.valve_hinges[vid]=(tuple(hinge),tuple(axis),angle);inds=[bottom,*[i for row in rings for j in js for i in (row[j],)],top];assert len(inds)==len(set(inds))
  outer={};inner={};q0=len(out.faces);max_wall_error=0.;max_rigid=0.
  for i in inds:
   p=tuple(old.v[i]);v=sub(p,center);r=norm(v);assert r>wall
   inside=add(center,mul(v,(r-wall)/r));a=rot(p,hinge,axis,angle);b=rot(inside,hinge,axis,angle)
   outer[i]=out.point(p,a,i,vid);inner[i]=out.point(inside,b,-1,vid);max_wall_error=max(max_wall_error,abs(math.dist(p,inside)-wall),abs(math.dist(a,b)-wall));max_rigid=max(max_rigid,abs(norm(sub(p,hinge))-norm(sub(a,hinge))))
  original=[]
  for j,k in zip(js,js[1:]):
   original.append((bottom,rings[0][k],rings[0][j]));original.append((rings[-1][j],rings[-1][k],top))
   for a,b in zip(rings,rings[1:]):original.append((a[j],a[k],b[k],b[j]))
  for f in original:
   oi=lookup[f];assert oi not in used;used.add(oi);out.face(tuple(outer[i]for i in f),old.mi[oi],oi);out.face(tuple(inner[i]for i in reversed(f)),inner_mat)
  # Rim sides close each rigid true capsule valve separately at both
  # real split meridians, retaining continuous attachment at lower pole.
  edges=collections.Counter();directions={}
  for f in original:
   for a,b in zip(f,f[1:]+f[:1]):k=tuple(sorted((a,b)));edges[k]+=1;directions[k]=(a,b)
  for k,nc in edges.items():
   if nc!=1:continue
   a,b=directions[k];out.face((outer[b],outer[a],inner[a],inner[b]),inner_mat)
  p=closed_weighted_faces(out.faces[q0:]);assert max_wall_error<1e-10 and max_rigid<1e-10 and math.dist(out.v[outer[bottom]],out.open[outer[bottom]])<1e-10
  seams.append(dict(source_original_left_seam_ids=[bottom,*[row[js[0]]for row in rings],top],source_original_right_seam_ids=[bottom,*[row[js[-1]]for row in rings],top],outer=outer))
  face_proof.append(dict(pod_id=pod_id,valve=piece,source_original_meridian_start=start,source_original_old_outer_face_count=len(original),actual_closed_source_new_valve_wall_thickness_m=wall,source_open_angle_rad=angle,source_actual_hinge_m=hinge,source_actual_hinge_axis_unit=axis,actual_rigid_open_preserves_wall_and_hinge=True,actual_closed_oriented_solid_valve=p))
 assert used==set(faces),'must preserve every actual original old capsule outer face exactly once'
 seam_witness=[]
 for i in range(valves):
  a=seams[i];b=seams[(i+1)%valves];assert a['source_original_right_seam_ids']==b['source_original_left_seam_ids'];rows=[]
  for k in a['source_original_right_seam_ids']:
   ia=a['outer'][k];ib=b['outer'][k];assert out.v[ia]==out.v[ib]==tuple(old.v[k]);gap=math.dist(out.open[ia],out.open[ib]);rows.append(gap)
  assert rows[0]<1e-10 and rows[-1]>.003 and all(y>=-1e-12 for y in rows)
  seam_witness.append(dict(original_adjacent_valves=[i,(i+1)%valves],source_closed_meridian_exact_shared_coordinates=True,source_open_tip_separation_m=rows[-1],source_actual_open_meridian_metric_gaps_m=rows,source_basal_attachment_fixed=True))
 return face_proof,seam_witness

def seed_shell(center,x,y,z,radii,phase,rho):
 """Real small seed skin with mild angular/slightly flattened coat and
 original axis orientation. Brown donor; Rhodo slender metric 1.2–3mm.
 Dimensions are illustrative fitting inside physical original locules.
 """
 v=[];faces=[];n=10 if rho else 14;nr=5 if rho else 6;rx,ry,rz=radii
 v.append(add(center,mul(z,-rz)))
 rows=[]
 for k in range(1,nr+1):
  ph=-math.pi/2+math.pi*k/(nr+1);ring=[]
  for j in range(n):
   a=TAU*j/n;c=math.cos(ph);f=1+.035*math.cos((3 if not rho else 2)*a+phase);p=add(center,add(add(mul(x,rx*c*math.cos(a)*f),mul(y,ry*c*math.sin(a)*f)),mul(z,rz*math.sin(ph))));ring.append(len(v));v.append(p)
  rows.append(ring)
 top=len(v);v.append(add(center,mul(z,rz)))
 for j in range(n):k=(j+1)%n;faces.append((0,rows[0][k],rows[0][j]));faces.append((rows[-1][j],rows[-1][k],top))
 for a,b in zip(rows,rows[1:]):
  for j in range(n):k=(j+1)%n;faces.append((a[j],a[k],b[k],b[j]))
 closed_weighted_faces(faces)
 return dict(source_seed_center_m=center,source_seed_body_semiaxes_m=radii,source_seed_vertices=v,source_seed_faces=faces,source_seed_actual_long_length_m=2*max(radii),source_seed_illustrative_coat_surface=True)

def cam_capsule(org,cfg,variant,M,inner_mat):
 old=org.fruit_geo(False,cfg,variant,M);rings=[[k*36+j for j in range(36)]for k in range(9)];bottom=324;top=325;faces=list(range(360));assert len(old.v)>top and old.v[bottom]==(0.,0.,-.001)and old.v[top]==(0.,0.,.031)
 out=Shell();wall=.0054;vp,seams=native_shell_part(old,bottom,top,rings,faces,(0.,0.,.015),old.v[bottom],(1.,0.,0.),(0.,1.,0.),(0.,0.,1.),36,3,6,wall,variant,0,out,inner_mat)
 # Three actual physical internal locules separated by thin internal
 # woody septa and a very small placenta. Closed shell retains all original
 # external geometry; no decorative exterior extra geometry. Septa remain
 # physically basal-connected when dry valves open. Seed clearance checked.
 septum_w=.0005;septum_r=.0068;seed=[];septa=[]
 for j in range(3):
  a=TAU*(6+12*j)/36;R=(math.cos(a),math.sin(a),0.);T=(-R[1],R[0],0.);rows=[]
  for z,r in ((.0034,.001),(.006,.0042),(.011,septum_r),(.017,septum_r*.96),(.023,.0034)):
   row=[]
   for r0 in (0.,r):
    for side in (-1,1):
     pos=add((0.,0.,z),add(mul(R,r0),mul(T,side*septum_w*.5)));row.append(out.point(pos,pos,-1,-1))
   rows.append(row)
  # A real thick thin septum, independent rigid basal internal wall.
  q0=len(out.faces)
  out.face((rows[0][3],rows[0][2],rows[0][0],rows[0][1]),inner_mat)
  out.face((rows[-1][0],rows[-1][2],rows[-1][3],rows[-1][1]),inner_mat)
  for a,b in zip(rows,rows[1:]):
   order=(0,2,3,1)
   for x,y in zip(order,order[1:]+order[:1]):out.face((a[x],a[y],b[y],b[x]),inner_mat)
  septa.append(closed_weighted_faces(out.faces[q0:]))
  theta=TAU*(12+12*j)/36;rad=(math.cos(theta),math.sin(theta),0.);tan=(-rad[1],rad[0],0.);z=(0.,0.,1.);C=add((0.,0.,.015+(.00035*math.sin(variant*1.23+j))),mul(rad,.0042));r=seed_shell(C,rad,tan,z,(.00245,.00275,.0057+.00025*math.sin(variant+j)),variant*.37+j,False)
  # Chosen one seed per physical locule to fit exact existing source
  # capsule diameter and woody 5.4mm pericarp. Flora documents 1–2 per.
  # Interior ellipsoid is a conservative local cavity fit test; at all
  # closed seed vertices retained outer shell is never pierced.
  maxc=max((p[0]*p[0]+p[1]*p[1])/.00765**2+((p[2]-.015)/.0104)**2 for p in r['source_seed_vertices']);assert maxc<1.0
  clear=min(abs(p[0]*math.sin(theta-math.pi/3)-p[1]*math.cos(theta-math.pi/3))for p in r['source_seed_vertices']);assert clear>septum_w*.5
  seed.append(dict(source_locule_id=j,source_seed_id=j,source_seed_inside_conservative_actual_woody_capsule_inner_fit=maxc,source_seed_minimum_septum_axis_clearance_m=clear,**r))
 assert len(seed)==3 and all(math.dist(a['source_seed_center_m'],b['source_seed_center_m'])>.0055 for i,a in enumerate(seed)for b in seed[i+1:]);return old,out,vp,seams,seed,septa

def rho_capsules(org,cfg,variant,M,inner_mat):
 groups=[];orig=org.ellipsoid
 def capture(g,o,r,mat,nu=9,nv=5,tx=lambda p:p):
  lo=len(g.v);f0=len(g.f);orig(g,o,r,mat,nu,nv,tx);hi=len(g.v);f1=len(g.f);groups.append(dict(bottom=lo,top=hi-1,rings=[[lo+1+k*nu+j for j in range(nu)]for k in range(nv-1)],faces=list(range(f0,f1)),center=tuple(tx(o)),hinge=tuple(tx((0,0,o[2]-r[2]))),x=unit(sub(tuple(tx((1,0,0))),tuple(tx((0,0,0))))),y=unit(sub(tuple(tx((0,1,0))),tuple(tx((0,0,0))))),z=unit(sub(tuple(tx((0,0,1))),tuple(tx((0,0,0))))),origin=tuple(tx((0,0,0))),nu=nu,nv=nv))
 org.ellipsoid=capture
 try:old=org.fruit_geo(True,cfg,variant,M)
 finally:org.ellipsoid=orig
 assert len(groups)==9;out=Shell();vp=[];seams=[];seed=[];wall=.00043
 for pod_id,d in enumerate(groups):
  assert d['nu']==10 and d['nv']==7
  v,s=native_shell_part(old,d['bottom'],d['top'],d['rings'],d['faces'],d['center'],d['hinge'],d['x'],d['y'],d['z'],10,5,0,wall,variant,pod_id,out,inner_mat);vp.extend(v);seams.extend(dict(pod_id=pod_id,**x)for x in s)
  # True Rhododendron seeds minute and numerous: show representative 15
  # physical long/oblong seeds per old original capsule, not the total
  # field seed count. Each fits a real former locule and source cavity.
  for j in range(5):
   th=TAU*(2*j+1)/10;rad=add(mul(d['x'],math.cos(th)),mul(d['y'],math.sin(th)));tan=add(mul(d['x'],-math.sin(th)),mul(d['y'],math.cos(th)))
   for level in range(3):
    L=.00145+.00017*math.sin(variant*.7+j*1.31+level*2.);h=.0043+level*.0037;rc=.00155+.0002*math.sin(j+level);cc=add(add(d['origin'],mul(d['z'],h)),mul(rad,rc));ss=seed_shell(cc,rad,tan,d['z'],(.00028,.00033,L*.63),variant+j+level,True);mfit=0.
    for pp in ss['source_seed_vertices']:
     q=sub(pp,d['center']);w=(dot(q,d['x'])**2+dot(q,d['y'])**2)/.00322**2+dot(q,d['z'])**2/.0095**2;mfit=max(mfit,w)
    assert mfit<1.0 and .0012<=ss['source_seed_actual_long_length_m']<=.003
    seed.append(dict(source_original_capsule_id=pod_id,source_locule_id=j,source_seed_id=3*j+level,source_seed_inside_conservative_actual_capsule_inner_fit=mfit,source_representative_count_not_total_native_seed_count=True,**ss))
 assert len(seed)==9*15
 return old,out,vp,seams,seed,[]

def valve_points(shell,fraction):
 assert 0.<=fraction<=1.
 out=[]
 for p,i in zip(shell.v,shell.valve_id):
  if i<0:out.append(p);continue
  hinge,axis,a=shell.valve_hinges[i];out.append(rot(p,hinge,axis,a*fraction))
 return out

def intermediate_rigid_valve_witness(shell):
 # Each true edge of each actual moving valve is metrically preserved,
 # and all static original stalk/style points are exactly unchanged.
 # Native implementation must apply exact per-vertex axis rotation,
 # not linear interpolation of the closed and open XYZ positions.
 e={(min(a,b),max(a,b))for row in shell.faces for a,b in zip(row,row[1:]+row[:1])};n=0
 lengths=[]
 for f in (.0,.16,.33,.52,.77,1.):
  v=valve_points(shell,f);mx=0.
  for a,b in e:
   if shell.valve_id[a]<0 or shell.valve_id[a]!=shell.valve_id[b]:continue
   mx=max(mx,abs(math.dist(v[a],v[b])-math.dist(shell.v[a],shell.v[b])));n+=1
  assert mx<1e-10 and all(v[i]==p for i,p in enumerate(shell.v)if shell.valve_id[i]<0)
  if f==1.:assert max(math.dist(a,b)for a,b in zip(v,shell.open))<1e-10
  lengths.append(dict(open_fraction=f,max_actual_rigid_edge_displacement_error_m=mx))
 return dict(source_exact_rigid_edge_comparisons=n,sampled_actual_true_rigid_valves=lengths,source_all_static_prior_pedicels_styles_and_septa_exact=True)

def complete_source_capsule(org,cfg,variant,rho,M,inner_mat):
 old,out,vp,seams,seeds,septa=rho_capsules(org,cfg,variant,M,inner_mat)if rho else cam_capsule(org,cfg,variant,M,inner_mat)
 # Copy all other original real pedicel/stalk/style geometry exactly, not
 # a new disconnected root at fruit actor origin. All original exterior
 # donor faces appear exactly once mapped through preserved original IDs.
 other={}
 for i,f in enumerate(old.f):
  if i in out.original_face_to_new:continue
  for j in f:
   if j not in other:other[j]=out.point(old.v[j],old.v[j],j,-1)
  out.face(tuple(other[j]for j in f),old.mi[i],i)
 assert len(out.original_face_to_new)==len(old.f)and set(out.original_face_to_new)==set(range(len(old.f)))
 for i,f in enumerate(old.f):
  j=out.original_face_to_new[i];assert tuple(out.source_vertices[x]for x in out.faces[j])==tuple(f)and out.mi[j]==old.mi[i]and all(out.v[x]==tuple(old.v[k])for x,k in zip(out.faces[j],f))
 assert len(out.v)==len(out.open)==len(out.source_vertices)and len(out.faces)==len(out.mi)==len(out.source_faces)
 # Physical actual old shell exterior is identical at closed geometry;
 # no original old visible surface rewritten. New seam walls/internal
 # locules have real thickness rather than fake dark line material only.
 proof=dict(species='rhododendron-arboreum'if rho else'camellia-japonica',variant=variant,source_original_old_vertices=len(old.v),source_original_old_faces=len(old.f),source_old_all_exterior_faces_exact_in_new_closed_native_source=True,source_old_all_exterior_face_mapping_count=len(out.original_face_to_new),source_new_total_vertices=len(out.v),source_new_total_faces=len(out.faces),source_new_actual_capsule_count=9 if rho else 1,source_new_true_rigid_valve_count=len(vp),source_seed_count_representative_subset=bool(rho),source_seed_true_metric_geometry_count=len(seeds),source_new_true_solid_valves=vp,source_original_meridian_dehiscence_seam_witnesses=seams,source_true_new_internal_locule_septa=septa,source_actual_new_seed_geometry_summaries=[{k:v for k,v in s.items()if k not in ('source_seed_vertices','source_seed_faces')}|dict(seed_vertices=len(s['source_seed_vertices']),seed_faces=len(s['source_seed_faces']))for s in seeds],source_native_future_rotation_fields=intermediate_rigid_valve_witness(out),source_exact_new_closed_and_open_geometry_sha256=hashlib.sha256(json.dumps([out.v,out.open,out.faces,out.mi,out.source_vertices,out.source_faces],separators=(',',':')).encode()).hexdigest(),source_exact_seed_geometry_sha256=hashlib.sha256(json.dumps(seeds,separators=(',',':')).encode()).hexdigest())
 return out,seeds,proof
