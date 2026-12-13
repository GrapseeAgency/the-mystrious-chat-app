"""Acer palmatum | The first forks, an edit *of* the verified Maple-Clearing scene.
All time curves, the age camera, the source organs and their points remain editable.
No playback handlers or drivers. Blender 4.3.2. See README for exact commands.
"""
import bpy, sys, numpy as np, json, hashlib, math, random, collections
from pathlib import Path
from mathutils import Vector as V, Quaternion as Q, Matrix
from math import sin,cos,sqrt,pi,floor,ceil
D=bpy.data;s=bpy.context.scene;C=D.collections
here=Path(__file__).resolve().parent
src=Path(D.filepath).resolve();dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert src!=dest and not dest.exists()
assert hashlib.sha256(src.read_bytes()).hexdigest()=='ecc587a34808363a5edddd6c2dca7ae6c0d3604e5dda5f9570a520effa9ca363'
ledger=json.loads((here/'whorls.json').read_text())
assert ledger['pose_sha256']==s['pose1800_sha256']
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.edit.use_global_undo=False
def say(*args):print('AGE',*args,flush=True)
def find(group,prefix):return next(x for x in group if x.name.startswith(prefix))
def sat(a):return max(0.,min(1.,float(a)))
def smooth(a):a=sat(a);return a*a*(3.-2.*a)
def arr(o,label):
    k=o.data.shape_keys.key_blocks[label];a=np.empty(len(k.data)*3,dtype='f')
    k.data.foreach_get('co',a);return a.reshape((-1,3))
def key(o,name,A):
    q=o.shape_key_add(name=name,from_mix=False);q.data.foreach_set('co',np.array(A,dtype='f').ravel());return q
def add_curve(act,path,pts,index=0,kind='BEZIER',group='First wood'):
    f=act.fcurves.find(path,index=index)
    if not f:f=act.fcurves.new(path,index=index,action_group=group)
    for t,v in pts:
        k=f.keyframe_points.insert(t,v,options={'FAST'})
        k.interpolation=kind
        if kind=='BEZIER':k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
    f.update();return f
def track(item,action):
    item.animation_data_create();item.animation_data.action=action
def act(name):return D.actions.new(name)
def appear(t,end=None):
    x=act('Opening %06.2f | bud delay'%t)
    pts=[(t-1,1),(t,0)]+([] if end==None else [(end,1)])
    for path in ['hide_render','hide_viewport']:add_curve(x,path,pts,kind='CONSTANT')
    return x
def timekey(fc):
    return [(round(k.co.x,5),k.co.y) for k in fc.keyframe_points]
R=random.Random(481972)
U=R.uniform
src_axes={o['source_organ_id']:o for o in C['Source woody axes'].objects}
assert len(src_axes)==len(ledger['parts'])==2889
root=src_axes[s['tree_root_id']]
field=find(D.objects,'Acer | higher resolution sway')
palette=find(C,'07 |')
gn=find(C,'06 |').objects[0].modifiers[1].node_group
active=C.new('15 | Nursery · ten springs before the clearing');s.collection.children.link(active)
shift=1800
s.frame_set(1);s.frame_end=972+shift;s.frame_start=1
s.name='Maple | The first forks'
s['starting_commit']='3fa80e41baf05438e63d9dae99458c1aba51af5e'
s['parent_maple_sha256']=hashlib.sha256(src.read_bytes()).hexdigest()
s['calendar']='1801 = old day-1800 crown, 2596 = old 796 autumn. 180 frames per seasonal cycle. First frames are a compressed art chronology.'
s['date_offset']=-1
s['condition']='Developmental interpretation using retained dated organs. Not a time-to-size forecast.'
# Move, rather than re-create, the entire existing programme. The annual
# geometry field retains exactly the same argument as at the source frame.
for m in s.timeline_markers:m.frame+=shift
for action in list(D.actions):
    for f in action.fcurves:
        for q in f.keyframe_points:q.co_ui=(q.co.x+shift,q.co.y)
        f.update()
scene_port=gn.nodes['Synthetic day'].outputs['Frame']
old_sockets=[l.to_socket for l in scene_port.links]
n=gn.nodes.new('ShaderNodeMath');n.operation='SUBTRACT';n.name=n.label='Local frame · retain the clearing calendar'
n.location=(-2160,1060);gn.nodes['Synthetic day'].location=(-2370,850)
gn.links.new(scene_port,n.inputs[0]);n.inputs[1].default_value=shift
for sock in old_sockets:gn.links.new(n.outputs[0],sock)
# Repeat the *actual* first spring colour and blade folds in earlier years.
def extend_cycles(action,paths):
    for f in action.fcurves:
        if not any(p in f.data_path for p in paths):continue
        one=[(t,v) for t,v in timekey(f) if shift-51<=t<shift+129]
        assert one
        add_curve(action,f.data_path,[(t-i*180,v)for i in range(10,0,-1)for t,v in one],f.array_index)
