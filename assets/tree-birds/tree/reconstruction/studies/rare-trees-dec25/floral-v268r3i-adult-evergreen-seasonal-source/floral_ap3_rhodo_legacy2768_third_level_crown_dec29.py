"""Actual f188 original child2768 graft into already qualified original
legacy branch13 (original parent11, sibling12). Real source clocks/path and
thickness are measured, not rebuilt from a visual approximation. Exact
qualified two-branch and nine-actor donor checkpoint retained. The new
third-level shoot's true terminal foliage3940 corrected only at true cap.
Remaining original legacy axes and full crown/lifecycle are held."""
import ast,json,hashlib,math,types
from pathlib import Path
import numpy as np
from plant_graph import graph,ArcPath,living_mount_site
from animation_plan import branch_rows,evaluated_scalar_rows,wind_bin,wind_samples
from floral_ap3_rhodo_two_legacy_living_foliage_dec29 import source as qualified
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
from floral_ap3_rhodo_multi_legacy_material_source_dec29 import ray_hits,unit
from floral_ap3_rhodo_coherent_young_stage_source_v3_dec28 import rows_at,Mats
from floral_ap3_rhodo_terminal_4621_true_neck_dec28 import pose as terminal_pose
from rhododendron_crown_orientation import rho_crown_roll,rho_cluster_signature
from floral_ap3_rhodo_terminal_preformed_blade_unfold_dec28 import apply as terminal
from floral_ap3_rhodo_v4c_leaf4674_physical_early_rest_dec28 import apply as rest
from juvenile_arrangement import JUVENILE_ARRANGEMENT,flex_upper_blade
from juvenile_foliage_spacing import JUVENILE_FOLIAGE_SPACING,flex_foliage_member
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source'
def signed(P):return float(np.sum(P[:,0]*np.roll(P[:,1],-1)-P[:,1]*np.roll(P[:,0],-1))*.5)
def orient(a,b,c):return float(np.linalg.det(np.stack((b-a,c-a))))
def annulus(O,I,outer,inner):
 assert signed(O)>0 and signed(I)>0
 def inside(q,P):
  x,y=q;return bool(sum((a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0] for a,b in zip(P,np.roll(P,-1,axis=0)))%2)
 def visible(a,b,idx):
  if inside((a+b)*.5,I):return False
  for h in range(len(I)):
   k=(h+1)%len(I)
   if idx in(h,k):continue
   c,d=I[h],I[k]
   if orient(a,b,c)*orient(a,b,d)<-1e-22 and orient(c,d,a)*orient(c,d,b)<-1e-22:return False
  return True
 M,N=len(O),len(I);choices=[]
 for start in range(N):
  order=[(start+k)%N for k in range(N)];memo={(0,0):(0.,[])}
  for j in range(M+1):
   for k in range(N+1):
    if (j,k)not in memo:continue
    cost,done=memo[j,k];u=j%M;v=order[k%N];a,b=O[u],I[v]
    if not visible(a,b,v):continue
    if j<M:
     w=(j+1)%M;c=O[w];ar=.5*orient(a,c,b)
     if ar>1e-14 and visible(c,b,v) and not inside((a+c+b)/3,I):
      key=j+1,k;z=cost+float(np.linalg.norm(c-b)**2)
      if key not in memo or z<memo[key][0]:memo[key]=(z,done+[((outer[u],outer[w],inner[v]),ar)])
    if k<N:
     w=order[(k+1)%N];c=I[w];ar=.5*orient(a,c,b)
     if ar>1e-14 and visible(a,c,w)and not inside((a+c+b)/3,I):
      key=j,k+1;z=cost+float(np.linalg.norm(a-c)**2)
      if key not in memo or z<memo[key][0]:memo[key]=(z,done+[((outer[u],inner[w],inner[v]),ar)])
  if(M,N)in memo:choices.append((memo[M,N][0],start,memo[M,N][1]))
 assert choices,'new material footprint chart held'
 _,chosen,triangulation=min(choices,key=lambda z:(z[0],z[1]));faces=[x[0]for x in triangulation];areas=[x[1]for x in triangulation];assert len(faces)==M+N and abs(sum(areas)-(signed(O)-signed(I)))<1e-10
 return faces,dict(chosen=chosen,actual_min_chart_area=min(areas),actual_annulus_area=sum(areas),actual_footprint_area=signed(I))
