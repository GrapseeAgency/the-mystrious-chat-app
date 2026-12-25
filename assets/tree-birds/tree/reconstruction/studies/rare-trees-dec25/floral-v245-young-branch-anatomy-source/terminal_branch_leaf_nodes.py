"""Biological V245 selective early woody-branch leaf emergence, source only.
Corrects actual f180 naked upper scaffold (e.g. Rhodo primary 926 0.89m
bare end, 1079 1.02m). Fixed real phyllotactic insertion stations on
existing primary/secondary cambial paths; true adjacent Rhodo terminal
flush leaf nodes, Cam alternate leaves, no enlarged organ, no moving
foliage proxy, no extra wood or adult canopy. Limit-seat supports will
use actual native source topology and every integer visible source frame.
"""
import bisect,collections,math,random
from plant_graph import length_fraction,depth_fraction,reach_frame,smooth
from vascular_skin_final import basis,wrap
from animation_plan import pioneer_rows,scale_rows
from branch_flush_plan import target,candidate_rows
from apical_node_plan import sample_curve,GOLDEN
TAU=math.tau;WITNESSES=(140,180,205)
def scale(n,f):return sample_curve(scale_rows(n['attached_scale_rows']),f)
def current_radius(a,path,u,f):
 front=length_fraction(a,f)
 if front<=u:return 0.
 _,_,r=path.at(u)
 if front<.999999:
  w=max(.008,min(.10,3*a.radii[0]/path.length));r*=.09+.91*smooth((front-u)/w)
 return r*depth_fraction(a,f)
def biological_clock(cfg,a,path,u,i,rho):
 reached=reach_frame(a,u)
 # New protective tissue opens only after fixed node is physically reached
 # and real branch tissue has begun enough radial development. Not a leaf
 # translating along a tip. Need physical >0.60mm source radial tissue
 # for existing 0.3mm limit-seat inset even in a new small branch.
 start=next((f for f in range(reached+2,min(250,a.end+31))if current_radius(a,path,u,f)>=.00060),None)
 if start is None:return None
 start+=i%2 if rho else 0
 full=start+(13 if rho else 15);substantial=start+(4 if rho else 5)
 drop=max(full+48,a.end+48,300+(i*17)%35)
 if drop>=350:return None
 return dict(reach_frame=reached,emergence_frame=start,substantial_frame=substantial,full_frame=full,senescence_frame=drop-16,abscission_frame=drop,attached_scale_rows=[(1,.00001),(start-1,.00001),(start,.10),(start+2,.36),(substantial,.68),(full,1.),(drop-1,1.),(drop,.00001),(720,.00001)],attached_pitch_rows=[(1,-.74 if rho else -.65),(start,-.74 if rho else -.65),(start+2,-.50 if rho else -.42),(substantial,-.16),(full,0.),(720,0.)])
def branch_face_lookup(skin,allowed):
 found={}
 for f in skin.faces:
  if len(f)!=4:continue
  a,b,c,d=[skin.descriptors[j]for j in f];aid=a[0]
  if aid not in allowed:continue
  n=skin.plans[aid]['n']
  if a[0]==b[0]==c[0]==d[0] and a[1]==b[1] and c[1]==d[1]==a[1]+1 and b[2]==c[2]==(a[2]+1)%n and d[2]==a[2]:found[(aid,a[1],a[2])]=f
 return found
