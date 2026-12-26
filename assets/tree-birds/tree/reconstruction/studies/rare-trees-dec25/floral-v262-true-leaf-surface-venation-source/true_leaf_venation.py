"""Species-aware true original mature/renewal leaf surface anatomy.
Actual old Rhododendron `leaf` source adds a raised .46mm-offset midrib
and paired small tubes only on adaxial blade, despite original depressed
midrib trough shape. Flora of China: deeply impressed upper midrib and
prominent lower 15–26 pairs under compact tomentum. Retain exact leaf
blade/petiole/seat/count and all original vascular vertex IDs and faces;
move real old existing rhododendron tone-down vein geometry to physically
embedded abaxial contact, revealing already sculpted upper groove.
Camellia both sides have elevated midvein; keep all true old upper
geometry and add only a metric lower midrib using same original measured
midrib ring geometry. No leaf scale inflation, no topology bloat for
Rhodo; Cam separate additive lower donor after original face roster.
Actual native and optics still required.
"""
import math,hashlib,json

def need(x,m):
 if not x:raise RuntimeError(m)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(v,k):return tuple(x*k for x in v)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def norm(v):return math.sqrt(dot(v,v))
def avg(rows):return tuple(sum(x[k]for x in rows)/len(rows)for k in range(3))
def dig(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def _tri_z(p,a,b,c):
 x,y=p;den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
 if abs(den)<1e-18:return None
 u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den;v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den;w=1-u-v
 if min(u,v,w)<-1e-8:return None
 return u*a[2]+v*b[2]+w*c[2]
def exact_discrete_surface(blade,nu,nv,L,Lp,thickness):
 # Exact prior native-source shell_grid topology (bottom faces retain
 # original winding and fan triangulation), not just analytic blade.
 g=[[blade(i/nu,2*j/nv-1,i)for j in range(nv+1)]for i in range(nu+1)]
 def old_surface(x,y):
  t=(x-Lp)/L*nu
  if t<-1e-8 or t>nu+1e-8:return None
  i=min(nu-1,max(0,int(t)));rows=(i,)+(tuple(k for k in (i-1,i+1)if 0<=k<nu))
  for k in rows:
   for j in range(nv):
    a,b,c,d=g[k][j+1],g[k+1][j+1],g[k+1][j],g[k][j]
    z=_tri_z((x,y),a,b,c)
    if z is None:z=_tri_z((x,y),a,c,d)
    if z is not None:return z-thickness*.5
  return None
 return old_surface

def derive_lower_ring_positions(g,t,blade,thickness,L,Lp,normal,surface,petiole_tissue):
 path=t['local_path'];radii=t['radii'];n=t['resolution'];a=t['v0'];old=[];new=[];rows=[];central=len(path)==13
 for i,(p,r)in enumerate(zip(path,radii)):
  u=max(0.,min(1.,(p[0]-Lp)/L));v=min((0.,-.30,.30,-.64,.64,-.90,.90),key=lambda k:abs(blade(u,k,round(u*t['bladenu']))[1]-p[1]));base=blade(u,v,round(u*t['bladenu']));need(abs(p[0]-base[0])<1e-10 and abs(p[1]-base[1])<1e-10 and .000025<p[2]-base[2]<.0006,'actual exact old native-source raised upper vein positions differ');top_offset=p[2]-base[2]
  orig=g.v[a+i*n:a+(i+1)*n];center=avg(orig);need(math.dist(center,t['world_path'][i])<1e-10,'actual original vein tube ring centroid differs');local=[tuple(dot(sub(x,center),d)for d in t['basis'])for x in orig];outside=0;rooted=False;root_margin=None
  if central and i==0:
   # Genuine basal continuation into ORIGINAL existing petiole terminal
   # wood rather than require full cross-section over a zero-width leaf
   # blade base. Move only root ring center a quarter-mm inside actual
   # old terminal petiole segment; measure conservative inscribed tube
   # containment, then subsequent vein rings cross actual lower shell.
   A,B=petiole_tissue['local_path'][-2:];d=sub(B,A);ln=norm(d);d=mul(d,1/ln);targetp=sub(B,mul(d,.00024));targetp=add(targetp,(0.,0.,-.00010));u0=dot(sub(targetp,A),d);dist=norm(sub(sub(targetp,A),mul(d,u0)));radius=min(petiole_tissue['radii'][-2:])*math.cos(math.pi/petiole_tissue['resolution']);need(dist<radius and .00001<u0<ln,'actual true vein root not within conservative existing old petiole terminal tissue');offset=[];root_margin=radius-dist;surface_bot=targetp[2];rooted=True
  else:
   # Stop lower raised midrib a fraction before the overly narrow exact
   # old blade tip. Living leaf vein tapers into leaf tissue, never protrudes
   # as a new detached lower needle at the blade's nearly collapsed apex.
   x=p[0];y=p[1]
   if central and i==len(path)-1:x=Lp+.985*L;y=0.
   surface_bot=surface(x,y);need(surface_bot is not None,'actual original vein ring center outside actual discrete blade');raw=[]
   for dx,dy,dz in local:
    bb=surface(x+dx,y+dy)
    if bb is None:outside+=1;continue
    raw.append(surface_bot+dz-bb)
   need(len(raw)>=2 and max(raw)-min(raw)>2e-8,('actual real lower vein ring contact interval has no true discrete blade variation',i,u,v,raw,outside));correction=-(min(raw)+max(raw))*.5+.06*(max(raw)-min(raw));need(abs(correction)<=max(.00025,2*r),('actual effective source lower vein would require excessively detached ring displacement',i,u,v,r,correction));targetp=(x,y,surface_bot+correction);offset=[z+correction for z in raw];need(min(offset)<-1e-8 and max(offset)>1e-8,'actual original discrete lower shell contact failed despite physical ring correction')
  delta=sub(targetp,p);change=tuple(sum(delta[j]*t['basis'][j][k]for j in range(3))for k in range(3));nrow=[add(x,change)for x in orig];need(math.dist(avg(nrow),add(center,change))<1e-10,'actual translated lower vein ring centroid differs');err=max(abs(math.dist(q,orig[(j+1)%n])-math.dist(nrow[j],nrow[(j+1)%n]))for j,q in enumerate(orig));need(err<1e-10,'actual original real vein ring metric shape changed');rows.append(dict(old_upper_actual_center_offset_m=top_offset,old_upper_actual_highest_ring_offset_m=top_offset+max(dot(sub(x,center),normal)for x in orig)-thickness*.5,new_lower_actual_exposed_m=None if rooted else -min(offset),new_lower_actual_embed_m=None if rooted else max(offset),source_actual_conservative_petiolar_root_margin_m=root_margin,actual_original_ring_metric_edge_error_m=err,source_actual_root_ring_inside_true_old_petiole_tissue=rooted,source_actual_ring_vertex_outside_discrete_blade_count=outside,source_actual_discrete_lower_surface_ring_vertex_checks=0 if rooted else len(offset)));old.extend(orig);new.extend(nrow)
 return old,new,rows

def modified_donor(org,cfg,v,rho,M,family):
 """Intercept actual old leaf author only to record exact measured
 call geometry. Preserve old donor RNG and all nonvascular source
 points, including subordinate Rhodo real branch internals. For Cam
 collect separate lower overlay after original entire donor, all old
 vertex/face/range IDs stay byte-equivalent. Pure source only.
 """
 old_leaf=org.leaf;old_tube=org.tube;old_shell=org.shell_grid;records=[];cam=[];active=False
 def leaf(g,rho,base,phi,length,width,petiole,tilt,rng,M,young=False):
  nonlocal active
  need(not active,'nested old original leaf capture unexpected');active=True;verts0=len(g.v);faces0=len(g.f);tubes=[];shell=[]
  def tube(o,path,radii,mat,res=7,tx=lambda x:org.V(x)):
   O=tuple(tx((0.,0.,0.)));basis=tuple(sub(tuple(tx(p)),O)for p in ((1.,0.,0.),(0.,1.,0.),(0.,0.,1.)));t=dict(basis=basis,v0=len(o.v),f0=len(o.f),local_path=[tuple(x)for x in path],world_path=[tuple(tx(p))for p in path],radii=list(radii),resolution=res,mat=mat);old_tube(o,path,radii,mat,res,tx);t.update(v1=len(o.v),f1=len(o.f));tubes.append(t)
  def grid(o,fn,nu,nv,m_top,m_bottom,thick,tx,edge=None,fold=None):
   q=dict(v0=len(o.v),f0=len(o.f),fn=fn,nu=nu,nv=nv,thick=thick,top=m_top,bottom=m_bottom);old_shell(o,fn,nu,nv,m_top,m_bottom,thick,tx,edge,fold);q.update(v1=len(o.v),f1=len(o.f));shell.append(q)
  org.tube=tube;org.shell_grid=grid
  try:old_leaf(g,rho,base,phi,length,width,petiole,tilt,rng,M,young)
  finally:org.tube=old_tube;org.shell_grid=old_shell;active=False
  need(len(shell)==1 and len(tubes)>=4 and tubes[0]['v0']==verts0 and tubes[-1]['v1']==len(g.v) and tubes[0]['v1']==shell[0]['v0'] and shell[0]['v1']==tubes[1]['v0'],'actual original petiole/leaf blade/vein source ranges differ');q=shell[0];R=g.leaf_ranges[-1];normal=tuple(R['blade_normal']);need(abs(norm(normal)-1.)<1e-10 and R['first_vertex']==verts0 and R['first_face']==faces0,'actual original complete leaf source range/orientation differs')
  need(tubes[1]['resolution']==5 and len(tubes[1]['local_path'])==13 and (18<=((len(tubes)-2)//2)<=22 if rho else 7<=((len(tubes)-2)//2)<=9),'actual exact prior leaf vein source pair counts differ')
  work=tubes[1:]if rho else tubes[1:2];moved=0;ros=[];old_ranges=[];surface=exact_discrete_surface(q['fn'],q['nu'],q['nv'],length,petiole,q['thick'])
  for t in work:
   t['bladenu']=q['nu'];old,new,rows=derive_lower_ring_positions(g,t,q['fn'],q['thick'],length,petiole,normal,surface,tubes[0]);ids=list(range(t['v0'],t['v1']));need(len(ids)==len(old)==len(new),'actual old vein source range differs');old_ranges.append([ids[0],ids[-1]+1]);ros.extend(rows)
   if rho:
    # Exact original vascular topology, one physical vein now in the
    # correct lower biological location, no new vertex/face/leaf count.
    for i,p in zip(ids,new):g.v[i]=p
   else:
    # Actual lower central raised vein plus exact same old upper vein.
    # No original geometry/face/leaf IDs changed; supplemental source
    # donor uses real old ring shapes rather than generic cylinders.
    cam.append(dict(v=new,faces=[tuple(j-t['v0']for j in f)for f in g.f[t['f0']:t['f1']]],mi=list(g.mi[t['f0']:t['f1']]),source_original_upper_vertex_ids=ids,source_original_upper_face_ids=list(range(t['f0'],t['f1']))))
   moved+=len(ids)
  # Existing old upper blade groove is genuinely modeled. Measure local
  # source blade center against flank on actual original shell rather
  # than assert after blindly lowering unrelated geometry.
  groove=[]
  for u in (.2,.35,.5,.65,.8):
   a=q['fn'](u,0.,round(u*q['nu']));b=q['fn'](u,.18,round(u*q['nu']));c=q['fn'](u,-.18,round(u*q['nu']));groove.append((b[2]+c[2])*.5-a[2])
  records.append(dict(source_exact_prior_leaf_range=R,source_exact_prior_real_lateral_vein_pair_count=(len(tubes)-2)//2,source_actual_vein_vertex_count=moved,source_old_true_upper_midvein_center_offset_m=ros[0]['old_upper_actual_center_offset_m'],source_old_true_upper_midvein_highest_projection_m=ros[0]['old_upper_actual_highest_ring_offset_m'],source_actual_min_new_lower_vein_exposed_metric_m=min(x['new_lower_actual_exposed_m']for x in ros if x['new_lower_actual_exposed_m']is not None),source_actual_min_new_lower_vein_embedded_metric_m=min(x['new_lower_actual_embed_m']for x in ros if x['new_lower_actual_embed_m']is not None),source_actual_max_cross_section_metric_error_m=max(x['actual_original_ring_metric_edge_error_m']for x in ros),source_actual_discrete_surface_ring_vertex_checks=sum(x['source_actual_discrete_lower_surface_ring_vertex_checks']for x in ros),source_actual_ring_vertices_outside_discrete_blade_at_tissue_perimeter=sum(x['source_actual_ring_vertex_outside_discrete_blade_count']for x in ros),source_actual_root_ring_into_existing_real_petiole_count=sum(x['source_actual_root_ring_inside_true_old_petiole_tissue']for x in ros),source_actual_conservative_petiolar_root_insert_margin_m=min(x['source_actual_conservative_petiolar_root_margin_m']for x in ros if x['source_actual_conservative_petiolar_root_margin_m']is not None),source_actual_prior_midvein_near_upper_blade_groove_values_m=groove,source_actual_old_vein_vertex_local_ranges=old_ranges,source_original_true_blade_and_petiole_not_modified=True,source_grounded_real_mature_vein_role='original physical adaxial vein moves to abaxial'if rho else'actual additional abaxial midrib while old upper geometry preserved'))
 org.leaf=leaf
 try:
  if family=='mature':g,S=org.foliage_geo(rho,cfg,v,M,False)
  elif family=='renewal':g,S=org.foliage_geo(rho,cfg,v,M,True)
  elif family=='pioneer':g=org.pioneer_geo(rho,cfg,v,M);S=None
  else:raise RuntimeError('unknown exact old donor family')
 finally:org.leaf=old_leaf
 need(g.leaf_count==len(records)==len(g.leaf_ranges),'actual exact old leaf geometry count differs')
 return g,cam,records,S
