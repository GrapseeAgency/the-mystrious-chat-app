"""Find the same native leaf by emitter, raw point and mounted donor on matched old footage."""
import sys,hashlib,json,math
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
R=sys.argv[sys.argv.index('--')+1:]
D,ARCH=map(Path,R[:2]);TAG=R[2]
assert TAG in ('01','04')
D.mkdir(parents=True,exist_ok=True)
with open(bpy.data.filepath,'rb')as x:sha=hashlib.file_digest(x,'sha256').hexdigest()
assert sha=='e71d66d4eb59a1758d12a4bd0e72c74dbe5db109d71d4b6ef5aefbba478a7d5d'
im=json.loads(ARCH.read_text());A=im['scopes'][TAG]
s=next(q for q in bpy.data.scenes if q.name.startswith(TAG));bpy.context.window.scene=s
def md(o):return next(m for m in o.modifiers if m.type=='NODES'and m.node_group.nodes.get('Rooted to the branch'))
def arr(a,k='co',w=3):
 q=np.empty(len(a)*w,'f');a.foreach_get(k,q);return q.reshape(-1,w)
def sight(f):
 s.frame_set(int(f));bpy.context.view_layer.update()
 return bpy.context.evaluated_depsgraph_get()
probes={}
def register(name):
 o=s.objects[name];t=o.copy();m=md(t);g=m.node_group.copy();m.node_group=g
 s.collection.objects.link(t);t.hide_render=True
 root=g.nodes['Rooted to the branch'];store=g.nodes.new('GeometryNodeStoreNamedAttribute')
 store.domain='POINT';store.data_type='FLOAT';store.inputs['Name'].default_value='Spring Span stock selection'
 g.links.new(root.inputs['Points'].links[0].from_socket,store.inputs['Geometry'])
 g.links.new(root.inputs['Selection'].links[0].from_socket,store.inputs['Value'])
 g.links.new(store.outputs['Geometry'],next(n for n in g.nodes if n.type=='GROUP_OUTPUT').inputs[0])
 bpy.context.view_layer.update()
 probes[name]=(t,o)
def leaves(name,f):
 if name not in probes:register(name)
 g=sight(f);t,o=probes[name];e=t.evaluated_get(g)
 P=e.data;flag=arr(P.attributes['Spring Span stock selection'].data,'value',1)[:,0]
 ids=np.flatnonzero(flag>.5)
 V=arr(P.vertices)[ids];M=np.asarray(e.matrix_world);V=V@M[:3,:3].T+M[:3,3]
 # Store each original 15k-vertex donor only once, not a copy for every
 # instanced leaf on an older crown. The only per-instance record is its pose.
 donors={};live=[]
 for it in g.object_instances:
  if not it.is_instance or it.parent.name!=name or not it.object.name.startswith('Blade '):continue
  key=it.object.name
  if key not in donors:donors[key]=arr(it.object.data.vertices)
  live.append((key,it.matrix_world.copy(),donors[key]))
 assert len(live)==len(ids),(name,f,len(live),len(ids))
 if len(ids):
  actual=np.array([tuple(x.translation)for _,x,_ in live])
  err=np.max(abs(actual-V));assert err<4.5e-5,(name,err,f)
 return dict(zip(ids.tolist(),live)),V
def civil(y,d):return 1144+365*(y-2)+d
def clock_for(name):
 G=md(s.objects[name]).node_group
 value=G.nodes['Season • day of year'].outputs[0]
 path=value.path_from_id('default_value')
 return next(fc for fc in G.animation_data.action.fcurves if fc.data_path==path)
def get_start(name,idx,y):
 o=s.objects[name];c=clock_for(name);day=float(o.data.attributes['start'].data[idx].value)
 F=next(f for f in range(civil(y,1),civil(y,366)) if c.evaluate(f)>=day)
 return F,day,float(o.data.attributes['form'].data[idx].value)
