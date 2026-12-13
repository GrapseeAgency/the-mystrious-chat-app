"""A Flower Opens / Prunus x yedoensis. Continue either exact Bark and Wood project.
blender -b INPUT.blend --disable-autoexec -t 1 --python-exit-code 7 -P Source/cups.py -- OUTPUT.blend
"""
import bpy,sys,hashlib,json,math
import numpy as np
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,pi,atan2
D=bpy.data;S=bpy.context.scene
old=Path(D.filepath).resolve();out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
portrait=S.camera.name.startswith('Profile')
digest=hashlib.sha256(old.read_bytes()).hexdigest()
assert out!=old and out.suffix=='.blend'
assert digest==('8baaa289581d8e6f41cde379c63b78cde688ea9c4955d9d52dd46f8cb90e63f8' if portrait else '43873398321b337c23b7f702cbb8ffdd5bc47a24926e7aad31bbfc5ba9d6f065')
assert S['collar_sites']==12
S['main_base']='4b2fa64d0ad5347555d22f3a0225af27e010f656';S['previous_hash']=digest
S.name='A Flower Opens / '+('Portrait' if portrait else 'Yoshino')
S['revision']='A Flower Opens | from one cup to the next'
def xyz(seq):
 a=np.empty(3*len(seq),'f');seq.foreach_get('co',a);return a.reshape(-1,3).astype('d')
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-12)
def smooth(a):
 t=np.clip(a,0.,1.);return t*t*(3.-2.*t)
def ease(fc):
 for p in fc.keyframe_points:p.interpolation='LINEAR'
 fc.update()
def track(o,path,f,v):
 setattr(o,path,v);o.keyframe_insert(path,frame=f)
def paint(title,color,rough=.52):
 m=D.materials.new(title);m.use_nodes=True;m.diffuse_color=(*color,1.)
 p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*color,1)
 p.inputs['Roughness'].default_value=rough
 return m
def read(a,typ,kind,n,b=1):
 o=np.empty(n*b,kind);a.foreach_get(typ,o);return o.reshape(n,b)if b>1 else o
def prop(m,name,t,domain,arr):
 a=m.attributes.new(name,t,domain)
 a.data.foreach_set('vector'if t=='FLOAT_VECTOR'else 'value',np.asarray(arr,'i'if t=='INT'else'f').ravel())
cluster=D.collections['C | Pedicel and flower templates']
cages=D.collections.new('I | Flower cages from Bark and Wood')
D.collections['90 | Editable organ library • unhide to edit'].children.link(cages)
# The macro lenses use flower-site IDs in the original crown, not relocated copies.
# Determine each position from the inherited instancer's actual motion before editing.
views=[
 ('Yoshino | one cup',450,0,[-.907203,-.265981,-.32594],.055,.0034),
 ('Yoshino | from below',450,0,[-.007552,-.718123,.695876],.057,-.0012),
 ('Yoshino | anthers',464,0,[-.799936,-.49609,.337634],.040,.0042),
 ('Yoshino | crossing',513,0,[-.622982,-.56075,.54556],.104,.0015)]
