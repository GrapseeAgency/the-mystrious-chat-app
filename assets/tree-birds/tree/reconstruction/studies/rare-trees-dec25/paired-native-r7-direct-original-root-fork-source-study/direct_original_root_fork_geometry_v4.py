"""New physically connected lateral root branches directly on the ORIGINAL
R6 native root body, not a split/reinterpolated strip. This avoids the earlier
new substrip's four young-age strict crossings. Every original vertex and
host is retained. New root graft removes only a pair of actual adjacent
source root skin quads; resulting six-sided aperture and tapered laterals
are welded into one oriented closed woody body, not posed overlaid roots.
Source-only; strict independent actual all-age geometry gate follows.
"""
import math
import numpy as np
from grounded_root_relief import grade,need
from r6_living_side_root_body_v2 import soil_floor_bounds
from r7_actual_welded_first_lateral_root_v2 import eligible,boundary
def unit(x):
 n=float(np.linalg.norm(x));need(n>1e-14,"nondegenerate actual native parent root frame");return x/n
def layout(roots,adult,off,flat,roles):
 selected,allroots=eligible(roots,adult);need(len(selected)==2,"actual two strongest separate native long exposed parent roots")
 # Only actual original root faces; no new source strip vertices.
 face_map={tuple(sorted(flat[off[i]:off[i+1]])):int(i)for i in np.flatnonzero(np.diff(off)==4)}
 meta=[];removed={}
 for ax,L,W,angle in selected:
  R=next(q for q in roots if q["axis"]==ax);rings=np.asarray(R["rings"],np.int32);q=adult[rings].astype(float);c=q.mean(1);f=unit(c[2,:2]-c[0,:2]);side=np.array([-f[1],f[0],0.]);others=[u[3]for u in allroots if u[0]!=ax];sgn=1. if min((o-angle)%math.tau for o in others)>min((angle-o)%math.tau for o in others)else -1.;desired=sgn*side;pool=[]
  for j in (0,1,2):
   a,b=rings[j:j+2];pc=.5*(q[j].mean(0)+q[j+1].mean(0))
   for i in range(len(a)):
    k=(i+1)%len(a);l=(i+2)%len(a);f0=face_map.get(tuple(sorted([int(a[i]),int(a[k]),int(b[k]),int(b[i])])));f1=face_map.get(tuple(sorted([int(a[k]),int(a[l]),int(b[l]),int(b[k])])))
    if f0 is None or f1 is None:continue
    bd=boundary([flat[off[f0]:off[f0+1]],flat[off[f1]:off[f1+1]]]);x=adult[bd].astype(float);C=x.mean(0);n=unit(np.sum(np.cross(x-C,np.roll(x-C,-1,axis=0)),axis=0));D=unit(C-pc)
    if float(n@D)<0:n*=-1.
    h=float(C[2]-grade(C[0],C[1]));align=float(n@desired);R0=np.linalg.norm((x-C)-np.outer((x-C)@n,n),axis=1);rad=float(np.median(R0))
    if align<.64 or not -.064<h<.026 or not .020<rad<.092:continue
    # Choose actual near-grade lateral living body, not the crest or root
    # end. Root side is determined by actual measured open azimuth gap.
    score=2.1*align-17*abs(h+.010)-.12*j-.9*abs(rad-.047)
    pool.append((score,bd,f0,f1,j,i,C,h,align,rad))
  need(bool(pool),"actual original native root side contiguous face socket")
  _,bd,f0,f1,j,i,C,h,align,rad=max(pool,key=lambda x:x[0]);need(f0 not in removed and f1 not in removed,"distinct native root lateral sockets")
  f0ids=flat[off[f0]:off[f0+1]].tolist();f1ids=flat[off[f1]:off[f1+1]].tolist();shared=list(set(f0ids)&set(f1ids));need(len(shared)==2,"exact two original source quads share one native axial edge");positions=[bd.tolist().index(x)for x in shared];need((positions[0]-positions[1])%6==3,"actual six-sided old root patch opposite original common seam")
  dormant=[]
  for iz in range(6):
   ds=[min((iz-jz)%6,(jz-iz)%6)for jz in positions];need(ds[0]!=ds[1],"unique exact original dormant shared seam address");dormant.append(int(shared[int(ds[1]<ds[0])]))
  z={"axis":ax,"original_parent_rings":rings[j:j+2].tolist(),"native_old_source_socket_faces":[f0,f1],"boundary":bd.tolist(),"dormant_exact_original_shared_edge_source_map":dormant,"dormant_two_original_native_face_windings":[f0ids,f1ids],"source_station":j,"source_angular_sector":i,"actual_adult_socket_centre_m":C.tolist(),"actual_adult_socket_above_grade_m":h,"actual_side_alignment":align,"actual_parent_socket_radius_m":rad,"actual_outward_adult_direction":desired.tolist(),"actual_parent_forward_direction":np.r_[f,0.].tolist(),"actual_long_parent_root_m":L}
  removed[f0]=len(meta);removed[f1]=len(meta);meta.append(z)
 faces=[];mats=[];affected=[];v=len(adult)
 for j in range(len(off)-1):
  if j not in removed:faces.append(flat[off[j]:off[j+1]].tolist());mats.append(int(roles[j]))
 for a in meta:
  r=np.asarray(a["boundary"],np.int32);ids=np.arange(v,v+8*6,dtype=np.int32).reshape(8,6);v+=ids.size;a["new_ring_ids"]=ids.tolist();f0,f1=a["native_old_source_socket_faces"];role=int(roles[f0]);need(role==int(roles[f1]),"actual same native tissue material")
  for layer,z in enumerate(ids):
   for j in range(6):
    i=(j+1)%6;face=[int(r[j]),int(r[i]),int(z[i]),int(z[j])]
    if layer==0:
     # Dormant root patch reproduces original two actual native quads
     # *exactly*, including their original fan triangle diagonals. All
     # other newly connected faces collapse to the actual shared edge.
     # No old vertex interpolation or rounded numerical offset.
     dm=a["dormant_exact_original_shared_edge_source_map"];mapped=[int(r[j]),int(r[i]),dm[i],dm[j]]
     if len(set(mapped))==4:
      match=next(w for w in a["dormant_two_original_native_face_windings"]if set(w)==set(mapped))
      p0=next(h for h in range(4)if mapped[h:]+mapped[:h]==match);face=face[p0:]+face[:p0]
    affected.append(len(faces));faces.append(face);mats.append(role)
   r=z
  affected.append(len(faces));faces.append(r.tolist());mats.append(role)
 O=np.r_[0,np.cumsum([len(q)for q in faces])].astype(np.int64);F=np.asarray([n for q in faces for n in q],np.int32)
 return meta,O,F,np.asarray(mats,np.int32),np.asarray(affected,np.int32),v
