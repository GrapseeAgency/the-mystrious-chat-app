"""Magnolia / continuation of the recovered editable spring checkpoint and V67.
Run from the folder containing input/, scratch/ and out/, using the command in READ ME.
Only local, in-file Blender geometry, materials and keys are used for animation.
"""
import bpy, numpy as np, json, random, hashlib, sys, math, time, os
from pathlib import Path
from math import sin,cos,pi,tau,atan2,sqrt
from mathutils import Vector as V, Quaternion, Euler
from collections import defaultdict
root=Path(__file__).resolve().parent
def load(name):return json.loads((root/'scratch'/(name+'.json')).read_text())
def rng(tag):return random.Random(int(hashlib.sha256(str(tag).encode()).hexdigest()[:16],16))
def mix(a,b,k):return a+(b-a)*k
def at(arr,t):
    s=min(len(arr)-1,max(0,t*(len(arr)-1)));i=min(len(arr)-2,int(s));return mix(arr[i],arr[i+1],s-i)
def avg(a):return sum(a,V())/len(a)
def rgb(c):return tuple(c)+(1.,) if len(c)==3 else tuple(c)
def linear(ad):
    if ad and ad.action:
        for f in ad.action.fcurves:
            for k in f.keyframe_points:k.interpolation='LINEAR'
def keyed(obj,key,frames):
    for t,v in frames:
        setattr(obj,key,v);obj.keyframe_insert(data_path=key,frame=t)
def msg(*a):print('MAGNOLIA  ',*a,flush=True)
def coll(name,parent=None):
    c=bpy.data.collections.new(name)
    if parent:parent.children.link(c)
    return c
def geom(name,points,faces,mats,ids=None,uv=None):
    m=bpy.data.meshes.new(name);m.from_pydata(points,[],faces);m.update()
    for mat in mats:m.materials.append(mat)
    if faces:
        m.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype='bool'))
        if ids is not None:m.polygons.foreach_set('material_index',np.array(ids,dtype='i'))
    if uv is not None:
        chart=m.uv_layers.new(name='Surface');li=np.empty(len(m.loops),dtype='i');m.loops.foreach_get('vertex_index',li);chart.data.foreach_set('uv',np.asarray(uv,dtype='f')[li].ravel())
    return m
def new(name,m,c):
    o=bpy.data.objects.new(name,m);c.objects.link(o);return o
def knots(o,states):
    # Absolute keys interpolate complete yearly poses. Constant extrapolation is deliberate.
    keys=None;keysched=[]
    for i,(y,pos) in enumerate(states.items()):
        k=o.shape_key_add(name=f'Year {y:02}',from_mix=False)
        if i==0:keys=o.data.shape_keys;keys.use_relative=False
        k.interpolation='KEY_LINEAR';k.data.foreach_set('co',np.asarray(pos,dtype='f').ravel())
        keysched.append((1+10*(y-2),k.frame))
    keyed(keys,'eval_time',keysched);linear(keys.animation_data)
def connect(nt,a,b):
    if isinstance(a,bpy.types.NodeSocket):nt.links.new(a,b)
    else:b.default_value=a
def create(nt,typ,loc,label='',pairs=()):
    n=nt.nodes.new(typ);n.location=loc
    if label:n.label=label;n.name=label
    for k,v in pairs:connect(nt,v,n.inputs[k])
    return n
def mkmat(name,col,rough=.55,trans=0):
    mat=bpy.data.materials.new(name);mat.diffuse_color=rgb(col);mat.use_nodes=True
    t=mat.node_tree;bs=t.nodes.get('Principled BSDF');bs.location=(230,130);bs.inputs['Base Color'].default_value=rgb(col)
    bs.inputs['Roughness'].default_value=rough;bs.inputs['Specular IOR Level'].default_value=.25
    out=t.nodes.get('Material Output');out.location=(850,100)
    if trans:
        tr=create(t,'ShaderNodeBsdfTranslucent',(225,-400),'Diffuse through thin tissue');tr.inputs[0].default_value=rgb(col)
        create_mix=create(t,'ShaderNodeMixShader',(540,110),'Backlit tissue',[(0,trans),(1,bs.outputs[0]),(2,tr.outputs[0])]);connect(t,create_mix.outputs[0],out.inputs[0])
    return mat
def pig(mat,v):
    t=mat.node_tree
    for n in t.nodes:
        if n.type in ['BSDF_PRINCIPLED','BSDF_TRANSLUCENT']:connect(t,v,n.inputs[0])
def ramp(t,loc,x,stops,name=''):
    n=create(t,'ShaderNodeValToRGB',loc,name,[(0,x)]);n.color_ramp.interpolation='EASE'
    for j,(pos,c) in enumerate(stops):
        e=n.color_ramp.elements[j] if j<2 else n.color_ramp.elements.new(pos);e.position=pos;e.color=rgb(c)
    return n
def noise(t,p,scale,d,loc):
    return create(t,'ShaderNodeTexNoise',loc,'',[(0,p),('Scale',scale),('Detail',d)]).outputs['Fac']
def bump(t,f,strength,dist,loc=(0,-260)):
    b=create(t,'ShaderNodeBump',loc,'Fine relief',[('Strength',strength),('Distance',dist),('Height',f)])
    connect(t,b.outputs[0],t.nodes.get('Principled BSDF').inputs['Normal'])
def color_mix(t,mode,fac,a,b,loc):
    n=create(t,'ShaderNodeMixRGB',loc,'',[(0,fac),(1,a),(2,b)]);n.blend_type=mode;return n.outputs[0]
