"""Acer palmatum | Summer wood. Author a new, editable file from The turning edge.
No handlers, self-registering code, render scripts or external data needed at playback.
"""
from pathlib import Path
import sys,bpy,numpy as np,random,hashlib,json,collections
from math import sin,cos,pi,tau,sqrt,hypot,exp,ceil,floor
from mathutils import Vector as V, Quaternion as Q, Matrix
D=bpy.data; C=D.collections; s=bpy.context.scene
src=Path(D.filepath).resolve();dst=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert not dst.exists() and src!=dst
parent=hashlib.sha256(src.read_bytes()).hexdigest()
assert parent=='5f464d9a5c906390e4dba5df1f8ce589f4ff730d055c549b81fb2cfdaa293f5d'
bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
def say(*v):print('WOOD',*v,flush=True)
def find(c,p):return next(x for x in c if x.name.startswith(p))
def smooth(x):
    x=min(1,max(0,x));return x*x*(3-2*x)
def coords(o,label):
    pts=o.data.shape_keys.key_blocks[label].data;A=np.empty(len(pts)*3,'f')
    pts.foreach_get('co',A);return A.reshape(-1,3)
def key(o,label,arr):
    q=o.shape_key_add(name=label,from_mix=False)
    q.data.foreach_set('co',np.array(arr,dtype='f').ravel());return q
def kf(block,path,knots):
    for t,v in knots:
        setattr(block,path,v);block.keyframe_insert(data_path=path,frame=t)
def act(k):
    return k.id_data.animation_data.action
def fc(o,k):
    return o.data.shape_keys.animation_data.action.fcurves.find('key_blocks["'+k+'"].value')
def smooth_window(f):
    a,b=f.keyframe_points[:2];a.interpolation='BEZIER';a.handle_right_type=b.handle_left_type='FREE'
    step=(b.co.x-a.co.x)/3
    a.handle_right=(a.co.x+step,a.co.y);b.handle_left=(b.co.x-step,b.co.y);f.update()
def ages(k,knots):
    kf(k,'value',knots)
    f=act(k).fcurves.find(k.path_from_id('value'))
    for p in f.keyframe_points:
        p.interpolation='BEZIER';p.handle_left_type=p.handle_right_type='AUTO_CLAMPED'
    f.update()
def attr(o,k,dim=1):
    a=np.empty(len(o.data.vertices)*dim,'f')
    o.data.attributes[k].data.foreach_get('vector'if dim>1 else'value',a)
    return a.reshape((-1,dim))if dim>1 else a
def add(m,k,values,kind='FLOAT'):
    a=m.attributes.new(k,kind,'POINT')
    a.data.foreach_set('vector'if kind=='FLOAT_VECTOR'else'value',np.asarray(values,dtype='i'if kind=='INT'else'f').ravel())
s.frame_set(1);s.name='Maple | Summer wood'
s['starting_commit']='2e162a54bc3330a9ad9715634eeebb4b3f2eb4b8';s['parent_maple_sha256']=parent
W={o['source_organ_id']:o for o in C['Source woody axes'].objects}
root=W[s['tree_root_id']];field=find(s.objects,'Acer | higher resolution sway');B=find(s.objects,'Acer | young leaf pairs')
assert len(W)==2889 and s.frame_end==2772 and s.camera.name.startswith('F ·')
notes=json.loads(find(D.texts,'First forks ·').as_string())['pairs']
pts=np.array([v.co[:] for v in B.data.vertices])
start=attr(B,'first_flush')+1800;expiry=attr(B,'last_flush')+1800
length=attr(B,'chord_m');facing=attr(B,'rest_facing',3);out=attr(B,'bud_facing',3)
moving=attr(B,'emergence');travel=attr(B,'extension_end')
paths={k:coords(o,'Basis').reshape(-1,16,3) for k,o in W.items()}
axes={k:v.mean(1)+np.array(W[k].location) for k,v in paths.items()}
branches=collections.defaultdict(list)
for k,o in W.items():branches[o['source_parent_id']].append(k)
C17=C.new('17 | Laterals in the light');s.collection.children.link(C17)
R=random.Random(681129);U=R.uniform;Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0))
# The long inherited whips accelerate from rest and settle at full extension.
# For these one-window axes Blender's flat tangent cubic with one-third
# handles is the same polynomial as the point field's SMOOTHSTEP curve.
active=sorted({k for i,k,_,_,_ in notes if moving[i]>0})
for k in active:
    o=W[k];birth=o['spring_frame'];end=o['tip_frame']
    for ch in ('In the bud','First-year wood','Wood behind the buds'):
        f=fc(o,ch)
        if f is None:continue
        assert abs(f.keyframe_points[0].co.x-birth)<.001 and abs(f.keyframe_points[1].co.x-end)<.001
        smooth_window(f)
