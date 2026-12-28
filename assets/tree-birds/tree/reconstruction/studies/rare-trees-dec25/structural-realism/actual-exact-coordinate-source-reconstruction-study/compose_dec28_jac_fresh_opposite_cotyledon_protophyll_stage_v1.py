"""Distinct fresh biologically witnessed Jacaranda seedling (NOT historical
f15 recovery). Existing prior four original actors and source clocks remain
intact as custody. Figure4G exact species relative stage proportions:
slender hypocotyl, one bilobed opposite cotyledon pair, epicotyl then
opposite first true odd-pinnate pair and folded terminal bud. Original
whole scale and exact belowgrade roots preserved. Static stage, no invented
historical cotyledon timing, no native or app claim.
"""
from pathlib import Path
import sys,json,math
import numpy as np
from scipy.spatial.transform import Rotation
from compose_dec28_jac_f15_curved_cylindrical_hypocotyl_v3 import D,need,sha,hd,faces,faces2tris,pairs,hits,unit,K,smooth,rotate,terrain
from derive_dec28_jac_first_imparipinnate_juvenile_v2 import Mesh,tube
from derive_dec28_jac_f15_fresh_grounded_actual_root_axes_v3 import closest_triangle_pair,point_triangle
def section(V,t,fan):
 r=[]
 for i in range(11):
  j=(i+1)%11;r.append((1-t)*V[i]+t*V[11+i]);a,b=(i,j)if fan==0 else(j,i);r.append((1-t)*V[a]+t*V[11+b])
 return np.asarray(r)