def mkbark(old):
    col=(.14,.105,.075) if old else (.18,.12,.063)
    mat=mkmat('Bark • '+('silver umber' if old else 'cinnamon shoot'),col,.78)
    t=mat.node_tree;geo=create(t,'ShaderNodeTexCoord',(-1280,0))
    n=create(t,'ShaderNodeVectorMath',(-1050,40));n.operation='MULTIPLY';connect(t,geo.outputs['Object'],n.inputs[0]);n.inputs[1].default_value=(1.2,1.2,.44)
    medium=noise(t,n.outputs[0],19,5,(-840,240));fine=noise(t,n.outputs[0],215,3,(-820,-140))
    tones=[(.18,(.038,.028,.023)),(.67,(.218,.161,.115)),(.79,(.265,.235,.177)),(.52,(.105,.084,.066))] if old else [(.20,(.055,.033,.018)),(.76,(.235,.16,.085)),(.61,(.13,.072,.044))]
    pigment=ramp(t,(-520,275),medium,tones,'Mottled bark • sun and shade')
    value=ramp(t,(-515,-100),fine,[(.30,(.30,.24,.17)),(.76,(1.,.975,.91))],'Fine grain')
    pig(mat,color_mix(t,'MULTIPLY',.48,pigment.outputs[0],value.outputs[0],(-120,180)))
    bump(t,fine,.4,.0018)
    return mat
# Work directly in the original scene: retain original camera, lights, floor, all matching
# branch objects and names. A linked hierarchy copy keeps the unmodified source for comparison.
bpy.ops.wm.open_mainfile(filepath=str(root/'input/Spring.blend'),load_ui=False)
bpy.context.preferences.edit.use_global_undo=False;bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene;s.name='01 • Magnolia | Living study'
arc=bpy.data.scenes.new('02 • Earlier spring | Original');arc.world=s.world.copy();arc.render.engine='CYCLES';arc.cycles.use_denoising=False
old={}
for o in list(s.objects):
    orig=o.name
    if orig.startswith('trunk') and ':' in orig:
        arc.collection.objects.link(o);s.collection.objects.unlink(o);continue
    copy=o.copy();copy.name='Archive • '+orig;arc.collection.objects.link(copy)
    if o.type in {'CAMERA','LIGHT'} or orig=='Neutral review ground':o.data=o.data.copy()
    if o.type=='CAMERA':arc.camera=copy
    if orig.startswith('trunk'):old[orig]=o
msg('Opened native spring',len(arc.objects),'objects • reusing',len(old),'wood objects')
years=range(2,26);D={y:load('year'+str(y)) for y in years};F=load('flower')
parent=s.collection;forest=coll('01   /   Persistent woody framework',parent)
orders=[coll(f'{i}    {name}',forest) for i,name in enumerate(['Leader & roots','Low scaffolds','Upper arms','Lateral shoots','Terminal twigs'])]
canopy=coll('02   /   Seasonal organs • edit points',parent)
studio=coll('03   /   Light & cameras',parent)
bank=bpy.data.scenes.new('03 • Editable organ library')
leaves=coll('Blade variants • V67',bank.collection);cups=coll('Tepal variants • V67',bank.collection);buds=coll('Bud casings • V67',bank.collection)
bark,twig=mkbark(True),mkbark(False)
def tube(pts,r,seg,phase=0,weather=0):
    verts=[];faces=[];u=None
    for j,(p,rad) in enumerate(zip(pts,r)):
        d=(pts[min(j+1,len(pts)-1)]-pts[max(0,j-1)]).normalized()
        if u is None:u=d.cross(V((1,0,0)) if abs(d.x)<.93 else V((0,1,0))).normalized()
        else:u=(u-d*u.dot(d)).normalized()
        v=d.cross(u)
        for k in range(seg):
            a=tau*k/seg;rf=rad*(1+weather*(.075*sin(3*a+.2*j+phase)+.05*sin(7*a-.34*j+2*phase)+.035*sin(2*a-.14*j)))
            verts.append(p+rf*(cos(a)*u+sin(a)*v))
            if j:
                p0=(j-1)*seg+k;p1=(j-1)*seg+(k+1)%seg;faces.append((p0,p1,p1+seg,p0+seg))
    faces.extend((tuple(reversed(range(seg))),tuple(range(len(verts)-seg,len(verts)))))
    return verts,faces
def locate(points,v):
    # Locate the original vascular station on its supporting bent axis, not on its bounding box.
    winner=1e6;v=V(v);best=(0,0)
    for i in range(len(points)-1):
        a=points[i];d=points[i+1]-a;r=max(0,min(1,(v-a).dot(d)/max(d.length_squared,1e-14)));dist=(a+r*d-v).length_squared
        if dist<winner:winner=dist;best=(i,r)
    return best
def anchor(row,p):
    i,t=locate(row['orig'],p);return row['c'][i].lerp(row['c'][i+1],t)
def jitter(p):
    x,y,z=p
    return V((.045*sin(z*4.33+x*1.83+y)+.016*sin(x*5.3+z*10+y*2.7),.044*sin(y*3.6-z*4.6+x*4.1)+.024*sin(x*7.3+z*8.5),.036*sin(x*4.57+y*3.84+z*2.13)+.028*sin(y*9+z*5.3)))*min(1,max(0,z*.84))
for age in years:
    rows=D[age]['wood']
    for name,w in rows.items():
        pts=list(map(V,w['c']));r=w['r'];order=w['order']
        if name=='trunk' and len(pts)==7:
            t=[0,.035,.075,.15,.27,.49,1.]
            pts=[pts[0].lerp(pts[1],k) for k in t]+pts[2:];r=[mix(r[0],r[1],k) for k in t]+r[2:]
        w['orig']=pts;w['r']=r
        c=[v+jitter(v)*min(1,(age-2)/6) for v in pts]
        if w['parent']:
            par=rows[w['parent']];shift=anchor(par,pts[0])-c[0];c=[p+shift*(1-j/6) for j,p in enumerate(c)]
        w['c']=c
