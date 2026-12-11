"""Author exact piecewise-linear organ tracks and prove explicit swept neighbors.
Drive shape-key sequences from normalized climate calendar progress, not app age.
"""
import bpy,sys,json,math,hashlib
from pathlib import Path
from mathutils import Vector as V,Quaternion
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).parent))
from continuous_contact_guard import Track,certify
typ,name,outf=sys.argv[sys.argv.index('--')+1:]; out=Path(outf)
out.parent.mkdir(parents=True,exist_ok=True)
o=bpy.data.objects[name]; bodies=bpy.data.collections['03 Single flowers']; woody=bpy.data.collections['01 Woody organs']; stems=bpy.data.collections['02 Pedicels']; leaves=bpy.data.collections['04 Alternate blades']
keys=(0.,.2,.4,.6,.8,1.)
hold=(.079,.318,.509,.762,.937)
def mesh(o):
 m=o.data;m.calc_loop_triangles()
 return [o.matrix_world@p.co for p in m.vertices],[tuple(t.vertices) for t in m.loop_triangles]
def bb(v):
 return [min(q[k] for q in v) for k in range(3)]+[max(q[k] for q in v) for k in range(3)]
def overlaps(a,b,e=2e-6):
 return all(a[i]-e<=b[i+3] and b[i]-e<=a[i+3] for i in range(3))
def body(v,t):return BVHTree.FromPolygons(v,t,all_triangles=True)
def contact(a,b):return bool(body([V(p) for p in a],[(0,1,2)]).overlap(body([V(p) for p in b],[(0,1,2)])))
def avg(v):return sum(v,V())/len(v)
orig,tri=mesh(o)
stalk=bpy.data.objects[name+('.petiole' if typ=='leaf' else '.pedicel')]
root_p,_=mesh(stalk)
anchor=avg(root_p[-5:]); axis=(anchor-avg(root_p[:5])).normalized()
pad=.050
zone=bb(orig); zone=[x-pad for x in zone[:3]]+[x+pad for x in zone[3:]]
if typ=='leaf':ignored={name,stalk.name}
else:ignored={name,stalk.name,name+'.stamens',name+'.calyx'}
# Intended attachments are kept out of the foreign contact certificate, and
# owner wood is retained. The target base and supporting stalk are not edited.
neighbors={}
for other in (*woody.objects,*bodies.objects,*stems.objects,*leaves.objects):
 if other.name in ignored:continue
 if not overlaps(zone,bb([other.matrix_world@V(q) for q in other.bound_box])):continue
 p,j=mesh(other); b=bb(p)
 if not overlaps(zone,b):continue
 neighbors[other.name]=(p,j,b,body(p,j))
