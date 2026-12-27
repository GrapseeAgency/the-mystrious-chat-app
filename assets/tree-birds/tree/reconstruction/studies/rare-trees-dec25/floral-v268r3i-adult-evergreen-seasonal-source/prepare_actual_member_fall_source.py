"""Actual original tissue-unit detach/landing adapters. Replace H3 generic
falling flower proxies with exact actual source corolla/petal member and
create representative falling older leaves, captured from evaluated native
source pose at release, full donor coordinates and root/soil ground seating.
Ordinary source only; native execution/optical acceptance pending."""
import argparse,ast,hashlib,json,shutil
from pathlib import Path
p=argparse.ArgumentParser()
for n in 'previous','previous-manifest','output','manifest':p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
def edit(name,fn):
 f=a.output/name;s=fn(f.read_text());ast.parse(s,filename=name);f.write_text(s)
def exact(s,old,new):
 assert s.count(old)==1,old[:120];return s.replace(old,new,1)

def org(s):
 s+='''

def detached_original_member_geo(g,member,progress,actual_vertices=None):
 # The exact real original member's faces and material indices, not
 # a recreated generic bell/leaf, scale proxy, or complete flower.
 inds,base,threshold=g.senescence_members[member]
 weight=max(0.,min(1.,progress/threshold));out=Geo();remap={j:k for k,j in enumerate(inds)}
 for j in inds:
  original=V(g.v[j]);wilt=V(g.senescence_fields[j][0]);expected=original+(wilt-original)*weight
  # Optional actual evaluated native pose at last attached frame. Source
  # proof must preserve exact mapped topology, native author compares the
  # actual visible source position to the analytic donor field first.
  pos=V(actual_vertices[j]) if actual_vertices is not None else expected
  assert (pos-expected).length<.000003
  out.vertex(pos-V(base))
 for f,mat in zip(g.f,g.mi):
  inside=sum(j in remap for j in f);assert inside in (0,len(f))
  if inside:out.face(tuple(remap[j] for j in f),mat)
 assert len(out.v)==len(inds) and len(out.f)>0
 return out,tuple(base),tuple(inds),threshold
'''
 return s
edit('organs.py',org)

def clock(s):
 s+='''

def evaluated_scalar_rows(rows,f):
 # Exact same piecewise linear channel as ordinary native modifier keys.
 for (a,x),(b,y) in zip(rows,rows[1:]):
  if a<=f<=b:return x+(y-x)*(f-a)/(b-a)
 return rows[0][1] if f<rows[0][0] else rows[-1][1]

def member_detachment_date(rows,threshold):
 # Delete Geometry selected at a strictly greater native member threshold.
 # Choose the actual first integer frame beyond threshold; later native
 # author checks float32 evaluated modifier on both source dates.
 birth=next(f for f in range(2,721) if evaluated_scalar_rows(rows,f)>threshold)
 assert evaluated_scalar_rows(rows,birth-1)<=threshold<evaluated_scalar_rows(rows,birth)
 return birth

def representative_seasonal_members(sites,rho,count=8):
 # Deterministic spread across the existing exact source graph traversal.
 # This models representative fallen organ flight, not every invisible
 # tissue across a whole adult tree. Their true source owners are retained.
 leaves=[i for i,s in enumerate(sites)if seasonal_renewal_site(s,rho)]
 flowers=[i for i,s in enumerate(sites)if s['flower']]
 def pick(x):
  assert len(x)>=count
  return [x[min(len(x)-1,round(j*(len(x)-1)/(count-1)))]for j in range(count)]
 return pick(leaves),pick(flowers)
'''
 return s
edit('animation_plan.py',clock)