leafmat=palette.objects[0].data.materials[0]
extend_cycles(leafmat.node_tree.animation_data.action,['Autumn','Drying','Young leaves'])
for i,o in enumerate(palette.objects):
    a=o.data.shape_keys.animation_data.action
    extend_cycles(a,['Membrane unfolds','Seasonal curl'])
    add_curve(a,'key_blocks["Midrib flex"].value',[(j,.12+.10*sin(.216*j+i))for j in range(0,1799,5)])
sway=field.data.shape_keys.animation_data.action
for i,f in enumerate(list(sway.fcurves)):
    if i in {4,5}:continue
    add_curve(sway,f.data_path,[(t,(.45+.3*sin(.023*t+i)**2)*(.59*sin(.096*t+i*.52)+.31*sin(.181*t+1.31*i)+.1*cos(.28*t))*(1-smooth((t-1760)/40)))for t in range(1,1798,3)])
say('source timeline rephased')
# A 100-unit growing season per 180 frames. No internode extension or new
# wood during leaf fall or dormancy. The first few nodes get more screen
# time than later ones; source day is preserved separately on each object.
def clock(a):
    p=floor(a/100)
    return p*180.-51.+(a-100*p)
def active_day(d):
    if d<=21:return 5.+d*2.43
    if d<90:return 56.03+(d-21)*.60
    return 100.+(d-90)*(896./1710.)
def seq(a,b,fn):
    # Include both sides of each stop, preserving a true dormant plateau.
    result=[(clock(a),fn(0.))]
    for p in range(floor(a/100)+1,floor(b/100)+1):
        q=p*100
        if q>a and q<=b:
            t=clock(q);v=fn((q-a)/(b-a));result.extend([(t-80,v),(t,v)])
    if result[-1][0]!=clock(b):result.append((clock(b),fn(1.)))
    return result
def intervals():
    schedule={};meta={}
    for k,typ,d,nodes in ledger['parts']:
        o=src_axes[k];p=o['source_parent_id']
        B=arr(o,'Basis').reshape(-1,16,3);centres=B.mean(axis=1)
        L=float(np.linalg.norm(centres[-1]-centres[0]))
        a=active_day(d)
        if typ=='framework':
            duration=5.0 if d<22 else 1.9+L*11.
        elif typ=='authored-scaffold':
            duration=U(19,33) if o['attachment_along']==1 else U(22,40)
        elif typ=='proximal-axillary':
            a=max(78 if d<25 else 55.,a+U(1.8,7.7));duration=1.85+L*38
        elif typ=='secondary-axillary':
            a+=U(1.5,9.5);duration=3.+L*52
        else:
            a+=U(1.,4.5);duration=U(1.5,3.7)
        a=max(a,schedule.get(p,(-99.,-99.))[1]+.13)
        # Avoid the tip dwelling part-way through an extension over winter.
        if (a%100)+duration>100.:a=ceil(a/100)*100.+U(.01,1.5)
        b=a+duration
        schedule[k]=(a,b)
        meta[k]=(typ,d,nodes,L,B,centres)
    # Keep the last small terminals ahead of the inherited summer sockets.
    peak=max(b for a,b in schedule.values())
    if peak>=999:
        for k,(a,b) in schedule.items():
            def tail(x):return 600.+(x-600.)*397./(peak-600.) if x>=600 else x
            schedule[k]=(tail(a),tail(b))
    return schedule,meta
schedule,meta=intervals()
say('history',[(f,len([k for k,(a,b)in schedule.items()if clock(b)<f]))for f in [1,15,40,180,360,540,720,1080,1440,1750,1801]])
# The prior annual action is dated at its source. Retain its mature behaviour
# exactly. Give the first cambium a lead-in before that, instead of inflating
# the supporting column abruptly in the next single summer.
old=src_axes[s['tree_root_id']].data.shape_keys.animation_data.action
annual_path='key_blocks["Annual cambium"].value'
old_keys=timekey(old.fcurves.find(annual_path))
schedule2=[(600,.0),(700,.012),(800,.030),(900,.066),(1000,.106)]
late=[(1749,.106),(1801,.122),(1848,.128),(1929,.128),(1952,.139),(1998,.21),(2036,.229),(2109,.229)]+[(t,v)for t,v in old_keys if t>2109]
def late_curve(b):
    # Nonzero cross section only after this individual internode has extended.
    series=[]
    if b<1000:
        series=[(clock(b),0.)]
        for h,v in schedule2:
            if h>b:series+=[(clock(h)-80.,v),(clock(h),v)]
    return sorted(dict(series+late).items())