reach=B.modifiers[0].node_group
reach.nodes['Expansion from the bud'].interpolation_type='SMOOTHSTEP'
s['eased_axes']=len(active)
say('smooth extension',len(active))

# New short, light-seeking side shoots depart from inherited, living nodes
# rather than arbitrary locations in the crown. They vary in orientation
# and number of leaf pairs. Avoid crowding the old terminal fans.
def age(j):return -51+180*j
def season(t):return floor((t+51)/180.)
young=collections.defaultdict(list)
for i,k,node_id,side,u in notes:
    if side==1:young[k].append((u,i,node_id))
locations=[];pairs=[];params=collections.defaultdict(list);newtips=[];adjacent=[]
# Each record contributes once to the supported lamina area of its own
# parent at summer's end. The proxy is the sum of chord-length squares.
# A little more leaf surface catches the light on the old exposed whips.
# Do not alter the earlier leaf records. All new pairs are on real wood.
L=attr(B,'chord_m');t=np.zeros(len(L))
for i,k,_,_,u in notes:
    z=pts[i,2];radius=np.linalg.norm(pts[i,:2])
    t[i]=1+smooth((start[i]-26)/250.)*(.072+.084*smooth((radius+.35*z-.7)/.83))
add(B.data,'chord_before_summer',L)
B.data.attributes['chord_m'].data.foreach_set('value',(L*t).astype('f'))
B.data.update()
length=attr(B,"chord_m")
receipts=collections.defaultdict(list)
for i,k,_,_,u in notes:receipts[k].append((u,start[i],expiry[i],(length[i]/.062)**2))
def blades(o,k,a,b,arc,width,theta,alternator):
    e=arc[0];d=(arc[-1]-arc[0]).normalized()
    # Work at ring centres to make a common rest point for the opposite pair.
    rings=[3,6,9] if width>.102 else [4,9]
    if width>.163:rings=[2,5,8,10]
    if width<.057:rings=[7]
    seq=[]
    for j,row in enumerate(rings):
        now=arc[row];t=row/11;v=(arc[row+1]-arc[row-1]).normalized()
        q=theta+1.572*j+U(-.27,.27);h=V((cos(q),sin(q),0))
        h=(h-v*v.dot(h)).normalized()
        if h.length<.1:h=v.cross(X).normalized()
        sc=U(.042,.064)*(1.-.27*t)*min(1.,.66+width*2.7)*alternator
        bud=U(2.1,11.8);phase=U(-2.,2.)
        for mate in (-1,1):
            side=h*mate;vec=V((side.x,side.y,0))
            if vec.length<.02:vec=V((mate,0,0))
            vec=Q(Z,U(-.26,.26))@vec.normalized()
            rot=Matrix((vec.cross(Z),vec,Z)).transposed().to_quaternion()@Q(X,U(-.14,.53)+side.z*.39)@Q(Y,U(-.44,.44))
            chord=sc*U(.87,1.12);born=a+(b-a)*(.29+.45*t)+U(0,.53)
            touchdown=(now.x+U(-.36,.74),now.y+U(-.35,.31),U(.005,.016))
            rowid=len(locations)
            locations.append(tuple(now));pairs.append((rowid,o.name,k,row,mate))
            dx=e-now
            rowdata=dict(first_flush=born-1800,last_flush=(669. if arc[0].z<1.07 else 1021.),bud_break=bud+U(-.4,.4),
                abscission=U(132,155)-2.3*now.z,float_days=U(5.5,9.1)+.66*now.z,
                rest_facing=tuple(rot.to_euler()),sway=phase+U(-1.,1.),amplitude=U(.043,.093),
                ground_facing=(U(-.27,.27),U(-.24,.24),U(-pi,pi)),landing_delta=tuple(V(touchdown)-now),
                landing_point_m=touchdown,retention=R.choice([14.,17.,20.,35.]),chord_m=chord,variant=R.randrange(19),
                bud_birth=born-1800,bud_mask=float(mate==1),bud_facing=tuple((v+.81*side).normalized().to_track_quat('Z','Y').to_euler()),
                shoot_id=-210000-rowid,folded_socket=tuple(dx),emergence=a,extension_end=b)
            for label,x in rowdata.items():params[label].append(x)
            seq.append((born,chord))
    return seq
