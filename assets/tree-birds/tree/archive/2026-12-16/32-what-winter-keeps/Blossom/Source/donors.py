"""Recover genuine Air in the Branches leaf identities from the old native ground pose."""
import bpy, numpy as np, math
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree
from collections import Counter
from geometry import Nodes
BANKS=('04 • Leaf fans','Fan | alternate blades')
FRAME=1549
TARGET=5850
TEMPLATE='D | Serrate blades with petiole'
def get_array(m,n,field='value'):
 d=m.attributes[n].data;k=3 if field=='vector'else 1
 v=np.empty(k*len(d),'f');d.foreach_get(field,v)
 return v.reshape(-1,3)if k==3 else v
def pos(m):
 v=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',v);return v.reshape(-1,3)
def linked(s):
 assert len(s.links)<=1
 return s.links[0].from_socket if s.is_linked else s.default_value
def raw(S,required=None):
 S.frame_set(FRAME);bpy.context.view_layer.update();D=bpy.data
 dg=bpy.context.evaluated_depsgraph_get()
 templates=sorted((o.name for o in D.collections[TEMPLATE].objects));assert len(templates)==22
 world={k:[]for k in BANKS}
 inv={k:D.objects[k].matrix_world.inverted()for k in BANKS}
 for q in dg.object_instances:
  if not q.is_instance or not q.parent:continue
  bank=q.parent.original.name
  if bank not in world:continue
  typ=q.object.original.name
  if typ not in templates:continue
  M=q.matrix_world; p=inv[bank]@M.translation
  if not (.003<float(p.z)<.095) or abs(M.to_3x3().determinant())<=1e-12:continue
  world[bank].append((p.copy(),M.copy(),typ))
 transfers=[];meta={};watch=[]
 for ib,bank in enumerate(BANKS):
  ob=D.objects[bank]
  mod=next(m for m in ob.modifiers if m.type=='NODES')
  prior=mod.node_group
  G=prior.copy();mod.node_group=G;N=Nodes(G)
  node=N.nodes['Instance on Points'];p=linked(node.inputs['Points'])
  for key,source in [('probe_rest',N.nodes['Map Range.004'].outputs['Result']),
                     ('probe_size',linked(node.inputs['Scale'])),('probe_select',linked(node.inputs['Selection']))]:
   p=N.store(p,key,source,'Donor probe (not saved)')
  N.feed(p,N.nodes['Group Output'].inputs['Geometry'])
  watch.append((mod,prior,G))
 try:
  bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  for ib,bank in enumerate(BANKS):
   ob=D.objects[bank]
   m=ob.evaluated_get(dg).data
   x=pos(m);rest=get_array(m,'probe_rest');scale=get_array(m,'probe_size')
   select=get_array(m,'probe_select');age=get_array(m,'quiet_fall_litter')
   home=get_array(ob.data,'autumn_socket','vector')
   assert len(m.vertices)==len(ob.data.vertices)==len(rest)==len(home)
   ii=np.flatnonzero((rest==1.)&(scale>.0001)&(select>.5)&(x[:,2]>.003)&(x[:,2]<.095))
   native=world[bank];kd=KDTree(len(native))
   for j,(p,X,t)in enumerate(native):kd.insert(p,j)
   kd.balance();chosen=set();ambiguous=0;maxerr=0.
   for j in ii:
    pp,k,err=kd.find(x[j])
    if err>2.e-5 or k in chosen:
     ambiguous+=1;continue
    p,X,t=native[k];ort=X.to_scale()
    if min(ort)<1.e-4:continue
    z,Y,s=X.decompose()
    exact=Matrix.LocRotScale(z,Y,s)
    residual=max(abs(exact[a][b]-X[a][b])for a in range(4)for b in range(4))
    assert residual<.000025,(bank,int(j),residual)
    chosen.add(k);maxerr=max(maxerr,float(err))
    # Rank IDs using their native authored autumn seat and reproducible variation.
    # The broken edge is a patchy shelter cue, not a fitted local moisture map.
    hx,hy,_=map(float,home[j])
    salt=((int(j)*198491317+((ib+1)*6542203))&0xffffffff)/4294967295.
    sheen=((int(j)*83492791+((ib+1)*390102481))&0xffffffff)/4294967295.
    shelter=.55+.22*math.cos(3.5*hx+.7*math.sin(1.41*hy))+.19*math.sin(4.1*hy+.21+2.*hx)
    local=math.exp(-.10*(hx*hx+hy*hy))
    rank=.59*salt+.26*shelter+.15*local
    transfers.append(dict(bank=ib,id=int(j),template=templates.index(t),origin=list(z),
                          euler=list(Y.to_euler('XYZ')),scale=list(s),shade=float(age[j]),rank=rank,shelter=shelter,salt=sheen))
   meta[bank]=dict(rest_candidates=int(len(ii)),native_spatial_links=len(chosen),not_matched=int(ambiguous),max_error_m=maxerr)
   assert len(chosen)>=len(ii)*.95,(bank,meta[bank])
 finally:
  for m,g,t in watch:
   m.node_group=g;bpy.data.node_groups.remove(t)
  bpy.context.view_layer.update()
 if required is None:out=sorted(transfers,key=lambda a:(-a['rank'],a['bank'],a['id']))[:TARGET]
 else:
  out=[r for r in transfers if (r['bank'],r['id'])in required]
  assert {(q['bank'],q['id'])for q in out}==required,(len(out),len(required),'old paired leaf sites')
 assert len(out)==TARGET
 out.sort(key=lambda a:(a['bank'],a['id']))
 assert len({(a['bank'],a['id'])for a in out})==TARGET
 return out,templates,meta