def reset_annual(action,trackdata):
    x=action.fcurves.find(annual_path)
    if x:action.fcurves.remove(x)
    add_curve(action,annual_path,trackdata,group='Wood deposition')
for a in [old,find(C,'10 |').objects['Cambium | fluted collar · occluded scars'].data.shape_keys.animation_data.action]:
    reset_annual(a,late_curve(600.))
# Shape data lives on each original 16-sided axis. No changed basis, parent
# or origin. Noncentral buds emerge from INSIDE the relevant parent ring.
# The first two rings interpolate to their original bark position with age.
# A narrow inherited terminal can be the parent of a long new shoot. E.g.
# ecd5b1... is 800 mm long but had just a 0.067 mm radius. Preserve its
# actual centreline, ordinal and parent; thicken each load-bearing ring,
# including the intervening supporting stub. A line cannot support foliage.
outgoing=collections.defaultdict(list)
for k in schedule:
    p=src_axes[k]['source_parent_id']
    if p:outgoing[p].append((src_axes[k]['attachment_along'],k))
span={}
for k in reversed(schedule):
    L=meta[k][3]
    span[k]=max([L]+[L*u+.93*span[c] for u,c in outgoing[k]])
def bore(k,o,B,centres,v,radius,r0):
    typ,d,nodes,L,_,_=meta[k]
    if typ=='compact-terminal' or span[k]<.057:return r0,None,None
    # Longest supported path tapers after each lateral rather than jumping
    # at the node. A cap keeps the first low forks finer than the young stem.
    ratio=np.linalg.norm(centres-centres[0],axis=1)/max(L,1e-8)
    u=ratio.clip(0.,1.)
    distal=L*(1.-u)
    for h,c in outgoing[k]:
        post=np.maximum(u-h,0.)/max(1.-h,.001)
        post=np.minimum(post/.46,1.)
        fade=1.-post**2*(3.-2.*post)
        distal=np.maximum(distal,L*np.maximum(h-u,0.)+span[c]*fade)
    # Keep the smaller twigs fine and stay off the original main stem.
    strength=smooth((span[k]-.057)/.095)
    low=(.00069+.00257*np.minimum(.79,distal)**.76)*(.51+.49*strength)
    if typ=='framework' and d<130:
        low*=.46
    elif typ=='framework' and float(radius[0].mean())>.0045:
        low*=.67
    if L<.160 and span[k]<.310:low*=.80
    low=low[:,None,None]
    old=arr(o,'Annual cambium').reshape(B.shape)
    oldr=np.linalg.norm(old-old.mean(axis=1,keepdims=True),axis=2,keepdims=True)
    # Where the recovered trunk is already stout enough, only the young
    # section changes. Additional xylem fades out as legacy wood takes over.
    r0=np.maximum(r0,np.minimum(radius,low))
    extra=np.maximum(0.,low-radius)
    if extra.max()<.0000001:return r0,None,None
    unit=v/radius
    mean=radius.mean(axis=(1,2));ok=(mean>.000003).nonzero()[0]
    if not len(ok):return r0,None,None
    for j in (mean<=.000003).nonzero()[0]:
        unit[j]=unit[ok[np.argmin(abs(ok-j))]]
    held=np.maximum(0.,low-oldr)
    return r0,unit*extra,unit*np.maximum(0.,extra-held)
reinforced=0