def make_arm(p,k,i,u,source_node,e,guide,width,a,b,side):
    # A small upward knee followed by a longer, lighter internode. The
    # node at the base does not slide toward the tip during elongation.
    d=guide.normalized();binormal=Z.cross(d).normalized()
    offset=U(-.19,.19);roll=U(.12,.33);base_r=.00098+.0062*width
    arc=[];P=[];H=[];faces=[]
    for j in range(12):
        t=j/11
        z=e+width*(d*t+Z*(roll*t**2-.075*sin(t*pi))+binormal*(offset*t**2+.023*sin(t*tau+side*.9)*t))
        arc.append(z)
    ref=binormal.copy()
    for j,z in enumerate(arc):
        t=j/11
        tangent=(arc[min(j+1,11)]-arc[max(j-1,0)]).normalized()
        ref=(ref-tangent*ref.dot(tangent)).normalized()
        y=tangent.cross(ref);r=base_r*(1.-.78*t**.89)*(1+.18*exp(-(t/.09)**2))
        for m in range(8):
            angle=tau*m/8.
            offset=(ref*cos(angle)+y*sin(angle))*r*(1+.037*cos(3*angle+4*t))
            P.append(tuple(z+offset));H.append(tuple(z+offset*(1.32+.96*(1-t)**2)))
            if j: 
                aa=j*8+m;bb=j*8+(m+1)%8
                faces.append((aa-8,bb-8,bb,aa))
    faces.append(tuple(range(7,-1,-1)));faces.append(tuple(range(88,96)))
    m=D.meshes.new('Acer | secondary internodes');m.from_pydata(P,[],faces)
    m.materials.append(p.data.materials[0]);m.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool));m.update()
    o=D.objects.new('Lateral | %04d · %s'%(len(newtips),k),m);C17.objects.link(o)
    o['source_parent_id']=k;o['attachment_along']=float(u);o['station_index']=i;o['source_node']=source_node
    o['extension_start']=a;o['extension_end']=b
    o['attachment_ring']=0
    o.shape_key_add(name='Basis',from_mix=False)
    unopened=key(o,'Through the scales',np.broadcast_to(np.array(e),(len(P),3)))
    stronger=key(o,'Branch wood',H)
    ages(unopened,[(a,1.),(b,0.)]);smooth_window(fc(o,'Through the scales'))
    year=season(b);ages(stronger,[(b,0.),(age(year+1),0.),(age(year+1)+85,.64),(age(year+2),.64),(age(year+2)+89,1.)])
    for nm in ['hide_render','hide_viewport']:kf(o,nm,[(a-.1,True),(a,False)])
    o.modifiers.new('Same moving tree','LATTICE').object=field
    seq=blades(o,k,a,b,arc,width,U(-pi,pi),U(.95,1.21))
    for t,chord in seq:receipts[k].append((u,t,9999,(chord/.062)**2))
    newtips.append((o.name,k,i,a,b,tuple(arc[-1])))
    adjacent.append(np.array(arc[-1]))
def new_arms():
    mats=collections.Counter()
    for k,p in sorted(W.items(),key=lambda item:item[1]['tip_frame']):
        a0=p['tip_frame'];year=season(a0);lin=axes[k];v=V(lin[-1]-lin[0]);L=v.length
        if year<1 or year>9 or L<.052 or not young[k]:continue
        if max(lin[-1,2],lin[0,2])<.50:continue
        d=v.normalized()
        # Discount already occupied forks, especially on the inner framework.
        if L<.145 and R.random()>(.62 if year<5 else .28):continue
        space=2 if L>.535 else 1
        placed=0
        for u,i,sid in sorted(young[k],key=lambda q:abs(q[0]-(.51 if L>.46 else .69))):
            if not .128<u<.949 or placed>=space:continue
            if any(abs(W[j]['attachment_along']-u)*L<.038 and np.linalg.norm(axes[j][-1]-axes[j][0])>.04 for j in branches[k]):continue
            e=V((pts[i]+pts[i-1])*.5)
            if e.z<.405 or e.z>3.70:continue
            if np.linalg.norm(np.array(e)-((1-u)*lin[0]+u*lin[-1]))>.00012:continue
            # The **same** node as the old blade, in its outward-facing half.
            from mathutils import Euler
            side=1
            q=Euler(facing[i]).to_matrix()@Y
            if q.dot(V((e.x*.36+.21,e.y*.36-.35,.18)))<0:side=-1;q=Euler(facing[i-1]).to_matrix()@Y
            q=(q-d*d.dot(q)).normalized()
            width=U(.085,.211) if L>.14 else U(.043,.102)
            if L>.55:width*=1.17
            width*=.88+.18*smooth(e.z-1.)
            delayed=year+(1 if a0-age(year)>68 or R.random()<( .31 if year<5 else .61 ) else 0)
            if delayed>9:delayed=9
            a=max(a0+U(.4,5.7),age(delayed)+U(9.,48.))
            b=a+U(10,16)+28*width
            if b>age(delayed)+100:continue
            direction=(q*.77+d*.39+Z*U(.045,.52)).normalized()
            trial=np.array(e+direction*width)
            if adjacent and np.linalg.norm(np.array(adjacent)-trial,axis=1).min()<.104:continue
            make_arm(p,k,i,u,sid,e,direction,width,a,b,side)
            placed+=1;mats[delayed]+=1
            if placed==space:break
    say('laterals by spring',sorted(mats.items()),len(newtips),len(pairs))