if not portrait:
 nodes={i:dict()for _,i,*_ in views}
 anchors={}
 for ob in cluster.objects:
  v=xyz(ob.data.shape_keys.key_blocks[0].data)
  positions=[]
  for j in range(int(ob.name.split('|')[1].split()[0])):
   m=30+250*j;center=v[m+1:m+6].mean(0);axis=unit(center-v[m])
   positions.append((center,axis))
  anchors[ob.name]=positions
 branch=D.objects['Fan | clustered flowers'];md=branch.modifiers[-1];assert md.type=='NODES' and md.show_viewport
 # The instance's array index can change when its neighbours shed. Resolve
 # each original site against the actual pre-instance carrier on every frame.
 poses=[*range(1351,1409),*range(1597,1649,4)]
 S.frame_set(1382);g=bpy.context.evaluated_depsgraph_get();target={}
 for it in g.object_instances:
  if not it.is_instance or not it.parent or it.parent.name!=branch.name:continue
  i=it.persistent_id[0]
  if i in nodes and it.object.name in anchors:target[i]=(it.object.name,np.array(it.matrix_world.translation))
  if len(target)==len(nodes):break
 assert set(target)==set(nodes)
 md.show_viewport=False;bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
 verts=xyz(branch.evaluated_get(g).data.vertices)
 station={i:int(np.argmin(np.linalg.norm(verts-pt,axis=1))) for i,(name,pt)in target.items()}
 errors={i:float(np.linalg.norm(verts[station[i]]-pt))for i,(name,pt)in target.items()}
 print('CARRIERS',station,errors,flush=True);assert max(errors.values())<.00001
 sockets={};lex={i:dict()for i in nodes}
 for f in poses:
  S.frame_set(f);g=bpy.context.evaluated_depsgraph_get();vv=branch.evaluated_get(g).data.vertices
  sockets[f]={i:vv[slot].co.copy() for i,slot in station.items()}
 md.show_viewport=True;bpy.context.view_layer.update()
 byname={name:i for i,(name,_)in target.items()};assert len(byname)==len(target)
 for f in poses:
  S.frame_set(f);g=bpy.context.evaluated_depsgraph_get()
  seen=set()
  for it in g.object_instances:
   if not it.is_instance or not it.parent or it.parent.name!=branch.name:continue
   site=byname.get(it.object.name)
   if site is None or (it.matrix_world.translation-sockets[f][site]).length>.000002:continue
   a=np.array(it.matrix_world);nodes[site][f]=(it.object.name,a);seen.add(site)
   lex[site][f]=int(it.persistent_id[0])
   if len(seen)==len(nodes):break
 print('TRACKS',[(i,len(p))for i,p in nodes.items()],flush=True)
 for name,site,head,direct,width,alt in views:
  data=D.cameras.new(name);lens=D.objects.new(name,data);D.collections['81 | Studio daylight and cameras'].objects.link(lens)
  data.lens=112.;data.clip_start=.006;data.dof.use_dof=True;data.dof.aperture_fstop=66.;data.dof.aperture_blades=9
  vec=unit(np.array(direct));lens.rotation_euler=V(-vec).to_track_quat('-Z','Y').to_euler()
  lens['anchor_index']=station[site];lens['field_ids']=json.dumps(lex[site]);lens['carrier']='Fan | clustered flowers';lens['birth_site']=site;lens['floret']=head;lens['altitude']=alt
  known=nodes[site];assert 1382 in known
  lens['template']=known[1382][0];lens['known_samples']=json.dumps(sorted(known))
  for f,(source,a) in sorted(known.items()):
   c,d=anchors[source][head];target=a[:3,:3]@(c+alt*d)+a[:3,3]
   dist=width*data.lens/data.sensor_width
   track(lens,'location',f,target+vec*dist)
  data.dof.focus_distance=dist
  for fc in lens.animation_data.action.fcurves:ease(fc)
  print('LENS',name,site,lens['template'],len(known),sorted(t for t in known if t<1409)[::7],flush=True)
# New tissue colours remain local to the flower library.
cupped=paint('Flower | russet hypanthium',(.191,.032,.044),.63)
disk=paint('Flower | nectary rim',(.482,.163,.094),.39)
sep=paint('Flower | pointed sepals',(.319,.053,.064),.61)
nerve=paint('Flower | sepal midline',(.201,.093,.037),.55)
style=paint('Flower | central style',(.688,.663,.264),.38)
stigma=paint('Flower | broad stigma',(.927,.813,.253),.32)
fil=paint('Flower | fine filament',(.924,.691,.529),.42)
cobalt=paint('Flower | split anther',(.911,.437,.036),.6)
dust=paint('Flower | pollen edge',(.994,.681,.154),.71)
# Local variation travels with the organs, not with the camera.
for ma,low,high,scale,depth in [(cupped,(.097,.012,.016),(.361,.083,.093),970,.000061),(sep,(.127,.018,.032),(.403,.103,.116),1140,.000046),(cobalt,(.31,.055,.006),(.984,.483,.031),3527,.000033),(dust,(.513,.152,.009),(1.,.789,.153),5783,.000031)]:
 nt=ma.node_tree;ns=nt.nodes;b=ns['Principled BSDF'];ln=nt.links.new
 a=ns.new('ShaderNodeTexCoord');a.location=(-1150,205)
 t=ns.new('ShaderNodeTexNoise');t.location=(-865,194);t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=2.8
 ln(a.outputs['Object'],t.inputs['Vector'])
 r=ns.new('ShaderNodeValToRGB');r.location=(-593,323);r.color_ramp.elements[0].position=.324;r.color_ramp.elements[1].position=.648
 r.color_ramp.elements[0].color=(*low,1.);r.color_ramp.elements[1].color=(*high,1.)
 ln(t.outputs['Fac'],r.inputs[0]);ln(r.outputs[0],b.inputs['Base Color'])
 v=ns.new('ShaderNodeBump');v.location=(-478,-113);v.inputs['Strength'].default_value=.48;v.inputs['Distance'].default_value=depth
 ln(t.outputs['Fac'],v.inputs['Height']);ln(v.outputs['Normal'],b.inputs['Normal'])