def stem(V,F,fan,plane,H,priorR,aspect):
 c0=V[:11].mean(0);c1=V[11:22].mean(0);c2=V[22:33].mean(0);t=.08;seam=section(V,t,fan);cc=seam.mean(0)
 baseR=float(np.mean(np.linalg.norm(V[:11]-c0,axis=1)));h0=cc[2]-plane;assert h0>0
 # Reference Fig4G stem thickness relative to height approx 1.5–2%;
 # choose 1.8% diameter and retain true actual base belowgrade. Cotyledon
 # node at .55 of standing height, true leaf node near .965. These are
 # fresh illustration proportions, not measured actual frame chronology.
 rad=.009*H;cotZ=plane+.55*H;topZ=plane+.965*H;endZ=plane+H;flare=2*baseR
 olddir=(c1[:2]-c0[:2])/(c1[2]-c0[2]);lean=unit(c2[:2]-c0[:2])*.03
 def center(z):
  s=z-cc[2];return np.r_[cc[:2]+lean*s+(olddir-lean)*flare*(1-np.exp(-s/flare)),z]
 def tangent(z):return unit(np.r_[lean+(olddir-lean)*np.exp(-(z-cc[2])/flare),1.])
 # Clip exact original lowest ring surface at actual abovegrade seam:
 # unchanged old triangles cover all prior root/soil contact points.
 P=V.tolist();edges={}
 def edge(a,b):
  key=tuple(sorted((a,b)))
  if key not in edges:
   i,j=key;assert i<11<=j<22;edges[key]=len(P);P.append(((1-t)*V[i]+t*V[j]).tolist())
  return edges[key]
 base=[]
 for tri in faces2tris(F[:11],fan):
  poly=[]
  for a,b in zip(tri,np.roll(tri,-1)):
   ia=a<11;ib=b<11
   if ia:poly.append(int(a))
   if ia!=ib:poly.append(edge(int(a),int(b)))
  base.extend((poly[0],poly[j],poly[j+1])for j in range(1,len(poly)-1))
 ring=[]
 for i in range(11):
  j=(i+1)%11;ring.append(edge(i,11+i));a,b=(i,j)if fan==0 else(j,i);ring.append(edge(a,11+b))
 assert np.array_equal(np.asarray(P)[ring],seam)
 N=22;ax=tangent(cc[2]);off=seam-cc;oldrad=off-(off@ax)[:,None]*ax;u=unit(oldrad[0]);w=unit(np.cross(ax,u));theta=np.unwrap(np.arctan2(oldrad@w,oldrad@u));assert np.min(np.diff(theta))>0 and theta[-1]-theta[0]<2*np.pi
 rr=float(np.mean(np.linalg.norm(oldrad,axis=1)));angles=np.arange(N)*2*np.pi/N;angles+=float(np.mean(theta-angles));assert rr>rad
 bR=min(priorR,.78*rad);bl=aspect*bR;assert 0<bl<endZ-topZ
 # Cylindrical seedling shaft until first true pair, abrupt old cone
 # eliminated. Living apex source radius bounded by original prior bud.
 heights=sorted(set(np.linspace(cc[2],endZ-bl,47)[1:].tolist()+[cotZ,topZ]+[endZ-bl*.76,endZ-bl*.54,endZ-bl*.30,endZ-bl*.12,endZ]))
 def radius(z):
  s=z-cc[2];a=smooth(s/flare);h=(z-cc[2])/(topZ-cc[2]);shaft=rad*(1-.20*np.clip(h,0.,1.))
  if z<=endZ-bl:return (1-a)*rr+a*shaft
  k=(z-(endZ-bl))/bl
  # Rounded pointed plumule, not long bare woody spear.
  knots=[0.,.24,.46,.70,.88,1.];values=[.8*rad,.92*bR,bR,.82*bR,.46*bR,.10*bR]
  return float(np.interp(k,knots,values))
 prev=ring;Fnew=[]
 for z in heights:
  t0=tangent(z);u0=rotate(u,ax,t0);w0=unit(np.cross(t0,u0));q=smooth((z-cc[2])/flare);ang=(1-q)*theta+q*angles;ri=np.linalg.norm(oldrad,axis=1);r0=radius(z);R=(1-q)*ri*(r0/rr)+q*r0
  axial=(1-q)*(off@ax);U=center(z)+(np.cos(ang)[:,None]*u0+np.sin(ang)[:,None]*w0)*R[:,None]+axial[:,None]*t0
  nxt=list(range(len(P),len(P)+N));P.extend(U.tolist())
  for i in range(N):
   j=(i+1)%N;Fnew.extend(faces2tris([[prev[i],prev[j],nxt[j],nxt[i]]],fan).tolist())
  prev=nxt
 tip=len(P);P.append(center(endZ).tolist());Fnew.extend((prev[i],prev[(i+1)%N],tip)for i in range(N))
 T=np.concatenate((np.asarray(base,dtype='i4'),np.asarray(Fnew,dtype='i4'),faces2tris(F[133:],fan)));X=np.asarray(P,dtype='f4');used=np.unique(T);mp=np.full(len(X),-1,dtype='i4');mp[used]=np.arange(len(used),dtype='i4');X=X[used];T=mp[T]
 E=np.sort(np.concatenate((T[:,[0,1]],T[:,[1,2]],T[:,[2,0]])),axis=1);_,cnt=np.unique(E,axis=0,return_counts=True);assert np.all(cnt==2)
 return X,T,center,tangent,cotZ,topZ,dict(actual_original_basal_seam_height_above_true_plane_m=h0,actual_preserved_old_lower_source_triangles=len(base),actual_preserved_old_basal_root_faces=len(F[133:]),actual_source_figure_relative_cotyledon_node=.55,actual_source_figure_relative_first_true_node=.965,actual_new_juvenile_hypocotyl_radius_m=rad,actual_new_terminal_bud_radius_m=bR,actual_new_terminal_bud_length_m=bl,actual_new_tube_top_height_m=H,actual_new_plant_lateral_lean_m=float(np.linalg.norm(center(endZ)[:2]-c0[:2])),actual_new_vertex_count=len(X),actual_new_triangle_count=len(T))