def mapped_node(skin,lookup,a,node):
 i=a.id;u=node['station'];p=skin.plans[i];us=p['us'];N=p['n'];k=max(0,min(len(us)-2,bisect.bisect_right(us,u)-1))
 if not (us[0]+.003<u<.975):return None
 t=(u-us[k])/(us[k+1]-us[k]);want=node['desired_azimuth_rad'];choices=[j for j in range(N)if(i,k,j)in lookup]
 if not choices:return None
 j=min(choices,key=lambda j:(abs(wrap(TAU*(j+.5)/N-want)),j))
 if abs(wrap(TAU*(j+.5)/N-want))>TAU/N*1.5:return None
 f=lookup[i,k,j];frac=(want*N/TAU-j)%N;v=max(.17,min(.83,frac))if frac<1 else .5
 if t>=v:ids=(f[0],f[2],f[3]);weights=(1-t,v,t-v)
 else:ids=(f[0],f[1],f[2]);weights=(1-v,v-t,t)
 assert min(weights)>=-1e-9 and abs(sum(weights)-1)<1e-10
 _,z,r=skin.paths[i].at(u);x,y,_=basis(z,skin.ref[i]);ang=TAU*(j+v)/N
 radial=tuple(x[k]*math.cos(ang)+y[k]*math.sin(ang)for k in range(3));side=tuple(-x[k]*math.sin(ang)+y[k]*math.cos(ang)for k in range(3))
 # Keep true horizontal-radial component available for a physically falling
 # leaf at later abscission, not a vertically impossible outward fall.
 if math.hypot(radial[0],radial[1])<.42:return None
 # Name of old helper field retained for exact generic limit patch indexing;
 # here this face is genuinely source axis i, never main trunk source.
 return dict(**node,trunk_face_indices=tuple(f),triangle_indices=ids,barycentric_weights=weights,actual_radial_direction=radial,actual_side_direction=side,actual_trunk_tangent=z,parent_radius_m=r,actual_azimuth_rad=ang,actual_source_parent_face_axis_id=i)
def gap_rows(a,path,old_tracks,new_nodes):
 rows=[]
 for f in WITNESSES:
  front=length_fraction(a,f);hi=max((s for s,r in old_tracks if sample_curve(r,f)>.45 and s<=front),default=0.)
  oldgap=(front-hi)*path.length
  nj=max((n['station']for n in new_nodes if scale(n,f)>.45 and n['station']<=front),default=0.)
  rows.append(dict(frame=f,source_front=front,source_current_tissue_length_m=front*path.length,previous_substantial_leaf_gap_m=oldgap,candidate_substantial_leaf_gap_m=(front-max(hi,nj))*path.length))
 return rows
