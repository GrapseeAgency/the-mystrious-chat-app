# Hand tools attach to the live pose through their grips. The two arms and legs are baked
# analytical two-link poses, with a continuously turning elbow/knee plane and planted feet.
a=Form()
a.path([(0,0,0),(0,0,1.61)],[.015,.019],'b87a42',straw,12)
a.path([(0,0,.18),(0,0,.06)],.023,'a77235',metal,10)
for j in range(18):
    y=(j/17-.5)*.67
    a.path([(0,0,.175),(.06,y*.63,.132),(.102,y,.043),(.095,y,-.023)],[.004,.0051,.0045,.0026],'525c4c',metal,6)
a.path([(.067,-.222,.131),(.067,.222,.131)],.0083,'95582a',metal)
a.path([(0,0,1.285),(0,0,1.53)],.023,'465743',rubber)
rake=a.bake('01  /  Spring rake · ash handle',tools);hide(rake,93,142)
a=Form()
a.loft([(0,0,-.232,.105,.105),(0,0,-.195,.113,.113),(0,0,-.03,.152,.152),(0,0,0,.151,.151)],'a37c46',straw,22,capped=False)
a.rim((0,0,0),.152,.008,'cc9b54',straw)
a.path([(0,-.15,0),(0,-.14,.092),(0,-.098,.131),(0,-.044,.15),(0,.044,.15),(0,.095,.134),(0,.143,.092),(0,.151,0)],.007,'565048',metal)
a.orb((0,0,-.038),(.132,.132,.04),'603d20',ceramic)
for j in range(101):
    phi=R()*tau;d=R()**.5*.134
    a.orb((d*cos(phi),d*sin(phi),U(-.029,-.012)),U(.006,.014),pick(['65391a','69451d','9c683c','bc8645']),ceramic,6,4)
bucket=a.bake('02  /  Compost · seed pail',tools);hide(bucket,143,174)
a=Form()
a.loft([(0,0,-.354,.122,.111),(0,0,-.345,.162,.137),(0,0,-.318,.166,.143),(0,0,-.137,.15,.132),(0,0,-.123,.147,.128),(0,0,-.106,.122,.094)],'328686',paint,32,capped=False)
a.orb((0,0,-.12),(.118,.091,.005),'1a4344',paint);a.rim((0,0,-.106),.121,.006,'91afaa',metal,ry=.094)
for j in [-.339,-.194,-.134]:a.rim((0,0,j),.162 if j<-.3 else .152,.005,'397471',metal,ry=.137)
a.path([(-.142,0,-.15),(-.156,0,-.062),(-.118,0,-.015),(-.074,0,0),(.081,0,0),(.133,0,-.022),(.152,0,-.061),(.132,0,-.165)],.012,'256969',paint,11)
a.path([(-.073,0,0),(.087,0,0)],.016,'905d34',straw)
a.path([(-.146,0,-.129),(-.252,0,-.111),(-.266,0,-.156),(-.248,0,-.243),(-.161,0,-.266)],.014,'266564',paint,12)
a.path([(.126,0,-.299),(.236,0,-.264),(.439,0,-.102),(.47,0,-.081)],[.056,.035,.017,.019],'438d87',paint,16)
a.path([(.449,0,-.105),(.493,0,-.074),(.512,0,-.07)],[.021,.047,.054],'af8b47',metal,18)
a.path([(.507,0,-.073),(.519,0,-.066)],.053,'d4b471',metal,21)
can=a.bake('03  /  Watering can · green enamel and brass',tools);hide(can,175,226)
# Deck, basket and turning wheels are separate, position-keyed components.
a=Form();bodypaint='ba4822'
a.box((-.027,0,.14),(.645,.525,.135),bodypaint,paint,.056)
a.box((-.031,0,.118),(.681,.537,.062),'323632',rubber,.026)
a.box((-.043,0,.24),(.372,.349,.131),'303532',rubber,.054)
a.box((-.048,0,.319),(.334,.318,.061),bodypaint,paint,.024)
a.box((-.439,0,.203),(.345,.431,.226),'263a37',fabric,.054)
a.box((-.421,0,.316),(.366,.457,.063),'333d37',rubber,.026)
a.orb((.048,-.067,.355),(.052,.052,.017),'54504a',metal)
for j in range(8):a.box((-.17+.026*j,-.177,.251),(.015,.012,.062),'a2aaa1',metal,.005)
for j in (-1,1):
    a.path([(-.245,j*.204,.138),(-.313,j*.221,.367),(-.745,j*.235,.951),(-.829,j*.231,1.015)],.017,'999b91',metal,10)
    a.path([(-.157,j*.199,.134),(-.316,j*.221,.369)],.012,'404e45',metal)