W=D[25]['wood'];bones={};stats={'originalObjects':len(arc.objects),'reusedWood':len(old),'woodByYear':{y:len(D[y]['wood']) for y in years}}
def weathered(w,seed):
    n=w['order'];pts=w['c'];rs=w['r'];across=(28,16,11,8,6)[n];base=(1.18,1.38,1.39,1.66,1.79)[n]
    rr=[r*base*(1+.27*math.exp(-i*.92) if n else 1+.05*math.exp(-i*.98)) for i,r in enumerate(rs)]
    for j in range(len(rr)):
        rr[j]=max(rr[j],min((.00345 if n<4 else .00265),rr[0]*.66))
    if n>0:
        # Separate short collar extending along, not out from, the woody axis.
        pts=[pts[0],pts[0].lerp(pts[1],.22),pts[0].lerp(pts[1],.48)]+pts[1:]
        rr=[rr[0]*1.12,rr[0]*.93,rr[0]*.83]+rr[1:]
    return tube(pts,rr,across,seed,1 if n<2 else .65)
for name,last in W.items():
    n=last['order'];a=next(y for y in years if name in D[y]['wood']);poses={};phase=rng(name).random()*tau
    for y in range(a,26):
        w=D[y]['wood'][name];v,f=weathered(w,phase)
        if y==a and y>2:
            par=D[a-1]['wood'].get(w['parent'])
            q=anchor(par,w['orig'][0]) if par else w['c'][0];poses[a-1]=[q]*len(v)
        poses[y]=v
    m=geom(name+' • cambium',v,f,[bark if n<=2 else twig])
    if name in old:
        ob=old[name];ob.data=m;s.collection.objects.unlink(ob);orders[n].objects.link(ob)
    else:ob=new(name,m,orders[n])
    # The native OBJ checkpoint carries a 180-degree Z correction per object. Apply
    # it once at the root, not once per ancestor of the new hierarchy.
    ob.rotation_euler=(0.,0.,0.)
    ob['V67 ID']=name;ob['branch order']=n;ob['first sampled age']=a;ob['support']=last['parent'] or 'soil'
    if last['parent']:ob.parent=bones[last['parent']]
    bones[name]=ob;knots(ob,poses)
    if n<=1:
        mod=ob.modifiers.new('Weathered cambium','SUBSURF');mod.levels=1;mod.render_levels=2
msg('Native growth keys',len(bones),'axes')
for k in range(9):
    g=rng(('root',k));a=k*tau/9+g.uniform(-.23,.23);length=g.uniform(.28,.56);curve=g.uniform(-.46,.46);scale=g.uniform(.69,1.22)
    poses={}
    for y in years:
        w=D[y]['wood']['trunk'];b=w['r'][0]*1.05
        pts=[V((length*u*cos(a+curve*u),length*u*sin(a+curve*u),z*scale))*b/.163 for u,z in [(0,.245),(.18,.105),(.39,.055),(.57,.011),(.78,-.025),(1.,-.053)]]
        v,f=tube(pts,[b*scale*x for x in [.65,.57,.43,.29,.18,.085]],14,a,1.5);poses[y]=v
    o=new('Root flare %02d'%k,geom('Flaring buttress',v,f,[bark]),orders[0]);o.parent=bones['trunk'];knots(o,poses)
    mod=o.modifiers.new('Root roll','SUBSURF');mod.levels=1;mod.render_levels=2
# Distinct living organs come from V67 meshes rather than library models.
def smoothcol(n,c):
    return tuple(v*(1.+n) for v in c)
def leafmat(i):
    gr=rng('leafpig'+str(i));green=gr.choice([(.028,.092,.014),(.047,.141,.022),(.059,.165,.02),(.096,.209,.033),(.049,.12,.027),(.109,.192,.035)])
    gold=gr.choice([(.65,.28,.039),(.77,.43,.055),(.65,.335,.044),(.41,.145,.022),(.76,.525,.099),(.53,.206,.021)])
    fresh=gr.choice([(.177,.31,.038),(.245,.326,.044),(.159,.301,.064)])
    mat=mkmat('Blade %02d • chlorophyll to ochre'%i,green,.47,.29)
    t=mat.node_tree
    tex=create(t,'ShaderNodeTexCoord',(-1230,-90));mottle=noise(t,tex.outputs['UV'],6,4,(-1040,-110))
    r=ramp(t,(-760,-100),mottle,[(.26,(.45,.51,.42)),(.71,(1.,1.,.87))],'Mottled wax')
    rgbn=create(t,'ShaderNodeRGB',(-750,330),'Annual pigment');c=rgbn.outputs[0]
    fall=268+i*2.25;drop=283+i*2.25
    keyed(c,'default_value',[(1,rgb(green)),(231,rgb(green))]+[(x+offset,rgb(v)) for offset in (49,414) for x,v in [(fall-14,green),(drop-5,gold),(drop+12,smoothcol(-.31,gold)),(354,smoothcol(-.4,gold))] if offset==49]+[(526,rgb(fresh)),(550,rgb(fresh)),(590,rgb(green)),(414+fall-14,rgb(green)),(414+drop-5,rgb(gold)),(414+drop+12,rgb(smoothcol(-.31,gold)))])
    mult=color_mix(t,'MULTIPLY',.68,c,r.outputs[0],(-385,265));pig(mat,mult)
    b=noise(t,tex.outputs['UV'],155,2,(-720,-440));bump(t,b,.18,.00013)
    return mat