def improvement(rows):return sum((r['previous_substantial_leaf_gap_m']-r['candidate_substantial_leaf_gap_m'])*(2. if r['frame']==180 else 1.)for r in rows)
def make_candidate_plan(cfg,axes,sites,skin,slug):
 rho=slug.startswith('rho');threshold=.23 if rho else .14;minimum_spacing=.115 if rho else .078
 groups=collections.defaultdict(list);oldt=collections.defaultdict(list)
 for s in sites:
  i=s['axis'];a=axes[i]
  if a.kind!='wood' or a.order not in (1,2):continue
  groups[i].append(s['station'])
  if s.get('interim'):oldt[i].append((s['station'],scale_rows(candidate_rows(a,s,rho)if target(a,s)else pioneer_rows(s))))
 eligible=[]
 for a in axes:
  if a.kind!='wood' or a.order not in (1,2)or a.id not in skin.plans or a.birth>=205:continue
  path=skin.paths[a.id];r=gap_rows(a,path,oldt[a.id],[])
  x=max(q['previous_substantial_leaf_gap_m']for q in r)
  if x>threshold and path.length>minimum_spacing*2:eligible.append((a.id,a.order,x,r))
 # Select genuinely underleafed early scaffold only. Bound actor count and
 # source seats to avoid excessive object/shape/animation expense.
 chosen=[]
 for order,cap in ((1,8 if rho else 7),(2,10 if rho else 8)):
  ranked=sorted([r for r in eligible if r[1]==order],key=lambda r:(-r[2],r[0]))
  chosen.extend(ranked[:cap])
 lookup=branch_face_lookup(skin,{x[0]for x in chosen});nodes=[];rows=[];omitted=[]
 for aid,order,oldg,bef in chosen:
  a=axes[aid];path=skin.paths[aid];L=path.length
  stations=sorted({0.,1.,*groups[aid]});rng=random.Random(cfg['seed']+aid*10931+245834)
  picks=[];group_no=0
  # Natural discrete clusters in real intervals between previous fixed
  # leaves. Neither extend past the actual path nor add another geometry
  # axis. Multiple tiny separate insertion stations compress a Rhodo
  # flush; Camellia single alternate node in its shorter internode.
  for lo,hi in zip(stations,stations[1:]):
   if (hi-lo)*L<minimum_spacing:continue
   if (hi-lo)*L>minimum_spacing*2.3:
    centers=[lo+(hi-lo)*v for v in (.33,.67)]
   else:centers=[(lo+hi)*.5]
   for u in centers:
    count=3 if rho else 1
    width=rng.uniform(.030,.043) if rho else 0.;alpha=rng.random()*TAU
    group=[]
    for rank in range(count):
     offset=0. if count==1 else (rank/(count-1)-.5)*width/L;v=u+offset
     if not .04<v<.97:continue
     if min(abs(v-q)*L for q in stations)<(.038 if rho else .026):continue
     Lf=rng.uniform(.076,.127) if rho else rng.uniform(.055,.095)
     W=min(.044,Lf*rng.uniform(.29,.34)) if rho else min(.057,Lf*rng.uniform(.44,.55))
     pet=rng.uniform(.010,.023) if rho else rng.uniform(.005,.010)
     # Rhodo clustered alternate/pseudowhorled terminal leaves on distinct
     # nodes, no single same-plane copied cards; Cam alternate single node.
     az=(alpha+rank*GOLDEN)%TAU
     tmpid=aid*200+group_no*4+rank;t=biological_clock(cfg,a,path,v,tmpid,rho)
     if t is None:continue
     n=dict(id=tmpid,source_axis=aid,station=v,arc_length_m=v*L,original_leader_pioneer_site=None,flush_group=group_no,rank_within_flush=rank,nodes_in_group=count,desired_azimuth_rad=az,leaf_length_m=Lf,leaf_width_m=W,petiole_length_m=pet,adult_leaf_tilt=(rng.uniform(-.48,.22)if rho else rng.uniform(-.18,.54)),**t)
     n=mapped_node(skin,lookup,a,n)
     if n is None:continue
     group.append(n)
    group_no+=1
    if len(group)<(2 if rho else 1):omitted.append(dict(axis=aid,group_center_station=u,reason='No complete biological safe leaf group on unobstructed existing tissue'));continue
    picks.append(group)
  selected=[]
  for _ in range(2 if rho else 3):
   base=improvement(gap_rows(a,path,oldt[aid],selected));ranked=[]
   for group in picks:
    candidate=selected+group;x=improvement(gap_rows(a,path,oldt[aid],candidate))-base
    if x>.007:ranked.append((x,-group[0]['station'],group))
   if not ranked:break
   _,_,best=max(ranked,key=lambda q:q[:2]);selected.extend(best);picks.remove(best)
  if selected:
   nodes.extend(selected)
   rows.append(dict(source_axis=aid,order=order,old_max_gap_m=oldg,added_real_individual_leaf_nodes=len(selected),source_witness_gaps=gap_rows(a,path,oldt[aid],selected)))
 # IDs distinct from earlier V242 leader object IDs. Native adapters use
 # distinct V245 object prefix; old ledgers remain unchanged.
 nodes.sort(key=lambda n:(n['source_axis'],n['station']))
 for k,n in enumerate(nodes):n['id']=10000+k
 assert nodes and len(nodes)==len({(n['source_axis'],n['station'])for n in nodes})and len(nodes)<=(108 if rho else 45)
 return dict(species=slug,original_axis_and_site_count_unchanged=True,nodes=nodes,affected_axis_metrics=rows,candidate_unobstructed_axis_count=len(rows),chosen_underleafed_axes=[x[0]for x in chosen],omitted_blocked_or_unsafe_candidate_groups=omitted,scope='Fixed real juvenile leaf insertion stations; author/independent native physical verification still required.')