a.path([(-.828,-.253,1.015),(-.828,.254,1.015)],.023,'1e2424',rubber,12)
a.path([(-.822,-.211,1.015),(-.771,-.2,1.036),(-.771,.2,1.036),(-.822,.211,1.015)],.008,'c63d15',paint)
machine=a.bake('04  /  Push mower · walking deck',tools);hide(machine,308,398)
wheels=[]
for x in [-.238,.208]:
    for side in [-1,1]:
        a=Form();r=.127 if x<0 else .112
        a.path([(0,-.04,0),(0,-.029,0),(0,.029,0),(0,.04,0)],[r*.916,r,r,r*.916],'252522',rubber,24)
        a.path([(0,-.043,0),(0,.043,0)],r*.683,'aeb6a8',metal,22)
        for j in range(8):
            phi=tau*j/8
            a.path([(0,.045*side,0),(.073*cos(phi),.045*side,.073*sin(phi))],.01,'485247',metal,6)
        for j in range(20):
            phi=tau*j/20
            a.path([(cos(phi)*r,-.031,sin(phi)*r),(cos(phi+.076)*r,.031,sin(phi+.076)*r)],.006,'2f322e',rubber,6)
        a.path([(0,-.058,0),(0,.058,0)],.029,'d45525',paint,14)
        ob=a.bake('Mower  /  wheel',tools,machine);ob.location=(x,side*.277,r+.003);hide(ob,308,398);wheels.append((ob,r))
rotY=lambda a:Q((0,1,0),a);rotZ=lambda a:Q((0,0,1),a)
def orient(a):return V((0,0,1)).rotation_difference(V(a).normalized())
def joints(base,target,pole,l1,l2):
    d=target-base;r=d.length;d.normalize()
    p=pole-d*e if (e:=pole.dot(d)) else pole
    p.normalize();a=min(l1,max(.005,(r*r+l1*l1-l2*l2)/(2*r)))
    if r>=l1+l2:a=(l1/(l1+l2))*r
    return base+d*a+p*sqrt(max(.00026,l1*l1-a*a))
def seg(ob,f,p,q,length):
    pose(ob,f,p,orient(q-p),(1,1,(q-p).length/length))
def shoe(x,y,z,side,f):
    if 308<=f<=398 or 175<=f<=226:
        pace=1.285 if f>=308 else 1.145
        phase=((x+5.66)/pace+(.50 if side>0 else 0))%1
        stride=phase*2
        if stride<1:
            dx=.25*pace-.5*stride*pace;b=0
        else:
            q=stride-1;dx=-pace*.25+pace*.50*ease(q);b=sin(q*pi)
        a=y+.117*side;h=land(x+dx,a)
        if h<-.7:h=z
        return V((dx,.117*side,h-z+.096+.101*b)),rotY(.24*b)
    dx=(-.144 if side<0 else .176);yy=.14*side
    return V((dx,yy,land(x+dx,y+yy)-z+.097)),rotZ(.12*side)
def stance(f):
    if f<=142:
        sweep=cl((f-96)/22) if f<119 else cl((f-118)/22)
        pull=ramp(sweep,.23,.79)
        h=.05+.193*(1-ramp(sweep,0,.21))+.146*ramp(sweep,.76,1.)
        x=-3.785;y=-.814
        return x,y,.866+.024*pull,.42-.168*pull,.11+.11*pull
    if f<=174:
        t=(f-143)/32
        return -3.285,-.727,.902,.224+.121*sin(t*tau)**2,.24
    if f<=226:
        p=ramp(f,175,188)*(1-ramp(f,215,226))
        walk=ramp(f,176,207)
        return -3.334+2.189*walk,-.736+.169*walk,.891+.016*cos(4*pi*2*walk),.177+.183*p,.11+.17*p
    if 308<=f<=398:
        x=interp(lanes['Mower X'],f)-1.217
        return x,-1.017,.907+.018*cos(x*9.779),.231+.026*sin(x*4.891),.125
    raise ValueError(f)
def shower(f):
    x,y,hip,lean,look=stance(f);z=land(x,y);p=ramp(f,175,188)*(1-ramp(f,215,226))
    # Rotate the can around the carrying hand; the spout, rose and emission origin move together.
    q=rotZ(.076+.49*ramp(f,190,208))@rotY(.031+.782*p+.043*sin(f*.36))
    grip=V((x+.516+.048*p,y-.112+.143*ramp(f,190,208),z+1.017+.093*p))
    head=grip+q@V((.519,0,-.066));back=grip+q@V((-.263,.01,-.151))
    return grip,q,head,back
def feedpose(f):
    t=((f-143)/16)%1;p=ramp(t,.07,.56)*(1-ramp(t,.56,.996))
    return V((.244+.451*p,-.132+.083*p,.932+.258*p+.094*sin(t*pi)))
