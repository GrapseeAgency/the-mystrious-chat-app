"""One new model-development Camellia axillary lateral on original leaf3768.
The true existing leaf base and qualified f145 world geometry dictate the
actual parent aperture. All original source vertices/actors and clocks are
retained. New axillary shoot grows gradually from a cambial patch and bears
alternating physical serrulate donor leaves, not a canopy card. Candidate
source date only; biological photoreal acceptance and temporal weld held.
"""
import numpy as np,math, collections
from floral_ap3_camellia_coherent_stage_final_assembly_dec28 import stage
from floral_ap3_camellia_coherent_young_stage_source_v6_dec28 import make_context
from floral_ap3_camellia_live_owner_mount_table_dec28 import unit,ray

def source(frame=145):
 assert frame==145
 skin,O,W,F,old,actors,affected,target,q=stage(frame)
 cfg=skin.cfg;axis=2608;site=3768;leaf=actors['leaf-'+str(site)]['points'];base=np.asarray(leaf[:6]).mean(0)
 idx=collections.defaultdict(dict)
 for j,(a,k,c) in enumerate(skin.descriptors):
  if a==axis:idx[k][c]=j
 N=skin.plans[axis]['n'];R=np.asarray([[W[idx[k][c]]for c in range(N)]for k in sorted(idx)]);C=R.mean(1);us=skin.plans[axis]['us'];u=.4
 lo=max(k for k,x in enumerate(us)if x<=u);hi=lo+1;t=unit(C[hi]-C[lo]);s=(u-us[lo])/(us[hi]-us[lo]);center=(1-s)*C[lo]+s*C[hi];rad=unit(base-center-t*((base-center)@t));radius,_=ray((1-s)*R[lo]+s*R[hi],center,rad,t)
 # Axillary shoot originates above the real selected leaf on its outward
 # sector; choose actual next parent strip nearest the physical axil, not
 # a post-hoc collision search or arbitrary free-floating branch position.
 aim=center+rad*radius+t*max(.002,radius*.70)
 face_by={tuple(f):j for j,f in enumerate(F)};candidates=[]
 for k in range(lo,min(hi+1,len(R)-1)):
  for c in range(N):
   d=(c+1)%N;f=(idx[k][c],idx[k][d],idx[k+1][d],idx[k+1][c]);fid=face_by.get(f)
   if fid is None:continue
   p=W[list(f)];normal=unit(np.cross(p[1]-p[0],p[2]-p[0]))
   if normal@rad>.65:candidates.append((float(np.linalg.norm(p.mean(0)-aim)),fid,f,k,c,normal))
 _,fid,aperture,k,c,normal=min(candidates,key=lambda x:(x[0],x[1]));P=W[list(aperture)];seat=P.mean(0)
 root_r=min(.42*radius,.40*min(np.linalg.norm(P-np.roll(P,-1,axis=0),axis=1)))
 # Candidate model clock: the persistent original node had leaf emergence
 # at source65, completed primary at78. Activation after that completed
 # primary flush; new lateral only, no original timing changes.
 birth=112;end=164;progress=(frame-birth)/(end-birth);progress=progress*progress*(3-2*progress)
 extent=.12*progress;direction=unit(normal+.72*t+np.array((0.,0.,.34)))
 tangent0=direction;side=unit(np.cross(tangent0,t));bend=unit(np.cross(side,tangent0));root_theta=math.atan2((P[0]-seat)@side,(P[0]-seat)@bend)
 points=[tuple(x)for x in W];faces=[];rings=[];centers=[];tangents=[];radii=[]
 for j,a in enumerate((.035,.13,.29,.49,.69,.85,1.)):
  Q=seat+extent*(a*direction+.21*a*a*np.array((0.,0.,1.))+.045*a*a*side)
  T=unit(direction+.42*a*np.array((0.,0.,1.))+.09*a*side);Y=unit(side-T*(side@T));X=unit(np.cross(Y,T));r=root_r*(1-.81*a**.8)*(.55+.45*progress);ring=[]
  for h in range(8):
   phi=root_theta+2*math.pi*h/8;ring.append(len(points));points.append(tuple(Q+r*(math.cos(phi)*X+math.sin(phi)*Y)))
  centers.append(Q);tangents.append(T);radii.append(r);rings.append(ring)
 # The actual material hole edges are the original four directed parent
 # edges. Stitch to the eight-sided live neck, with no buried tube cap.
 for h in range(4):
  a=aperture[h];b=aperture[(h+1)%4];r=rings[0];faces.extend(((a,b,r[(2*h+2)%8],r[2*h+1]),(a,r[2*h+1],r[2*h])))
 for A,B in zip(rings,rings[1:]):
  for h in range(8):faces.append((A[h],A[(h+1)%8],B[(h+1)%8],B[h]))
 cap=len(points);points.append(tuple(centers[-1]+tangents[-1]*radii[-1]*.45));faces.extend((rings[-1][h],rings[-1][(h+1)%8],cap)for h in range(8))
 # Use actual species donor shape (paired lamina, true entire petiole,
 # serrulate Camellia blade), new alternating persistent site identities.
 _,_,_,_,M,org,_=make_context();new={};nodes=[]
 for j,k in enumerate((3,5)):
  leaf_birth=birth+(12 if j==0 else 21);scale=(frame-leaf_birth)/24;scale=float(np.clip(scale,0,1));scale=scale*scale*(3-2*scale)*(.62 if j==0 else .45)
  g=org.juvenile_upper_leaf_geo(False,cfg,(site+j)%8,M);G=np.array(g.v)*scale
  T=tangents[k];Y=unit(side-T*(side@T));X=unit(np.cross(Y,T));phi=1.25+j*2.399963229728653;out=math.cos(phi)*X+math.sin(phi)*Y;across=unit(np.cross(T,out));surf,_=ray(np.asarray(points)[rings[k]],centers[k],out,T)
  # Exact current polygon radius and finite measured petiole root; same
  # true transverse surface embedding used by existing qualified mounts.
  anchor=centers[k]+out*(surf-min(.00022,surf*.30));base0=G[:6].mean(0);V=(G-base0)@np.column_stack((out,across,T)).T+anchor
  name='axil3768-leaf-'+str(j);new[name]=dict(points=V,faces=g.f);nodes.append(dict(id=name,frame_birth=leaf_birth,station_ring=k,scale=scale,actual_support_radius_m=surf))
 meta=dict(original_axil_leaf_id=site,original_parent=axis,actual_parent_face_id=fid,actual_parent_aperture=list(aperture),actual_donor_ring=k,actual_root_radius_m=root_r,actual_source_leaf_base_m=base.tolist(),actual_material_seat_m=seat.tolist(),actual_axil_distance_m=float(np.linalg.norm(aim-seat)),new_model_clock=dict(birth=birth,end=end),source_model_progress=progress,actual_shoot_polyline_m=float(np.linalg.norm(np.diff(np.asarray([seat]+centers),axis=0),axis=1).sum()),new_leaf_nodes=nodes)
 return W,F,actors,np.asarray(points),faces,fid,new,meta