# Cubic interpolation retains all the source blade stations, including the notch.
def cubic(u):
 k=np.minimum(3,np.floor(u).astype(int));t=u-k
 a=np.column_stack([-.5*t+t*t-.5*t**3,1.-2.5*t*t+1.5*t**3,.5*t+2.*t*t-1.5*t**3,.5*t**3-.5*t*t])
 q=np.zeros((len(k),5))
 for i in range(4):q[np.arange(len(k)),np.clip(k+i-1,0,4)]+=a[:,i]
 return q
A=cubic(np.linspace(0,4,9));tensor=np.einsum('ik,jl->ijkl',A,A).reshape(81,25)
u=np.linspace(-1.,1.,9);s=np.linspace(0.,1.,9);U,L=np.meshgrid(u,s)
theta=np.linspace(0.,2.*pi,8,endpoint=False)
def rim(ctr,x,y,rx,ry,n=8,furrow=0.):
 a=theta if n==8 else np.arange(n)*2*pi/n
 return ctr+(rx*np.cos(a))[:,None]*x+(ry*np.sin(a)*(1.-furrow*np.sin(a)**8))[:,None]*y
def hoop(start,count,rows,mat=1,caps=True):
 def mi(i,j):return start+i*count+(j%count)
 if caps:face([mi(0,j) for j in reversed(range(count))],mat[0] if isinstance(mat,list)else mat)
 for row in range(rows-1):
  for j in range(count):
   m=mat[row]if isinstance(mat,list)else mat
   if m==9 and j in (1,2,5,6):m=10
   face([mi(row,j),mi(row,j+1),mi(row+1,j+1),mi(row+1,j)],m)
 if caps:face([mi(rows-1,j) for j in range(count)],mat[-1] if isinstance(mat,list)else mat)
def grid(start,cols,rows,mat,edge=0):
 for i in range(rows-1):
  for j in range(cols-1):
   idx=start+i*cols+j
   face([idx,idx+cols,idx+cols+1,idx+1],edge if edge and j in (1,2)else mat)