def folded(incline,amount,skew):
 q=list(orig)
 if typ=='leaf':
  assert len(q)==57
  C=[q[5*i+2] for i in range(11)]
  for j,c in enumerate(C):
   T=((C[j+1] if j<10 else q[56])-(C[j-1] if j else q[55])).normalized()
   along=math.sin(math.pi*(j+1)/12)**.82
   for sign in (-1,1):
    Q=Quaternion(T,math.radians(sign*incline*along*amount*(1+sign*skew)))
    for k in (1,2):q[5*j+2+sign*k]=c+Q@(orig[5*j+2+sign*k]-c)
  assert q[55]==orig[55] and q[56]==orig[56] and all(q[5*i+2]==C[i] for i in range(11))
  assert max(abs((q[k]-q[k+1]).length-(orig[k]-orig[k+1]).length) for k in range(54) if k%5!=4)<3e-7
 else:
  assert len(q)==125
  for k in range(5):
   j=k*25; root=avg(q[j:j+5]); T=avg(q[j+20:j+25])-root
   R=T.cross(axis).normalized()
   for v in range(5,25):
    flex=(v//5)/4
    Q=Quaternion(R,math.radians(amount*incline*flex*(1+skew*math.sin(k*2.4))))
    q[j+v]=root+Q@(orig[j+v]-root)
  assert all(q[j*25+k]==orig[j*25+k] for j in range(5) for k in range(5))
 return q
def meshtracks(va,vb,t):
 return [Track(tuple(tuple(va[i]) for i in f),tuple(tuple(vb[i]) for i in f)) for f in t]
def certify_scene(poses):
 result=[]
 for k,(va,vb) in enumerate(zip(poses,poses[1:])):
  tracks=meshtracks(va,vb,tri); swept=bb(va+vb); checked=0; skipped=0; hit=[]; unresolved=[]; tg=0
  for n,(p,t,b,ST) in neighbors.items():
   if not overlaps(b,swept):continue
   targets=meshtracks(p,p,t)
   tg+=len(targets)
   bounds=[(Y.bounds(0.,1.),Y) for Y in targets]
   for i,X in enumerate(tracks):
    sx=X.bounds(0.,1.)
    for j,(sy,Y) in enumerate(bounds):
     if not overlaps(sx,sy):skipped+=1;continue
     checked+=1;r=certify(X,Y,contact,max_depth=15,max_nodes=1024)
     if r['explicit_hit']:hit.append((n,i,j,r['explicit_hit']))
     if r['unresolved']:unresolved.append((n,i,j,r['unresolved']))
  for i,A in enumerate(tracks):
   bx=A.bounds(0.,1.)
   for j,B in enumerate(tracks[i+1:],i+1):
    if set(tri[i])&set(tri[j]):continue
    # Different petal recurve surfaces are separate but each petal itself is an
    # interior lamina. Leaves also check non-adjacent ribbon faces.
    if typ=='bloom' and tri[i][0]//25==tri[j][0]//25:continue
    if not overlaps(bx,B.bounds(0.,1.)):continue
    checked+=1;r=certify(A,B,contact,max_depth=15,max_nodes=1024)
    if r['explicit_hit']:return result+[dict(time=[keys[k],keys[k+1]],checked=checked,explicit_hits=[('self-foreign-free-face',i,j,r['explicit_hit'])],unresolved=[])]
    if r['unresolved']:return result+[dict(time=[keys[k],keys[k+1]],checked=checked,explicit_hits=[],unresolved=[('self-foreign-free-face',i,j,r['unresolved'])])]
  result.append({'time':[keys[k],keys[k+1]],'checked':checked,'cert_disjoint_broad':skipped,'explicit_hits':hit,'unresolved':unresolved})
 return result
def sampled(poses,t):
 k=min(int(t*5),4);r=t*5-k
 pose=[a.lerp(b,r) for a,b in zip(poses[k],poses[k+1])]
 M=body(pose,tri); actual=bb(pose)
 touched=sorted(n for n,(p,f,b,T) in neighbors.items() if overlaps(actual,b) and M.overlap(T))
 if typ=='bloom':
  R=[body(pose,[row for row in tri if row[0]//25==i]) for i in range(5)]
  touched+=['self-petal-%d-%d'%(i,j) for i in range(5) for j in range(i+1,5) if R[i].overlap(R[j])]
 return touched
def keys_match(poses):
 # Blender's editable relative block: consecutive generated shapes transition
 # linearly, with basis contribution exactly 1 minus the two active weights.
 inv=o.matrix_world.inverted()
 o.shape_key_add(name='Fully expanded, fixed base',from_mix=False)
 for i,verts in enumerate(poses[:-1]):
  key=o.shape_key_add(name=f'Author sample {keys[i]*100:03.0f} percent',from_mix=False)
  for v,p in zip(key.data,verts):v.co=inv@p
  for j in range(len(keys)):
   key.value=float(i==j);key.keyframe_insert(data_path='value',frame=1+20*j)
 action=o.data.shape_keys.animation_data.action
 for f in action.fcurves:
  for k in f.keyframe_points:k.interpolation='LINEAR'
 frozen=[]
 for t in hold:
  val=1+100*t;i=math.floor(val); bpy.context.scene.frame_set(i,subframe=val-i)
  e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh()
  k=min(int(t*5),4);u=t*5-k
  pred=[a.lerp(b,u) for a,b in zip(poses[k],poses[k+1])]
  error=max((x-e.matrix_world@y.co).length for x,y in zip(pred,me.vertices))
  e.to_mesh_clear();frozen.append(error)
 assert max(frozen)<1e-6,frozen
 return frozen
rejected=[]
angles=[-64,-52,-40,-32,48,36,28,20,-24,14,-14,9,-9] if typ=='leaf' else [56,44,36,28,20,16]
for ang in angles:
 for skew in ((0.,-.50,.50,-.78,.78) if typ=='leaf' else (0.,-.23,.23)):
  poses=[folded(ang,1-t,skew) for t in keys]
  held={t:sampled(poses,t) for t in hold}
  if any(held.values()):rejected.append([ang,skew,'holdout collision',held]);continue
  result=certify_scene(poses)
  if any(q['explicit_hits'] or q['unresolved'] for q in result):
   rejected.append([ang,skew,'interval collisions or unresolved',[(r['time'],len(r['explicit_hits']),len(r['unresolved'])) for r in result]]);continue
  errors=keys_match(poses)
  bpy.context.scene.frame_set(101)
  bpy.ops.wm.save_as_mainfile(filepath=str(out.with_suffix('.blend')),compress=True)
  proof={'accepted':True,'target':name,'stage_sample_angles':[ang,skew],'holdout_actual_blender_deviation_m':errors,'holdouts_normalized':list(hold),'intervals':result,'neighbor_meshes':len(neighbors),'excluded_intentional_attached':sorted(ignored),'rejected':rejected,'scope':'Exact local representative organ motion with independently bounded stationary neighboring evaluated surfaces and stationary parent; not moving-neighbor, whole-tree wind, or deployed app.'}
  out.with_suffix('.json').write_text(json.dumps(proof,indent=2));sys.exit(0)
out.with_suffix('.json').write_text(json.dumps({'accepted':False,'target':name,'rejected':rejected,'neighbor_meshes':len(neighbors)},indent=2))