def source(f=188):
 assert f==188;C,H,old,actors,mounts,face_host,n0,prior=qualified();folprior=json.load(open(D/'floral-ap3-rhodo-two-legacy-living-foliage-v3-f188-dec29-proof.json'));assert folprior['pass_local']and phash(C)==folprior['actual_wood_sha256']and fhash(H)==folprior['actual_wood_faces_sha256'];by={x['name']:x for x in folprior['actual_actor_rows']};assert all(phash(x['points'])==by[n]['candidate']and fhash(x['faces'])==by[n]['faces']for n,x in actors.items())
 meta12,meta13=prior['actual_source_axes'];u13=meta13['actual_original_outer_points_u'];n12=16*len(meta12['actual_original_outer_points_u'])+17;n13=16*len(u13)+17;parent_start=len(C)-n13;assert parent_start>=n12
 cfg,axes,sites=graph('rhododendron-arboreum');a=axes[2768];assert a.parent==13;path=ArcPath(a.points,a.radii);l,d=branch_rows(a);front=evaluated_scalar_rows(l,f);depth=evaluated_scalar_rows(d,f);rp=json.load(open(D/'floral-ap3-rhodo-coherent-young-stage-f188-v3-dec28-proof.json'));legacy=next(q for q in rp['actual_visible_legacy_curve_source_rows']if q['axis']==2768);assert front==legacy['actual_original_length_scalar']==1. and depth==legacy['actual_original_depth_scalar']and [a.birth,a.end]==[legacy['original_birth'],legacy['original_end']]and phash(a.points)==legacy['actual_new_source_path_sha256']and hashlib.sha256(np.asarray(a.radii,dtype='<f8').tobytes()).hexdigest()==legacy['actual_original_radii_sha256']
 rings=np.arange(parent_start,parent_start+16*len(u13)).reshape((-1,16));face_by={tuple(x):j for j,x in enumerate(H)};quads={}
 for k in range(len(u13)-1):
  for c in range(16):
   q=(c+1)%16;F=(int(rings[k,c]),int(rings[k,q]),int(rings[k+1,q]),int(rings[k+1,c]));assert F in face_by;quads[k,c]=(face_by[F],F)
 planes=[];exits=[];P=np.asarray(a.points);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
 for diag in (0,1):
  ts=[];keys=[]
  for key,(fid,F) in quads.items():
   tri=((F[0],F[1],F[2]),(F[0],F[2],F[3]))if diag==0 else((F[0],F[1],F[3]),(F[1],F[2],F[3]));ts.extend(tri);keys.extend((key,key))
  V=C[ts];planes.append((V,keys));hits=[]
  for k in range(len(P)-1):
   v=P[k+1]-P[k];length=np.linalg.norm(v);t=unit(v);h,dist=ray_hits(P[k],t,V)
   hits.extend((float(arc[k]+dist[j]),keys[j])for j in h if dist[j]<=length+1e-10)
  assert hits;exits.append(min(hits))
 distance=max(x[0]for x in exits);q,t,r=path.at(distance/path.length);u=(distance+1.5*r*depth)/path.length;assert u<.60;Q,T,root=path.at(u);Q=np.asarray(Q);T=unit(T);radius=root*depth;X=unit(np.cross(T,np.array((0.,0.,1.))))if abs(T[2])<.9 else unit(np.cross(T,np.array((0.,1.,0.))));Y=unit(np.cross(T,X));R=np.asarray([Q+radius*(math.cos(2*math.pi*j/16)*X+math.sin(2*math.pi*j/16)*Y)for j in range(16)]);material=set()
 for q in R:
  for V,keys in planes:
   h,t=ray_hits(q,-T,V);assert len(h);j=min(h,key=lambda i:t[i]);material.add(keys[j])
 k0=min(k for k,c in material);k1=max(k for k,c in material)+1;center=exits[0][1][1];cols=[((c-center+8)%16)-8 for k,c in material];c0=min(cols);c1=max(cols)+1;keys=[(k,(center+c)%16)for k in range(k0,k1)for c in range(c0,c1)];removed={quads[key][0]for key in keys};outer=[int(rings[k0,(center+c)%16])for c in range(c0,c1+1)]+[int(rings[k,(center+c1)%16])for k in range(k0+1,k1+1)]+[int(rings[k1,(center+c)%16])for c in range(c1-1,c0-1,-1)]+[int(rings[k,(center+c0)%16])for k in range(k1-1,k0,-1)]
 chart={};tri=[];uv=[]
 for k in range(k0,k1):
  for c in range(c0,c1):
   F=quads[k,(center+c)%16][1];co=((c,k),(c+1,k),(c+1,k+1),(c,k+1))
   for v,q in zip(F,co):
    if v in chart:assert chart[v]==q
    chart[v]=q
   for t in ((0,1,2),(0,2,3)):tri.append(C[[F[i]for i in t]]);uv.append(np.asarray([co[i]for i in t],float))
 tri=np.asarray(tri);rim=[];I=[]
 for q in R:
  h,t=ray_hits(q,-T,tri);assert len(h);j=min(h,key=lambda z:t[z]);p=q-t[j]*T;a0,b,c=tri[j];M=np.column_stack((b-a0,c-a0));s,v=np.linalg.lstsq(M,p-a0,rcond=None)[0];assert min(s,v,1-s-v)>=-1e-8;rim.append(p);I.append(uv[j][0]+s*(uv[j][1]-uv[j][0])+v*(uv[j][2]-uv[j][0]))
 O=np.asarray([chart[x]for x in outer],float);I=np.asarray(I);base=len(C);inner=list(range(base,base+16));G,detail=annulus(O,I,outer,inner);points=list(C)+rim
 # Original child paths and current exact tapered radius; preserve real distal
 # source node positions. Ring sectors transported along original path.
 uu=[u]+[float(q/path.length)for q in arc if u<q/path.length<=1+1e-10];assert abs(uu[-1]-1)<1e-10;profile=np.asarray(((0.,1.),(.6,1.),(.8,.95),(.9,.75),(.96,.42),(.985,.19),(1.,.085)));rr=[];oldX=X
 for s in uu:
  P0,t,r=path.at(s);t=unit(t);x=unit(oldX-t*(oldX@t));y=unit(np.cross(t,x));oldX=x;rad=r*depth*np.interp(s,profile[:,0],profile[:,1]);row=[]
  for k in range(16):phi=2*math.pi*k/16;row.append(len(points));points.append(np.asarray(P0)+rad*(math.cos(phi)*x+math.sin(phi)*y))
  rr.append(row)
 for j in range(16):k=(j+1)%16;G.append((inner[j],inner[k],rr[0][k],rr[0][j]))
 for A,B in zip(rr,rr[1:]):
  for j in range(16):k=(j+1)%16;G.append((A[j],A[k],B[k],B[j]))
 cap=len(points);points.append(np.asarray(a.points[-1]));G.extend((rr[-1][j],rr[-1][(j+1)%16],cap)for j in range(16));Z=np.asarray(points);assert np.array_equal(C,Z[:len(C)])
 # Reconstruct the exact original terminal donor, not a new visual proxy.
 i=3940;s=sites[i];assert s['axis']==2768 and s['station']==1. and not living_mount_site(s);kind,w,h=rows_at(s,f);assert kind=='foliage'and not h;M=Mats();org=types.ModuleType('rho_actual_third_level_donor');src=(E/'organs.py').read_text();exec(compile(src.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),str(E/'organs.py'),'exec'),org.__dict__);g=org.adult_annual_foliage_geo(True,cfg,s['variant'],M)[0];upper=JUVENILE_ARRANGEMENT['rhododendron-arboreum'];fol=JUVENILE_FOLIAGE_SPACING.get('rhododendron-arboreum',{});assert i not in upper
 if i in fol:
  for member,pitch,roll in fol[i]:flex_foliage_member(g,True,member,pitch,roll)
 terminal(g,i,s,w,f);rest(g,i,s,w,f);roll=rho_crown_roll(s,rho_cluster_signature(g));pred=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py';names={'qt_mul','qt_normal','quat_xyz','matrix','rotation'};nodes=[n for n in ast.parse(pred.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names];rot=next(n for n in nodes if n.name=='rotation');code=ast.unparse(rot).replace('rotation(s, roll)','rotation(s, roll, frame)').replace('], 115)','], frame)').replace('matrix(host) @ matrix(wind)','matrix(wind) @ matrix(host)');nodes=[ast.parse(code).body[0]if n.name=='rotation'else n for n in nodes];ns=dict(np=np,math=math,wind_bin=wind_bin,wind_samples=wind_samples,evaluated_scalar_rows=evaluated_scalar_rows);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(pred),'exec'),ns);P=w*np.asarray(g.v)@ns['rotation'](s,roll,f).T+np.asarray(s['point']);q=next(x for x in rp['actual_actor_rows']if x['name']=='leaf-3940');assert phash(P)==q['original_world_sha256']==q['candidate_world_sha256']and fhash(g.f)==q['faces_sha256'];V,neck=terminal_pose(P,Z[rr[-1]],Z[rr[-2]])
 detail.update(actual_parent=13,original_axis=2768,original_clock=[a.birth,a.end],original_station=a.station,actual_depth=depth,actual_ray_exits_m=exits,actual_first_ring_radius_m=radius,actual_material_keys=keys,actual_parent_removed_face_ids=sorted(removed),original_child_tip_m=list(a.points[-1]),actual_terminal_actor=dict(site=i,birth=s['birth'],scale=w,original=phash(P),new=phash(V),faces=fhash(g.f),neck=neck))
 return C,H,Z,G,removed,actors,dict(points=V,faces=g.f,neck_roles=[list(range(32))]),detail