new_arms()
# On the first long upward leaders the summer is not quite over when
# extension stops. Use their *own* opposite leaf nodes for a smaller,
# asynchronous late flush. Only a few of the older buds qualify.
def late_flush():
    from mathutils import Euler
    occupied={i for _,_,i,*rest in newtips}
    n=0
    for k,o in sorted(W.items(),key=lambda e:e[1]['tip_frame']):
        lin=axes[k];delta=V(lin[-1]-lin[0])
        if season(o['tip_frame'])!=4 or delta.length<.44 or lin[-1,2]<.66:continue
        d=delta.normalized();last=-1.;count=0
        for u,i,sid in sorted(young[k]):
            if i in occupied or not .17<u<.91 or u-last<.162:continue
            if any(abs(W[m]['attachment_along']-u)<.042 and np.linalg.norm(axes[m][-1]-axes[m][0])>.036 for m in branches[k]):continue
            e=V((pts[i]+pts[i-1])*.5)
            if e.z<.675:continue
            a=o['tip_frame']+.25+3.6*u+U(0.,2.);b=min(a+U(11.,18.),768.6)
            if b-a<8:continue
            d1=Euler(facing[i]).to_matrix()@Y
            # Favour the unobstructed sector left by the lower internode.
            if count%2==int(d1.x>0):d1=-d1
            v=(d1-d*d.dot(d1)).normalized()
            side=1 if count%2 else -1
            v=(.78*v+.35*d+Z*.27+X*(side*.29)).normalized()
            width=U(.093,.188)*(1-.22*u)
            make_arm(o,k,i,u,sid,e,v,width,a,b,side)
            n+=1;count+=1;last=u
    say('summer flush',n)
late_flush()

assert len(newtips)>75
M=D.meshes.new('Acer | on the short lateral shoots');M.from_pydata(locations,[],[])
for k,items in params.items():
    add(M,k,items,'FLOAT_VECTOR' if isinstance(items[0],tuple)else'INT'if k in ('variant','shoot_id')else 'FLOAT')
M.update()
HF=B.copy();HF.data=M;HF.name='Acer | sheltered lateral fans';C17.objects.link(HF)
HF.animation_data_clear();HF.hide_render=HF.hide_viewport=False
s['summer_shoots']=len(newtips);s['summer_blades']=len(pairs)
D.texts.new('Summer wood · shoot ledger').from_string(json.dumps(dict(pairs=pairs,tips=newtips),separators=(',',':')))
# Count the supported relative leaf area above each axis at the end of
# its first ten extension seasons. A dark year cannot remove old wood.
# This is local, so a lateral born in year five affects its supporting
# fork but not the opposite one. It is not a whole-tree scale track.
summer=np.arange(10)*180.+49.
support={};cap={}
late_years={}
for k,o in sorted(W.items(),key=lambda e:e[1]['tip_frame'],reverse=True):
    basal=np.zeros(10)
    for u,a,b,size in receipts[k]:
        basal+=((a<summer)&(summer<b))*size
    for q in branches[k]:basal+=support[q]
    support[k]=basal
    # A little lag as a flush hardens. Use the larger of recent productive
    # years, integrating the conducting footprint without redistributing it.
    high=np.sqrt(np.maximum.accumulate(basal))
    high[0]=0.
    acc=high.copy()
    for y in range(1,10):acc[y]=.62*high[y]+.38*acc[y-1]
    cap[k]=acc
