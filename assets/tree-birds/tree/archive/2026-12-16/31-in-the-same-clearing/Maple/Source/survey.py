"""Collect conservative native portrait projections and exact scenery bounds."""
import bpy,sys,numpy as np,json,hashlib,math
from pathlib import Path
from mathutils import Vector
D=bpy.data;W=bpy.context.window
S=D.scenes['Maple | Between the Lobes'];O=D.scenes['Maple | Where the Wing Fell · origin']
base='558748645441a06b3c8c50cb5750050656d5b76f3ef290146d06c38f43ca7eec'
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()==base
out=Path(sys.argv[-1]);P=json.loads(out.read_text())if out.exists()else dict(parent_sha256=base,schema=2,scenes={})
assert P['parent_sha256']==base
# Hidden workshop donors never contribute to the photographed silhouette.
D.batch_remove(ids=[o for name in ('Permanent leaf scars','Editable leaf organs')for o in D.collections[name].objects])
mat=lambda q:[list(v)for v in q]
old={}
for q,tag in ((O,'PO'),(S,'PL')):
 w=next(o for o in q.objects if o.type=='CAMERA' and o.name.startswith('Still Under the Sky | '+tag+' ·'))
 old[q.name]=w
def row(o):
 box=np.array([tuple(o.matrix_world@Vector(v))for v in o.bound_box])
 return dict(name=o.name,materials=[q.name if q else None for q in o.data.materials],lo=box.min(0).tolist(),hi=box.max(0).tolist(),
   verts=len(o.data.vertices),polys=len(o.data.polygons),modifiers=[(m.name,m.type)for m in o.modifiers],scope=[c.name for c in o.users_collection])
def bbox(q):
 return np.array(q.bound_box)
