"""Age each tissue on inherited spring clusters. Original flower and seed origins."""
from first_green_utils import *
import math
def voice(g,name,poses,x,y):
    n=new(g,'ShaderNodeValue',name,x,y);keys(n.outputs[0],'default_value',[(year+t,v) for year in (2469,2649) for t,v in poses])
    return n.outputs[0]
def enamel(m,prefix,col0,col1,rust,tip,axes,eta,subtle):
    g=m.node_tree
    use=g.nodes['Principled BSDF'];trans=next((n for n in g.nodes if n.type=='BSDF_TRANSLUCENT'),None)
    u=paint(g,'fg_petal',-2320,960).outputs['Vector']
    sep=new(g,'ShaderNodeSeparateXYZ','At the face of the petal',-2100,837);attach(g,sep,0,u)
    v=vec(g,'MULTIPLY',u,axes,'To the rim',-2120,192)
    wash=new(g,'ShaderNodeTexNoise','Filaments of colour',-1870,324);attach(g,wash,'Vector',v)
    for k,t in [('Scale',3.6),('Detail',4.7),('Roughness',.64),('Distortion',.135)]:attach(g,wash,k,t)
    hue=ramp(g,wash.outputs[0],.28,.68,.12,.895,'Rose near the rim',-1550,491)
    ran=new(g,'ShaderNodeObjectInfo','Differences across the spray',-1910,1187).outputs['Random']
    speck=op(g,'MULTIPLY',ran,.19,'Not all flowers open together',-1480,1156)
    bloom=op(g,'ADD',hue,speck,'Pigment in the tissue',-1257,778)
    colour=blend(g,bloom,(*col0,1.),(*col1,1.),prefix+' | fresh',-990,750)
    margin=ramp(g,sep.outputs[2],.55,.98,0.,.411,'Edge of the sepal',-1610,-50)
    edge=blend(g,margin,colour,(*tip,1.),'Light at the margins',-757,370)
    dry=voice(g,'After anthesis',[(0,.105),(9,.03),(16,0.),(19,.0),(24,.374),(29,.846),(44,.97),(172,1.)],-1288,-460)
    burn=op(g,'ADD',dry,op(g,'MULTIPLY',speck,.284,'Individual dates',-1169,-748),'Spent tissue at fruit set',-858,-318)
    older=blend(g,burn,edge,(*rust,1.),prefix+' | after flowering',-532,420)
    bump=new(g,'ShaderNodeBump','Soft folds down the blade',-447,-280)
    for k,t in [('Strength',subtle),('Distance',eta),('Height',wash.outputs[0])]:attach(g,bump,k,t)
    for p in (use,trans):
        if p:attach(g,p,0,older);attach(g,p,'Normal',bump.outputs[0])
def deepen(s):
    parent=D.collections['18 | Under the leaves · bloom and flight']
    unique={}
    for o in parent.objects:
        if o.name.startswith('Calyx '):unique[o.data.name]=o
    assert len(unique)==10
    for name in sorted(unique):
        o=unique[name];j=int(name.split()[2]);lag=.82*j
        a=raw(o);p=a.copy();assert len(p)>=989
        uv=a*1000.
        for k in range(10):
            outer=k%2==0;start=9*5+14*7+k*7*5
            b=p[start:start+35].reshape(7,5,3)
            u=uv[start:start+35].reshape(7,5,3)
            w=math.cos(j*2.36+k*2.2);tilt=math.sin(1.6*j-2.36*k)
            for row,r in enumerate((0.,.18,.37,.61,.84,.965,1.)):
                for c,t in enumerate((-1.,-.46,0.,.46,1.)):
                    x=b[row,c];a0=np.arctan2(x[1],x[0]);unit=np.array([math.cos(a0),math.sin(a0)])
                    ray=np.array([-unit[1],unit[0]])
                    x[:2]+=unit*r*(.000243 if outer else .000365)+ray*(.000263*r*r*tilt)
                    x[2]-=(.000745+.00026*w)*r**1.37
                    x[2]+=r*(.000134*tilt*t+.000047*math.cos(k*1.78+t*4.17+r))
                    u[row,c]=[t,r,k/10.+r*.16+abs(t)**2*.36]
        for k in range(8):
            start=9*5+14*7+350+62*k
            q=a[start:start+62];w=p[start:start+62];base=q[:4].mean(0);tip=q[8:12].mean(0)
            rad=tip[:2]/max(.000001,np.linalg.norm(tip[:2]))
            amount=.000285+math.sin(k*2.31+1.7*j)*.000168
            d=np.array([rad[0],rad[1],-.62])*amount
            w[4:8]+=d*.46;w[8:]+=d
            uv[start:start+62]=(q-base)*972.
        stamp(o,'fg_petal',uv)
        key=o.shape_key_add(name='First green | sepals recurve after opening',from_mix=False)
        key.data.foreach_set('co',np.asarray(p,'f').ravel())
        keys(key,'value',[(base+d+lag,v)for base in (2469.,2649.)for d,v in [(6,0.),(11,.09),(15,.31),(20,.58),(26,1.),(34,.96),(75,0.)]])
    for o in parent.objects:
        if o.name.startswith('Calyx '):
            n=o.modifiers.new('First green | petal curves','SUBSURF')
            n.levels=1;n.render_levels=1;n.show_only_control_edges=True
    for args in (
      ('Acer | wine-red sepals','Crimson',(.118,.00215,.007),(.497,.018,.025),(.173,.021,.009),(.661,.123,.027),(3.67,1.38,2.87),.000012,.115),
      ('Acer | pale petals','Petal',(.416,.258,.101),(.956,.861,.648),(.31,.123,.029),(.968,.758,.616),(4.67,1.16,3.24),.000009,.085),
      ('Acer | anthers','Grains',(.458,.147,.011),(.971,.702,.129),(.121,.044,.013),(.957,.614,.057),(8.61,8.61,8.61),.000006,.189),
      ('Acer | nectar ring','Disk',(.059,.063,.003),(.568,.238,.015),(.199,.073,.018),(.818,.362,.041),(2.1,2.1,3.8),.000017,.085)):
        enamel(D.materials[args[0]],*args[1:])
    s['fg_bloom_types']=len(unique)