tally=collections.Counter()
for i,(k,o) in enumerate(src_axes.items()):
    typ,d,nodes,L,B,centres=meta[k]
    p=o['source_parent_id'];a,b=schedule[k];born=clock(a);end=clock(b)
    assert not p or schedule[p][1]<=a
    loc=np.array(o.location);delta=np.zeros(3)
    if p:
        pp=meta[p][-1]
        delta=np.array(src_axes[p].location)+pp[0]+(pp[-1]-pp[0])*o['attachment_along']-loc
    v=B-centres[:,None]
    radius=np.maximum(np.linalg.norm(v,axis=2,keepdims=True),.0000001)
    # Primary growth produces smooth thin shoots, not the shrunken mature
    # silhouette. Growing secondary xylem fills their old cross sections.
    r0=np.minimum(radius*.995,.00075+.00144*(radius/.01724)**1.46)
    if typ=='framework' and d<50:
        r0=np.minimum(radius*.998,.00066+.00138*(radius/.01724)**1.68)
    r0,brace,subsumed=bore(k,o,B,centres,v,radius,r0)
    young=centres[:,None]+v*(r0/radius)
    young[0]+=delta;young[1]+=delta*.38
    folded=(B-B[0].mean(0))*.000075+delta
    key(o,'In the bud',folded)
    key(o,'First-year wood',young)
    A=act('Shoot | '+k);track(o.data.shape_keys,A)
    # The two channels are complementary during elongation. Afterwards the
    # tender radial key ages into the original rings, season by season.
    collapse=seq(a,b,lambda f:1-f);expand=[(t,1-v)for t,v in collapse]
    thick=seq(b,1000.,lambda t:1.-t**1.12)
    add_curve(A,'key_blocks["In the bud"].value',collapse,kind='LINEAR')
    add_curve(A,'key_blocks["First-year wood"].value',expand+thick[1:],kind='LINEAR')
    reset_annual(A,late_curve(b))
    if brace is not None:
        reinforced+=1
        key(o,'Wood behind the buds',B+brace)
        add_curve(A,'key_blocks["Wood behind the buds"].value',expand,kind='LINEAR')
        if subsumed.max()>.0000001:
            key(o,'Taken into the cambium',B-subsumed)
            add_curve(A,'key_blocks["Taken into the cambium"].value',late_curve(b))
        o['supported_tip_path_m']=span[k]
    track(o,appear(born))
    o['spring_frame']=born;o['tip_frame']=end;o['first_day_record']=d;o['shoot_kind']=typ
    tally[typ]+=1
    if i%650==0:say('wood',i)
say('created',dict(tally));say('reinforced',reinforced);s['supported_axes']=reinforced
# The four outer bark ridges belong to their supporting axes, not a young
# sapling. Begin them within the existing wood; gradually raise them.
shells=[find(C,'10 |').objects['Cambium | fluted collar · occluded scars']]+[x for x in find(C,'13 |').objects if x.name.startswith('Silver branch')]
for o in shells:
    trunk=o.name.startswith('Cambium')
    route=o['leader_organs'if trunk else'axes'].split(',')
    b=max(schedule[q][1]for q in route)
    T=max(720.,clock(b)+2)
    say('skin',o.name,T)
    track(o,appear(T))
    rows=76 if trunk else 24
    P=arr(o,'Basis').reshape(-1,rows,3);M=P.mean(1,keepdims=True)
    H=arr(o,'Annual cambium').reshape(P.shape)
    sk=key(o,'Silk beneath the grain',M+.002*(P-M))
    A=o.data.shape_keys.animation_data.action.copy();track(o.data.shape_keys,A)
    add_curve(A,'key_blocks["Silk beneath the grain"].value',[(T,1.),(min(1898.,T+240.),0.)])
    if T>1020:
        xs=[(T,0.)]+[(t,r)for t,r in late_curve(600.)if t>T+11]
        reset_annual(A,xs)
# Tiny old scar objects are not the developing wood; hold until their
# corresponding tissues are present. One timed visibility action per set.
for name in ['Permanent leaf scars','Recorded compact buds']:
    C0=C[name];shared=appear(1749.)
    for o in C0.objects:track(o,shared)
# Original 3,678 blades come out of the immediately preceding dormant period,
# not en masse in the middle of an open summer.
for o in C['Editable leaf organs'].objects:
    A=o.animation_data.action
    p=o['source_parent_id'];begin=max(clock(schedule[p][1])+1.,1749.+U(.6,14.7))
    for f in A.fcurves:
        if f.data_path=='scale':
            v=f.keyframe_points[0].co.y
            add_curve(A,'scale',[(begin,0),(begin+U(10.5,22),v)],f.array_index)
        if f.data_path in ('hide_viewport','hide_render'):
            add_curve(A,f.data_path,[(begin-1,1),(begin,0)],kind='CONSTANT')