def batch(S,key,sample,layer):
 W.scene=S;W.view_layer=S.view_layers[layer]
 V=S.render;V.resolution_x=390;V.resolution_y=844;V.resolution_percentage=100
 A=P['scenes'].setdefault(key,dict(name=S.name,view=layer,old_camera=old[S.name].name,scenery=[],samples={}))
 if not A['scenery']:
  S.frame_set(max(1,160 if key=='origin' else 1500))
  for x in S.objects:
   if x.type=='MESH'and any(k in x.name.lower()for k in ('unbroken soil','soil floor','ground plane','below ground','only, behind signed ground','fringe','scenery reference','low grass between','moss, leaf','bare ground','litter plane','silhouette lawn')):
    A['scenery'].append(row(x))
 print('CLEARING_SCENERY',key,len(A['scenery']),[(x['name'],x['lo'],x['hi'])for x in A['scenery']],flush=True)
 # Cutaway walls, detached litter and free samara flights are not positive silhouette constraints.
 a=np.linspace(0,math.tau,40,endpoint=False)
 basis=np.array([(math.cos(x),math.sin(x),v)for v in (-1.55,-.85,-.27,0.,.27,.85,1.55)for x in a]+[(0.,0.,1.),(0.,0.,-1.)])
 for t in sample:
  if str(t) in A['samples']:continue
  S.frame_set(t);g=bpy.context.evaluated_depsgraph_get()
  woods=[];seen={};oldc=old[S.name].evaluated_get(g);c=oldc.matrix_world
  # Conservative bbox support for every actual exposed analytic wood and native leaf copy.
  # The lightweight sample keeps the exact attached blades, not the expensive roots/soil.
  for ins in g.object_instances:
   x=ins.object;n=x.name
   if x.type!='MESH'or x.hide_render:continue
   if key=='origin':
    if not n.startswith('Where the Wing Fell | ') or not any(z in n for z in ('Inherited shaft','True leaf','Seed leaf','Triangular first leaf','One wing')):continue
    kind='wood'if 'Inherited shaft'in n else 'attached' 
   else:
    if n.startswith('Wood '):kind='wood'
    elif n.startswith('Leaf ·') and ins.is_instance:
     host=ins.parent.name.lower() if ins.parent else ''
     if any(x in host for x in ('litter bank','windrow','flight','fallen blades','falling blades')):continue
     kind='attached'
    elif n.startswith(('Calyx ','Calyx·')) and ins.is_instance:kind='attached'
    else:continue
   b=bbox(x)
   if not(len(b)==8)or(np.all(b==-1)):continue
   M=np.array(ins.matrix_world)
   z=b@M[:3,:3].T+M[:3,3]
   if kind=='wood':woods.append(z)
   else:
    if key=='main' and float(z[:,2].max())<(.05 if t<200 else .09):continue
    seen.setdefault(kind,[]).append(z)
  allp=np.concatenate(woods+seen.get('attached',[]))
  grass=allp
  leafcount=len(seen.get('attached',[]))
  if key=='main' and leafcount>=500:
   # Under review the original crown includes true moving leaves well
   # beyond the permanent-wood core. Keep their actual world extents.
   # Only isolated detached/ground flecks outside 0.15% of either tail
   # qualify as not defining the screen-space silhouette.
   L=np.asarray(seen['attached'])
   piv=L.mean(1);low,hi=np.percentile(piv,[.15,99.85],axis=0)
   eligible=((piv[:,0]>=low[0])&(piv[:,0]<=hi[0])&(piv[:,1]>=low[1])&(piv[:,1]<=hi[1])&(piv[:,2]<=hi[2]))
   grass=np.concatenate((np.concatenate(woods),L[eligible].reshape(-1,3)))
  if not len(woods):wood=allp;tip=allp[allp[:,2].argmax()];base0=allp[allp[:,2].argmin()]
  else:
   wood=np.concatenate(woods);tip=wood[wood[:,2].argmax()];base0=wood[wood[:,2].argmin()]
  witness=[]
  for A0 in (grass,wood):
   hi=np.full(len(basis),-np.inf);best=np.zeros((len(basis),3));ix=np.arange(len(basis))
   for start in range(0,len(A0),8192):
    bit=A0[start:start+8192];score=bit@basis.T;at=score.argmax(0);peak=score[at,ix];fresh=peak>hi
    hi[fresh]=peak[fresh];best[fresh]=bit[at[fresh]]
   witness.append(np.unique(best,axis=0).tolist())
  r=c.to_quaternion()@Vector((1.,0.,0.));u=c.to_quaternion()@Vector((0.,1.,0.))
  cf=np.array([tuple(v)for v in oldc.data.view_frame(scene=S)])
  inv=c.inverted();m=np.array(inv);Q=wood@m[:3,:3].T+m[:3,3];mi=cf[:,:2].min(0);ma=cf[:,:2].max(0);K=(Q[:,:2]-mi)/(ma-mi)
  outrow=dict(all=witness[0],wood=witness[1],axis_boxes=len(woods),foliage_boxes=leafcount,min=allp.min(0).tolist(),max=allp.max(0).tolist(),fit_filter='attached leaf and flower instances, robust outer tails plus all surveyed native wood',root=base0.tolist(),tip=tip.tolist(),
      old_lens=oldc.data.ortho_scale,old_matrix=mat(c),old_wood_bounds=K.min(0).tolist()+K.max(0).tolist())
  A['samples'][t]=outrow
  print('CLEARING_SAMPLE',key,t,len(woods),len(seen.get('attached',[])),round(float(np.ptp(wood[:,2])),4),round(float(np.ptp(K[:,1])),4),flush=True)
  out.write_text(json.dumps(P,ensure_ascii=False,separators=(',',':')))
batch(O,'origin',[1,12,30,49,66,83,99,115,132,148,155,160,164,168],'Whole origin portrait')
batch(S,'main',[1,6,12,17,21,29,38,48,63,85,100,123,139,155,170,180,186,193,203,222,263,312,365,420,500,555,610,665,760,830,900,990,1080,1190,1260,1360,1450,1520,1620,1700,1801,1990,2120,2260,2400,2480,2520,2580,2650,2700,2760,2810,2880,2940,2972,3004,3026,3064,3098,3120],'Whole maple portrait')
print('CLEARING EXACT NATIVE SURVEY COMPLETE',flush=True)
