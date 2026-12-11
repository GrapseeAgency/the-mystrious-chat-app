"""Anchored common branch-flex and lagged moving leaf pair.
One complete narrow scope, differential trajectories rather than rigid tree sway.
"""
import bpy,sys,math,json
from pathlib import Path
from itertools import combinations
from mathutils import Vector as V,Quaternion
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).parent))
from continuous_contact_guard import Track,certify
destination=Path(sys.argv[sys.argv.index('--')+1]);S=bpy.context.scene
W={o.name:o for o in bpy.data.collections['01 Woody organs'].objects}
L={o.name:o for o in bpy.data.collections['04 Alternate blades'].objects}
O={**W,**L};owners={n:o['parent_id'] for n,o in W.items()}
def load(o):
 m=o.data;m.calc_loop_triangles()
 return [o.matrix_world@p.co for p in m.vertices],[tuple(t.vertices) for t in m.loop_triangles]
def bb(v):
 return tuple(min(p[i] for p in v) for i in range(3))+tuple(max(p[i] for p in v) for i in range(3))
def hitbox(a,b):
 return all(a[i]<=b[i+3]+2.2e-6 and b[i]<=a[i+3]+2.2e-6 for i in range(3))
def tri(v,t):return BVHTree.FromPolygons(v,t,all_triangles=True)
def static_face(a,b):return bool(tri([V(x) for x in a],[(0,1,2)]).overlap(tri([V(x) for x in b],[(0,1,2)])))
def avg(v):return sum(v,V())/len(v)
def track(a,b,f):return Track(tuple(tuple(a[k]) for k in f),tuple(tuple(b[k]) for k in f))
def closest(p,cs):
 c=[]
 for i,(a,b) in enumerate(zip(cs,cs[1:])):
  d=b-a;v=max(0.,min(1.,(p-a).dot(d)/max(1e-12,d.length_squared)));x=a+d*v
  c.append(((p-x).length,i,v,x))
 return min(c,key=lambda x:x[0])
bounds={n:bb([o.matrix_world@V(p) for p in o.bound_box]) for n,o in O.items()}
kid=set(owners.values())
leaves={}
for n,o in L.items():
 if 'woody_branch_id' not in o or n.endswith('.petiole') or n+'.petiole' not in L:continue
 leaves.setdefault(o['woody_branch_id'],[]).append(n)
candidates=[]
for n,owned in leaves.items():
 if '.YC' not in n or n in kid or n not in W or not 2<=len(owned)<=4:continue
 cs=[W[n].matrix_world@p.co for p in W[n].data.vertices]
 v=world_to_camera_view(S,S.camera,avg(cs))
 if .54<v.y<.84 and (.21<v.x<.38 or .63<v.x<.84):candidates.append((v.y,n,owned))