say('root carrying area',support[s['tree_root_id']].round(1).tolist(),cap[s['tree_root_id']].round(2).tolist())
# The pressure response is edited as a relative key on each supporting axis.
# Along the axis it tapers in the ratio of the old collar radii. Fluting
# follows the base mesh so this adds no new cylinders over the old wood.
thickened=0;deposit={}
def deposit_ring(k,o,basis,annual,stem=False,skin=False):
    global thickened
    q=cap[k]
    if q[-1]<1.17:return
    rings=basis.mean(1,keepdims=True);dist=basis-rings
    xylem=annual-annual.mean(1,keepdims=True)
    ra=np.linalg.norm(xylem,axis=2,keepdims=True)
    rb=np.linalg.norm(dist,axis=2,keepdims=True)
    av=float(ra[0].mean())
    if av<.00013:return
    extra=min((.000437 if not skin else .000478)*q[-1],av*(.401 if av>.006 else .235))
    if extra<.00013:return
    h=np.linspace(0,1,len(basis))[:,None,None]
    idx=np.arange(basis.shape[1])[None,:,None];az=tau*idx/basis.shape[1]
    flutes=1+.062*np.cos(3*az+.96*h)+.031*np.sin(4*az-2.72*h)
    head=(.23 if stem else .164)*np.exp(-h*(18 if skin else 6))
    if not stem and np.linalg.norm(rings[-1]-rings[0])<.044:head*=.23
    limb=1+head*np.maximum(0.,np.cos(az*5+.84))**2
    scale=(ra/av).clip(.08,1.24)**.86
    # Radial offsets use a zero-mean vector per ring. This keeps every
    # young shoot centre on its own node before deformation by the wind.
    u=xylem/np.maximum(ra,1e-10)
    delta=u*(extra*scale*limb*flutes)
    delta-=delta.mean(1,keepdims=True)
    channel=key(o,'Wood under a living crown',basis+delta)
    channel.slider_max=1.05
    live_after=W[k]['tip_frame']+1.0
    if skin:
        f=o.animation_data.action.fcurves.find('hide_render')
        live_after=max(live_after,next(p.co.x for p in f.keyframe_points if p.co.y<.5))
    knots=[(live_after,0.)];last=0.
    for year in range(1,10):
        a=age(year);b=a+100.
        if b<live_after+9:continue
        if a>live_after:knots.append((a,last))
        last=float(q[year]/q[-1])
        knots.append((b,last))
    if last<.999:
        knots.append((1749.,last));knots.append((1848.,1.))
    # The original cambium assumes the new load gradually, not all at once.
    # A very fine twig never loses its support if its old tissue was thinner.
    handover=min(1.,max(0.,(av-float(rb[0].mean()))*.45/extra))
    for point in fc(o,'Annual cambium').keyframe_points:
        t,v=point.co
        if t<=knots[-1][0]+.01:continue
        knots.append((t,1.-handover*max(0.,(v-.106)/.894)))
    ages(channel,knots)
    thickened+=1
    o['supported_leaf_area_proxy']=float(support[k].max()*.062**2)
    o['summer_increase_mm']=extra*2000.
    if not skin:deposit[k]=dict(chord_squares_m2=(support[k]*.062**2).round(6).tolist(),
        peak_mm=round(extra*2000,5),mature_handover=round(handover,4))
for k,o in W.items():
    if cap[k][-1]<1.17:continue
    A=paths[k];T=coords(o,'Annual cambium').reshape(A.shape)
    deposit_ring(k,o,A,T,o==root)
for o in [find(s.objects,'Cambium | fluted collar')]+[x for x in s.objects if x.name.startswith('Silver branch')]:
    trunk=o.name.startswith('Cambium')
    k=o['leader_organs'if trunk else'axes'].split(',')[0]
    P=coords(o,'Basis').reshape(-1,76 if trunk else 24,3);T=coords(o,'Annual cambium').reshape(P.shape)
    deposit_ring(k,o,P,T,trunk,True)
s['living_wood_channels']=thickened
say('new ring channels',thickened,root['summer_increase_mm'])
D.texts.new('Summer wood · recorded demand').from_string(json.dumps(deposit,separators=(',',':')))
# A folded spring pair holds closer to the stem during extension. Only
# older leaves hanging on the inside of the tree get the low-light angle.
g=B.modifiers[-1].node_group;G=g.nodes
def node(nt,typ,name,x,y):
    n=nt.nodes.new(typ);n.label=n.name=name;n.location=(x,y);return n
def connect(nt,a,b):
    if isinstance(a,(int,float,tuple)):b.default_value=a
    else:nt.links.new(a,b)
def scalar(h,op,a,b,title,x,y):
    m=node(h,'ShaderNodeMath',title,x,y);m.operation=op
    connect(h,a,m.inputs[0]);connect(h,b,m.inputs[1]);return m.outputs[0]
def ramp(h,a,p,q,u,v,name,x,y):
    r=node(h,'ShaderNodeMapRange',name,x,y);r.clamp=True;r.interpolation_type='SMOOTHSTEP'
    for j,b in enumerate((a,p,q,u,v)):connect(h,b,r.inputs[j])
    return r.outputs[0]
def mix(h,f,a,b,name,x,y,style='MIX'):
    n=node(h,'ShaderNodeMixRGB',name,x,y);n.blend_type=style
    for j,k in enumerate((f,a,b)):connect(h,k,n.inputs[j])
    return n.outputs[0]
fresh=ramp(g,G['Age of this petiole'].outputs[0],0.,13.,.84,0.,'Reach | early clasp',-880,-3600)
light=scalar(g,'ADD',G['Fan | hinge at point'].outputs[0],fresh,'Reach | open off the bud',-435,-3540)
g.links.new(light,G['Combine XYZ'].inputs[0])
# Fine, downward whips at the bottom of the canopy formerly remained
# suspended in front of the trunk after their last leaf and bud seasons.
# Follow inherited parent IDs and the extension ledger. A limb that carries
# any later shoot stays, even if it is low. Retain the wood on the timeline.
story=json.loads(D.texts['Maple · extension ledger.json'].as_string())
renew=find(D.objects,'Acer | renewal on source sockets')
leaves={o['source_organ_id']:o['source_parent_id']for o in C['Editable leaf organs'].objects}
ids=story['negative_socket_id_order'];assert len(ids)==len(renew.data.vertices)
expiry=attr(renew,'last_flush')+1800
occupied={str(q[1])for q in story['axes']}|{t[1]for t in newtips}
for o in [find(s.objects,'Cambium | fluted collar')]+[o for o in s.objects if o.name.startswith('Silver branch')]:
    occupied.update(o['axes' if 'axes'in o else 'leader_organs'].split(','))