say('inherited organs carried forward')
# Growth at the first forks. Reuse the verified palmate palette and actual
# source node normals. Opposite pairs share a date and an occupied socket;
# their light response, pitch and release trajectories vary within the pair.
rows=[];fields=collections.defaultdict(list);ids=[];groups=collections.Counter()
Z=V((0,0,1));X=V((1,0,0))
def station(ident,k,u,radial,size):
    typ,d,nodes,L,B,cc=meta[k]
    a,b=schedule[k]
    o=src_axes[k]
    now=clock(b);season=floor(b/100.)
    if season>=10:return
    spot=V(o.location)+V(cc[0])+(V(cc[-1])-V(cc[0]))*u
    d0=V(cc[-1]-cc[0]).normalized()
    radial=(radial-d0*radial.dot(d0)).normalized()
    if radial.length<.2:return
    if spot.z<.105:return
    # Avoid collision between fans on a spur. Compare stations, not mirrored
    # mates. Preserve leaves at the freshly visible ends over deep shade.
    first=now+U(.08,1.7)
    last=-51.+180*min(10,season+(2 if spot.z<.64 else R.choice((2,3,3,4))))
    if first>=last-40:return
    limit=U(.708,.836)*size
    x,y,z=spot
    key3=(floor(x/.10),floor(y/.10),floor(z/.10))
    for dx in range(-1,2):
        for dy in range(-1,2):
            for dz in range(-1,2):
                for prior,expiry in bins.get((key3[0]+dx,key3[1]+dy,key3[2]+dz),()):
                    if expiry>first and (prior-spot).length<limit:return
    bins[key3].append((spot,last))
    face=(cos(U(-.1,.1)),sin(U(-.1,.1)),0.)
    budbreak=U(2.,11.)
    for side in (-1,1):
        u0=radial*side;eye=V((u0.x,u0.y,0.))
        if eye.length<.1:eye=V((side,0,0))
        eye.normalize()
        opening=Q(Z,U(-.35,.35))@eye
        # Keep a slight cup over the main vein; the opposing blades occupy
        # separate azimuths, lifted towards open light at distinct inclinations.
        rot=Matrix((opening.cross(Z),opening,Z)).transposed().to_quaternion()
        rot=rot @ Q((1,0,0),U(-.22,.43)+.44*u0.z+.09*max(.0,1.-z))
        rot=rot @ Q((0,1,0),U(-.51,.51)-.08)
        d1=rot.to_euler()
        sz=size*U(.86,1.11)*(1.06+.27*smooth((z-.43)/.61))
        landing=(x+U(-.34,.59),y+U(-.25,.27),U(.006,.014))
        # A tiny inset places the petiole origin inside the stem. The shared
        # higher resolution field moves all these coordinates before instancing.
        pos=spot+u0*min(.00016,.2*o['collar_radius_m'])
        drift=V(landing)-pos
        rows.append(tuple(pos));ids.append([len(rows)-1,k,ident,side,round(u,7)])
        data=dict(first_flush=first-shift,last_flush=last-shift,bud_break=budbreak+U(-.4,.4),
            abscission=U(132,156)-2.1*z,float_days=U(5.,10.)+z*.83,rest_facing=tuple(d1),
            sway=U(-pi,pi),amplitude=U(.031,.095),ground_facing=(U(-.19,.19),U(-.18,.18),U(-pi,pi)),
            landing_delta=tuple(drift),landing_point_m=landing,retention=R.choice([15.,16.,18.,37.]),
            chord_m=sz,variant=R.randrange(19),bud_birth=now-shift,bud_mask=1. if side==1 else 0.,
            bud_facing=tuple((d0+.73*u0).normalized().to_track_quat('Z','Y').to_euler()),shoot_id=-100000-len(rows))
        for label,val in data.items():fields[label].append(val)
        groups[typ]+=1
bins=collections.defaultdict(list)
for k in sorted(schedule,key=lambda i:schedule[i][1]):
    typ,d,nodes,L,B,cc=meta[k]
    if typ=='compact-terminal' and R.random()<.15:continue
    if L<.003:continue
    if not nodes:continue
    if typ=='framework':
        size=U(.045,.065);count=1
    elif typ=='authored-scaffold':size=U(.041,.061);count=max(1,int(L/.075))
    elif typ=='compact-terminal':size=U(.031,.051);count=1
    else:size=U(.039,.058);count=max(1,int(L/.075))
    chosen=sorted(nodes,key=lambda r:-r[1])
    for r in chosen[:count]:
        ident,u,*q=r
        station(ident,k,u,V(q),size)
say('leaf positions',len(rows),dict(groups))
# Inherit the native calendar, breeze, membrane, floor targeting, and release
# mechanics without coupling the young tissue controls to the older cohort.
g=gn.copy();g.name='Acer | unfolding on the first internodes'
G=g.nodes
def pipe(a,b):g.links.new(a,b)
f=G['Local frame · retain the clearing calendar'].outputs[0]
def mathop(name,op,a,b,x,y):
    d=G.new('ShaderNodeMath');d.name=d.label=name;d.operation=op;d.location=(x,y)
    pipe(a,d.inputs[0]);pipe(b,d.inputs[1]);return d.outputs[0]
