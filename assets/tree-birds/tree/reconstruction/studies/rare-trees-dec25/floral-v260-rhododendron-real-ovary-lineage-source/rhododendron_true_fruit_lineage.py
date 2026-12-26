"""Exact old 19-bell original Rhododendron donor → real nine partial-set
fruiting ovaries. Prior V256 metric valve, capsule and representative
seed shape retained through rigid local transform to selected original
true floral base. Remove only old unrelated fake fruit pedicels; source
actual persistent original flowering stalk/calyx retained once. Each
developing individual fruit expands around this actual original ovary
seat rather than whole truss translating/scaling away.
Source-only, not actual native or optics.
"""
import math,hashlib,json
from species_capsule_dehiscence import Shell,sub,add,mul,dot,cross,norm,unit,rot,complete_source_capsule,valve_points
from physical_seed_corridor import prepare_shell,choose_path
def need(x,m):
 if not x:raise RuntimeError(m)
def dig(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def actual_old_flower_members(org,cfg,v,M):
 bells=[];ped=[];active=False;oldrose=org.rose_bell;oldtube=org.tube
 def capture_tube(g,path,radii,mat,res=7,tx=lambda p:org.V(p)):
  f=len(g.f);vv=len(g.v);oldtube(g,path,radii,mat,res,tx)
  if not active:ped.append(dict(f0=f,f1=len(g.f),v0=vv,v1=len(g.v),source_original_pedicel_path=[tuple(p)for p in path]))
 def capture_rose(g,origin,direction,rng,M,scale=1,roll=0.):
  nonlocal active;f=len(g.f);vv=len(g.v);active=True
  try:oldrose(g,origin,direction,rng,M,scale,roll)
  finally:active=False
  x,y,z=org.frame_from_z(direction);x,y=x*math.cos(roll)+y*math.sin(roll),-x*math.sin(roll)+y*math.cos(roll)
  bells.append(dict(id=len(bells),true_ovary_base=tuple(origin),frame=(tuple(x),tuple(y),tuple(z)),f0=f,f1=len(g.f),v0=vv,v1=len(g.v),actual_original_calyx_face_ids=list(range(f,f+5)),source_old_actual_corolla_scale=scale,source_old_actual_roll=roll))
 org.tube=capture_tube;org.rose_bell=capture_rose
 try:g=org.rho_truss(cfg,v,M)
 finally:org.tube=oldtube;org.rose_bell=oldrose
 need(len(ped)==len(bells)==19,'actual old native-source 19 genuine inflorescence donors differ')
 for p,b in zip(ped,bells):
  need(p['f1']==b['f0'] and p['v1']==b['v0']and p['source_original_pedicel_path'][-1]==b['true_ovary_base'],'actual original stalk endpoint not genuine old individual ovary')
  b['ped']=p
 return g,bells

def actual_old_fruit_components(org,cfg,v,M):
 tubes=[];ell=[];T=org.tube;E=org.ellipsoid
 def tube(g,path,radii,mat,res=7,tx=lambda p:org.V(p)):
  f=len(g.f);vv=len(g.v);T(g,path,radii,mat,res,tx);tubes.append(dict(f0=f,f1=len(g.f),v0=vv,v1=len(g.v),path=[tuple(tx(p))for p in path]))
 def ellipse(g,o,r,mat,nu=9,nv=5,tx=lambda p:org.V(p)):
  lo=len(g.v);f=len(g.f);E(g,o,r,mat,nu,nv,tx);ell.append(dict(v0=lo,v1=len(g.v),f0=f,f1=len(g.f),old_base=tuple(tx((0.,0.,0.))),old_frame=tuple(unit(sub(tuple(tx(p)),tuple(tx((0.,0.,0.)))))for p in((1.,0.,0.),(0.,1.,0.),(0.,0.,1.)))))
 org.tube=tube;org.ellipsoid=ellipse
 try:g=org.fruit_geo(True,cfg,v,M)
 finally:org.tube=T;org.ellipsoid=E
 need(len(tubes)==18 and len(ell)==9,'actual old 9 real prior fruit capsule geometry components differ')
 for k,e in enumerate(ell):
  p=tubes[k*2];t=tubes[k*2+1];need(p['f1']==e['f0']and e['f1']==t['f0']and p['v1']==e['v0']and e['v1']==t['v0'],'old source exact capsule components not contiguous')
  e.update(ped=p,style=t)
 return g,ell

def source_transform(old,new):
 P=old['old_base'];A=old['old_frame'];Q=new['true_ovary_base'];B=new['frame']
 def vec(v):return tuple(sum(dot(v,a)*b[j]for a,b in zip(A,B))for j in range(3))
 def pos(p):return add(Q,vec(sub(p,P)))
 need(math.dist(pos(P),Q)<1e-12 and all(abs(norm(x)-1.)<1e-7 for x in B),'actual old→true ovary rigid transform invalid')
 return pos,vec

def sep_on_axis(a,b,d):
 if norm(d)<1e-12:return -1e9
 d=unit(d);A=[x[0]*d[0]+x[1]*d[1]+x[2]*d[2] for x in a];B=[x[0]*d[0]+x[1]*d[1]+x[2]*d[2] for x in b];return max(min(A)-max(B),min(B)-max(A))
def separation_lower_bound(a,b,axes):
 return max(sep_on_axis(a,b,d)for d in axes if norm(d)>1e-10)

def choose_true_berries(oldfruit,bells,oldpod,prior_shell,variant):
 # Choose 9 actual true existing flowering bell bases with genuinely
 # spatially separated full open capsule envelopes. No patterned
 # invented fruit truss; deterministic illustrative subset.
 cand=[]
 for j,b in enumerate(bells):
  pos,vec=source_transform(oldpod[0],b);pts=[pos(q)for q,k in zip(prior_shell.open,prior_shell.valve_id)if k>=0 and k//10==0];c=add(b['true_ovary_base'],mul(b['frame'][2],.009))
  cand.append(dict(pts=pts,c=c,b=b))
 pair={}
 for i,a in enumerate(cand):
  for j,b in enumerate(cand[i+1:],i+1):
   d=sub(a['c'],b['c']);A=a['b']['frame'];B=b['b']['frame'];axes=[d,*A,*B,*[cross(x,y)for x in A for y in B],*[(math.cos(k*math.pi/8),math.sin(k*math.pi/8),z)for k in range(8)for z in (-.5,0.,.5)]]
   pair[i,j]=separation_lower_bound(a['pts'],b['pts'],axes)
 def p(a,b):return pair[tuple(sorted((a,b)))]
 # Try real existing members as first seeds, choose a deterministic
 # maximin genuine subset with a good clearance bound. Candidate
 # order varied by true original variant; result still real geometry.
 ranked=[]
 for start in range(19):
  q=[start]
  while len(q)<9:
   choices=[(min(p(j,k)for k in q),.000001*math.sin(1.7*j+variant*.91),j)for j in range(19)if j not in q];q.append(max(choices)[2])
  low=min(p(i,j)for k,i in enumerate(q)for j in q[k+1:]);ranked.append((low,.000001*math.sin(start*3.17+variant*.72),q))
 score,_,q=max(ranked);return q,score

def true_lineage(org,cfg,v,M,inner_mat):
 flower,bells=actual_old_flower_members(org,cfg,v,M);old,components=actual_old_fruit_components(org,cfg,v,M);prior,oldseeds,oldproof=complete_source_capsule(org,cfg,v,True,M,inner_mat);chosen,score=choose_true_berries(old,bells,components,prior,v)
 # Map old nine source pod IDs to true selected member nearest azimuth
 # directions, preserving source capsule identities and metric shapes.
 available=set(chosen);mapping={}
 for k,e in enumerate(components):
  d=e['old_frame'][2];j=min(available,key=lambda i:(-dot(d,bells[i]['frame'][2]),i));available.remove(j);mapping[k]=j
 need(len(set(mapping.values()))==9,'actual same original flower ovary selected twice')
 tf={k:source_transform(components[k],bells[j])for k,j in mapping.items()}
 old_vertex_pod={};removed_f=set();removed_v=set()
 for k,e in enumerate(components):
  for i in range(e['ped']['v0'],e['style']['v1']):old_vertex_pod[i]=k
  removed_f.update(range(e['ped']['f0'],e['ped']['f1']));removed_v.update(range(e['ped']['v0'],e['ped']['v1']))
 def pod(i):
  val=prior.valve_id[i];x=prior.source_vertices[i]
  if val>=0:return val//10
  return old_vertex_pod[x]if x>=0 else -1
 out=Shell();remap={};vertices_by_pod=collections_by={i:[]for i in mapping}
 for i,f in enumerate(prior.faces):
  if prior.source_faces[i]in removed_f:continue
  for j in f:
   if j in remap:continue
   k=pod(j);need(k>=0 and prior.source_vertices[j]not in removed_v,'actual retained fruit source vertex partition differs');pos,vec=tf[k];r=out.point(pos(prior.v[j]),pos(prior.open[j]),prior.source_vertices[j],prior.valve_id[j]);remap[j]=r;vertices_by_pod[k].append(r)
  out.face(tuple(remap[j]for j in f),prior.mi[i],prior.source_faces[i])
 for val,(h,z,a)in prior.valve_hinges.items():
  pos,vec=tf[val//10];out.valve_hinges[val]=(pos(h),vec(z),a)
 need(set(out.original_face_to_new)==set(prior.original_face_to_new)-removed_f,'actual original real capsule body/style old surface identity map incomplete')
 # Every old true fruit vertex (except old unrelated pedicels) only
 # rigidly changes actual pose; original capsule body shape preserved.
 edge_err=0.
 for oldf in prior.faces:
  if any(j not in remap for j in oldf):continue
  for a,b in zip(oldf,oldf[1:]+oldf[:1]):
   edge_err=max(edge_err,abs(math.dist(prior.v[a],prior.v[b])-math.dist(out.v[remap[a]],out.v[remap[b]])))
 need(edge_err<1e-10,'old real source capsule body metric shape changed')
 seed=[]
 for oldseed in oldseeds:
  k=oldseed['source_original_capsule_id'];pos,_=tf[k];q=dict(oldseed);q['source_existing_true_flower_member_id']=mapping[k];q['source_seed_center_m']=pos(q['source_seed_center_m']);q['source_seed_vertices']=[pos(p)for p in q['source_seed_vertices']];need(max(abs(math.dist(a,b)-math.dist(c,d))for a,b,c,d in zip(oldseed['source_seed_vertices'],oldseed['source_seed_vertices'][1:],q['source_seed_vertices'],q['source_seed_vertices'][1:]))<1e-10,'old true metric seed geometry changed in rigid pose');seed.append(q)
 # Conservative separation of actual true individual capsule opened
 # hulls using real measured points and tested separating axes, not
 # visual inspection or old unrelated circular truss.
 separation=[]
 for k,ix in vertices_by_pod.items():
  for j,jx in vertices_by_pod.items():
   if k>=j:continue
   A=bells[mapping[k]];B=bells[mapping[j]];d=sub(A['true_ovary_base'],B['true_ovary_base']);axes=[d,*A['frame'],*B['frame'],*[cross(x,y)for x in A['frame']for y in B['frame']],*[(math.cos(a*math.pi/8),math.sin(a*math.pi/8),z)for a in range(8)for z in(-.5,0.,.5)]]
   clo=separation_lower_bound([out.v[x]for x in ix],[out.v[x]for x in jx],axes);opened=separation_lower_bound([out.open[x]for x in ix],[out.open[x]for x in jx],axes);separation.append(dict(old_pod_pair=[k,j],actual_original_true_ovary_pair=[mapping[k],mapping[j]],source_certified_closed_convex_hull_separation_lower_bound_m=clo,source_certified_opened_convex_hull_separation_lower_bound_m=opened))
 # Source original pedicel retained geometry IDs and real calyx tissue
 # exactly attached to matching original individual flower seat.
 seats=[]
 for k,j in mapping.items():
  b=bells[j];p=b['ped'];base=b['true_ovary_base'];z=b['frame'][2];real_end=b['ped']['source_original_pedicel_path'][-1];need(base==real_end,'actual old real flower pedicel endpoint differs')
  seats.append(dict(source_old_capsule_id=k,source_actual_original_flower_member=j,source_actual_true_ovary_pedicel_base=base,source_actual_true_retained_original_pedicel_face_ids=list(range(p['f0'],p['f1'])),source_actual_true_retained_original_calyx_face_ids=b['actual_original_calyx_face_ids'],source_actual_true_flower_pedicel_endpoint_gap_m=math.dist(base,real_end),source_actual_same_old_real_flower_pedicel_must_remain_once_no_duplicate=True))
 return flower,bells,old,components,prior,out,seed,seats,mapping,separation,edge_err,score,vertices_by_pod

def grow_fixed_pod_positions(shell,mapping,bells,vertices_by_pod,scale,open_fraction):
 source=valve_points(shell,open_fraction);p=list(source)
 for k,inds in vertices_by_pod.items():
  o=bells[mapping[k]]['true_ovary_base']
  for j in inds:p[j]=add(o,mul(sub(source[j],o),scale))
 return p
