"""Tiny closed seats follow the actual ring used by each released leaf."""
import math
from drift import positions
from first_green_utils import *
from growth import vis,keys_shape,state
NS='The Living Tip | '
Z=V((0.,0.,1.))
def material():
    m=D.materials.new(NS+'Fine leaf seat, turning cork');m.use_nodes=True
    g=m.node_tree;n=g.nodes['Principled BSDF']
    tex=new(g,'ShaderNodeTexCoord','In the small original tissue',-820,420).outputs['Object']
    x=new(g,'ShaderNodeTexNoise','Irregular thin skin closure',-630,384)
    attach(g,x,0,tex);x.inputs['Scale'].default_value=2750.;x.inputs['Detail'].default_value=2.4
    attach(g,n,0,blend(g,x.outputs['Fac'],(.145,.136,.053,1.),(.332,.267,.120,1.),'New cork beside darker stem',-380,407))
    n.inputs['Roughness'].default_value=.73
    dark=D.materials.new(NS+'Minute vascular fleck at early leaf seat');dark.diffuse_color=(.081,.059,.022,1.)
    dark.use_nodes=True;dark.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8
    return m,dark
def build(O,C,events,shaft):
    mats=material()
    times=sorted(set([event['release'] for event in events]+[144,149,155,159,162,165]))
    frames={};Q=[]
    for t in times:
        O.frame_set(t);g=bpy.context.evaluated_depsgraph_get()
        P=positions(shaft,g).reshape(-1,16,3)
        frames[t]=P
    for e in events:
        f0=e['release'];j=e['cortex_ring'];far=V(e['movement'][0]['centre'])
        centres=frames[f0].mean(1);basis=V(centres[j+1]-centres[j-1]).normalized()
        direc=far-V(centres[j]);direc=(direc-basis*direc.dot(basis))
        if direc.length<.00018:direc=V((1.,(-1.)**e['index']*.41,0.))
        direc.normalize()
        N=20;K=5;faces=[];shade=[]
        for i in range(N):
            j1=(i+1)%N
            faces.append((0,1+i,1+j1));shade.append(1 if i in (2,7,12,16)else 0)
        for k in range(1,K):
            for i in range(N):
                j1=(i+1)%N;old=1+N*(k-1);now=old+N
                faces.append((old+i,now+i,now+j1,old+j1));shade.append(0)
        series=[]
        for t in times:
            if t<f0:continue
            v0=frames[t];p=v0[j];c=v0.mean(1);centre=V(c[j])
            stem=V(c[j+1]-c[j-1]).normalized()
            dr=direc-stem*direc.dot(stem);dr.normalize();side=stem.cross(dr).normalized()
            radii=np.linalg.norm(p-c[j],axis=1)
            rad=radii.mean()
            halfwidth=.00067 if e['kind']=='cotyledon'else .00052
            halfheight=.00054 if e['kind']=='cotyledon'else .00072
            strength=state(t,[(f0,.58),(min(f0+7,160),1.),(162,.84),(165,.08)])if f0+7<162 else max(.08,1.-((t-f0)/(165-f0))**3)
            res=[centre+dr*(rad+.000031*strength)]
            for r0 in range(1,K+1):
                u=r0/K
                for a in range(N):
                    t0=math.tau*a/N
                    rho=1.+.096*math.sin(3.*t0+.4*e['index'])+.045*math.cos(5*t0-.6)
                    dw=halfwidth*u*rho*math.cos(t0)*strength;dh=halfheight*u*rho*math.sin(t0)*strength
                    surface=(dr*math.cos(dw/rad)+side*math.sin(dw/rad)).normalized()
                    alignment=np.asarray(surface)
                    ip=int(np.argmax((p-c[j])@alignment))
                    radius=rad*.54+radii[ip]*.46
                    offset=.000039-.000031*u*u
                    loc=centre+surface*(float(radius)+offset*strength)+stem*dh
                    res.append(loc)
            series.append((t,res))
        n=obj(C,NS+('Cork at the original seat %02d'%e['index']),series[0][1],faces,mats,shade)
        keys_shape(n,series);vis(n,f0+1,164)
        n['original_actuator']=e['parent_organ'];n['retained_ring']=j
        Q.append(dict(name=n.name,original=e['parent_organ'],ring=j,first=f0+1,last=164,small_study=True))
    return Q
