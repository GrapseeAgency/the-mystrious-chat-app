"""Paired Buds | flesh of the receptacle and the shoulder below each spray."""
from first_green_utils import *
from math import sin,cos,pi
from mathutils import Matrix
import json

def cups():
    flowers=sorted([q for q in D.collections['18 | Under the leaves · bloom and flight'].objects if q.name.startswith('Calyx ')],key=lambda q:q.name)
    forms={q.data.name:q for q in flowers}
    assert len(forms)==10 and len(flowers)==177
    for idx,(tag,o) in enumerate(sorted(forms.items())):
        x=raw(o)
        newday=x.copy()
        r=newday[:45].reshape(5,9,3)
        for k,span in enumerate((2.062,1.069,1.029,1.,1.)):
            for j in range(9):
                phase=2*pi*j/9.+idx*.29
                r[k,j,:2]*=span*(1.+(.043 if k<3 else 0.)*cos(phase*5+.33*k))
                r[k,j,2]-=(.000082,.000142,.000061,0.,0.)[k]*(1.+.291*cos(phase*3.))
        # Keep opposite pairs in register with the animated centre:
        # horizontal offsets are always about the original ring axis.
        for k in (0,1,2):
            r[k,:,:2]+=x[k*9:(k+1)*9,:2].mean(0)-r[k,:,:2].mean(0)
        key=o.shape_key_add(name='Paired Buds | the narrow neck below the sepals',from_mix=False)
        key.data.foreach_set('co',newday.astype('f').ravel())
        keys(key,'value',[(base+d+.68*idx,v)for base in (2469.,2649.)for d,v in [(1,.0),(5,.25),(13,.94),(20,1.),(29,.93),(40,.0)]])
    # The surviving part of each inflorescence keeps its tissue colour 
    # after the delicate corolla has been shed.
    m=D.materials['Acer | pedicel']
    g=m.node_tree;bsdf=next(q for q in g.nodes if q.type=='BSDF_PRINCIPLED')
    a=new(g,'ShaderNodeTexCoord','Lenticels carried with the stalk',-2533,-2695).outputs['Object']
    grain=vec(g,'MULTIPLY',a,(1803.,1803.,837.),'Hairline in the tender skin',-2121,-2579)
    n=new(g,'ShaderNodeTexNoise','Beneath the red skin',-1779,-2488)
    for k,v in [('Vector',grain),('Scale',1.51),('Detail',4.7),('Roughness',.613)]:attach(g,n,k,v)
    t=ramp(g,n.outputs[0],.26,.67,.011,.76,'Speckled colour',-1254,-2358)
    age=new(g,'ShaderNodeValue','From blossom to fruit',-1753,-3281)
    keys(age.outputs[0],'default_value',[(year+t,v)for year in (2469.,2649.)for t,v in [(0,.06),(16,.0),(29,.19),(62,.82),(112,1.),(168,1.)]])
    pigment=blend(g,age.outputs[0],(.229,.014,.021,1.),(.137,.142,.017,1.),'Green under the seed',-1244,-3200)
    p=bsdf.inputs[0]
    old=p.links[0].from_socket if p.is_linked else tuple(p.default_value)
    attach(g,bsdf,0,blend(g,t,old,pigment,'Vary the original stalk colour',-702,-2378))
    bump=new(g,'ShaderNodeBump','Fine skin on the stalk',-588,-3118)
    for k,v in [('Height',n.outputs[0]),('Distance',.000011),('Strength',.193)]:attach(g,bump,k,v)
    if bsdf.inputs['Normal'].is_linked:attach(g,bump,'Normal',bsdf.inputs['Normal'].links[0].from_socket)
    attach(g,bsdf,'Normal',bump.outputs[0])

def shoulder(stem,id0,folder):
    # The axes are extracted from this peduncle, not a global floor or an
    # estimated calendar. The branch end of the cuff overlaps its old seat.
    pts=np.array([tuple(p.co)for p in stem.data.vertices],float).reshape(-1,5,3)
    mid=pts.mean(1)
    w=np.linalg.norm(pts-mid[:,None,:],axis=-1).mean(1)
    A=V(mid[0]);B=V(mid[1]);C=V(mid[2])
    z=(B-A).normalized();dx=V(pts[0,0])-A
    x=(dx-z*z.dot(dx)).normalized();y=z.cross(x).normalized()
    verts=[];polys=[];ring=18
    for k,(t,span) in enumerate([(-.171,.781),(-.112,1.272),(.013,1.682),(.086,1.721),(.178,1.531),(.304,1.32),(.537,1.122),(.891,1.063),(1.12,1.038),(1.26,.826)]):
        base=A.lerp(B,t) if t<=1. else B.lerp(C,t-1.)
        radius=float(w[0]+(w[1]-w[0])*min(1.,max(.0,t)))
        for j in range(ring):
            a=2.*pi*j/ring;f=cos(3.*a+.77*id0)
            d=radius*span*(1.+.074*f+.036*sin(5*a+t*3.))
            depth=(.19+.043*f)*radius*cos(2*a+t+.55*id0)
            p=base+d*(x*cos(a)+y*sin(a))+z*depth
            v=len(verts);v1=v+1 if j<ring-1 else v-ring+1
            verts.append(p)
            if k:polys.append((v-ring,v1-ring,v1,v))
    polys.append(tuple(reversed(range(ring))))
    o=obj(folder,'Opposite | flower stalk shoulder %02d'%id0,verts,polys,[D.materials['Acer | pedicel']])
    o.parent=stem;o.matrix_parent_inverse=Matrix.Identity(4)
    o['birth_ring']=list(A);o['stem_radius_m']=float(w[0])
    # Parent scale and wind are inherited. Its visibility flags are not.
    for path in ('hide_render','hide_viewport'):
        ch=stem.animation_data.action.fcurves.find(path) if stem.animation_data and stem.animation_data.action else None
        if ch:
            for t in ch.keyframe_points:
                setattr(o,path,bool(t.co.y));o.keyframe_insert(data_path=path,frame=t.co.x)
        else:setattr(o,path,getattr(stem,path))
    return o

def make(s,folder):
    cups()
    ledger=json.loads(D.texts['Keys | bloom and release ledger'].as_string())
    for r in ledger['sites']:
        shoulder(D.objects[r['stem']],r['site'],folder)
    s['pb_calyx_bases']=177;s['pb_flower_shoulders']=len(ledger['sites'])