def reshape(old,meta,v,age):
 out=np.empty((v,3),np.float32);out[:len(old)]=old;records=[]
 for a in meta:
  bd=np.asarray(a["boundary"],np.int32);ids=np.asarray(a["new_ring_ids"],np.int32);q=old[bd].astype(float);C=q.mean(0);rootq=old[np.asarray(a["original_parent_rings"],np.int32)].astype(float);rc=rootq.mean((0,1));df=rootq[1].mean(0)-rootq[0].mean(0);nn=np.sum(np.cross(q-C,np.roll(q-C,-1,axis=0)),axis=0)
  # Preserve exactly the two original source skin quads before the parent
  # becomes a substantial established juvenile root. Even dormant new
  # topology has no substitute geometry: all new positions are the
  # exact original two shared-edge vertex bytes, all other faces zero area.
  dormant=old[np.asarray(a["dormant_exact_original_shared_edge_source_map"],np.int32)]
  if age<=.29:
   for z in ids:out[z]=dormant
   records.append({"axis":a["axis"],"actual_exact_two_native_original_dormant_faces":True,"actual_native_socket_radial_m":0.,"actual_genuine_child_lateral_length_m":0.,"actual_child_growth_factor":0.,"physical_root_sections":[]});continue
  if np.linalg.norm(df)<=1e-14 or np.linalg.norm(nn)<=1e-14:
   # Actual original R6 dormant parental roots really collapse to an
   # existing native sediment point at age zero. Preserve that exact
   # degenerate skin closure until the original parent's own birth, not
   # an invented infinitesimal direction/old strip subdivision.
   for j,z in enumerate(ids):out[z]=(C+(1.-(j+1)/9.)*(q-C)).astype(np.float32)
   records.append({"axis":a["axis"],"actual_exact_dormant_parental_root_collapse":True,"actual_native_socket_radial_m":0.,"actual_genuine_child_lateral_length_m":0.,"actual_child_growth_factor":0.,"physical_root_sections":[]});continue
  f=unit(df);n=unit(nn)
  if n@(C-rc)<0:n*=-1.
  # Use actual living side normal on *each* native age. A tiny young root
  # is a genuine small connected continuation, not a new interpolated
  # dormant disk/hide-and-pop. Adult side is gradually swept axially.
  side=unit(n-.30*float(n@f)*f);D=unit(.83*n+.17*side);up=np.array([0.,0.,1.]);vertical=up-(up@D)*D
  if np.linalg.norm(vertical)<.20:vertical=f-(f@D)*D
  vertical=unit(vertical);lateral=unit(np.cross(vertical,D));W=q-C;W-=np.outer(W@D,D);R=np.column_stack((W@lateral,W@vertical));rr=np.linalg.norm(R,axis=1);need(float(rr.min())>1e-14,"original actual native root socket has six real radial sectors")
  R/=rr[:,None];r=float(np.median(rr));scale=float(np.clip(r/a["actual_parent_socket_radius_m"],0.,1.5));g=float(np.clip((age-.30)/.58,0.,1.));g=g*g*(3.-2.*g)
  cr=min(r*.74,.034*scale);need(cr>1e-12,"positive living cambial lateral root radius")
  length=cr*(5.6+4.5*g);radius=cr*np.asarray([1.,.91,.78,.62,.46,.30,.17,.07]);tvals=np.asarray([.09,.18,.30,.43,.57,.71,.86,1.]);forward=f-float(f@D)*D;forward=unit(forward);bend=forward*.19*length
  sections=[]
  for j,(t,rj) in enumerate(zip(tvals,radius)):
   cen=C+D*(length*t)+bend*t*t
   lo,hi=soil_floor_bounds(cen[:1],cen[1:2]);top=max(0.,min(.022,float(C[2]-lo[0])+cr*.65));goal=float(lo[0])+top*(1.-t)**1.8-rj-.026*scale*t*t
   # The actual near-grade mature root gradually follows native soil,
   # keeping thick tissue below it. Near the socket, local exact native
   # parent normal remains primary, no abrupt grade snap.
   b=g*t*t*(3.-2.*t);cen[2]=(1.-b)*cen[2]+b*goal
   ring=cen+rj*(R[:,0,None]*lateral+R[:,1,None]*vertical)
   if j==0:
    # Existing aperture's six source vertices are the true load-bearing
    # rim; first collar extrudes that exact patch morphology before rounder
    # cambial root body, not a separate sphere/cylinder.
    local=C+.80*(q-C)+D*(length*t)
    ring=.67*local+.33*ring
   elif j==1:
    local=C+.65*(q-C)+D*(length*t)+bend*t*t
    ring=.24*local+.76*ring
   # A real visible shallow lateral root has a rounded near-surface
   # shoulder, then an actual buried continuation. Earlier direct
   # natural offspring was almost entirely below soil at adulthood,
   # making its real bifurcation nearly illegible in close optics.
   # Retain an individual measured parent-relative crest on the first
   # three stations only, never an upturned outer pointed foot.
   crest_lift=0.
   if j<3:
    lo0,hi0=soil_floor_bounds(ring[:,0],ring[:,1]);h0=ring[:,2]-hi0;b0=ring[:,2]-lo0
    peak=min(.023,.33*r)*scale
    target=g*peak*max(0.,1.-t/.44)**1.25
    crest_lift=max(0.,min(target-float(h0.max()),-float(b0.min())-max(.003,.25*rj),.018*scale))
    ring[:,2]+=crest_lift
   gate=float(np.clip((age-.29)/.345,0.,1.));gate=gate*gate*(3.-2.*gate)
   ring=dormant.astype(float)+gate*(ring-dormant.astype(float));out[ids[j]]=ring.astype(np.float32);h=ring[:,2]-grade(ring[:,0],ring[:,1]);sections.append({"source_station":j,"physical_top_above_grade_m":float(h.max()),"physical_bottom_below_grade_m":float(h.min()),"physical_radius_m":float(rj),"actual_individual_near_soil_crest_lift_m":crest_lift,"distance_m":float(np.linalg.norm(cen-C))})
  records.append({"axis":a["axis"],"actual_native_socket_radial_m":r,"actual_genuine_child_lateral_length_m":length,"actual_child_growth_factor":g,"physical_root_sections":sections})
 need(np.array_equal(out[:len(old)],old),"all exact original native coordinates, no root replacement")
 return out,records