# Convert each existing C-template in place. The former source mesh, every control
# curve, its original vertex order and its attributes live in collection I.
for oi,ob in enumerate(list(cluster.objects)):
 src=ob.data;oldkeys=src.shape_keys
 orig=D.objects.new('Bark and Wood | '+ob.name,src);cages.objects.link(orig);orig.hide_render=True
 n=int(ob.name.split('|')[1].split()[0]);assert len(src.vertices)==15+n*250
 keys=[xyz(k.data)for k in oldkeys.key_blocks]
 blocks=[];coords=[];charts=[];tags=[];headid=[];faces=[];mats=[];marks=[];nv=0
 def face(ids,mat):
  faces.append(tuple(ids));mats.append(mat);marks.append(group)
 def append(all_poses,chart=None):
  global nv
  x=np.asarray(all_poses).reshape(3,-1,3);n1=x.shape[1]
  idx=nv;nv+=n1
  coords.append(x);charts.append(np.zeros((n1,3))if chart is None else chart.reshape(n1,3))
  tags.extend([group]*n1)
  return idx
 # Preserve the primary stalk and every pedicel, including the old creased rims.
 ids=np.array([*range(15),*[k for j in range(n)for k in range(15+j*250,30+j*250)]])
 group=0;append([k[ids]for k in keys]);remap={t:i for i,t in enumerate(ids)}
 crease={(remap[a],remap[b])for e in src.edges for a,b in [sorted(e.vertices)] if a in remap and b in remap and src.attributes['crease_edge'].data[e.index].value>.5}
 for pol in src.polygons:
  if pol.material_index==0:face([remap[i]for i in pol.vertices],0)
 for j in range(n):
  base=30+j*250;v=keys[0];h=v[base+1:base+6].mean(0);z=unit(h-v[base])
  x=unit(v[base+1]-h);y=unit(np.cross(z,x));x=unit(np.cross(y,z))
  pivot=v[base-5:base].mean(0);prox=v[base-10:base-5].mean(0);stem=unit(pivot-prox)
  assert np.linalg.norm(pivot-h)<.0001,(oi,j,pivot,h)
  rng=np.random.default_rng(31338+oi*977+j*31);pick=rng.uniform
  az=2*pi*pick(0,1);row=nv;group=100*(j+1)
  # Hypanthium rises from the final section of this pedicel. One continuous
  # mesh runs from its throat through the style to the flattened stigma.
  layers=[];tall=pick(.0078,.00965)
  for i,(dz,r)in enumerate([(-.00715,.000735),(-.00668,.000867),(-.00607,.00134),(-.005,.00157),(-.0034,.00217),(-.00214,.00261),(-.00094,.00281),(-.00038,.00272),(-.00016,.00242),(.00012,.00147),(.00029,.00042),(.00054,.00024),(.00326,.000185),(.0065,.000165),(tall-.00053,.000149),(tall-.00036,.00039),(tall-.000139,.000549),(tall+.000043,.000532),(tall+.000194,.000249)]):
   a=smooth((dz+.0072)/.00715);axis=unit(z*a+(1-a)*stem)
   center=h+dz*axis+.000418*smooth(dz/tall)*(x*cos(az)+y*sin(az))
   xx=unit(x-axis*(x@axis));yy=unit(np.cross(axis,xx))
   layers.append(rim(center,xx,yy,r,.93*r,12))
  index=append([layers]*3)
  hoop(index,12,len(layers),[1]*7+[3]*3+[7]*5+[8]*3)
  # Five petal surfaces. Keep the original colour chart on denser, irregular
  # ridges. The first row is tucked into the receptacle in each pose.
  petals=[];lobes=[]
  for a in range(5):
   group=100*(j+1)+a+1
   pos=base+6+25*a
   line=v[pos:pos+25];ax=unit(line[22]-line[2]);u=unit(ax-z*(z@ax));w=unit(np.cross(z,u))
   lobes.append(atan2(u@y,u@x));e=pick(0,6.283)
   reach=pick(.915,1.133);turn=pick(-.00042,.00068);drape=pick(-.0004,.00032)
   pose=[]
   for b,k in enumerate(keys):
    net=(tensor@k[pos:pos+25]).reshape(9,9,3)
    across=net-net[:,4:5,:]
    net+=across*(.063+(reach-1)*L[:,:,None])
    axial=net-h;scale=1. if b!=1 else .33
    # Lift the outside corner differently on the two sides as it unfolds.
    rip=.000112*np.cos(7*U+e+1.7*L)+.000079*np.sin(12*U+4*L+e)
    edge=(.000407*U**2+turn*U+drape)*L**1.36
    net+=z*((edge+rip*L)*scale)[:,:,None]
    net+=u*((.00034-.00019*b)*np.cos(4*U+e)*L**3)[:,:,None]
    net+=w*(.000144*np.sin(4.17*L+e)*L**2)[:,:,None]
    # The mature heart notch sits at the middle of the free edge. Only
    # smooth the central pit if the original lobe was overly deep.
    net[-1,4]=.836*net[-1,4]+.082*(net[-1,3]+net[-1,5])
    net[0]=h+.00127*u-.00089*z+.00098*w*U[0,:,None]
    net[1]=.83*net[1]+.17*net[0]
    pose.append(net)
   index=append(pose,np.stack(((U+1)*.5,L,np.full_like(L,.23+oi*.173+j*.244+a*.385)),axis=-1))
   grid(index,9,9,2);petals.append(index)
  # Five narrow sepals between adjacent petals. They bend away from the
  # opening cup, then bend farther back after the pollen display.
  scales=[]
  for a in range(5):
   group=100*(j+1)+6+a
   angle=lobes[a]+.612+pick(-.091,.088);u=x*cos(angle)+y*sin(angle);w=np.cross(z,u)
   vals=[];length=pick(.94,1.08);bend=pick(-.00043,.00041)
   for b in range(3):
    ring=[]
    for k,(rad,dz) in enumerate([[(1.36,-2.27),(2.72,-1.67),(3.64,-1.62),(4.54,-2.48),(5.12,-3.47),(5.49,-4.16)],[(1.36,-2.27),(2.81,-1.73),(3.26,-.47),(3.62,.82),(3.72,1.68),(3.71,2.35)],[(1.36,-2.27),(2.73,-1.93),(3.37,-2.62),(3.67,-3.87),(3.78,-5.02),(3.68,-5.92)]][b]):
     t=k*.2;span=[.00071,.00113,.00119,.000945,.00052,.000062][k]
     c=h+z*(dz*.001)+u*((rad*length)*.001)+w*(t*bend)
     ring.extend(c+w*(r*span)+u*(.000175*(1-r*r)) for r in (-1,-.15,0,.15,1))
    vals.append(ring)
   i=append(vals);grid(i,5,6,6,11);scales.append(i)
  # The original thirteen measured filament directions form the inner whorl.
  # Nineteen interleaved outer stamens each carry their own gold, grooved head.
  stems=[];angles=[];phase=pick(0,2*pi)
  for k in range(32):
   group=100*(j+1)+11+k
   if k<13:
    stem0=base+6+125+8*k
    tip=v[stem0+2:stem0+4].mean(0)-h
    a=atan2(tip@y,tip@x)
    reach=np.linalg.norm(tip-z*(tip@z))*.836;ht=.00141+.927*(tip@z)
   else:
    a=(k-13)*2*pi/19+phase+pick(-.087,.087)
    reach=pick(.00463,.00611);ht=pick(.00472,.00665)
   phi=pick(-.51,.48);tilt=pick(-.00044,.00049)
   rr=pick(.000081,.000126)
   u=x*cos(a)+y*sin(a);w=np.cross(z,u);r0=(.001017 if k<13 else .00185)*pick(.896,1.093)
   heel=h+u*r0-z*.000688
   states=[]
   for b,(span,height)in enumerate([(reach,ht),(r0+(reach-r0)*.214,ht*.808),(reach*1.217,ht*.857)]):
    tip=h+u*span+z*height+w*tilt
    heart=h+u*(.79*r0+.21*span)+z*height*.594+w*tilt*.37
    q=unit(tip-heart);side=unit(w-q*(w@q));norm=unit(np.cross(q,side))
    head=unit(side*cos(phi)+norm*sin(phi));minor=np.cross(q,head)
    # Rings of the anther and of the filament share the boundary: no
    # detached dots or camera-facing cards.
    tube=[rim(p,side,norm,d,d)for p,d in [(heel,1.3*rr),(heart,1.1*rr),(.82*tip+.18*heart,rr),(tip-q*.000174,.72*rr)]]
    add=[rim(tip+q*dz,head,minor,width,depth,8,pinch) for dz,width,depth,pinch in [(-.000133,.000349,.000185,.48),(.000092,.000586,.000324,.693),(.000376,.000546,.000312,.682),(.000492,.000312,.000172,.41)]]
    states.append(tube+add)
   i=append(states);hoop(i,8,8,[4,4,4,9,9,9,9]);stems.append(i)
  # Heads on one cluster open at related, not identical, moments.
  delay=(j-(n-1)/2)*2.73+pick(-.55,.55)
  blocks.append(dict(head=j,site=base,tip=h.tolist(),axis=z.tolist(),begin=row,end=nv,petals=petals,sepals=scales,anthers=stems,delay=float(delay)))
 # Preserve all pedicel topology and crease weights before adding the new organs.
 m=D.meshes.new('Cherry / open throat %02d'%oi)
 pts=np.concatenate(coords,axis=1)
 m.from_pydata(pts[0].tolist(),[],faces);m.update()
 assert len(m.vertices)==nv and np.isfinite(pts).all()and not m.validate()
 for a in [src.materials[0],cupped,src.materials[2],disk,fil,src.materials[5],sep,style,stigma,cobalt,dust,nerve]:m.materials.append(a)
 m.polygons.foreach_set('use_smooth',np.ones(len(faces),'?'))
 m.polygons.foreach_set('material_index',np.array(mats,'i'))
 prop(m,'Blade and petal chart','FLOAT_VECTOR','POINT',np.concatenate(charts))
 prop(m,'floral_zone','INT','FACE',marks);prop(m,'floral_vertex','INT','POINT',tags)
 hard=np.array([tuple(sorted(k.vertices))in crease for k in m.edges],'f');assert hard.sum()==(n+1)*10
 prop(m,'crease_edge','FLOAT','EDGE',hard)
 ob.data=m;ob['floret_map']=json.dumps(blocks,separators=(',',':'));ob['former_floret_control']=orig.name
 k=ob.shape_key_add(name='Basis',from_mix=False)
 for b in blocks:
  for alt in (1,2):
   name=oldkeys.key_blocks[alt].name+(' / %02d'%(b['head']+1)if b['head'] else '')
   k=ob.shape_key_add(name=name,from_mix=False)
   delta=pts[0].copy();i,e=b['begin'],b['end'];delta[i:e]=pts[alt,i:e]
   k.data.foreach_set('co',delta.astype('f').ravel())
   fc=oldkeys.animation_data.action.fcurves.find(oldkeys.key_blocks[alt].path_from_id('value'))
   assert fc is not None
   k.keyframe_insert('value',frame=1)
   new=m.shape_keys.animation_data.action.fcurves.find(k.path_from_id('value'))
   sample=read(fc.keyframe_points,'co','f',len(fc.keyframe_points),2)
   # Apply a small shift in the local opening calendar. The younger years
   # occupy less than half the timeline per season, so use a smaller shift.
   offset=b['delay']*(1. if alt==1 else .724)
   sample[:,0]+=np.where(sample[:,0]<1327,offset*.431,offset)
   new.keyframe_points.clear();new.keyframe_points.add(len(sample));new.keyframe_points.foreach_set('co',sample.astype('f').ravel());ease(new)
 print('CUP',oi,n,nv,len(m.polygons),round(blocks[0]['delay'],3),flush=True)
S['throat_revision']='All 21 inherited corymbs. 62 individual opening schedules. Same bloom stations.'
S['floret_guide']='Collection I holds the previous 21 editable flower controls. Use C to edit the functioning organs.'
for f,l in ((1358,'Flower / tight cup'),(1370,'Flower / sepals folding away'),(1380,'Flower / pollen on the rim'),(1396,'Flower / late reflex'),(1623,'Flower / return')):
 S.timeline_markers.new(l,frame=f)
t=D.texts['READ ME • Yoshino'];prev=t.as_string();t.clear()
t.write('''A FLOWER OPENS / YOSHINO
All 21 flowering templates in C have changed. I holds their old controls.
Each head has its own opening and reflex keys. Follow the blossom with
Yoshino | one cup or Yoshino | from below at 4:3, frames 1358–1398.
Yoshino | anthers is a close view of a second floret at f1382.
Yoshino | at the garden wall is the whole tree at 5:6.
Bark and Wood and the preceding notes follow.

'''+prev)
S.render.filepath='//Render/Yoshino-A-Flower-Opens-'
S.frame_set(1382);bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)
print('WRITTEN',out.name,flush=True)