def floor(s):
 s+='''

def flight_center(start,landing,t,phase,flutter_m):
 # A deterministic luffing fall: continuous start and end, bounded
 # lateral flutter, gentle gravity-driven descent. Native orientation
 # and actual shell-grade contact evaluated independently by author.
 t=max(0.,min(1.,t));w=math.sin(math.pi*t)
 return (start[0]+(landing[0]-start[0])*t+flutter_m*w*math.sin(3*math.tau*t+phase),
   start[1]+(landing[1]-start[1])*t+flutter_m*.72*w*math.sin(2*math.tau*t+phase+.6),
   start[2]+(landing[2]-start[2])*(t**1.28))

def seated_shell_height(grade,xy,rotated_vertices,depth=.00015):
 # Exact upper envelope of both possible soil triangles, every actual
 # donor shell vertex. A real supporting point touches within 0.15 mm.
 return max(grade.pair(xy[0]+p[0],xy[1]+p[1])[1]-p[2] for p in rotated_vertices)+depth

def shell_grade_min(grade,center,rotated_vertices):
 return min(center[2]+p[2]-grade.pair(center[0]+p[0],center[1]+p[1])[1] for p in rotated_vertices)
'''
 return s
edit('surface_floor.py',floor)

def author(s):
 s=exact(s,"from mathutils import Vector,Matrix,Euler","from mathutils import Vector,Matrix,Euler,Quaternion")
 s=exact(s,"add_curved_local_grass,shade_blade_rows","add_curved_local_grass,shade_blade_rows,root_cylinders,root_corridor_clear,flight_center,seated_shell_height,shell_grade_min")
 s=exact(s,"flower_senescence_rows,fruit_maturity_rows","flower_senescence_rows,fruit_maturity_rows,evaluated_scalar_rows,member_detachment_date,representative_seasonal_members")
 s=exact(s,"local_anthesis_donor,adult_annual_foliage_geo","local_anthesis_donor,adult_annual_foliage_geo,detached_original_member_geo")
 s=exact(s,"foliage_leaf_counts=[]\nfor j in range(8):","foliage_leaf_counts=[];FOL_SOURCE=[];BLOOM_SOURCE=[]\nfor j in range(8):")
 s=exact(s,"g,l=adult_annual_foliage_geo(rho,cfg,j,M);FOL.append","g,l=adult_annual_foliage_geo(rho,cfg,j,M);FOL_SOURCE.append(g);FOL.append")
 s=exact(s,"g=local_anthesis_donor(cfg,j,rho,M)\n BLOOM.append","g=local_anthesis_donor(cfg,j,rho,M);BLOOM_SOURCE.append(g)\n BLOOM.append")
 # Record actual representative actor by source ID. All original site
 # and donor identities preserved before the adult release event.
 s=exact(s,"flower_support=[]\nfor i,s in enumerate(sites):","flower_support=[];adult_fall_leaf_actors={};adult_fall_flower_actors={}\nfall_leaf_ids,fall_flower_ids=representative_seasonal_members(sites,rho,8)\nfor i,s in enumerate(sites):")
 s=exact(s,"adult_turnover_objects.append(f)\n  n=mesh_link","adult_turnover_objects.append(f)\n  if i in fall_leaf_ids:adult_fall_leaf_actors[i]=f\n  n=mesh_link")
 s=exact(s,"flower_support.append((s,bl,first_end))","flower_support.append((s,bl,first_end))\n if i in fall_flower_ids:adult_fall_flower_actors[i]=bl")
 # Remove old generic falling blossom block. Replace only adult actor source,
 # original site list, macro camera and every juvenile actor are unchanged.
 start=s.index("# Individual falling blossoms/corollas selected from real seats")
 end=s.index("# Fixed root lens for real relative scale",start)
 s=s[:start]+'''# The representative adult old leaves and petals/corollas detach from
# their own actual native donor only after all parent actors are linked and
# evaluated. Generic falling bell/full Cam flower proxies no longer used.
fall_plans=[]
for kind,ids,actor_map,donors in (('leaf',fall_leaf_ids,adult_fall_leaf_actors,FOL_SOURCE),('corolla',fall_flower_ids,adult_fall_flower_actors,BLOOM_SOURCE)):
 for sid in ids:
  site=sites[sid];donor=donors[site['variant']];member=0;threshold=donor.senescence_members[member][2]
  rows=foliage_turnover_rows(site,rho) if kind=='leaf' else flower_senescence_rows(site,rho)
  drop=member_detachment_date(rows,threshold)
  fall_plans.append((drop,kind,sid,actor_map[sid],donor,member,rows))
stage("actual_source_detachment_plans_ready",actual_leaf_releases=len(fall_leaf_ids),actual_corolla_releases=len(fall_flower_ids))
'''+s[end:]
 # The original author built all objects off-scene. Only now does native
 # actor matrix/actual GN geometry exist, capture the last attached pose.
 old='''stage("all_objects_linked",objects=len(scene.objects),action_datablocks=len(bpy.data.actions))
# Essential author state checks'''
 new='''stage("all_objects_linked",objects=len(scene.objects),action_datablocks=len(bpy.data.actions))
fall_receipts=[];cylinders=root_cylinders(axes)
# Capture actual last-attached native geometry and transform at each actual
# source-selected tissue member's discrete release. Interleave batches by
# date to avoid repeated dependency rebuilds where multiple share a frame.
for drop in sorted({row[0] for row in fall_plans}):
 group=[row for row in fall_plans if row[0]==drop]
 scene.frame_set(drop-1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 pending=[]
 for _,kind,sid,actor,donor,member,rows in group:
  eo=actor.evaluated_get(dg);mod=eo.modifiers['Adult tissue member senescence'];socket=actor['native_member_senescence_socket']
  progress=float(mod[socket]);expected=evaluated_scalar_rows(rows,drop-1);assert abs(progress-expected)<3e-6
  threshold=donor.senescence_members[member][2];assert progress<=threshold+1e-7
  exact=eo.data;assert len(exact.vertices)==len(donor.v), 'first original member already removed before source detachment'
  if kind=='corolla':
   opening=float(eo.modifiers['Botanical petal unfold'][actor['corolla_open_socket']]);assert opening>.999
  actual={i:tuple(exact.vertices[i].co) for i in donor.senescence_members[member][0]}
  geo,base,inds,th=detached_original_member_geo(donor,member,progress,actual)
  matrix=eo.matrix_world.copy();scale0=matrix.to_scale();assert max(abs(t-1.)for t in scale0)<3e-5
  q0=matrix.to_quaternion();p0=matrix@V(base)
  # Actual donor quaternion/translation at the final attached frame.
  err=max((p0+q0@V(tuple(geo.v[j][k]*scale0[k]for k in range(3)))-(matrix@V(actual[i]))).length for j,i in enumerate(inds));assert err<3e-6
  pending.append((kind,sid,actor,geo,base,inds,th,progress,p0,q0,scale0,err))
 scene.frame_set(drop);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 for kind,sid,actor,geo,base,inds,th,progress,p0,q0,scale0,err in pending:
  eo=actor.evaluated_get(dg);val=float(eo.modifiers['Adult tissue member senescence'][actor['native_member_senescence_socket']]);assert val>th
  donor=FOL_SOURCE[sites[sid]['variant']] if kind=='leaf' else BLOOM_SOURCE[sites[sid]['variant']]
  assert len(eo.data.vertices)<=len(donor.v)-len(inds), 'actual selected old tissue did not detach'
  # The actual detached unit has precisely the original selected face
  # topology and its last attached evaluated local geometry.
  me=geo.mesh(bpy,slug+' | actual detached '+kind+' %04d'%sid,materials)
  at=me.attributes.new('native_senescence_amount','FLOAT','POINT');at.data.foreach_set('value',[min(1.,progress/th)]*len(me.vertices))
  fobj=bpy.data.objects.new(('Detached evergreen leaf ' if kind=='leaf' else 'Detached flower actual member ')+f'{sid:04d}',me);environment.objects.link(fobj)
  fobj.rotation_mode='QUATERNION';fobj.scale=scale0;fobj['actual_source_site_id']=sid;fobj['actual_original_member_index']=0;fobj['actual_release_frame']=drop
  # Plane normal of the actual evaluated organ, not a stock card; the
  # curved shell keeps its own geometry and lands with a natural orientation.
  import numpy as np
  sample=np.array(geo.v);centroid=sample.mean(axis=0);_,_,vh=np.linalg.svd(sample-centroid,full_matrices=False)
  normal=V(vh[-1]);normal.normalize()
  if normal.z<0:normal=-normal
  yaw=(sid*2.399963229728653)%TAU;qend=Quaternion((0,0,1),yaw)@normal.rotation_difference(V((0,0,1)))
  def rotv(q):return [tuple(q@V(tuple(v[k]*scale0[k]for k in range(3)))) for v in geo.v]
  endv=rotv(qend);landing=None
  # Actual geometric footprint clearance from the original root atlas.
  # Bounded drift directions try the first physically admissible endpoint.
  for k in range(24):
   a=yaw+k*2.399963229728653;dist=.18+.025*k+min(.40,p0.z*.08)
   x=p0.x+dist*math.cos(a);y=p0.y+dist*math.sin(a)
   if math.hypot(x,y)<cfg['base_radius']*1.6:continue
   if not all(root_corridor_clear(x+v[0],y+v[1],cylinders,.004) for v in endv):continue
   landing=(x,y,seated_shell_height(mesh_grade,(x,y),endv));break
  assert landing is not None
  # Actual upper triangulated grade of all shell vertices at every flight
  # key, no intersection with soil. Orientation settles at the final seat.
  span=max(13,min(42,int(12+p0.z*5)));phase=yaw;locs=[];rots=[];mingrade=1e9
  for j in range(span+1):
   t=j/span;frame=drop-1+j
   q=q0.slerp(qend,t);q=Quaternion((0,0,1),.55*math.sin(math.pi*t)*math.sin(3*TAU*t+phase))@q
   if j==0:q=q0
   if j==span:q=qend
   vs=rotv(q);center=flight_center(tuple(p0),landing,t,phase,min(.16,.035+p0.z*.018))
   if j==0:center=tuple(p0)
   elif j==span:center=landing
   else:center=(center[0],center[1],max(center[2],seated_shell_height(mesh_grade,center[:2],vs)))
   gap=shell_grade_min(mesh_grade,center,vs);mingrade=min(mingrade,gap);assert gap>=-.000002
   locs.append((frame,center));rots.append((frame,tuple(q)))
  locs=[(1,locs[0][1])]+locs+[(720,landing)];rots=[(1,rots[0][1])]+rots+[(720,tuple(qend))]
  bulk_rows(fobj,'location',locs,3);bulk_rows(fobj,'rotation_quaternion',rots,4)
  # Invisible until actual first detached frame, without a visible scale
  # tween. Viewport scales remain tiny at pre-release, full size thereafter.
  bulk_rows(fobj,'hide_render',[(1,True),(drop-1,True),(drop,False),(720,False)],1,'CONSTANT')
  bulk_rows(fobj,'scale',[(1,(.00001,.00001,.00001)),(drop-1,(.00001,.00001,.00001)),(drop,tuple(scale0)),(720,tuple(scale0))],3,'CONSTANT')
  final_gap=shell_grade_min(mesh_grade,landing,endv);assert .00010<=final_gap<=.00020
  fall_receipts.append(dict(source_site_id=sid,kind=kind,member_index=0,actual_detachment_frame=drop,last_attached_actual_vertex_error_m=err,actual_original_donor_vertices=len(inds),actual_original_donor_faces=len(geo.f),actual_release_pose_world_m=tuple(p0),actual_skin_terrain_min_flight_margin_m=mingrade,actual_ground_support_margin_m=final_gap,landing=landing,actual_fall_frames=span))
stage("actual_original_detached_members_ready",count=len(fall_receipts))
# Essential author state checks'''
 assert old in s;s=s.replace(old,new,1)
 s=exact(s,"actual_adult_turnover_actors=len(adult_turnover_objects),","actual_original_member_fall_receipts=fall_receipts,actual_adult_turnover_actors=len(adult_turnover_objects),")
 s=s.replace('V268R3i1 exact attached basal ring wilt','V268R3i2 actual native source member release and terrain flight, exact attached basal ring wilt').replace('Young-V268R3i1.blend','Young-V268R3i2.blend')
 return s
edit('author.py',author)
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Representative 8 real old leaves plus 8 true original corolla/petal members per species; actual native attached pose capture, strict abscission threshold, exact soil-grade shell seating and flight keys. Native not executed, optical pending.'),indent=2,sort_keys=True)+'\n')