def allbelow(k):
    return {k}.union(*(allbelow(j)for j in branches[k]))
retired={};windows={};times=np.full(len(ids),3000.,'f')
for k,o in sorted(W.items(),key=lambda e:e[1]['tip_frame']):
    tip=axes[k];v=tip[-1]-tip[0];length=float(np.linalg.norm(v))
    if length<.315 or tip[0,2]>.65 or tip[-1,2]>.49:continue
    group=allbelow(k)
    if group.intersection(occupied) or group.intersection(retired):continue
    if max(np.max(axes[q][:,2])for q in group)>.633:continue
    indices=[i for i,ident in enumerate(ids) if leaves[ident] in group]
    last=max([1929.]+[float(expiry[i])for i in indices])
    if last>2498:continue
    # A final winter wind, after the last recorded leaf has already fallen.
    earliest=next(t for t in (2090,2269,2449,2470,2498) if t>last)
    t=earliest+U(.6,11.1);d=U(4.7,7.9);linger=U(29.,52.)
    for i in indices:times[i]=t
    rec=dict(axes=sorted(group),start=t,ground=t+d,expire=t+d+linger+19,
             renewal_count=len(indices),latest_possible_leaf=last)
    windows[k]=rec
    target=V((v[0],v[1],0.))
    if target.length<.02:target=V((.57,.41,0))
    pivot=tip[0]
    spin=Q(Z,U(-.34,.27))@V(v).rotation_difference(target)
    mat=np.array(spin.to_matrix());base=np.array((pivot[0]+U(-.105,.19),pivot[1]+U(-.17,.12),.016))
    for j in group:
        q=W[j];P=paths[j];local=P+np.array(q.location)-pivot
        shifted=local@mat.T
        shifted[:,:,2]=.017*np.tanh(shifted[:,:,2]*13.)
        finish=shifted+base-np.array(q.location)
        drop=key(q,'Release | spent shaded twig',finish)
        ages(drop,[(t,0.),(t+1,.061),(t+d*.66,.68),(t+d,1.)])
        sink=key(q,'Under the winter litter',P-np.array((0.,0.,.069)))
        ages(sink,[(t+d+linger,0.),(rec['expire']-.1,1.)])
        for path in ['hide_render','hide_viewport']:kf(q,path,[(rec['expire'],True)])
        q['spent_at']=t;q['on_ground_by']=t+d;q['under_litter']=rec['expire'];retired[j]=t
for name in ['Recorded compact buds','Permanent leaf scars']:
    for o in C[name].objects:
        parentid=o.get('source_parent_id')
        if parentid not in retired:continue
        o.animation_data.action=o.animation_data.action.copy()
        for path in ('hide_render','hide_viewport'):kf(o,path,[(retired[parentid],True)])
if retired:
    add(renew.data,'spent_at',times)
    m=renew.modifiers[-1];rg=m.node_group.copy();m.node_group=rg
    rg.name='Acer | keep dormant buds only on live axes'
    a=node(rg,'GeometryNodeInputNamedAttribute','Departure | last living bud',-1963,-3985)
    a.data_type='FLOAT';a.inputs['Name'].default_value='spent_at'
    gate=scalar(rg,'LESS_THAN',rg.nodes['Synthetic day'].outputs['Frame'],a.outputs['Attribute'],'Departure | still on wood',-1670,-3954)
    point=rg.nodes['Persistent axillary buds'].inputs['Selection']
    enabled=scalar(rg,'MULTIPLY',point.links[0].from_socket,gate,'Departure | dormant bud',-1464,-3864)
    connect(rg,enabled,point)