elapsed=mathop('Age of this petiole','SUBTRACT',f,G['first_flush'].outputs['Attribute'],-1830,2780)
r=G.new('ShaderNodeMapRange');r.clamp=True;r.interpolation_type='SMOOTHSTEP'
r.name=r.label='Expand after the tip arrives';r.location=(-1630,2700)
r.inputs[1].default_value=0.;r.inputs[2].default_value=11.;pipe(elapsed,r.inputs[0])
gate=G['Unfold opposite pairs'].outputs[0];dests=[l.to_socket for l in gate.links]
opening=mathop('The first opening','MULTIPLY',r.outputs[0],gate,-1430,2690)
for d in dests:pipe(opening,d)
bud=G['Persistent axillary buds'].inputs['Selection']
unspent=mathop('Before the socket retires','LESS_THAN',f,G['last_flush'].outputs['Attribute'],-830,2680)
keep=mathop('Bud site remains','MULTIPLY',unspent,bud.links[0].from_socket,-550,2700)
pipe(keep,bud)
m=D.meshes.new('Acer | first opposite leaves');m.from_pydata(rows,[],[])
for k,values in fields.items():
    vec=isinstance(values[0],tuple);integer=k in ('variant','shoot_id')
    a=m.attributes.new(k,'INT'if integer else 'FLOAT_VECTOR'if vec else'FLOAT','POINT')
    a.data.foreach_set('vector'if vec else'value',np.asarray(values,dtype='i'if integer else 'f').ravel())
m.update()
mount=D.objects.new('Acer | young leaf pairs · original node stations',m);active.objects.link(mount)
mount.modifiers.new('Opening breeze','LATTICE').object=field
mount.modifiers.new('Leaf emergence','NODES').node_group=g
mount['station_count']=len(rows)
track(mount,appear(-50.,1749.))
table=D.texts.new('First forks · stem and leaf correspondence.json')
table.from_string(json.dumps(dict(columns=['mesh point','axis','original node','side','axial fraction'],pairs=ids),separators=(',',':')))
# Juvenile shoots are coloured tissue, not ash bark in miniature. The smooth
# claret-olive surface fades to the original shader on the retained wood.
bark=root.data.materials[0];nt=bark.node_tree
def node(typ,label,x,y):
    n=nt.nodes.new('ShaderNode'+typ);n.name=n.label=label;n.location=x,y;return n
def link(a,b):nt.links.new(a,b)
tone=node('TexNoise','Copper and green on young bark',-134,-3750);tone.inputs['Scale'].default_value=9.;tone.inputs['Detail'].default_value=3.5
link(nt.nodes['Geometry'].outputs['Position'],tone.inputs[0])
pig=node('ValToRGB','Polished spring shoots',76,-3750)
pig.color_ramp.elements[0].position=.29;pig.color_ramp.elements[0].color=(.067,.087,.019,1.)
pig.color_ramp.elements[1].position=.71;pig.color_ramp.elements[1].color=(.279,.046,.021,1.)
pig.color_ramp.elements.new(.502).color=(.181,.084,.031,1.)
link(tone.outputs[0],pig.inputs[0])
mature=node('Value','From shoot cuticle to periderm',370,-3665)
for t,v in [(1,.018),(180,.07),(360,.16),(730,.33),(1250,.53),(1710,.85),(2029,1.)]:
    mature.outputs[0].default_value=v;mature.outputs[0].keyframe_insert('default_value',frame=t)
mixer=node('MixRGB','From new growth to old grain',621,-3705)
socket=nt.nodes['Principled BSDF'].inputs['Base Color']
link(mature.outputs[0],mixer.inputs[0]);link(pig.outputs[0],mixer.inputs[1]);link(socket.links[0].from_socket,mixer.inputs[2]);link(mixer.outputs[0],socket)
for name,maximum in [('Raised pores',.48),('Fine bark incision',.43)]:
    strength=nt.nodes[name].inputs['Strength']
    for t,v in [(1,.010),(300,.06),(980,.18),(1850,.31),(2170,maximum)]:
        strength.default_value=v;strength.keyframe_insert('default_value',frame=t)
# In macro the original low tussocks would hide the young trunk behind wide
# cards. Keep their exact footprint and bases; slim and relax the same blades
# until the maple grows above them. No edits to the phone verge or its masks.
close=D.objects['Garden | broken moss in the shade']
close.shape_key_add(name='Basis')
P=arr(close,'Basis')
strips=set()
for f in close.data.polygons:
    if len(f.vertices)!=3:continue
    strips.add(f.index-1)
    a=f.vertices[0]-4
    B=P[a:a+7]
    assert np.max(np.abs(B[4]-B[3]))<1e-6
    base=(B[0]+B[1])*.5;mid=(B[2]+B[3])*.5;top=B[6].copy()
    B[0]=base+(B[0]-base)*.55;B[1]=base+(B[1]-base)*.55
    mid2=base+(mid-base)*[.89,.89,.62]
    B[2]=B[5]=mid2+(B[2]-mid)*.205
    B[3]=B[4]=mid2+(B[3]-mid)*.205
    B[6]=base+(top-base)*[1.1,1.1,.53]