def acting(f):
    x,y,hip,lean,look=stance(f);z=land(x,y)
    if z<-.72:z=-.135
    origin=V((x,y,z));spine=rotY(lean);center=V((0,0,hip))
    pose(walker,f,origin);pose(torso,f,center,spine);pose(facePivot,f,None,rotY(look-lean*.41))
    if f<=142:
        sweep=cl((f-96)/22) if f<119 else cl((f-118)/22)
        pull=ramp(sweep,.23,.79);height=.043+.193*(1-ramp(sweep,0,.21))+.15*ramp(sweep,.758,1.)
        tip=V((mix(1.53,.762,pull),.057 if f<119 else -.129,0.))
        tip.z=land(x+tip.x,y+tip.y)-z+height
        axis=(V((.308,-.038,1.223))-tip).normalized()
        q=orient(axis);pose(rake,f,origin+tip,q)
        hands={-1:tip+axis*1.408,1:tip+axis*1.032}
    elif f<=174:
        loc=V((.229,.087,.808));pose(bucket,f,origin+loc)
        hands={-1:feedpose(f),1:loc+V((0,0,.151))}
    elif f<=226:
        grip,q,tip,back=shower(f);pose(can,f,grip,q)
        hands={-1:back-origin,1:grip-origin}
    else:
        px=interp(lanes['Mower X'],f);qz=land(px,y)
        if qz<-.65:qz=-.137
        pose(machine,f,(px,y,qz+.01))
        hands={j:V((.389,.168*j,qz+.01-z+1.017)) for j in (-1,1)}
        for w,r in wheels:pose(w,f,None,(0,px/r,0))
    for sy in (-1,1):
        obs=limbs[sy];footpos,turn=shoe(x,y,z,sy,f)
        thigh=center+V((.003,.092*sy,-.016));knee=joints(thigh,footpos,V((1,sy*.092,-.16)),.413,.414)
        seg(obs['thigh'],f,thigh,knee,.414);seg(obs['shin'],f,knee,footpos,.424)
        pose(obs['boot'],f,footpos,turn)
        shoulder=center+spine@V((.007,sy*.178,.464));hand=hands[sy]
        elbow=joints(shoulder,hand,V((-.81,sy*.52,-1)),.326,.293)
        seg(obs['upper arm'],f,shoulder,elbow,.325);seg(obs['forearm'],f,elbow,hand,.281)
        pose(obs['glove'],f,hand,rotY(lean))
for f in list(range(93,227))+list(range(308,399)):acting(f)
for o in list(work.objects):
    for frame,value in [(1,True),(92,True),(93,False),(226,False),(227,True),(307,True),(308,False),(398,False),(399,True)]:
        for prop in ('hide_render','hide_viewport'):key(o,prop,frame,value)
    linear(o)
for o in tools.objects:linear(o)
note('Baked articulated posture and contacts')
# Particles are mesh groups with explicit ballistic trajectories, not a transparent texture.
def shower_drops():
    a=Form();particles=[]
    for i in range(82):
        j=len(a.verts);a.orb((0,0,0),(U(.0033,.0056),U(.0033,.0056),U(.008,.020)),pick(['c4f3ff','87d9ed','76bdd8','dbfbff']),aqueous,6,4)
        particles.append((j,len(a.verts),R(),U(-.26,.256),U(-.29,.305),U(.024,.129)))
    drops=a.bake('Water  /  Falling spray · ballistic arcs',effects);hide(drops,182,224)
    def trajectory(f,d):
        j,k,phase,u,v,dx=d
        t=((f-182)/8.07+phase)%1.
        birth=f-8.07*t
        grip,q,rose,_=shower(max(175,birth));width=.079+t*.51
        pos=rose+V((dx*t+u*width,.15*t+v*width,-.064*t-.901*t*t))
        ok=182.<=birth<=215.75 and pos.z>=land(pos.x,pos.y)+.016
        return pos,(1. if ok else .0001)
    animate_particles(drops,particles,trajectory,182,224)
def animate_particles(o,particles,fn,start,end):
    p=read(o.data);o.shape_key_add(name='Origin');t=o.data.shape_keys;t.use_relative=False
    for f in range(start,end+1):
        buf=p.copy()
        for d in particles:
            j,k=d[:2];offset,scale=fn(f,d);buf[j:k]=p[j:k]*scale+np.array(offset)
        b=o.shape_key_add(name='Frame %03d'%f);b.data.foreach_set('co',buf.astype('f').ravel());b.interpolation='KEY_LINEAR'
        key(t,'eval_time',f,b.frame)
    linear(t)
def feed_dust():
    a=Form();particles=[]
    for i in range(55):
        j=len(a.verts);a.orb((0,0,0),U(.004,.012),pick(['664228','9b683c','ba8e51']),ceramic,6,4)
        particles.append((j,len(a.verts),U(0.,4.),U(.31,1.234),U(-.39,.38)))
    dust=a.bake('Compost  /  Two broadcast arcs',effects);hide(dust,149,178)
    def trajectory(f,d):
        j,k,phase,u,v=d
        birth=(149 if f<165 else 165)+phase;age=cl((f-birth)/11)
        pos=feedpose(birth)+V((-3.285,-.727,land(-3.285,-.727)))+V((age*u,age*v,.364*age-1.695*age**2))
        return pos,(.0001 if not 0<age<1 or pos.z<land(pos.x,pos.y) else 1.)
    animate_particles(dust,particles,trajectory,149,178)
shower_drops();feed_dust()
note('Water, compost, sweep and cut')