D.texts.new('Summer wood · short-lived spurs').from_string(json.dumps(windows,separators=(',',':')))
s['spent_clusters']=len(windows);s['spent_axes']=len(retired)
say('downward whips after the last leaf',len(windows),len(retired),sum(w['renewal_count'] for w in windows.values()))
# Reassert the difference between a young leader, an older shoulder and
# the hanging outer edge. Every organ still uses the same wind lattice.
# Its knots below the first fork do not move at all.
bend=field.shape_key_add(name='14 | Looking for the light',from_mix=False)
rise=field.shape_key_add(name='15 | Headroom at the fork',from_mix=False)
balance=field.shape_key_add(name='16 | Layered crown',from_mix=False)
p0=coords(field,'Basis')
for j,row in enumerate(p0):
    p=V(row);x,y,z=[p[i]*field.scale[i]+field.location[i]for i in range(3)]
    h=smooth((z-.25)/.94);r=hypot(x,y);v=smooth((r-.35)/1.97)
    def bell(a,b,c,d,e,f):
        return exp(-((x-a)/d)**2-((y-b)/e)**2-((z-c)/f)**2)
    # Encourage a slight change of direction at successive flushes.
    reach=h*(1-.72*v)
    turn=(reach*(.156*sin(4.8*z-.98*x+.43*y)+.112*cos(2.34*z+1.39*y)+.087*sin(3*x-1.1*y)),
          reach*(.078*sin(3.77*z+.47*x-.98*y)+.053*cos(4.3*x+.61*z)),
          h*(.093*sin(3.12*x+2.11*z+.58*y)+.069*cos(1.61*y-.73*x)))
    guard=bell(-.72,.19,1.63,1.14,1.86,1.12)
    shelter=bell(.84,-.26,2.07,1.05,2.3,1.13)
    shoulder=bell(-1.15,.47,3.34,1.35,2.4,.83)
    leader=bell(.17,-.52,3.86,1.04,1.63,1.73)
    lift=(h*(.078*sin(x*2.85-z*1.59)-.098*guard+.087*shelter),
          h*.076*sin(x*1.7+.88*y-.93*z),
          h*(.13+.28*guard+.22*shelter+.073*shoulder+.121*leader))
    # Leave air between the high fan and the outstretched lateral.
    near=bell(-2.26,-.12,2.86,1.07,2.44,.63)
    low=bell(-2.3,-.21,1.71,1.46,2.37,.86)
    east=bell(1.94,.11,2.77,1.04,2.1,.68)
    under=bell(1.98,-.17,1.74,1.08,2.3,.64)
    upper=bell(-.02,-.42,3.96,1.45,1.8,.87)
    tilt=(h*(-.03*x+.116*sin(2.18*x-2.13*z+.64*y)+.15*leader-.08*east),
          h*(.064*cos(2.89*y+1.32*x-z)-.066*low),
          h*(.326*near-.133*low+.309*east-.126*under+.19*upper+.084*cos(2.12*y-3.31*x-.76*z)))
    for k,vec in zip((bend,rise,balance),(turn,lift,tilt)):
        k.data[j].co=p+V(tuple(a/field.scale[i]for i,a in enumerate(vec)))
def flushes(chn,values):
    knots=[(1,0.)]
    for j in range(1,len(values)):
        knots+=[(age(j),values[j-1]),(age(j)+100.,values[j])]
    ages(chn,knots)
flushes(bend,[0,.18,.46,.75,.90,1,.94,.85,.79,.76,.74,.69,.65,.63,.62])
flushes(rise,[0,.021,.035,.09,.134,.208,.32,.45,.57,.66,.74,.81,.895,.97,1.])
flushes(balance,[0,0,0,.021,.04,.085,.12,.18,.26,.36,.47,.62,.77,.9,1.])
# A little more room and time where the light reaches. Use the original
# point coordinates, never a silhouette painted onto the render or a cutout.
mature=[o for o in s.objects if o.type=='MESH' and o.data.attributes.get('first_flush') and o not in (B,HF)]
for o in sorted(mature,key=lambda o:o.name):
    n=len(o.data.vertices)
    if not n:continue
    v=coords(o,o.data.shape_keys.key_blocks[-1].name)if o.data.shape_keys else np.array([p.co[:]for p in o.data.vertices])
    x,y,z=v.T
    # Soft changes in the available opening across different sides of
    # each bough; not one common size or release date for the tree.
    field1=np.sin(3.0*y+.87*x+.75*z)*np.sin(2.55*x-.47*z)
    field2=np.cos(2.81*z+.73*x-.97*y+.49*field1)
    air=np.clip(.59+.24*field1+.23*field2+.21*np.tanh(z-2.23),0,1)
    radius=(x*x+y*y)**.5
    protected=np.clip(1.74-1.26*radius,0,1)*np.clip(3.18-z,0,1)
    left=np.exp(-((x+2.32)/1.25)**2-((z-2.52)/.283)**2)
    right=np.exp(-((x-2.10)/1.05)**2-((z+.13*y-2.13)/.23)**2)
    pockets=np.clip(1.-.37*protected-.46*left-.43*right,.43,1.)
    a=attr(o,'chord_m');add(o.data,'chord_before_summer',a)
    a=(a*(.82+.41*air)*pockets).clip(.013,.086)
    o.data.attributes['chord_m'].data.foreach_set('value',a.astype('f'))
    for name,dv,mn,mx in [('bud_break',3.4*(.53-air),1.1,19.2),('abscission',9.3*(.47-air),129.,159.)]:
        old=attr(o,name);add(o.data,'old_'+name,old)
        o.data.attributes[name].data.foreach_set('value',np.clip(old+dv,mn,mx).astype('f'))
    o.data.update()