candidates.sort(key=lambda x:(-x[0],x[1]))
keys=[i/10 for i in range(11)];held=[.118,.263,.481,.719,.914]
accepted=None;rejected=[]
for _,n,owned in candidates[:12]:
 parent=owners[n]; names={n,*owned,*[q+'.petiole' for q in owned]}
 saved={q:load(O[q]) for q in names}
 facets=W[n].get('facets_authored',6);sv,sf=saved[n]
 assert len(sv)%facets==0
 C=[avg(sv[i:i+facets]) for i in range(0,len(sv),facets)]
 radial=(C[-1]-C[0]).normalized(); air=V((.81,.465,.18)); B=radial.cross(air).normalized()
 kin=sum((a-b).length for a,b in zip(C,C[1:]))
 piv={}
 for name in owned:
  pp,_=saved[name+'.petiole']; root=avg(pp[:5]); tip=avg(pp[-5:])
  _,i,v,p0=closest(root,C);piv[name]=i,v,p0,tip
 cluster=bb([p for k,(v,f) in saved.items() for p in v]); region=tuple(x-.063 for x in cluster[:3])+tuple(x+.063 for x in cluster[3:])
 around={q:load(o) for q,o in O.items() if q not in names and hitbox(bounds[q],region)}
 if parent not in around:continue
 for bend,flutter in ((5.6,7.4),(4.3,5.4),(3.1,4.2),(2.5,3.2)):
  F=[]
  for t in keys:
   gust=(math.sin(math.pi*t)**2)*(.77+.23*math.sin(math.tau*(1.14*t-.08)))
   T=[];nc=[C[0]]
   for j,(a,b) in enumerate(zip(C,C[1:])):
    x=(j+.5)/(len(C)-1)
    Q=Quaternion(B,math.radians(bend)*(x*x)*gust)
    nc.append(nc[-1]+Q@(b-a)); T.append(Q)
   assert abs(sum((a-b).length for a,b in zip(nc,nc[1:]))-kin)<1e-6
   I=[Quaternion(B,0.)]+[T[j-1].slerp(T[j],.5) for j in range(1,len(C)-1)]+[T[-1]]
   R={n:[nc[i//facets]+I[i//facets]@(p-C[i//facets]) for i,p in enumerate(sv)]}
   for j,name in enumerate(owned):
    i,v,p0,tip=piv[name]; ori=I[i].slerp(I[i+1],v); dest=nc[i].lerp(nc[i+1],v); moved_tip=dest+ori@(tip-p0)
    body,faces=saved[name]; stem,ff=saved[name+'.petiole']
    midriff=(body[56]-body[55]).normalized() if len(body)==57 else (avg(body)-tip).normalized()
    f=math.radians(flutter)*(math.sin(math.pi*t)**2)*math.sin(math.tau*(2.1*t-.13*j))
    tilted=Quaternion(ori@midriff,f)
    R[name]=[moved_tip+tilted@(dest+ori@(p-p0)-moved_tip) for p in body]
    R[name+'.petiole']=[dest+ori@(p-p0) for p in stem]
   R[n][:facets]=sv[:facets] # Exact old material collar remains pinned.
   if any(not hitbox(bb(v),region) or any(bb(v)[i]<region[i] or bb(v)[i+3]>region[i+3] for i in range(3)) for v in R.values()):raise RuntimeError('Outside captured enclosure')
   F.append(R)
  def intended(a,b,fa,fb):
   # Pith to the exact primary owner, and exact basal petiole to its branch.
   # These are short topology-defined tissue attachments, not general ignores.
   if a==n and b==parent:return max(fa)<2*facets
   if b==n and a==parent:return max(fb)<2*facets
   if a.endswith('.petiole') and b==n and a[:-8] in owned:return max(fa)<10
   if b.endswith('.petiole') and a==n and b[:-8] in owned:return max(fb)<10
   # Own blade base and petiole tip remain expressly connected; exclude only
   # exact tissue of the last stalk rings and earliest basal blade triangles.
   if b==a+'.petiole':return max(fb)<15 and min(fb)>=5 and (max(fa)<10 or 55 in fa)
   if a==b+'.petiole':return max(fa)<15 and min(fa)>=5 and (max(fb)<10 or 55 in fb)
   return False
  ext={q:(v,f,tri(v,f)) for q,(v,f) in around.items()}
  local=set(tuple(sorted((a,b))) for a,b in combinations(sorted(names),2))
  pairsets=[(a,b) for a in sorted(names) for b in sorted(around)]+sorted(local)
  allc=0;broad=0;fail=None
  for i,(Fa,Fb) in enumerate(zip(F,F[1:])):
   for a,b in pairsets:
    x,y=Fa[a],Fb[a];r,s=(Fa[b],Fb[b]) if b in names else (around[b][0],around[b][0])
    if not hitbox(bb(x+y),bb(r+s)):continue
    T1=saved[a][1];T2=saved[b][1] if b in names else around[b][1]
    U=[track(x,y,t) for t in T1];Q=[track(r,s,t) for t in T2]
    Bx=[u.bounds(0,1) for u in U]; By=[v.bounds(0,1) for v in Q]
    for h,u in enumerate(U):
     for j,v in enumerate(Q):
      if not hitbox(Bx[h],By[j]):broad+=1;continue
      if intended(a,b,T1[h],T2[j]):continue
      c=certify(u,v,static_face,max_depth=13,max_nodes=660);allc+=1
      if not c['clear']:fail=[i,a,b,h,j,c];break
     if fail:break
    if fail:break
   if fail:break
  if fail:rejected.append([n,[bend,flutter],fail]);continue
  accepted=(n,owned,bend,flutter,F,allc,broad,sorted(around));break
 if accepted:break
if not accepted:
 destination.with_suffix('.json').write_text(json.dumps({'accepted':False,'rejected':rejected},indent=2));sys.exit(0)
n,owned,bend,flutter,F,allc,broad,neigh=accepted
for name in F[0]:
 target=O[name]; inv=target.matrix_world.inverted()
 target.shape_key_add(name='Gust-rest original attached tissue',from_mix=False)
 for i in range(1,11):
  block=target.shape_key_add(name=f'Organic gust stage {i:02d}',from_mix=False)
  for v,p in zip(block.data,F[i][name]):v.co=inv@p
  for j in range(11):block.value=float(i==j);block.keyframe_insert(data_path='value',frame=1+10*j)
 for curve in target.data.shape_keys.animation_data.action.fcurves:
  for p in curve.keyframe_points:p.interpolation='LINEAR'
observed=[]
for t in held:
 f=1+100*t;u=math.floor(f);S.frame_set(u,subframe=f-u);G=bpy.context.evaluated_depsgraph_get()
 j=min(int(t*10),9);frac=t*10-j;e=0
 for name in F[0]:
  ob=O[name].evaluated_get(G);me=ob.to_mesh()
  e=max(e,max((ob.matrix_world@v.co-a.lerp(b,frac)).length for v,a,b in zip(me.vertices,F[j][name],F[j+1][name])))
  ob.to_mesh_clear()
 assert e<1.2e-6,e
 observed.append(e)
S.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(destination.with_suffix('.blend')),compress=True)
destination.with_suffix('.json').write_text(json.dumps({'accepted':True,'twig':n,'leaf_ids':owned,'old_attached_organ_owners_preserved':True,'gust_parameters_degrees':[bend,flutter],
  'scope':'Actual moving paired/quad leaves, support twig, and petioles. Fixed older outside canopy; explicit first-ring tissue exceptions only. Defined piecewise-linear continuous motion and five independently evaluated Blender subframes; no global wind guarantee.',
  'narrow_checks':allc,'broadphase_triangle_separations':broad,'stationary_neighbor_count':len(neigh),'subframe_holdout_errors_m':observed,'rejected_prior':len(rejected)},indent=2))