def rounded_outline():
 # The actual species figure and text show membranous, broad bilobed
 # cotyledons with central distal notch. Rounded reproducible outline,
 # not a second true compound leaf or smooth generic circle.
 p=np.asarray([(0.,0.),(.28,.055),(.45,.24),(.51,.53),(.45,.82),(.32,.98),(.18,1.),(.075,.93),(0.,.73),(-.075,.93),(-.18,1.),(-.32,.98),(-.45,.82),(-.51,.53),(-.45,.24),(-.28,.055)])
 o=[]
 for i,b in enumerate(p):
  a=p[(i-1)%len(p)];c=p[(i+1)%len(p)];d=p[(i+2)%len(p)]
  for x in(0.,.25,.5,.75):o.append(.5*((2*b)+(-a+c)*x+(2*a-5*b+4*c-d)*x*x+(-a+3*b-3*c+d)*x*x*x))
 return np.asarray(o)
def cotyl(p,ray,tan,H,side):
 m=Mesh();d=unit(ray+.12*tan);L=.115*H;W=L*(1+.035*side);pet=.065*H;th=.00145*H;r=.0015*H;root=p;tip=p+d*pet
 tube(m,'actual_cotyledon_petiole',p,tip+d*r*.2,r,r*.67)
 u=unit(np.cross(tan,d));v=unit(np.cross(d,u));outline=rounded_outline();N=len(outline);C=np.array([0.,.44]);verts=[];tris=[];R=5
 for sig in(1,-1):
  for j in range(1,R+1):
   q=j/R;S=C+(outline-C)*q
   for x,y in S:
    # Slightly cupped membranous face with subdued central vein.
    arch=.025*L*y*y+.018*W*(1.-abs(x)*2)**2
    P=tip+d*(y*L)+u*(x*W)+v*(arch+sig*th*.5*(1-.78*q));verts.append(P.tolist())
  arch=.025*L*C[1]**2+.018*W;verts.append((tip+d*(C[1]*L)+v*(arch+sig*th*.5)).tolist())
 stride=R*N+1
 for s in(0,1):
  k=s*stride
  for i in range(N):
   j=(i+1)%N;f=(k+R*N,k+i,k+j);tris.append(f if s==0 else f[::-1])
  for n in range(R-1):
   for i in range(N):
    j=(i+1)%N;f=((k+n*N+i,k+(n+1)*N+i,k+(n+1)*N+j),(k+n*N+i,k+(n+1)*N+j,k+n*N+j));tris.extend(f if s==0 else tuple(x[::-1]for x in f))
 for i in range(N):
  j=(i+1)%N;a=(R-1)*N+i;b=(R-1)*N+j;tris.extend(((a,a+stride,b+stride),(a,b+stride,b)))
 m.add('deeply_bilobed_membranous_cotyledon_lamina',verts,tris)
 v=np.asarray(m.vertices,dtype='f4');t=np.asarray(m.triangles,dtype='i4');M=np.full(len(t),2,dtype='i4');M[:m.groups[0][4]]=3
 return v,t,M,m.groups[0][4],dict(physical_blade_length_m=L,physical_blade_width_m=W,physical_petiole_length_m=pet,physical_membrane_thickness_m=th,physical_petiole_radius_m=r,source_distal_bilobe_notch_fraction=.73)