say('seasonal exposure',len(mature))
# Delayed colour down in the sheltered fans. Vary the final colour of
# each cluster, not the shape or placement of the veins.
nt=find(C,'07 |').objects[0].data.materials[0].node_tree;N=nt.nodes
q=node(nt,'ShaderNodeTexNoise','Crown | separate fans',-1717,-6080)
q.inputs['Scale'].default_value=1.48;q.inputs['Detail'].default_value=2.1;q.inputs['Roughness'].default_value=.572
connect(nt,N['Object Info.001'].outputs['Location'],q.inputs[0])
a=ramp(nt,q.outputs[0],.269,.711,-.167,.136,'Crown | shade delays colour',-1450,-6080)
b=scalar(nt,'ADD',N['Exposure | colour runs inward'].outputs[0],a,'Crown | branch by branch',-1190,-6020)
connect(nt,b,N['Math.009'].inputs[0])
N['Summer chlorophyll'].inputs[1].default_value=(.0025,.021,.014,1)
N['Summer chlorophyll'].inputs[2].default_value=(.131,.396,.024,1)
N['Mix (Legacy).009'].inputs[2].default_value=(.97,.454,.037,1)
N['Mix (Legacy).010'].inputs[1].default_value=(.155,.00073,.0093,1)
N['Mix (Legacy).010'].inputs[2].default_value=(.895,.009,.014,1)
N['Windward tips turn first'].inputs[3].default_value=-.115
N['Base transmission'].inputs[1].default_value=.281
N['Tip transmission'].inputs[1].default_value=.335
# A subtle difference in young vs old bark on one tree at the same time,
# rather than letting the new tips adopt the trunk's colour after year ten.
nt=root.data.materials[0].node_tree;N=nt.nodes
for k,o in W.items():
    o['summer_age']=float(o['tip_frame'])
for o in C17.objects:
    if o.get('extension_end'):o['summer_age']=float(o['extension_end'])
q=node(nt,'ShaderNodeAttribute','Wood | this shoot reached length',-1627,-5070)
q.attribute_type='OBJECT';q.attribute_name='summer_age'
t=node(nt,'ShaderNodeValue','Wood | native frame',-1610,-4870)
kf(t.outputs[0],'default_value',[(1,1.),(2772,2772.)])
for f in nt.animation_data.action.fcurves:
    if 'Wood | native frame' in f.data_path:
        for p in f.keyframe_points:p.interpolation='LINEAR'
age_value=scalar(nt,'SUBTRACT',t.outputs[0],q.outputs['Fac'],'Wood | age of this shoot',-1350,-4870)
local=ramp(nt,age_value,72.,762.,.03,1.,'Wood | copper to silver',-1131,-4870)
staged=scalar(nt,'MULTIPLY',local,N['From shoot cuticle to periderm'].outputs[0],'Wood | retain the young tips',-851,-4870)
connect(nt,staged,N['From new growth to old grain'].inputs[0])
# Colour and clarity in the garden. No changes to the phone template,
# the soil plane, any of the branch attachment dates or any camera track.
for m in [D.objects['Native distant shaded garden'].data.materials[0],D.objects['Unbroken soil, distant woodland blur'].data.materials[0]]:
    nt=m.node_tree;slot=nt.nodes['Principled BSDF'].inputs['Base Color']
    gain=node(nt,'ShaderNodeRGB','Garden | first light',1150,-2330)
    kf(gain.outputs[0],'default_value',[(1,(1.,1.,1.,1.)),(1260,(1.02,1.04,1.02,1.)),(2074,(.91,.97,1.,1.)),(2772,(.76,.86,.94,1.))])
    fac=mix(nt,1.,slot.links[0].from_socket,gain.outputs[0],'Garden | backlight',1493,-2270,'MULTIPLY')
    connect(nt,fac,slot)
s.frame_set(1);bpy.context.view_layer.update()
s.render.filepath='//frames/Summer-wood-'
s['variation']='Carrying wood from local leaf demand, paired lateral shoots, eased extensions, seasonal clearing between fans; no substitute tree.'
for t,title in [(365,'The first short laterals'),(744,'Follow the rising shoot'),(1260,'Fans pass the old fork'),(1620,'Wood below a living crown'),(2596,'Light in the turning crown')]:
    s.timeline_markers.new(title,frame=t)
D.texts.new('Open first · Summer wood').from_string("""The original sapling and the adult crown remain one tree.
Use camera F to watch the seasonal returns. For a fixed composition use
one of the inherited profile B cameras at its precise pixel dimensions.
The first new side branches grow from the old leaf pairs in collection
15. Their extensions, hardening and dormant life are in 17. The field in
13 carries both the old wood and the laterals. Curves named Wood under
a living crown reserve more wood for well-leafed sections of the tree.
The summer ledger explains the relative demand baked into this edit; it
is not automatically recalculated if you change a chord in the editor.
This is a botanical animation study, not a growth rate forecast.
""")
D.texts.new('Source · summer_wood.py').from_string(Path(__file__).read_text())
say('saving',len(D.objects))
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
say('size',dst.stat().st_size)