for f in close.data.polygons:
    if len(f.vertices)==4 and f.index not in strips:P[list(f.vertices),2]-=.032
k=key(close,'In the young clearing',P)
for t,v in [(1,.995),(160,.99),(690,.87),(1430,.13),(1801,0)]:
    k.value=v;k.keyframe_insert('value',frame=t)
# The sun arrives first at the opening shoots, then on the deeper bank.
# Keep the floor quiet while the first small internodes are still slender.
for m in set(list(close.data.materials)+[x for x in D.materials if x.name.startswith('Clearing |')]+[D.objects[x].data.materials[0]for x in ['Unbroken soil, distant woodland blur','Native distant shaded garden']]):
    if not m.use_nodes:continue
    nt=m.node_tree
    p=nt.nodes.get('Principled BSDF')
    if not p:continue
    socket=p.inputs['Base Color']
    shade=node('MixRGB','Spring light opens on the bank',-300,620);shade.blend_type='MULTIPLY'
    if socket.is_linked:link(socket.links[0].from_socket,shade.inputs[1])
    else:shade.inputs[1].default_value=socket.default_value
    shade.inputs[2].default_value=(.165,.245,.29,1)
    for t,v in [(1,.823),(560,.958),(1170,.957),(1580,.64),(1930,0.)]:
        shade.inputs[0].default_value=v;shade.inputs[0].keyframe_insert('default_value',frame=t)
    link(shade.outputs[0],socket)
