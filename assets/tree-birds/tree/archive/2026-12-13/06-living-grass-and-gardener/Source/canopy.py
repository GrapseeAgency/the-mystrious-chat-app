# Optional static dressing. Evaluate the original Magnolia collar in its own scene; take only
# the lower part at summer pose 596. No animated tree is hidden inside or required by this file.
treefile=Path(args[1]).resolve();treehash=sha(treefile)
assert treehash=='a87d4b40029e16cf8758a074eaefb24462b07e7f14953a714757f190fd15cdb5'
S['Study collar source SHA256']=treehash
oldscenes=list(D.scenes)
old_objects=set(D.objects);old_collections=set(D.collections)
with D.libraries.load(str(treefile),link=False) as (origin,copy):
    copy.scenes=[n for n in origin.scenes if n.startswith('01 ')]
study=copy.scenes[0];bpy.context.window.scene=study;study.frame_set(596)
dg=bpy.context.evaluated_depsgraph_get();bark=mat('Magnolia · lower bole',.91,grain=36)
parts=Form();parts.mat(bark)
for o in list(study.objects):
    if not(o.name.startswith('Root flare ') or o.get('branch order') in (0,1,2)):continue
    m=o.evaluated_get(dg);mesh=m.data
    if min((m.matrix_world@V(q)).z for q in m.bound_box)>4.5:continue
    data=[m.matrix_world@v.co for v in mesh.vertices];mapping={}
    for f in mesh.polygons:
        if all(data[j].z>4.5 for j in f.vertices):continue
        for j in f.vertices:
            if j in mapping:continue
            x,y,z=data[j];t=.83+.11*cos(127*x+73*y+z*1.97)+.1*cos(63*y+51*x+z*4.73)+U(-.091,.091)
            mapping[j]=parts.v((x*1.14,y*1.14,z*1.14-.044),lin('80634a')*t)
        parts.face(*(mapping[j] for j in f.vertices))
bpy.context.window.scene=S
for q in list(D.scenes):
    if q not in oldscenes:D.scenes.remove(q)
# Explicitly strip imported objects from the live file after copying just the lower trunk vertices.
D.batch_remove(ids=list(set(D.objects)-old_objects)+list(set(D.collections)-old_collections))
foot=parts.bake('Magnolia  /  596 · lower bole and flares only',tree)
foot['Removable']='This static contact proxy is separate from VERGE. Hide it when using a full tree.'
assert sha(treefile)==treehash
note('Collar vertices',len(parts.verts))
# Wet mulch: an independent ring that darkens while droplets land.
rain=Form()
for i in range(160):
    a=R()*tau;rad=U(.24,.483);x=rad*cos(a);y=rad*sin(a)*.89
    rain.orb((x,y,land(x,y)+.0005),(U(.017,.048),U(.014,.037),.0023),'432a16',ceramic,7,3)
mulch=rain.bake('Water  /  Wet speckles at the collar',effects)
for f,dz in [(1,-.029),(193,-.029),(215,0.),(240,-.002),(288,-.029)]:pose(mulch,f,(0,0,dz))
# A windblown mat of maple-like leaves. Individual blades curl, land and gather under two rake pulls.
leaff=Form();leaff.mat(leafmat);sketches=[]
for i in range(224):
    if i<176:
        x=-2.58+U(-.62,.57);y=-.79+U(-.604,.58)
    else:
        x=-1.91+U(-.53,.41);y=-.54+U(-.61,.44)
    r=U(.057,.115);z=land(x,y)+U(.037,.09)
    start=len(leaff.verts);tintcolor=lin(pick(['cc8329','c09633','86511f','b5521a','b67731','b74413','9d6424','a9672c']))*U(.69,1.24)
    a=U(-pi,pi);b=U(-.29,.33);c=U(-.21,.15)
    turn=Q((0,0,1),a)@Q((0,1,0),b)@Q((1,0,0),c)
    zero=V((x,y,z));core=leaff.v(zero,tintcolor)
    old=None
    for j in range(23):
        phi=(j%22)*tau/22;rad=r*(1 if j%2 else .607)*(.81+.19*cos(phi))
        pos=V((rad*cos(phi),rad*.895*sin(phi),.12*r*cos(4*phi)+.14*rad*sin(2*phi)))
        k=leaff.v(zero+turn@pos,tintcolor*U(.77,1.22))
        if old is not None:leaff.face(core,old,k)
        old=k
    leaff.path([zero+turn@V((r*t,0,.002)) for t in [-1.23,0,.83]],[.0018,.0013,.0007],tintcolor*.66,leafmat,4)
    sketches.append((start,len(leaff.verts),zero,U(1.6,3.92),R(),U(-.8,.8)))
litter=leaff.bake('Autumn  /  Fallen cover · rake gather',effects)
xyz=read(litter.data);rngleaves=np.random.default_rng(427)
# Original colour and vertex topology survive: absolute key poses keep every vein with its leaf.
litter.shape_key_add(name='Rest')
T=litter.data.shape_keys;T.use_relative=False
for k,f in enumerate([1,16,21,25,29,33,37,41,45,49,53,57,61,65,71,84,93,101,105,110,115,119,124,128,133,137,141,144,148,428]):
    buf=xyz.copy()
    for i,(a,b,p,z0,phase,d) in enumerate(sketches):
        t=cl((f-17-21*phase)/23);start=1-t;off=V((0,0,0));sc=1.
        off.z=z0*start**1.56-.012*ramp(f,64,85)
        off.x=-1.06*start+.27*sin(8*phase+start*tau*1.6)*start
        off.y=.36*sin(5*phase+start*tau)*start
        turn=Q((0,1,0),start*(6.7+phase*12))@Q((1,0,0),start*9*d)
        pull=ramp(f,101+phase*3,115+phase*3)if i%2 else ramp(f,123+phase*3,137+phase*3)
        if pull:
            dst=V((-3.097+phase*.168,-.92+.144*d,land(-3.06,-.93)+.065+.121*phase))
            off=(dst-p)*pull;off.z+=.065*sin(pi*pull)
            turn=Q((0,1,0),pull*d)
        vanish=ramp(f,136+phase*3,144+phase*3)
        sc=1-vanish
        off.z-=.26*vanish
        buf[a:b]=(xyz[a:b]-np.array(p))@np.array(turn.to_matrix()).T*sc+np.array(p+off)
    keyblock=litter.shape_key_add(name='Cover %03d'%f);keyblock.data.foreach_set('co',buf.astype('f').ravel());keyblock.interpolation='KEY_LINEAR'
    key(T,'eval_time',f,keyblock.frame)
linear(T);hide(litter,16,147)