def main(out):
 p=need(D/'dec28-jac-f15-four-juvenile-fresh-rooted-source-v2/fresh-jac-four-juvenile-rooted-f15-source.npz','f17be1ac18a3af19eb3b663999b3897597ec5738955c068522e739e8797c5d23')
 j=need(p.parent/'fresh-jac-four-juvenile-rooted-f15-source-receipt.json','1128245ca83e8b026d61c65195291aad0ff7f41c41f35cf1db13d65fe1b3249e')
 cur=need(D/'dec28-jac-f15-curved-cylindrical-hypocotyl-source-v3/fresh-jac-f15-curved-cylindrical-hypocotyl-source-receipt.json','2060be803e28f7538885c8d1b57079ffc778ce888966af435d9ba43ae361e073')
 old=need(D/'dec28-jac-f15-fresh-native-source-input-v2/fresh-jac-f15-native-source-input-receipt.json','e80a9d458927bd1ed503276e27e82c277dcaf9f136ea0fe03299590e20d8b811')
 clock=need(D/'DEC28-JAC-FIRST-LEAF-ORIGINAL-CLOCK-SOURCE-v1.json','d87681f05baf55533872eb4321985108312e93db2b51d1e0437c93fab680700c')
 bud=need(D/'dec28-jac-f15-four-juvenile-apex-source-v1/fresh-jac-f15-four-juvenile-apex-source-receipt.json','cba3b28d0177be0a2ef864e0ed4050ee8809ecb3160f1b0cb915afc32adff13b')
 J=json.loads(j.read_bytes());A=json.loads(cur.read_bytes());O=json.loads(old.read_bytes());B=json.loads(bud.read_bytes());assert J['actual_all_four_joint_source_pass']and A['actual_source_all_pass']and B['actual_new_apex_source_pass']
 Z=dict(np.load(p,allow_pickle=False));V=Z['root_host_world'].astype('f8');F=faces(Z['root_host_faces_flat'],Z['root_host_face_offsets']);plane=O['source_fixed_initial_ground_plane'];H=O['actual_source_plant_height_with_true_ground_intersection_m'];priorR=B['actual_fan_rows'][0]['actual_historical_bud_radius_bound_m'];aspect=B['actual_prior_jac_bud_physical_axis_aspect']
 ground=Z['ground_basis'].astype('f8')+J['actual_source_ground_pressure']*(Z['ground_pressure'].astype('f8')-Z['ground_basis'].astype('f8'));gt=[faces2tris(faces(Z['ground_corners'],Z['ground_offsets']),k)for k in(0,1)]
 Q={};exec(compile(K.read_bytes(),K.name,'exec'),Q);hosts=[];rows=[];held=[]
 for fan in(0,1):
  X,T,center,tan,cz,tz,stat=stem(V,F,fan,plane,H,priorR,aspect);tri=X.astype('f8')[T];n,hit=pairs(tri,tri,Q);aa,bb=hit[:,0],hit[:,1];keep=(aa<bb)&~np.any(T[aa,:,None]==T[bb,None,:],axis=(1,2));bad=hit[keep];stat.update(actual_full_self_narrow_pairs=n,actual_nonadjacent_self_pairs=len(bad),actual_self_witness=bad[:8].tolist())
  if len(bad):held.append([fan,'host self'])
  # All actual contact points of six unchanged roots must be under the
  # true soil; preserved old basal contact geometry, not floating/clashing.
  oldbasal=V[faces2tris(F[:11]+F[133:],fan)];rr=[]
  for i,x in enumerate(Z['six_active_roots_world'],1):
   rt=x.astype('f8')[Q['indices'](3,11,fan)];nn,h=pairs(tri,rt,Q);cp=[];near=[]
   for ai,bi in h:
    pts=Q['contact_points'](tri[ai],rt[bi])
    if not len(pts):pts=closest_triangle_pair(tri[ai],rt[bi]);near.append(float(np.linalg.norm(pts[0]-pts[1])))
    cp.extend(pts.tolist())
   cp=np.asarray(cp).reshape(-1,3);assert len(cp)>0
   burial=float(np.min(np.minimum(*[terrain(cp[:,:2],ground,t)for t in gt])-cp[:,2]));gap=max(min(float(np.linalg.norm(q-point_triangle(q,t)))for t in oldbasal)for q in cp)
   if burial<=0 or gap>Q['TOL']or max(near,default=0)>Q['TOL']:held.append([fan,i,'root witness',burial,gap])
   rr.append(dict(axis=i,actual_narrow_pairs=nn,actual_exact_root_contact_count=len(h),actual_min_true_root_contact_burial_m=burial,actual_old_basal_max_gap_m=gap))
  stat['actual_six_root_contacts']=rr;hosts.append((X,T));rows.append(stat)
 # Fresh opposite first pair using the existing two actual odd-pinnate
 # donors at old f15 source scale: rigid orientation and placement only.
 center0=center(tz);axis=tan(tz);oldP=Z['leaf_0_world'].astype('f8');dr=unit(oldP[19]-oldP[18]);ray=unit(dr-axis*(dr@axis));actors=[];arr={}
 for i in range(2):
  P=Z[f'leaf_{i}_world'].astype('f8');T=Z[f'leaf_{i}_triangles'];mat=Z[f'leaf_{i}_material_indices'];d=unit(P[19]-P[18]);rd=unit(d-axis*(d@axis));target=ray*(1 if i==0 else -1);ang=float(np.arctan2(axis@np.cross(rd,target),rd@target));R0=Rotation.from_rotvec(axis*ang).as_matrix();rel=(P-P[18])@R0.T;rr=float(np.max(np.linalg.norm(rel[:9]-(rel[:9]@unit(rel[19]-rel[18]))[:,None]*unit(rel[19]-rel[18]),axis=1)));ex=[hits(X.astype('f8')[t],center0,target)for X,t in hosts];assert all(len(x)%2 and x[0]>1.8*rr for x in ex);seat=center0+target*(min(x[0]for x in ex)-.72*rr);P1=(rel+seat).astype('f4')
  actors.append((P1,T,mat,36,dict(role='fresh opposite protophyll, same original source morphology and old f15 scale',original_actor_index=i,actual_source_prior_world_sha256=hd(Z[f'leaf_{i}_world']),actual_source_rigid_rotation_rad=ang,actual_source_rigid_BA_matrix=R0.tolist(),actual_source_fresh_seat_m=seat.tolist(),actual_source_new_node_center_m=center0.tolist(),actual_source_petiole_radial_direction=target.tolist(),actual_true_tree_ray_exits_m=[x.tolist()for x in ex],actual_petiole_radius_m=rr)))
 # Cotyledon pair at genuine lower biological node; no old clock exists.
 axis0=tan(cz);center1=center(cz);cr=unit(np.cross(axis0,ray));cr=unit(cr-axis0*(cr@axis0))
 for i in range(2):
  rr=.0015*H;target=cr*(1 if i==0 else -1);ex=[hits(X.astype('f8')[t],center1,target)for X,t in hosts];assert all(len(x)%2 and x[0]>1.8*rr for x in ex);seat=center1+target*(min(x[0]for x in ex)-.72*rr)
  P,T,M,n,stat=cotyl(seat,target,axis0,H,1 if i==0 else -1);stat.update(role='new biological cotyledon, actual specimen figure morphology, not historical actor/clock',actual_source_fresh_seat_m=seat.tolist(),actual_source_new_node_center_m=center1.tolist(),actual_source_petiole_radial_direction=target.tolist(),actual_source_host_material_ray_exits_m=[x.tolist()for x in ex]);actors.append((P,T,M,n,stat))
 for i,(P,T,mat,npet,stat)in enumerate(actors):
  tt=P.astype('f8')[T];checks=[]
  for fan,(X,F0)in enumerate(hosts):
   n,h=pairs(tt,X.astype('f8')[F0],Q);ok=h[:,0]<npet;bad=h[~ok];checks.append(dict(fan=fan,actual_narrow_pairs=n,actual_finite_petiole_contacts=int(ok.sum()),actual_distal_contacts=len(bad)))
   if not ok.any()or len(bad):held.append([i,fan,'leaf seat'])
  for fan,gg in enumerate(gt):
   n,h=pairs(tt,ground[gg],Q)
   if len(h):held.append([i,fan,'leaf ground'])
   for k,rt in enumerate(Z['six_active_roots_world'],1):
    n,h=pairs(tt,rt.astype('f8')[Q['indices'](3,11,fan)],Q)
    if len(h):held.append([i,fan,k,'leaf root'])
  for k,(W,U,*_)in enumerate(actors[:i]):
   n,h=pairs(tt,W.astype('f8')[U],Q)
   if len(h):held.append([i,k,'leaf neighbor',len(h)])
  if i>=2:
   # Cotyledon lamina independent closed shape; petiole intersects only
   # actual proximal attachment region. No nonadjacent lamina self.
   L=T[npet:];lt=P.astype('f8')[L];n,h=pairs(lt,lt,Q);aa,bb=h[:,0],h[:,1];ok=(aa<bb)&~np.any(L[aa,:,None]==L[bb,None,:],axis=(1,2))
   if ok.any():held.append([i,'cotyledon lamina self',int(ok.sum())])
   stat['actual_lamina_self_narrow_pairs']=n;stat['actual_lamina_nonadjacent_self_pairs']=int(ok.sum())
  stat['actual_leaf_checks']=checks;stat['actual_world_sha256']=hd(P);stat['actual_triangles_sha256']=hd(T);rows[0].setdefault('actual_four_fresh_organ_checks',[]).append(stat)
  arr.update({f'fresh_organ_{i}_world':P,f'fresh_organ_{i}_triangles':T,f'fresh_organ_{i}_material_indices':mat})
 result=dict(scope='Distinct reference-driven fresh static biological seedling on exact original grounded root system and source standing size. Original prior four leaves, actions, timings and fresh curved specimen preserved outside this candidate. First two previous true donor geometries reused rigidly at a genuine opposite upper node, not asserting historical source station; two new bilobed cotyledons at distinct true lower node with no historic clock. Third/fourth prior actors reserved in original source, not erased or added to this earlier biological stage. Illustration proportional inference only, not measured physical Jacaranda age or source frame/day equivalence.',biological_reference='UNESP https://repositorio.unesp.br/server/api/core/bitstreams/22cdf295-a575-438d-8fcf-41a2526d23b1/content#page=35 Figure4G actual species. Thin cylindrical hypocotyl, opposite open bilobed photosynthetic cotyledons, straight epicotyl, two opposite odd-pinnate first true leaves and tiny plumule. Reference seed scale does not scale G; standing size from existing source. Opposite species phyllotaxy verified https://repositorio.unesp.br/server/api/core/bitstreams/2c8f4a04-b524-4949-b5a7-59a596be8ff5/content#page=92 . Lower pair crossed to upper as fresh diagnostic anatomical orientation choice, not measured source angle.',source_hashes={str(x.relative_to(D)):sha(x)for x in(p,j,cur,old,clock,bud)},actual_new_static_biological_source_pass=not held,actual_held=held,actual_source_both_fans=rows)
 assert not out.exists();out.mkdir()
 if not held:
  X,T=hosts[0];arr.update(fresh_rooted_stem_world=X,fresh_rooted_stem_triangles=T,six_actual_roots_world=Z['six_active_roots_world'],original_ground_basis=Z['ground_basis'],original_ground_pressure=Z['ground_pressure'],original_ground_corners=Z['ground_corners'],original_ground_offsets=Z['ground_offsets']);ar=out/'fresh-jac-cotyledon-protophyll-stage-source.npz';np.savez_compressed(ar,**arr);result.update(actual_source_archive_sha256=sha(ar),actual_source_archive_bytes=ar.stat().st_size,actual_source_array_hashes={k:hd(v)for k,v in arr.items()})
 rec=out/'fresh-jac-cotyledon-protophyll-stage-source-receipt.json';rec.write_text(json.dumps(result,indent=2)+'\n');print(sha(rec),held,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
