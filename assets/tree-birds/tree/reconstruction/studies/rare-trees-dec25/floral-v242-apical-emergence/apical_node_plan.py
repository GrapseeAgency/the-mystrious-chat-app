"""V2.4.2 upper-leader new-leaf emergence source only.

Replace the 18 old main-leader interim pioneer displays (not graph sites,
mature crown, roots, branch foliage or lower V241 juveniles). Measured true
juvenile leaf nodes, species-specific phyllotaxy and pulse timing. No
native renderer or binary operations here.
"""
import bisect, math, random
from plant_graph import ArcPath,add,sub,mul,norm,unit,dot,reach_frame,length_fraction,depth_fraction
from vascular_skin_final import basis,wrap
from animation_plan import scale_rows
TAU=math.tau;GOLDEN=2.399963229728653

def sample_curve(rows,f):
 if f<=rows[0][0]:return rows[0][1]
 for (a,x),(b,y) in zip(rows,rows[1:]):
  if a<=f<b:return x+(y-x)*(f-a)/(b-a)
 return rows[-1][1]

def plan_leader_nodes(cfg,axes,sites,slug):
 rho=slug.startswith('rho');main=axes[0];path=ArcPath(main.points,main.radii)
 old=[(i,q) for i,q in enumerate(sites) if q.get('interim') and q['axis']==0]
 old.sort(key=lambda x:x[1]['station']);assert len(old)==18
 stations=[q['station'] for _,q in old]
 rng=random.Random(cfg['seed']+102419)
 positions=[]
 if not rho:
  # Alternate, single leaves. Interpolate real physical nodes between the
  # already measured source stations; target spacing is an illustrative
  # species-sized young-shoot model, not a claimed field-measured internode.
  for j,((i,q),(ni,nq)) in enumerate(zip(old,old[1:])):
   a=q['station'];b=nq['station'];distance=(b-a)*path.length
   subdivisions=max(1,round(distance/rng.uniform(.065,.082)))
   positions.append((a,i,j,0,1))
   for k in range(1,subdivisions):
    u=a+(b-a)*(k+rng.uniform(-.11,.11))/subdivisions
    positions.append((u,None,j,k,1))
  positions.append((stations[-1],old[-1][0],len(old)-1,0,1))
 else:
  # Source species has leaves concentrated near branch tips/flush ends.
  # Short genuinely distinct axial insertion nodes (not one fake whorl on
  # one plane), separated by naturally exposed inter-flush stem intervals.
  centres=[]
  for j,(i,q) in enumerate(old):
   if j:
    gap=(q['station']-old[j-1][1]['station'])*path.length
    if gap>.23:centres.append(((q['station']+old[j-1][1]['station'])/2,None))
   centres.append((q['station'],i))
  for n,(u,i) in enumerate(centres):
   count=(3 if n%5!=2 else 4)
   thickness=rng.uniform(.026,.043) if count==3 else rng.uniform(.039,.051)
   for k in range(count):
    offset=(k/(count-1)-.5)*thickness/path.length
    positions.append((u+offset,i if k==count//2 else None,n,k,count))
 positions.sort(key=lambda x:x[0])
 assert [q[0] for q in positions]==sorted({q[0] for q in positions})
 result=[]
 for i,(u,anchor,cluster,rank,count) in enumerate(positions):
  assert .26<u<.975
  if rho:
   angle=(cluster*GOLDEN*.83+rank*GOLDEN+rng.uniform(-.08,.08))%TAU
   L=rng.uniform(.076,.127);W=min(.044,L*rng.uniform(.29,.34));pet=rng.uniform(.010,.023);tilt=rng.uniform(-.68,.18)
  else:
   angle=(.35+i*GOLDEN+rng.uniform(-.10,.10))%TAU
   L=rng.uniform(.055,.095);W=min(.057,L*rng.uniform(.44,.55));pet=rng.uniform(.005,.010);tilt=rng.uniform(-.16,.54)
  reached=reach_frame(main,u);start=reached+1+(rank%2 if rho else 0)
  # Illustrative compressed animation clock: newly exposed small leaf
  # becomes discernible as the leader grows, not 15 frames after a
  # node exists. Real new leaves are still smaller than mature blades.
  full=start+(17 if rho else 15)
  substantial=start+(7 if rho else 6)
  retire=max(full+40,main.end+29+int((1-u)*16)+((i*11)%15))
  senesce=retire-16
  assert reached<start<=main.end and start<substantial<full<senesce<retire<365
  # Full-size older blade stays physically attached until staggered abscission.
  raw=[(1,.00001),(start-1,.00001),(start,.10),(start+3,.36),(substantial,.68),(full,1.),(retire-1,1.),(retire,.00001),(720,.00001)]
  opening=[(1,-.95 if rho else -.88),(start,-.95 if rho else -.88),(start+3,-.66 if rho else -.62),(substantial,-.24),(full,0.),(720,0.)]
  result.append(dict(id=i,source_axis=0,station=u,arc_length_m=u*path.length,original_leader_pioneer_site=anchor,flush_group=cluster,rank_within_flush=rank,nodes_in_group=count,desired_azimuth_rad=angle,leaf_length_m=L,leaf_width_m=W,petiole_length_m=pet,adult_leaf_tilt=tilt,reach_frame=reached,emergence_frame=start,substantial_frame=substantial,full_frame=full,senescence_frame=senesce,abscission_frame=retire,attached_scale_rows=raw,attached_pitch_rows=opening))
 assert {x['original_leader_pioneer_site'] for x in result if x['original_leader_pioneer_site'] is not None}=={i for i,q in old}
 return result,old

def surface_plan(skin,nodes):
 """Bind measured nodes to intact existing actual control skin triangles.
 Choose nearest safe angular cell only within a bounded angle; leave actual
 unseatable/collar space naturally bare rather than manufacture a floating
 leaf or move a leaf across the trunk."""
 us=skin.plans[0]['us'];n=skin.plans[0]['n'];lookup={}
 for f,aid in zip(skin.faces,skin.face_axis):
  if aid!=0 or len(f)!=4:continue
  a,b,c,d=[skin.descriptors[j] for j in f]
  if a[0]==b[0]==c[0]==d[0]==0 and a[1]==b[1] and c[1]==d[1]==a[1]+1 and b[2]==c[2]==(a[2]+1)%n and d[2]==a[2]:lookup[a[1],a[2]]=tuple(f)
 actual=[];omitted=[]
 for node in nodes:
  u=node['station'];k=max(0,min(len(us)-2,bisect.bisect_right(us,u)-1));t=(u-us[k])/(us[k+1]-us[k])
  desired=node['desired_azimuth_rad'];choices=[j for j in range(n) if (k,j) in lookup]
  if not choices:omitted.append(dict(**node,reason='no intact trunk-side cell at actual axial station'));continue
  j=min(choices,key=lambda v:(abs(wrap(TAU*(v+.5)/n-desired)),v))
  if abs(wrap(TAU*(j+.5)/n-desired))>TAU/n*1.8:
   omitted.append(dict(**node,reason='actual branch-collar cutout obstructs desired phyllotactic cell'));continue
  f=lookup[k,j];frac=(desired*n/TAU-j)%n;v=max(.17,min(.83,frac)) if frac<1. else .5
  if t>=v:ids=(f[0],f[2],f[3]);weights=(1-t,v,t-v)
  else:ids=(f[0],f[1],f[2]);weights=(1-v,v-t,t)
  assert all(x>=-1e-9 for x in weights) and abs(sum(weights)-1)<1e-12
  p,z,r=skin.paths[0].at(u);x,y,_=basis(z,skin.ref[0]);angle=TAU*(j+v)/n
  radial=unit(add(mul(x,math.cos(angle)),mul(y,math.sin(angle))))
  side=unit(add(mul(x,-math.sin(angle)),mul(y,math.cos(angle))))
  actual.append(dict(**node,trunk_face_indices=f,triangle_indices=ids,barycentric_weights=weights,actual_azimuth_rad=angle,actual_radial_direction=radial,actual_side_direction=side,actual_trunk_tangent=z,parent_radius_m=r))
 assert len(actual)+len(omitted)==len(nodes) and len(actual)>.80*len(nodes)
 return actual,omitted

def seat_from_shape(node,shape,axes,frame):
 p=(0.,0.,0.)
 for ix,w in zip(node['triangle_indices'],node['barycentric_weights']):p=add(p,mul(tuple(shape[ix]),w))
 r=node['parent_radius_m']*depth_fraction(axes[0],frame)
 # Petiole insertion into actual bark, not centerline. Inset remains smaller
 # in young thin wood; source subdivided-contact requires independent stock QA.
 inset=min(.0018,max(.00010,.016*r))
 q=sub(p,mul(node['actual_radial_direction'],inset))
 return q,p,inset

def source_gap(cfg,axes,old,nodes,frame,old_rows):
 path=ArcPath(axes[0].points,axes[0].radii);front=length_fraction(axes[0],frame)
 actual=[(x,sample_curve(scale_rows(x['attached_scale_rows']),frame)) for x in nodes if x['station']<=front]
 before=[(q,sample_curve(scale_rows(old_rows(q)),frame)) for i,q in old if q['station']<=front]
 def g(rows,threshold,cohorts):
  hi=max((x['station'] for x,v in rows if v>threshold),default=None);n=sum(v>threshold for x,v in rows)
  return dict(highest_station=hi,arc_gap_m=(front-hi)*path.length if hi is not None else None,**({'old_visible_cohorts':n,'old_visible_leaf_blades':n*(3 if cfg['taxon'].startswith('Rhododendron') else 1)} if cohorts else {'new_visible_individual_leaf_blades':n}))
 return dict(frame=frame,source_front=front,old=g(before,.45,True),new=g(actual,.45,False),old_small=g(before,.05,True),new_small=g(actual,.05,False))