stemmat=mkmat('Petioles • olive',(.12,.152,.031),.62)
vein=mkmat('Midrib • pale sap',(.202,.223,.054),.54,.16)
pollen=mkmat('Magnolia • pollen',(.77,.436,.081),.64)
casemat=mkmat('Bud • soft silver casing',(.254,.193,.113),.92)
t=casemat.node_tree;c=create(t,'ShaderNodeTexCoord',(-745,60))
bump(t,noise(t,c.outputs['Generated'],112,2,(-475,60)),.5,.00011)
def append_tube(v,f,idx,uv,pts,rs,seg,mat):
    base=len(v);vv,ff=tube(pts,rs,seg);v.extend(vv);f.extend([tuple(k+base for k in p) for p in ff]);idx.extend([mat]*len(ff));uv.extend([(0,0)]*len(vv))
def leaf_proto(i):
    q=D[25]['prototypes'][i];vv=[V(p) for p in q['v']];g=rng(q['id'])
    size=(vv[-2]-vv[1]).length;w=[(vv[3*j]-vv[3*j+2]).length*.5 for j in range(9)]
    l=.154;pet=.0265;tw=g.uniform(-.45,.45);bend=g.uniform(-.04,.15);curl=g.uniform(.04,.22);cap=g.uniform(-.07,.1)
    v=[];f=[];idx=[];uv=[];a=12;b=6
    def surf(t,x):
        width=at(w,t)*l/size*(.89+.17*t)
        return V((pet+t*l+abs(x)*.002*sin(pi*t),width*x+.009*sin(t*3.98+i*.55)*t,.009*t+l*(t*.155-bend*t*t-.12*t**3+cap*t*t)+width*(.143*(1-abs(x))+x*tw*t+curl*x*x*t)+.0016*sin(11*t+x*2+i*.4)*abs(x)*sin(t*pi)))
    for j in range(a+1):
        for k in range(b+1):
            t=j/a;x=k*2/b-1;v.append(surf(t,x));uv.append((t,k/b))
            if j and k:
                h=len(v)-1;f.append((h-b-2,h-1,h,h-b-1));idx.append(0)
    append_tube(v,f,idx,uv,[V(),V((pet*.56,0,.0017)),surf(0,0),surf(1/a,0)],[.00165,.00125,.001,.00092],5,1)
    append_tube(v,f,idx,uv,[surf(j/a,0) for j in range(a+1)],[.00084*(1-.91*j/a) for j in range(a+1)],4,2)
    # Fine secondaries as surface-following ribbons, rather than black lines printed on a quad.
    for j in range(1,10):
        for sign in [-1,1]:
            t0=j/a+g.uniform(-.015,.012)
            for k in range(5):
                amount=k/4;u=t0+.118*amount+.023*amount*amount
                for side in [-1,1]:
                    v.append(surf(u+side*.00145*(1-.81*amount),sign*amount*.885)+V((0,0,.00011)));uv.append((u,amount))
                if k:
                    h=len(v)-1;f.append((h-3,h-2,h,h-1));idx.append(2)
    ob=new(f'Blade {i:02} • lamina and veins',geom('Young lamina / '+q['id'],v,f,[leafmat(i),stemmat,vein],idx,uv),leaves)
    ob['V67 blade form']=q['id'];ob.location=(i%4*.24,i//4*.23,0)
def tepalmat(inside):
    mat=mkmat('Tepal • '+('porcelain lining' if inside else 'rose reverse'),(.89,.68,.72) if inside else (.73,.22,.36),.48,.21)
    t=mat.node_tree;tc=create(t,'ShaderNodeTexCoord',(-1270,230))
    sep=create(t,'ShaderNodeSeparateXYZ',(-1030,260),'Root to lip',[(0,tc.outputs['UV'])])
    stops=[(.0,(.484,.125,.19)),(.965,(.99,.93,.85)),(.37,(.984,.764,.77)),(.64,(.97,.88,.83))] if inside else [(.04,(.24,.014,.08)),(.99,(.975,.733,.706)),(.44,(.747,.187,.342)),(.74,(.96,.54,.59))]
    r=ramp(t,(-720,245),sep.outputs['X'],stops,'Tepal blush')
    scale=create(t,'ShaderNodeVectorMath',(-1030,-40));scale.operation='MULTIPLY';connect(t,tc.outputs['UV'],scale.inputs[0]);scale.inputs[1].default_value=(2,16,1)
    grain=noise(t,scale.outputs[0],3,3,(-785,-100));variation=ramp(t,(-480,-130),grain,[(.15,(.63,.475,.487)),(.74,(1.,1.,1.))],'Silken grain')
    pig(mat,color_mix(t,'MULTIPLY',.45,r.outputs[0],variation.outputs[0],(-145,230)))
    bump(t,grain,.17,.00017)
    return mat
outer=tepalmat(False);inner=tepalmat(True)
def flower_proto(i):
    q,stem,recept=list(F['full'].values())[i];g=rng(q['id']);rootp=avg([V(p) for p in stem['v'][:6]]);p=avg([V(p) for p in recept['v'][:8]])-rootp
    v=[];f=[];uv=[];idx=[];ratio=F['history'][q['id']]['w'];gain=.171/max(.11,ratio)
    for k,x in enumerate(q['v']):
        tepal=k//126;j,h=divmod(k%63,7);t=j/8.;u=(h-3)/3.
        delta=V(x)-p-rootp
        # Preserve nine living double surfaces; lift asymmetrically with a fluted rim.
        delta.x*=gain;delta.y*=gain;delta.z*=1.58
        delta.z+=.0055*t*t*sin(2.39*tepal+i*.79)+.0027*u*t*t*cos(10*t+tepal)+.0025*t**3*cos(3*u)
        v.append(p+delta);uv.append((t,h/6.))
    for row in q['f']:
        f.append(tuple(row[1:]));idx.append(0 if row[0]=='outer' else 1)
    for row,mat in [(stem,2),(recept,3)]:
        n=len(v)
        for x in row['v']:
            loc=V(x)-rootp
            if mat==3:loc=p+1.13*(loc-p)
            v.append(loc);uv.append((0,0))
        for a in row['f']:f.append(tuple(n+k for k in a[1:]));idx.append(mat)
    for j in range(37):
        ang=j*2.39996;z=.008+.00080*j;rr=.007-.000085*j;d=V((cos(ang),sin(ang),0));pt=p+V((0,0,z))
        append_tube(v,f,idx,uv,[pt+d*rr*.50,pt+d*rr*1.41+V((0,0,.002)),pt+d*rr*1.59+V((0,0,.006))],[.00090,.0012,.00044],4,3)
    ob=new(f'Cup {i:02} • nine tepals',geom('Double tepals / '+q['id'],v,f,[outer,inner,twig,pollen],idx,uv),cups)
    ob['V67 flower form']=q['id'];ob.location=(i%4*.24,-.3-i//4*.23,0)
    ob.shape_key_add(name='Open');k=ob.shape_key_add(name='Tightly furled')
    for j in range(len(q['v'])):
        d=v[j]-p;t=(j%63//7)/8;ff=1-.75*math.sin(pi*t/2)**.73
        k.data[j].co=p+V((d.x*ff,d.y*ff,d.z*(1+.33*t)+.019*t*t))
    onset=49+25*i/15
    keyed(k,'value',[(414+onset,1.),(414+onset+2,1.),(414+onset+11,0.)])
for i in range(16):leaf_proto(i);flower_proto(i)
for i,(q,b) in enumerate(F['buds']):
    p=avg([V(v) for v in b['v'][:6]]);v=[];f=[];idx=[]
    for mat,record in enumerate([q,b]):
        n=len(v);v.extend([V(x)-p for x in record['v']]);f.extend([tuple(n+k for k in r[1:]) for r in record['f']]);idx.extend([mat]*len(record['f']))
    ob=new(f'Bud {i:02} • casing and spur',geom(q['id']+' • casing',v,f,[casemat,twig],idx),buds);ob.location=(1.1,i*.12,0)
msg('Editable V67 exemplars',len(bank.objects))
# Native point rig. An editable key poses each annual station; growth, opening, drop and
# pigment are ordinary Blender channels. No frame handlers, drivers or auto-run scripts.
def animate_bank(name,kind,bank_,rows,states):
    ob=new(name,geom(name+' • anchors',states[25],[],[]),canopy);ob['organ role']=kind
    for key in rows[0]:
        vector=key in ('axis','drift','spin')
        att=ob.data.attributes.new(key,'FLOAT_VECTOR' if vector else 'FLOAT','POINT')
        att.data.foreach_set('vector' if vector else 'value',np.array([q[key]for q in rows],dtype='f').ravel())
    if len(states)>1:knots(ob,states)
    ob['sampled stations']=len(rows)
    nt=bpy.data.node_groups.new(name,'GeometryNodeTree')
    nt.interface.new_socket(name='Stations',in_out='INPUT',socket_type='NodeSocketGeometry')
    nt.interface.new_socket(name='Organs',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def nd(typ,x,y,title='',pairs=[]):return create(nt,typ,(x,y),title,pairs)
    def mathn(op,a,b,x,y,title=''):
        n=nd('ShaderNodeMath',x,y,title);n.operation=op;connect(nt,a,n.inputs[0]);connect(nt,b,n.inputs[1]);return n.outputs[0]
    def vec(op,a,b,x,y,title=''):
        n=nd('ShaderNodeVectorMath',x,y,title);n.operation=op;connect(nt,a,n.inputs[0]);connect(nt,b,n.inputs[3 if op=='SCALE' else 1]);return n.outputs[0]
    def smooth(val,lo,hi,x,y,title='',reverse=False):
        n=nd('ShaderNodeMapRange',x,y,title);n.data_type='FLOAT';n.interpolation_type='SMOOTHSTEP';n.clamp=True
        for j,v in enumerate([val,lo,hi,1. if reverse else 0.,0. if reverse else 1.]):connect(nt,v,n.inputs[j])
        return n.outputs[0]
    def attr(key,x,y):
        a=nd('GeometryNodeInputNamedAttribute',x,y,key);a.data_type='FLOAT_VECTOR' if key in ('axis','drift','spin') else 'FLOAT';a.inputs['Name'].default_value=key;return a.outputs['Attribute']
    def channel(label,keys,x,y):
        n=nd('ShaderNodeValue',x,y,label);n.use_custom_color=True;n.color=(.28,.42,.19);sock=n.outputs[0];keyed(sock,'default_value',keys);return sock
    source=nd('NodeGroupInput',-1600,1070).outputs[0]
    day=channel('Season • day of year',[(1,182.),(231,182.),(414,365.),(415,1.),(779,365.)],-1620,360)
    year=channel('Age • years',[(1,2.),(231,25.)],-1620,210)
    start=attr('start',-1600,-80);end=attr('end',-1600,-310)
    a=mathn('SUBTRACT',day,start,-1350,-80);d=mathn('SUBTRACT',day,end,-1350,-310)
    if kind=='leaf':
        b=mathn('SUBTRACT',year,attr('born',-1600,890),-1350,890)
        h=mathn('SUBTRACT',year,attr('retire',-1600,650),-1350,650)
        age1=smooth(b,0.,.62,-1120,900,'Extend');age2=smooth(h,0.,.69,-1120,620,'Shade • shed',True)
        age=mathn('MULTIPLY',age1,age2,-880,820)
        open_=smooth(a,0.,23.,-1090,160,'Unfurl');fall=smooth(d,0.,4.5,-1070,-380,'Detach')
        # A little linger on the ground, and a progressive exit rather than an opacity dissolve.
        rest=smooth(d,7.,25.,-1070,-90,'Wind clears the ground',True)
        airborne=attr('airborne',-780,-1130)
        short=smooth(d,-2.5,.02,-485,-1175,'Abscission',True)
        rest=mathn('MINIMUM',rest,mathn('MAXIMUM',short,airborne,-223,-1050),-18,-900,'Keep selected fallen blades')
        season=mathn('MULTIPLY',open_,rest,-800,110)
        growth=mathn('MULTIPLY',season,age,-535,570,'Living size')
        offset=vec('SCALE',attr('drift',-1030,-690),fall,-780,-415)
        wind=vec('SCALE',attr('spin',-1040,-920),fall,-780,-700)
        source=nd('GeometryNodeSetPosition',-500,1030,'Release & settle',[('Geometry',source),('Offset',offset)]).outputs[0]
        rotation=vec('ADD',attr('axis',-490,-410),wind,-240,-330,'Flutter')
    else:
        mature=smooth(year,24.,25.,-1010,810,'Late framework')
        if kind=='bud':
            all_=smooth(a,0.,3.,-1060,400,'Silvery envelope',True)
            next_=smooth(day,309.,341.,-1060,140,'New casings')
            span=mathn('MAXIMUM',all_,next_,-810,345)
        else:
            all_=smooth(a,-1.,7.,-1060,400,'Spring opening')
            next_=smooth(d,-5.,.75,-1060,140,'Spent',True)
            span=mathn('MULTIPLY',all_,next_,-810,345)
        growth=mathn('MULTIPLY',span,mature,-545,530)
        rotation=attr('axis',-240,-250)
    size=mathn('MULTIPLY',growth,attr('size',-525,180),-240,470)
    select=mathn('GREATER_THAN',size,.0005,25,760,'Visible organs')
    info=nd('GeometryNodeCollectionInfo',-120,110,'Original editable meshes',[('Collection',bank_),('Separate Children',True),('Reset Children',True)])
    inst=nd('GeometryNodeInstanceOnPoints',425,850,'Rooted to the branch',[('Points',source),('Selection',select),('Instance',info.outputs[0]),('Pick Instance',True),('Instance Index',attr('form',100,310)),('Rotation',rotation),('Scale',size)])
    nd('NodeGroupOutput',725,860,'',[(0,inst.outputs[0])])
    linear(nt.animation_data);ob.modifiers.new('Annual growth • native keys','NODES').node_group=nt
    return ob
# Follow every inherited V67 leaf position. The additional leaves are attached to adjacent
# points along the same living shoot, offset along its length with alternating azimuth.
all_sites=defaultdict(dict)
for age in years:
    for name,(p,a,tip,blade) in D[age]['leaf'].items():
        all_sites[name][age]=(p,V(a),V(tip),V(blade))
def site_on(w,a,shift):
    i,t=locate(w['orig'],a)
    return at(w['c'],(i+t)/(len(w['orig'])-1)+shift)
def first_station(row,name,yy,shift):
    age=min(row);p,a,_,_=row[age]
    if yy in row:p,a,_,_=row[yy]
    elif yy>age:p,a,_,_=row[max(row)]
    if p in D[yy]['wood']:
        return site_on(D[yy]['wood'][p],a,shift)
    w=D[age]['wood'][p]
    while w['parent'] and w['parent'] not in D[yy]['wood']:w=D[age]['wood'][w['parent']]
    if not w['parent']:return V()
    return anchor(D[yy]['wood'][w['parent']],w['orig'][0])
idxlog={}
rows=[];states={y:[]for y in years};idlog=[]
def leaf_site(name,youngest,last,ang,tilt,size,centers,form,g,emerge=None):
    born=1. if youngest==2 else youngest-g.uniform(.65,.97);retire=last+.02 if last<25 else 40.
    drop=283+2.25*form+g.uniform(-6.5,6.5)
    roll=g.uniform(-.525,.525);a=g.random()*tau;distance=g.uniform(.32,1.93)
    v=centers[25];drift=(distance*cos(a)+.34,distance*sin(a),-v.z+.024+g.random()*.017)
    spin=(tau*g.choice([1,-1])-roll,-tilt+g.uniform(-.23,.16),g.uniform(-4,4))
    rows.append(dict(born=born,retire=retire,airborne=1. if rng(name+'drop').random()<.125 else 0.,start=emerge or g.uniform(116.,131.),end=drop,size=size,form=form,axis=(roll,tilt,ang),drift=drift,spin=spin))
    idlog.append(name)
    for y in years:states[y].append(centers[y])
for name,row in sorted(all_sites.items()):
    g=rng(name);first,last=min(row),max(row);p,a,tip,end=row[last]
    juvenile=':juvenile' in name
    axis=(end-tip).normalized();ang=atan2(axis.y,axis.x)
    leafsize=(end-tip).length/.154;sitecount=1 if juvenile else g.choice([4,5,5,6,6,7])
    for j in range(sitecount):
        shift=0 if not j else (j//2+1)*g.uniform(.012,.034)*(-1 if j%2 else 1)
        a0=ang+j*2.39996+g.uniform(-.23,.23)
        tilt=(-axis.z*.61+g.uniform(-.3,.345)) if j==0 else g.uniform(-.71,.81)
        ss=leafsize*(1.12 if juvenile else g.uniform(.96,1.3))
        centers={}
        for y in years:
            yy=max(first-1,min(last,y))
            if yy not in centers:centers[yy]=first_station(row,name,yy,shift)
            centers[y]=centers[yy]
        leaf_site(name if j==0 else name+' • lateral '+str(j),first,last,a0,tilt,ss,centers,g.randrange(16),g)
# New sun-facing terminal shoots leaf out before long side branches emerge.
for p,w in W.items():
    if w['order']==0 or w['order']>=4:continue
    g=rng('apical'+p);first=next(y for y in years if p in D[y]['wood'])
    for j in range(14):
        phase=.51+.036*j;last=25 if w['order']==3 else min(25,first+g.randint(5,9))
        p0=D[first]['wood'][p]['c'][0]
        centers={y:at(D[y]['wood'][p]['c'],phase) if y>=first else p0 for y in years}
        if first>2 and w['parent'] in D[first-1]['wood']:
            centers[first-1]=anchor(D[first-1]['wood'][w['parent']],D[first]['wood'][p]['orig'][0])
        leaf_site(p+':extension'+str(j),first,last,j*2.39996+g.random(),g.uniform(-.64,.6),g.uniform(.71,1.06),centers,g.randrange(16),g)
# A temporary crown of young blades follows the leader while its lateral arms take over.
for j in range(14):
    g=rng('leader'+str(j));first=2 if j<2 else 3
    centers={y:at(D[y]['wood']['trunk']['c'],.987-.011*j) for y in years}
    leaf_site('trunk:leader'+str(j),first,g.uniform(9.1,12.1),j*2.39996+.67,-g.uniform(-.05,.73),g.uniform(.49,.82),centers,g.randrange(16),g)
idxlog['Leaf']=idlog
fol=animate_bank('Leaf • living calendar','leaf',leaves,rows,states)
stats['leafPoints']=len(rows);stats['persistentV67LeafSites']=len(D[25]['leaf']);stats['matureLeafCount']=sum(q['retire']>25 for q in rows)
msg('Anchored leaf stations',len(rows))
del states,rows
fb=[];bb=[];fc=[];idlog=[]
for name,q in F['history'].items():
    g=rng(name);sh=W[q['parent']]
    p=site_on(sh,q.get('springAnchor',q['anchor']),0)
    fform=round((q['onset']-49)*15/25)
    ax=(g.uniform(-.40,.42),g.uniform(-.38,.42),g.uniform(0,tau))
    sc=.89+.32*min(1,max(0,(q.get('w',.155)-.105)/.083))+g.uniform(-.04,.20)
    fc.append(p);idlog.append(name)
    fb.append(dict(start=q['onset'],end=q['end'],size=sc,form=fform,axis=ax))
    bb.append(dict(start=q['onset'],end=q['end'],size=g.uniform(.89,1.34),form=g.randrange(6),axis=ax))
stats['V67 bud sites']=len(fb)
# Small side spurs and late-open top buds bring density to the exposed upper wood.
endpoints={q['parent'] for q in F['history'].values()}
for name,w in W.items():
    if w['order']<3 or (w['c'][-1]-w['c'][0]).length < .156:continue
    g=rng('bloom'+name)
    sites=([.995] if name not in endpoints else []) + ([g.uniform(.38,.59)] if g.random()<.70 else [])
    if w['order']==3:sites.append(g.uniform(.175,.29))
    for j,where in enumerate(sites):
        p=at(w['c'],where)
        onset=g.uniform(53.,73.);end=onset+g.uniform(26.,38.)
        fform=round((onset-49)*15/25)
        a=g.uniform(0,tau);ax=(cos(a)*g.uniform(.18,.69),sin(a)*g.uniform(.18,.69),g.uniform(0,tau))
        sc=g.uniform(.71,1.08)
        fc.append(p);idlog.append(name+':spur'+str(j))
        fb.append(dict(start=onset,end=end,size=sc,form=fform,axis=ax))
        bb.append(dict(start=onset,end=end,size=g.uniform(.93,1.27),form=g.randrange(6),axis=ax))
idxlog['Flower and bud']=idlog;stats['flowerBudSites']=len(fb)
bl=animate_bank('Flower • before leaves','flower',cups,fb,{25:fc})
bu=animate_bank('Bud • winter casing','bud',buds,bb,{25:fc})
bpy.data.texts.new('Station index • JSON').write(json.dumps(idxlog,ensure_ascii=False,indent=1))
msg('Fitted spring points',len(fb))
# A camera over a seamless, matte, neutral stage so that plate edges never crop the specimen.
def look(cam,point,dirvec,scale):
    cam.data.type='ORTHO';cam.data.ortho_scale=scale;cam.location=point+dirvec*14
    cam.rotation_euler=(-dirvec).to_track_quat('-Z','Y').to_euler()
specimen=new('Magnolia • specimen origin',None,forest)
specimen.empty_display_type='CIRCLE';specimen.empty_display_size=.24;specimen.rotation_euler[2]=pi
for part in [bones['trunk'],fol,bl,bu]:part.parent=specimen
def display(p):return V((-p.x,-p.y,p.z))
def relink(o):
    s.collection.objects.unlink(o);studio.objects.link(o);return o
c=relink(s.camera);c.name='Portrait • 245°'
ground=relink(s.objects['Neutral review ground']);ground.location=(0,0,-.002);ground.scale=(3,3,1)
floor=mkmat('Limestone • matte ground',(.614,.642,.6),.96)
t=floor.node_tree;pos=create(t,'ShaderNodeNewGeometry',(-1160,320)).outputs['Position']
distance=create(t,'ShaderNodeVectorMath',(-930,360));distance.operation='LENGTH';connect(t,pos,distance.inputs[0]);across=create(t,'ShaderNodeMath',(-720,360));across.operation='MULTIPLY';connect(t,distance.outputs['Value'],across.inputs[0]);across.inputs[1].default_value=.024
base=ramp(t,(-500,380),across.outputs[0],[(0,(.35,.336,.287)),(.9,(.67,.696,.679)),(.32,(.65,.643,.577))],'Horizon')
grain=noise(t,pos,3.6,6,(-730,-75));shade=ramp(t,(-470,-60),grain,[(.22,(.47,.37,.286)),(.78,(.99,.985,.914))])
pig(floor,color_mix(t,'MULTIPLY',.24,base.outputs[0],shade.outputs[0],(-120,225)))
bump(t,grain,.21,.0017)
# A soft matte background, with real cast shadow and a subdued horizon.
bs=t.nodes.get('Principled BSDF');bs.inputs['Emission Strength'].default_value=.85
plaster=ramp(t,(-270,670),across.outputs[0],[(0,(.18,.158,.133)),(.86,(.484,.616,.686)),(.22,(.779,.759,.70)),(.055,(.45,.411,.351))],'Limestone scattering')
connect(t,plaster.outputs[0],bs.inputs['Emission Color'])
ground.data.materials.clear();ground.data.materials.append(floor)
for name,xyz,power,width,color in [('Key',(-5.5,-4.5,9.5),1350.,5.5,(1,.837,.686)),('Fill',(3.5,4.5,8.3),1490.,4.,(1,.88,.787))]:
    o=relink(s.objects[name]);o.location=xyz;o.rotation_euler=(V((0,0,2.6))-V(xyz)).to_track_quat('-Z','Y').to_euler()
    o.data.energy=power;o.data.size=width;o.data.color=color
sun=bpy.data.lights.new('Raking daylight','SUN');sun.energy=2.15;sun.angle=.115;sun.color=(1.,.928,.84)
o=new('Raking daylight',sun,studio);o.rotation_euler=V((.69,.42,-1)).to_track_quat('-Z','Y').to_euler()
sky=s.world.node_tree.nodes['Background'];sky.inputs['Color'].default_value=(.701,.771,.88,1);sky.inputs['Strength'].default_value=.96
s.render.engine='CYCLES';s.cycles.samples=40;s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=1;s.cycles.transparent_max_bounces=2
s.render.resolution_x=1600;s.render.resolution_y=1600;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.08;s.render.fps=30
s.frame_start=1;s.frame_end=764;s.render.filepath='//renders/Magnolia_'
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.unit_settings.system='METRIC'
d=V((cos(math.radians(245)),sin(math.radians(245)),.129)).normalized();right=V((-d.y,d.x,0)).normalized();up=right.cross(-d).normalized()
points=[display(q) for w in W.values()for q in w['c']]
u=[p.dot(right) for p in points];v=[p.dot(up) for p in points]
center=right*((min(u)+max(u))*.5)+up*((min(v)+max(v))*.5)
width=max(max(u)-min(u),max(v)-min(v))+.99;look(c,center,d,width)
msg('Fit',center,width,'m',right,up)
def alt(name,center,scale):
    camera=new(name,c.data.copy(),studio);look(camera,center,d,scale);return camera
alt('Sapling • frame 001',V((.015,0,.272)),.724)
target=max(map(display,fc),key=lambda pt:pt.dot(d)*.65-abs(pt.z-3.4)*.21)
macro=alt('Cup • frame 492',target+V((0,0,.082)),.52)
macrodir=V((-.4069662,-.8727419,.2696299)).normalized()
macro.location=V((-.407279,-3.7002125,4.452208))+macrodir*1.18
macro.rotation_euler=(-macrodir).to_track_quat('-Z','Y').to_euler()
macro.data.type='PERSP';macro.data.lens=108.;macro.data.dof.use_dof=True
macro.data.dof.focus_distance=1.18;macro.data.dof.aperture_fstop=5.2;macro.data.dof.aperture_blades=8
alt('Trunk • root crown',V((0,0,.62)),1.61)
alt('Fixed source framing • 8.8 m',V((0,0,2.32)),8.8)
for frame,title in [(1,'02 • Sapling'),(31,'05 • First forks'),(71,'09 • Juvenile crown'),(111,'13 • Framework'),(151,'17 • Lower arms'),(191,'21 • Crown infill'),(231,'25 • Mature summer'),(338,'Autumn'),(399,'Winter'),(415,'New year'),(471,'Bud break'),(492,'Spring cups'),(544,'Leaf out'),(596,'Green crown'),(704,'Pigment & drop'),(764,'Closed casings')]:s.timeline_markers.new(title,frame=frame)
stats['camera']={'scale':width,'center':list(center),'angle':245}
s['Source revision']='cf183ac9dfa7dafa67983e1ce06a2c3799b121d6';s['Species']='Magnolia × soulangeana';s['Seed']=92381
s.frame_set(492);bank.frame_set(492)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        z=area.spaces.active;z.overlay.show_overlays=False;z.region_3d.view_perspective='CAMERA';z.region_3d.view_camera_zoom=10;z.shading.type='SOLID';z.shading.color_type='MATERIAL';z.shading.light='STUDIO'
for o in s.objects:o.select_set(False)
bpy.context.view_layer.objects.active=bones['trunk']
readme=root/'README.md'
if readme.exists():bpy.data.texts.new('00  READ ME').write(readme.read_text())
(root/'out'/'source-stats.json').write_text(json.dumps(stats,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(root/'out'/'Magnolia.blend'),compress=True)
msg('Saved',s.frame_current,len(s.objects))
