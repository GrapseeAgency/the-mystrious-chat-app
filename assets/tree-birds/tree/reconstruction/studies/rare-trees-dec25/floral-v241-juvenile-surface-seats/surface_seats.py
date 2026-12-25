"""V2.4.1 true low juvenile shoot attachments on existing cambial skin.

The six exact graph seats remain on the central trunk. Each gets a new
surface-seated physical support instead of a donor projected along the
trunk centerline. Exact native shape key positions are evaluated by a fixed
barycentric source-face plan, then slightly inset into cambial wood. No
adult axis/root/shape-key/graph edits or native execution here.
"""
import bisect,math
from plant_graph import ArcPath,add,mul,sub,unit,norm,dot,depth_fraction
from vascular_skin_final import basis,wrap
TAU=math.tau

def plan_surface_seats(skin,sites,slug):
 trunk=skin.plans[0];us=trunk['us'];n=trunk['n'];faces={}
 for f,aid in zip(skin.faces,skin.face_axis):
  if aid!=0 or len(f)!=4:continue
  a,b,c,d=[skin.descriptors[j] for j in f]
  if a[0]==b[0]==c[0]==d[0]==0 and a[1]==b[1] and c[1]==d[1]==a[1]+1 and b[2]==c[2]==(a[2]+1)%n and d[2]==a[2]:
   faces[(a[1],a[2])]=tuple(f)
 rho=slug.startswith('rhodo');juvs=[(i,q) for i,q in enumerate(sites) if q.get('juvenile')];assert len(juvs)==6
 result=[]
 for rank,(i,site) in enumerate(juvs):
  assert site['axis']==0
  station=site['station'];k=max(0,min(len(us)-2,bisect.bisect_right(us,station)-1));t=(station-us[k])/(us[k+1]-us[k])
  phi=(.68+rank*2.399963229728653)%TAU
  # Keep exact original axial insertion station; select nearest genuine trunk
  # surface cell, excluding any root/branch collar cutout, not a fabricated
  # surface or the original centerline. Stay away from the angular edge.
  options=[j for j in range(n) if (k,j) in faces]
  assert options,('no remaining real trunk side at exact station',station)
  j=min(options,key=lambda x:(abs(wrap(TAU*(x+.5)/n-phi)),x))
  u=max(.20,min(.80,(phi*n/TAU-j)%n if (phi*n/TAU-j)%n<1. else .5))
  # If desired angular direction lies outside the nearest available cell, use
  # that actual cell centre instead; do not project onto a removed collar.
  if abs(wrap(phi-TAU*(j+.5)/n))>TAU/n*.5:u=.5
  f=faces[k,j]
  # Barycentric coordinates on one of the fixed triangles of the actual
  # un-subdivided face. Actual shape key coordinates are linearly interpolated
  # by the native source, so these fixed weights follow the evolving tissue.
  if t>=u:ids=(f[0],f[2],f[3]);weights=(1-t,u,t-u)
  else:ids=(f[0],f[1],f[2]);weights=(1-u,u-t,t)
  assert all(x>=-1e-9 for x in weights) and abs(sum(weights)-1)<1e-12
  _,tangent,r=skin.paths[0].at(station);x,y,_=basis(tangent,skin.ref[0]);angle=TAU*(j+u)/n
  rad=unit(add(mul(x,math.cos(angle)),mul(y,math.sin(angle))))
  # Species-specific staggered ascending side shoots, not a spare vertical
  # trunk and not a horizontal spoke. True outward component is retained.
  elev=math.radians((28 if rho else 36)+7*math.sin(rank*1.85+.43))
  direction=unit(add(mul(rad,math.cos(elev)),mul(tangent,math.sin(elev))))
  assert dot(direction,rad)>.68 and 0.<dot(direction,tangent)<.80
  result.append(dict(site_index=i,original_station=station,original_source_center_m=tuple(site['point']),trunk_face_indices=f,triangle_indices=ids,barycentric_weights=weights,angular_cell=j,angular_fraction=u,radial_direction=rad,ascending_lateral_direction=direction,parent_radius_m=r,original_donor_centerline_tangent=tuple(site['tangent'])))
 assert len({x['site_index'] for x in result})==6
 return result

def seat_from_shape(plan,shape,axes,frame):
 # shape provider accepts only the three actually chosen native vertices.
 p=(0.,0.,0.)
 for idx,w in zip(plan['triangle_indices'],plan['barycentric_weights']):p=add(p,mul(tuple(shape[idx]),w))
 r=plan['parent_radius_m']*depth_fraction(axes[0],frame)
 inset=min(.006,max(.00015,.035*r))
 seat=sub(p,mul(plan['radial_direction'],inset))
 return seat,p,inset

def native_surface_support(bpy,root,site,plan,skin,core,axes,collection,obj,bulk_rows,wind_samples,Euler,Vector):
 """Native author adapter. Uses actual existing native shape keys, no new
 body model. The stored original source-graph root remains untouched."""
 i=plan['site_index'];assert root.name.startswith('Shoot seat %04d |'%i)
 support=obj('V241 true juvenile surface seat %04d'%i,None,collection)
 support.rotation_mode='QUATERNION';support.rotation_quaternion=Vector((0,0,1)).rotation_difference(Vector(plan['ascending_lateral_direction']).normalized())
 support['v241_actual_surface_support']=True;support['juvenile_site']=i;support['v241_original_graph_seat_name']=root.name
 support['v241_triangle_indices']=list(plan['triangle_indices']);support['v241_triangle_weights']=list(plan['barycentric_weights']);support['v241_radial_direction']=plan['radial_direction'];support['v241_lateral_direction']=plan['ascending_lateral_direction'];support['v241_parent_radius_m']=plan['parent_radius_m']
 keys=core.data.shape_keys.key_blocks;frames=list(core['shape_source_frames']);rows=[]
 for frame in frames:
  key=keys[0 if frame==1 else 'Cambial tissue growth frame %04d'%frame]
  class Coords:
   def __getitem__(self,j):return key.data[j].co
  seat,p,inset=seat_from_shape(plan,Coords(),axes,frame);rows.append((frame,seat))
 # Identical linear interpolation anchors to the driven cambial mesh shape
 # keys. At every subframe barycentric seat stays on the same evolving face,
 # minus the interpolated small tissue inset.
 bulk_rows(support,'location',rows,3)
 slot=int(root['wind_phase_slot']);support['wind_phase_slot']=slot
 wd=[(f,tuple(Euler(v,'XYZ').to_quaternion())) for f,v in wind_samples(slot)]
 bulk_rows(support,'delta_rotation_quaternion',wd,4)
 return support
