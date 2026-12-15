"""One smooth, lenticular seed mesh, instantiated as independent native objects.
A local constraint follows each actual fruit until the modelled moment of
release. At that instant the same pose is transferred to world space.
"""
import random
def seedmodel(i,materials):
    verts=[];faces=[];slots=[]
    n=24
    # Polar direction through the hilum, not through the flat sides.
    top=1.01-.006*i
    for k,a in enumerate([.068,.13,.21,.31,.463,.65,.86,1.097,1.32,1.54,1.76,1.99,2.22,2.43,2.64,2.84,3.032]):
        for v in range(n):
            q=2*pi*v/n
            h=cos(a);r=sin(a)
            y=(.943+.039*cos(q*2.))*r*cos(q)
            z=r*sin(q)
            hilum=.112*exp(-(z*z*12.+y*y*32.))*fade((h-.66)/.28)
            x=top*h*(1.-.034*sin(q*2.+i)*r)-hilum+.026*z
            y+=.069*(1.-h*h)*sin(2.44*z+.68*i)
            z=z*(1.-.055*h)+.086*(h*h-.1)
            verts.append((x,y,z))
    verts.extend([(top-.112,0,.0774),(-top,0.,.0774)])
    for k in range(16):
        for v in range(n):
            j=(v+1)%n;b=k*n
            faces.append((b+v,b+v+n,b+j+n,b+j));slots.append(int(k==0 or (k==1 and abs(cos(2*pi*(v+.5)/n))<.43)))
    for v in range(n):
        j=(v+1)%n
        faces.extend([(len(verts)-2,v,j),(len(verts)-1,16*n+j,16*n+v)])
        slots.extend([1,0])
    me=D.meshes.new('Grain · smooth seed %d'%i)
    me.from_pydata(verts,[],faces)
    for mat in materials[4:]:me.materials.append(mat)
    me.polygons.foreach_set('material_index',np.asarray(slots,dtype='i'))
    me.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    add_attribute(me,'Grain · rest',np.asarray(verts)*.0065)
    me.update();return me
def channel(action,name,points,index=0,constant=()):
    ch=action.fcurves.new(data_path=name,index=index)
    ks=ch.keyframe_points
    ks.add(len(points));ks.foreach_set('co',np.array(points,'f').reshape(-1))
    for k,p in enumerate(ks):p.interpolation='CONSTANT' if k in constant else 'LINEAR'
    ch.update();return ch
def schedules(o,harvest):
    f=o.animation_data.action
    for prop in ('hide_viewport','hide_render'):
        channel(f,prop,[(1,1),(harvest,0)],constant={0,1})
def keypose(o,stamps):
    ac=o.animation_data.action
    prev=None
    for frame,row in stamps.items():
        q=row[1]
        if prev is not None and q.dot(prev)<0:q.negate()
        prev=q
    for index,(name,dim) in enumerate([('location',3),('rotation_quaternion',4),('scale',3)]):
        for j in range(dim):
            channel(ac,name,[(frame,float(row[index][j]))for frame,row in stamps.items()],j,constant={0})
def vertex_matrix(m):
    arr=np.empty(len(m.vertices)*3,'f')
    m.vertices.foreach_get('co',arr)
    return arr.reshape((-1,3)).astype(float)
def make_flight(parent,parent_ix,index,t,C,local,seed_mesh,cloud,source,shot,seed_origin,seed_radii):
    # A separate child follows the original pedicel. The open seed has no
    # parent after cast, so drying, old stalk animation and disappearance of
    # either shell cannot deform the seed in the air or on the studio sweep.
    sequence=100*parent_ix+index
    rng=random.Random(214301+sequence)
    o=D.objects.new(f'Grain · {parent_ix:02d} / {index+1}',seed_mesh);cloud.objects.link(o)
    o.rotation_mode='QUATERNION'
    o.animation_data_create();action=D.actions.new(o.name+' · out of the pod')
    o.animation_data.action=action
    seat=V(seed_origin);basis=local.to_quaternion();radius=V(seed_radii)
    constraint=o.constraints.new('CHILD_OF')
    constraint.name='Grain · attached until cast';constraint.target=parent
    constraint.inverse_matrix=Matrix.Identity(4)
    channel(action,'constraints["Grain · attached until cast"].influence',[(1,1.),(t,0.)],0,constant={0,1})
    schedules(o,source)
    # Last attached pose sampled in world space at the exact cast date.
    now=world(parent,t)
    location,rotation,extent=(now@Matrix.LocRotScale(seat,basis,radius)).decompose()
    launch=location.copy()
    sample=vertex_matrix(seed_mesh)
    def heel(q):
        return .018-min(float(z)for z in (sample*tuple(extent))@np.asarray(q.to_matrix())[2])
    lifetime=int(round(13.+2.5*sqrt(max(.1,launch.z))+rng.uniform(-1,1)))
    z=V((0.,0.,1.));side=rotation@V((1.,0.,0.))
    # Exit along a suture before the broad face turns back into view.
    side*=1. if (index+parent_ix)%2 else -1.
    tangent=V((side.x,side.y,0.));tangent.normalize()
    def sight(v):return (C@v).x
    reach=rng.uniform(.108,.35)
    outward=(sight(launch+tangent*reach)-sight(launch))*sight(launch)>0.
    if outward and abs(sight(launch))>shot*.72:tangent.negate();side.negate()
    target=launch+tangent*reach
    tilt=rng.uniform(.008,.033);axis=V((tangent.y,-tangent.x,0.)).normalized()
    flat=Quaternion(z,rng.uniform(-pi,pi))@Quaternion(V((1.,0.,0.)),pi/2)
    rest=Quaternion(axis,tilt)@flat
    spin=V((.311+rng.random(),-.38+rng.random(),.56+rng.random())).normalized()
    angle=rng.uniform(3.66,7.45)*(-1 if index%2 else 1)
    visible={1:(seat,basis,radius),t:(launch,rotation,extent)}
    jump=.066+.054*rng.random()
    turn=Quaternion(spin,angle)@rotation
    for k in sorted(set([1,2,4,7,10,13,lifetime-2,lifetime-1])):
        if k>=lifetime:continue
        u=k/lifetime
        here=launch.lerp(target,u)
        here.z=launch.z+(heel(turn)-launch.z)*u*u+jump*4.*u*(1.-u)
        # A quick lateral kick carries the seed beyond the opening.
        here+=tangent*(.023*min(1.,k*.5)*(1.-u))
        q=Quaternion(spin,angle*u)@rotation
        visible[t+k]=(here,q,extent)
    foot=t+lifetime
    # Set the lowest actual point of the seed on the existing plane.
    def land(k,q,dist,high):
        p=target+tangent*dist;p.z=heel(q)+high;visible[foot+k]=(p,q,extent)
    land(0,turn,0.,0.)
    land(2,turn.slerp(flat,.56),.015,rng.uniform(.016,.031))
    land(4,Quaternion(axis,.34)@flat,.025,.0002)
    land(5,Quaternion(axis,-.12)@flat,.032,.0025)
    land(7,rest,.035,0.)
    keypose(o,visible)
    o['Grain · mother']=parent.name
    o['Grain · first visible']=source
    o['Grain · cast']=t;o['Grain · impact']=foot;o['Grain · rest']=foot+7
    o['Grain · centre']=list(seat);o['Grain · radii']=list(radius)
    return o