def make_pose(name,i,f,z=None):
 keyset,_=leaves(name,f)
 assert i in keyset,(name,i,f)
 donor,T,P=keyset[i];v=T.to_3x3()
 basis=[x.normalized()for x in v.col]
 xx=P[:,0];L=float(np.ptp(xx));low=float(xx.min())
 width=L*v.col[0].length
 height_lc=.002;target=low+L*.57
 torso=P[(abs(xx-target)<L*.065)&(abs(P[:,1])<.003)]
 if len(torso):height_lc=float(np.median(torso[:,2]))
 pt=T@Vector((target,0.,height_lc))
 # View from the distal side so the first leaf does not hide behind its own shoot.
 F=(.87*basis[2]-.31*basis[1]+.55*basis[0]).normalized()
 # Give the continuously running sequence extra room to grow without a camera move.
 span=max(.033,width*(1.48 if z is None else 1.90))
 rr=F.to_track_quat('Z','Y').to_matrix().to_4x4()
 lens=68.
 dist=span*lens/36.
 rr.translation=pt+dist*F
 return dict(donor=donor,view_matrix=[list(k)for k in rr],focus=dist,lens=lens,start_pose=f,leaf_length_world=width,
             socket=list(T.translation),source_matrix=[list(q)for q in T],actual_view='From above and distal of the same old petiole.')
def choose_stations(role,y):
 if role=='middle':
  c=next(q for q in A if q.get('sample_year')==16)
 else:
  c=next(q for q in A if q.get('axis')=='trunk-1-late1-3-2')
 qs=c['stations']
 eligible=[w for w in qs if 'living calendar'in w['body'] or 'Soft terminal leaves'in w['body']]
 assert eligible
 for q in eligible:
  name,i=q['body'],q['original_carrier_point']
  D=md(s.objects[name]).node_group
  f,day,form=get_start(name,i,y)
  actual,_=leaves(name,f+10)
  if i in actual:
   return name,i,f,day,form,c['axis']
 raise ValueError((TAG,role,y,'No old leaf on the chosen marked axis'))
def build_group(name,i,f,phase,day,form,axis,role):
 f0=int(f)
 shots={}
 for key,d in phase.items():
  a=make_pose(name,i,f0+d)
  a['actual_frame']=f0+d;shots[key]=a
 return dict(emitter=name,index=i,start_frame=f0,data_start=day,form=form,axis=axis,photos=shots,role=role)
catalog={}
if TAG=='01':
 name='Field / Nursery flush'
 f=1267
 m,x=leaves(name,f)
 assert m
 # Old nursery, same returning blade across early and full photos.
 N=next(k for k in m if k in leaves(name,1294)[0] and k in leaves(name,1326)[0])
 catalog['nursery']=build_group(name,N,f,{'Nursery-First':0,'Nursery-Full':59},0,0,'Original nursery object','Archived width response, unchanged')
 mid=choose_stations('middle',16)
 name,i,f,d,form,ax=mid
 catalog['middle']=build_group(name,i,f,{'Middle-Opening':9,'Middle-Settling':20,'Middle-Full':35},d,form,ax,'Marked year-16 stock')
 for y in (24,25):
  name,i,f,day,form,ax=choose_stations('mature',y)
  phase={'Older-Opening':10,'Older-Full':34}if y==24 else {'Mature-Opening':9,'Mature-Settling':17,'Mature-Full':35}
  q=build_group(name,i,f,phase,day,form,ax,f'Marked year-{y} stock')
  if y==25:
   fixed=make_pose(name,i,f+12,z=True)
   for d in range(8,17):q['photos']['Ease-'+str(d)]=dict(**fixed,actual_frame=f+d)
   # Both winter and spring whole-plant cameras are the stock scene optics.
  catalog[str(y)]=q
else:
 name,i,f,day,form,ax=choose_stations('mature',25)
 catalog['25']=build_group(name,i,f,{'Trained-Opening':10,'Trained-Full':34},day,form,ax,'Marked trained branch')
(D/('old-leaf-register-'+TAG+'.json')).write_text(json.dumps(dict(parent=sha,scene=s.name,tag=TAG,entries=catalog),indent=2,ensure_ascii=False,allow_nan=False)+'\n')
print(TAG,[(k,v['emitter'],v['index'],v['start_frame'],list(v['photos']))for k,v in catalog.items()],flush=True)
