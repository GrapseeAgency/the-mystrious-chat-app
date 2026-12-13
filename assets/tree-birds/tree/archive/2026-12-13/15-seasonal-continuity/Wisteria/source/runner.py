"""Lift the four original trunk runners clear of the braid. The apical clock,
key names, pivot and wind on each original shoot remain unchanged."""
from mathutils import Matrix, Euler
c20=D.collections.new('20  /  Hikari • in the leaf axils')
P.children.link(c20)
def intrinsic(p,shift):
 ctr=p.mean(1)
 length=np.concatenate(([0.],np.cumsum(np.linalg.norm(np.diff(ctr,axis=0),axis=1))))
 angle=np.arange(p.shape[1])*(2*pi/p.shape[1])
 rad=np.linalg.norm(p-ctr[:,None,:],axis=2)
 return np.stack([np.cos(angle)*rad+shift,np.sin(angle)*rad+shift*.391,np.broadcast_to(length[:,None],rad.shape)],axis=2)
cane=woodmat.copy();cane.name='Hikari • tender cane aging into wood'
for node in cane.node_tree.nodes:
 if node.type=='MATH' and node.operation=='MULTIPLY' and abs(node.inputs[1].default_value-1./181.)<1.e-6:
  node.inputs[1].default_value=1./415.;node.label='Thin cane, slower hardening'
def budmat(n,col):
 m=D.materials.new('Hikari • '+n);m.use_nodes=True;m.diffuse_color=(*col,1.)
 bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=.57
 return m
bractmats=[budmat(n,c) for n,c in [('Scale',(0.157,.058,.019)),('Lip',(.229,.106,.032)),('Fold',(.094,.124,.019))]]
def linear(o,paths):
 for curve in action(o).fcurves:
  if curve.data_path in paths:
   for p in curve.keyframe_points:p.interpolation='LINEAR'
   curve.update()
carriers={}
for idx in layout:
 wh=D.objects['Aerial runner • %02d'%idx]
 assert not wh.parent and len(wh.data.vertices)==234 and wh.data.users==1
 old=stages(wh,6);cc=old[0].mean(1);dst=arc(cc,idx)
 t=np.linspace(0.,1.,len(cc));assert old.shape==(8,39,6,3)
 moved=[];rt=rotate(sides(cc),sides(dst))
 for k,pose0 in enumerate(old):
  end=1. if k==0 else max(.001,(k-1.)/7.)
  v=np.minimum(t,end)
  centres=np.column_stack([np.interp(v,t,x) for x in dst.T])
  # Slight pads where wood grows around a petiole.
  swell=1.+.16*sum(np.exp(-((t-(.092+.147*j))/.024)**2) for j in range(6))
  offset=rt(pose0-pose0.mean(1,keepdims=True))
  moved.append(centres[:,None,:]+offset*swell[:,None,None])
 stamp(wh,moved)
 times=peaks(wh)
 sk=wh.data.shape_keys
 times.append(max(k.co.x for k in fc(sk,sk.key_blocks[-1].path_from_id('value')).keyframe_points))
 assert sorted(set(times))==times
 setatt(wh,U,intrinsic(moved[0],idx*.344))
 setatt(wh,B,np.repeat(times[0]+(times[-1]-times[0])*t,6))
 setatt(wh,T,np.repeat(.84+.10*t,6))
 wh.data.materials[0]=cane
 wh['Hikari']='Same seven timed growth keys, original pith pivot, four paths to daylight.'
 carriers[idx]=(wh,dst,times,moved[1:]+[moved[0]])
 log(wh.name,'mm',round(np.linalg.norm(np.diff(dst,axis=0),axis=1).sum()*1000))
def axil(idx,j,wh,dst,loc,birth):
 # A brown outer scale embraces two shorter scales. The bud is seated on
 # the moving node and remains after its own leaf has departed.
 at=joint(dst,j);tangent=unit3(dst[int((.092+.147*j)*38)+1]-dst[int((.092+.147*j)*38)])
 a,b,r=layout[idx][2][j];leafout=view_frame(a,b,0)[:,0]
 out=unit3(leafout-tangent*(leafout@tangent))
 xx=unit3(np.cross(tangent,out));zz=unit3(.78*tangent+.58*out);yy=np.cross(zz,xx)
 verts=[];faces=[];materials=[];rng0=rng((idx,j))
 for l in range(3):
  az=l*2*pi/3.+.23;length=.0125*(1.-.112*l-.052*j)*rng0.uniform(.91,1.07)
  start=len(verts);phase=np.linspace(-1.,1.,7)
  for m in range(7):
   u=m/6.;rad=.00274*(.25+.94*sin(pi*(u*.85+.115)))*(1.-.11*l-.046*j)
   for g in phase:
    ang=az+g*(1.37-1.*u**3)+.29*u
    p=zz*length*u+out*(.0027-.00039*j)+rad*(xx*cos(ang)+yy*sin(ang))*(1.-.18*g*g)
    verts.append(tuple(p))
   if m>0:
    for h in range(6):
     c=start+7*(m-1)+h;faces.append((c,c+1,c+8,c+7));materials.append(1 if m==6 or h==0 else (2 if l==2 else 0))
 o=new('Axillary bud • %02d.%02d'%(idx,j),c20);o.parent=wh
 o.data.from_pydata(verts,[],faces)
 for m in bractmats:o.data.materials.append(m)
 for face,mi in zip(o.data.polygons,materials):face.material_index=mi;face.use_smooth=True
 o.data.update()
 key(o,'location',loc);linear(o,{'location'})
 born=birth[0]+3.;show(o,[(1,False),(born,True)])
 sizes(o,[(born,.01),(born+23.,.44),(570,.68),(620,.8),(birth[1]-14.,1.),(birth[1]+11.,.37),(885.,.69),(975.,.83),(birth[2]-11.,1.),(birth[2]+17.,.32)])