# For the macro view fill the inter-blade gaps with a small fringe of
# narrow folded leaves close to the existing tussocks, registered to the
# garden collection rather than the separately composited phone foreground.
def fringe():
    rng=random.Random(329741);uniform=rng.uniform
    A=[];F=[];colors=[]
    for j in range(3148):
        theta=uniform(-pi,pi)
        dist=.032+.98*rng.random()**.71
        x=cos(theta)*dist;y=sin(theta)*dist*.9
        patch=.5+.23*sin(17*x+11*y)+.22*cos(8*x-15*y+.37)
        h0=uniform(.027,.051)*(.68+.44*patch)*(1.-.46*smooth((dist-.6)/.4))
        for n in range(rng.randrange(3,7)):
            v=theta+2.39996*n+uniform(-.28,.28)
            D1=V((cos(v),sin(v),0));D2=V((-sin(v),cos(v),0))
            p=V((x,y,-.006))+D1*uniform(.001,.015)
            height=h0*uniform(.61,1.27);width=uniform(.0006,.00183)
            tilt=uniform(.16,.84);wring=uniform(-.66,.66)
            a=len(A)
            for t,w in [(0.,.62),(.42,1.),(.77,.52)]:
                center=p+height*(Z*(t-.21*t**3*tilt)+D1*(t*t*tilt*.83)+X*(.16*t*t))
                side=Q(Z,wring*t)@D2*w*width
                A.extend([center-side,center+D1*width*.27*w,center+side])
            A.append(p+height*(Z*(1.-.21*tilt)+D1*tilt*.93+X*.18))
            for d in (a,a+3):
                F.extend([(d,d+1,d+4,d+3),(d+1,d+2,d+5,d+4)])
            F.extend([(a+6,a+7,a+9),(a+7,a+8,a+9)])
            colors.extend([rng.choice((0,1,1,2,3,3,4,4,5,6))]*6)
    m=D.meshes.new('Acer | blades in the low light');m.from_pydata(A,[],F)
    for j,col in enumerate([(.036,.067,.014),(.075,.118,.019),(.098,.123,.033),(.103,.162,.021),(.114,.193,.031),(.125,.148,.044),(.192,.149,.054)]):
        mat=D.materials.new('Acer | grass beneath the early stem %02d'%j);mat.use_nodes=True
        b=mat.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1)
        b.inputs['Roughness'].default_value=.72;b.inputs['IOR'].default_value=1.28
        m.materials.append(mat)
    m.polygons.foreach_set('material_index',np.array(colors,dtype='i'))
    m.polygons.foreach_set('use_smooth',np.ones(len(colors),dtype=bool))
    obj=D.objects.new(m.name,m);find(C,'12 |').objects.link(obj)
    for t,z in [(1,0.),(860,0.),(1695,-.084)]:
        obj.location.z=z;obj.keyframe_insert('location',index=2,frame=t)
    for path in ('hide_render','hide_viewport'):
        add_curve(obj.animation_data.action,path,[(1694,0),(1695,1)],kind='CONSTANT')
    say('fine grass',len(A)//10)
fringe()

# Tracking lens F widens as the tree fills the garden. Cameras A through E,
# including all original phone studies, are left untouched.
garden=find(s.objects,'A ·')
cam=D.cameras.new('F · From the first fork');F=D.objects.new(cam.name,cam);active.objects.link(F)
cam.lens=86;cam.sensor_width=36.;cam.type='PERSP';cam.clip_start=.01;cam.clip_end=140
cam.dof.use_dof=True;cam.dof.aperture_blades=9;F.rotation_mode='QUATERNION'
for t,span,cx in [(1,.866,-.012),(17,1.07,.012),(57,1.12,-.006),(135,1.26,-.01),(170,1.52,.008),(282,1.57,.019),(328,1.92,.06),(512,2.28,-.034),(644,2.41,-.03),(700,2.84,.015),(719,3.016,.015),(747,3.96,.04),(815,4.15,.11),(914,4.73,.01),(1020,4.94,-.06),(1090,5.37,-.07),(1238,5.94,-.19),(1412,6.32,-.16),(1720,6.45,-.06),(1998,6.72,-.08),(2180,7.12,-.09),(2410,7.68,-.08),(2552,8.01,-.038),(2772,8.01,-.038)]:
    # A little lower and closer for the first stem; the same garden light.
    delta=smooth((span-.86)/6.95)
    q=V((-.207,.978,-.111-.088*delta)).normalized().to_track_quat('-Z','Y')
    Ux=q@X;Uy=q@V((0,1,0));Uz=q@Z
    dist=span*cam.lens/36.
    F.location=Uz*dist+Uy*((.277-.010*delta)*span)+Ux*cx;F.rotation_quaternion=q
    cam.dof.focus_distance=dist;cam.dof.aperture_fstop=3.8+delta*10.1
    for slot in ('location','rotation_quaternion'):F.keyframe_insert(slot,frame=t)
    for slot in ('focus_distance','aperture_fstop'):cam.dof.keyframe_insert(slot,frame=t)
for keyframes in [F.animation_data.action,cam.animation_data.action]:
    for f in keyframes.fcurves:
        for pt in f.keyframe_points:pt.handle_left_type='AUTO_CLAMPED';pt.handle_right_type='AUTO_CLAMPED'
        f.update()
for i,title in [(1,'A first fork'),(31,'The low arm'),(80,'First colour'),(117,'Bare shoot'),(173,'Second flush'),(365,'A higher leader'),(725,'New heights'),(1081,'Young framework'),(1441,'Sheltering arms'),(1788,'Crossing into Clearing')]:
    s.timeline_markers.new(title,frame=i)
s.camera=F;s.render.resolution_x=1344;s.render.resolution_y=1008;s.render.resolution_percentage=100
s.render.filepath='//frames/First-forks-';s.cycles.samples=18;s.cycles.use_denoising=False
s['lens']='F tracks age; A and the B profiles retain their original optics and framing.'
s['young_blades']=len(rows)
doc=D.texts.new('Open first · The first forks')
doc.from_string("""The same garden maple, earlier in life. The original woody objects now
start as slender unfolding shoots. Their birth and tip dates are editable
on their visible animation tracks. Collection 15 holds juvenile node pairs
and a new moving lens F. Wood behind the buds reinforces long whips;
Taken into the cambium backs that support off under older bark.
The young leaves, spring growth, secondary
thickness, seasonal phase, breeze and tracking camera are separate.

F12 at frame 1: the first green pairings. 31: first low branches.
80: first colour. 118: early dormancy. 173: another spring.
365 / 725 / 1081 / 1441: the leader and scaffolds develop.
1801: inherited original crown with an earlier onset of thickening.
2552 / 2596 / 2615 / 2645 / 2669: settled summer, red, release, winter,
return. For the source's late views add 1800 to each previous frame.
All earlier source and guide texts still refer to the original time base.
The unchanged phone cameras B require their respective pixel dimensions.
A is still the fixed full-growth garden camera at 1520 x 1152.
This is an art chronology, not measured growth on a real tree.
""")
D.texts.new('Source · awakening.py').from_string(Path(__file__).read_text())
s.frame_set(1);bpy.context.view_layer.update()
say('saving',len(D.objects),len(D.actions),len(D.shape_keys),s.camera.name)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
say('size',dest.stat().st_size)
