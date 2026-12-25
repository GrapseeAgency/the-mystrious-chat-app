"""E3 bark: a true persistent, curved longitudinal patch field; no photo pixels or Blender launch."""
import math,random,hashlib,bisect,collections
import numpy as np
TAU=2*math.pi;WIDTH=768;HEIGHT=3072
ATLAS_NAME='E3 living bark · local exposure phase and worn edges'
UV_NAME='E3 persistent bark rest coordinates'
def clamp(x,a=0.,b=1.):return max(a,min(b,x))
def angle(x):return (x+math.pi)%TAU-math.pi
def step(x):x=clamp(x);return x*x*(3-2*x)
def warp(s,t):
    # Smooth periodic-around-bole warp; no periodic bands along height.
    return (s+.105*np.sin(3*t+2.1*s)+.043*np.sin(13*t-5.6*s)+.014*np.sin(29*t+12.7*s),
            t+.067*np.sin(5*t+.81*s)+.039*np.sin(11*t-2.17*s)+.017*np.sin(23*t+7.1*s))
def seed_plan(length,old_patches):
    rng=random.Random(830214);seeds=[]
    n=max(18,int(length/.40))
    for j in range(n):
        for k in range(10 if j%3 else 9):
            s=length*(j+rng.uniform(.05,.95))/n;t=(k*TAU/10+j*1.753+rng.uniform(-.31,.31))%TAU
            seeds.append(dict(s=s,theta=t,width=rng.uniform(.106,.195),length=rng.uniform(.25,.76),phase=rng.random(),id=len(seeds)))
    # Physical former 48 peel phases and source locations stay asynchronous, but their
    # old fence-like broad shapes are replaced by narrow tapered, curving islands.
    sheets=[]
    for i,a in enumerate(old_patches):
        if i%4!=0 or not(.23<a['s']<length-.30):continue
        oldL=min(a['length']*.52,a['s']-.03,length-a['s']-.03)
        if oldL<.14:continue
        L=min(oldL*(.88+rng.random()*.14),1.02,2*(a['s']-.045),2*(length-a['s']-.045))
        assert L>.10
        shape=dict(s=a['s'],theta=a['theta'],length=L,width=min(.175,.43*a['width'])*rng.uniform(.82,1.10),phase=a['phase'],patch_id=i,id=len(seeds)+len(sheets),curl=rng.uniform(.65,1.24),sway=rng.uniform(.035,.085))
        # Retain the 48 original phase identities. Where the old strip footprints
        # collide, choose the closest nearby separate skin patch, not intersecting sheets.
        chosen=None
        for shrink in (1.,.83,.67):
            for dz,da in ((0.,0.),(.10,0.),(-.10,0.),(0.,.13),(0.,-.13),(.16,.19),(-.16,-.19),(.16,-.19),(-.16,.19),(.24,.30),(-.24,-.30)):
                q=dict(shape,s=shape['s']+dz,theta=(shape['theta']+da)%TAU,length=shape['length']*shrink,width=shape['width']*shrink)
                if q['s']-q['length']/2<.04 or q['s']+q['length']/2>length-.04:continue
                if all(not footprint_intersection(q,b)for b in sheets):chosen=q;break
            if chosen is not None:break
        assert chosen is not None,(i,shape)
        sheets.append(chosen)
    assert len(sheets)==48
    return seeds,sheets
def sheet_border(a,q):
    """q 0..1; paired curved ragged boundaries. Same function for atlas and actual sheet."""
    ph=a['patch_id']*.731;t=np.clip(q,0,1)
    mid=a['theta']+a['sway']*np.sin(7.5*t+ph)+.027*np.sin(17.2*t-ph)+.009*np.sin(31.1*t+ph)
    w=a['width']*(.065+.935*np.sin(math.pi*t)**.61)
    left=w*(1+.14*np.sin(15.7*t+ph)+.075*np.sin(37.4*t-ph)+.045*np.sin(61.3*t+ph))
    right=w*(1+.16*np.sin(12.9*t-ph)+.072*np.sin(39.1*t+ph)+.04*np.sin(58.7*t-ph))
    return mid,left,right
def footprint_intersection(a,b):
    low=max(a['s']-a['length']/2,b['s']-b['length']/2);high=min(a['s']+a['length']/2,b['s']+b['length']/2)
    if low>high:return False
    z=np.linspace(low,high,33);t=(z-a['s'])/a['length']+.5;u=(z-b['s'])/b['length']+.5
    ma,la,ra=sheet_border(a,t);mb,lb,rb=sheet_border(b,u);d=(mb-ma+math.pi)%TAU-math.pi
    return bool(np.any((d<ra+lb+.011)&(d>-(la+rb+.011))))
def classify(s,t,seeds,sheets):
    """Broadcast axial metres and angle radians, field id, local age offset, worn margin."""
    z,w=warp(s,t);d=np.full(np.broadcast(z,w).shape,np.inf,dtype=np.float64);d2=d.copy();label=np.zeros(d.shape,np.int32);ph=np.zeros(d.shape,np.float64)
    lo,hi=float(np.min(s)),float(np.max(s))
    # All candidates are included for exact nearest field: axial culling only when its
    # lower distance bound already exceeds every pixel's current second closest.
    for a in sorted(seeds,key=lambda a:abs(a['s']-(lo+hi)*.5)):
        bound=max(0.,lo-a['s']-.17,a['s']-hi-.17)/a['length']
        if bound*bound>float(np.max(d2)):continue
        az=(w-a['theta']+math.pi)%TAU-math.pi
        v=((z-a['s'])/a['length'])**2+(az/a['width'])**2
        win=v<d
        d2=np.where(win,d,np.minimum(d2,v));d=np.where(win,v,d);label=np.where(win,a['id'],label);ph=np.where(win,a['phase'],ph)
    edge=np.exp(-np.maximum(0.,d2-d)*2.8)
    sheet_score=np.full(d.shape,np.inf)
    for a in sheets:
        lo1=a['s']-a['length']/2;hi1=a['s']+a['length']/2
        if lo1>hi or hi1<lo:continue
        q=(s-lo1)/a['length'];mid,l,r=sheet_border(a,q);turn=(t-mid+math.pi)%TAU-math.pi;score=np.abs(turn)/np.where(turn<0,l,r)
        sel=(q>=0)&(q<=1)&(score<=1)&(score<sheet_score)
        sheet_score=np.where(sel,score,sheet_score);label=np.where(sel,a['id'],label);ph=np.where(sel,a['phase'],ph);edge=np.where(sel,np.maximum(np.exp(-5.4*np.maximum(0.,1-score)),np.exp(-12*np.maximum(0.,np.minimum(q,1-q)))),edge)
    return label,ph,edge
def field_atlas(length,seeds,sheets):
    # Binary texture phase is circular: RG unit-circle vector, B worn margin; alpha always 1.
    # No coarse vertex colour interpolation or hard-edged stripe IDs used by the shader.
    tex=np.empty((HEIGHT,WIDTH,4),np.uint8);labels=np.empty((HEIGHT,WIDTH),np.int32)
    t=(np.arange(WIDTH)[None,:]+.5)*TAU/WIDTH
    for start in range(0,HEIGHT,48):
        stop=min(HEIGHT,start+48);s=(np.arange(start,stop)[:,None]+.5)*length/HEIGHT
        ids,ph,edge=classify(s,t,seeds,sheets);labels[start:stop]=ids
        tex[start:stop,:,0]=np.rint(127.5+127.5*np.cos(TAU*ph)).astype(np.uint8);tex[start:stop,:,1]=np.rint(127.5+127.5*np.sin(TAU*ph)).astype(np.uint8)
        tex[start:stop,:,2]=np.rint(255*np.clip(edge,0,1)).astype(np.uint8);tex[start:stop,:,3]=255
    return tex,labels
def field_proof(length,seeds,sheets,tex,ids):
    unique,counts=np.unique(ids,return_counts=True);areas=dict(zip(unique.tolist(),counts.tolist()))
    assert len(unique)>300 and all(a['id'] in areas for a in sheets)
    # Continuous axial colour-id run lengths, independent of coarse geometry.
    runs=[]
    for k in range(0,WIDTH,4):
        c=ids[:,k];ix=np.r_[0,np.flatnonzero(c[1:]!=c[:-1])+1,HEIGHT];runs.extend(np.diff(ix).tolist())
    m=max(runs)*length/HEIGHT
    assert m<3.0,(m,len(unique))
    cover=[]
    for a in sheets:
        s=np.linspace(a['s']-.45*a['length'],a['s']+.45*a['length'],19)
        q=(s-a['s'])/a['length']+.5;mid,l,r=sheet_border(a,q);turn=mid[:,None]+np.linspace(-.74,.74,9)[None,:]*np.where(np.linspace(-.74,.74,9)[None,:]<0,l[:,None],r[:,None])
        ids0,_,_=classify(s[:,None],turn,seeds,sheets);coverage=float(np.mean(ids0==a['id']));cover.append(coverage)
    assert min(cover)>.91,(min(cover),cover)
    # Circular quantization proof in days, tested only pixels with labelled exact offset.
    ph=np.array([a['phase'] for a in seeds+sheets]);actual=np.arctan2(tex[:,:,1].astype(np.float64)/127.5-1,tex[:,:,0].astype(np.float64)/127.5-1)/TAU
    err=np.max(np.abs((actual-ph[ids]+.5)%1-.5))*365.
    assert err<.35
    return dict(atlas_bytes_sha256=hashlib.sha256(tex.tobytes()).hexdigest(),atlas_pixels=[WIDTH,HEIGHT],actual_visible_patch_ids=len(unique),max_axial_patch_run_m=m,median_axial_patch_run_m=float(np.median(runs))*length/HEIGHT,min_physical_sheet_core_field_coverage=min(cover),max_phase_quantization_days=float(err),physical_peel_phase_offsets_days=[a['phase']*365 for a in sheets],limitations='Mathematically authored field, not measured individual bark chemistry; final optical judgement separate.')
def sample_mesh(R,V,S,s,t):
    arclens=[v['s']for v in R];j=max(0,min(len(R)-2,bisect.bisect_right(arclens,s)-1));q=clamp((s-arclens[j])/(arclens[j+1]-arclens[j]))
    a=(t%TAU)*S/TAU;i=int(a)%S;u=a-int(a)
    def mix(a,b,t):return tuple(x*(1-t)+y*t for x,y in zip(a,b))
    p=mix(R[j]['p'],R[j+1]['p'],q);v=mix(mix(V[j*S+i],V[j*S+(i+1)%S],u),mix(V[(j+1)*S+i],V[(j+1)*S+(i+1)%S],u),q)
    d=tuple(x-y for x,y in zip(v,p));n=math.sqrt(sum(x*x for x in d));return p,d,tuple(x/n for x in d),R[j]['owner'] if q<.5 else R[j+1]['owner']
def new_ribbons(R,V,S,seeds,sheets):
    result=[]
    for a in sheets:
        # 31×9 real curved thin sheet, two sides with closed torn edges. No flat ribbon planes.
        N=31;W=9;v=[];thin=[];curl=[];own=[];faces=[];points=[]
        for j in range(N):
            q=j/(N-1);s=a['s']+(q-.5)*a['length'];mid,l,r=sheet_border(a,q)
            for k in range(W):
                f=2*k/(W-1)-1;th=float(mid+f*(l if f<0 else r))
                p,d,n,id0=sample_mesh(R,V,S,s,th);edge=abs(f);w=(.30+.70*edge**2)
                clearance=.0020+.0022*edge**1.8+.0012*(.5+.5*math.sin(q*21.+a['patch_id']))
                lift=a['curl']*(.005+.025*w*(.14+.86*q*q))*(.14+.86*math.sin(math.pi*q)**.65)
                # A loose edge forms a tiny curl; lower layer remains 1.3mm below upper.
                def coords(rad,delta):return tuple(x+rad*y+delta*z for x,y,z in zip(p,d,n))
                points.append((coords(1,clearance),coords(.018,.0004),coords(1,clearance+lift),n,id0))
        M=N*W
        for layer in (0,1):
            for a0,b,c,n,id0 in points:
                d=-.00125 if layer==0 else 0.
                v.append(tuple(x+d*y for x,y in zip(a0,n)));thin.append(tuple(x+d*.02*y for x,y in zip(b,n)));curl.append(tuple(x+d*y for x,y in zip(c,n)));own.append(id0)
        for j in range(N-1):
            for k in range(W-1):
                x=j*W+k;f=(x,x+1,x+W+1,x+W);faces.extend((tuple(reversed(f)),tuple(i+M for i in f)))
        rim=list(range(W))+[j*W+W-1 for j in range(1,N)]+[(N-1)*W+k for k in range(W-2,-1,-1)]+[j*W for j in range(N-2,0,-1)]
        for i,j in zip(rim,rim[1:]+rim[:1]):faces.append((i,j,j+M,i+M))
        E=collections.Counter(tuple(sorted((i,j)))for f in faces for i,j in zip(f,f[1:]+f[:1]))
        assert all(k==2 for k in E.values()),a['patch_id']
        result.append(dict(full=v,thin=thin,curl=curl,owner=own,faces=faces,phase=a['phase'],patch_id=a['patch_id']))
    return result
def source_uv(R,S,length):
    return [(i/S,r['s']/length)for r in R for i in range(S)]
def projected_uv(R,points,indices=None):
    length=R[-1]['s'];out=[];indices=list(indices)if indices is not None else list(range(len(R)))
    for p in points:
        i=min(indices,key=lambda k:sum((x-y)**2 for x,y in zip(p,R[k]['p'])))
        r=R[i];d=tuple(x-y for x,y in zip(p,r['p']));sc=lambda v:sum(x*y for x,y in zip(d,v))
        u=(math.atan2(sc(r['w']),sc(r['v']))%TAU)/TAU;z=clamp((r['s']+sc(r['u']))/length);out.append((u,z))
    return out
def loop_uv(faces,points):
    out=[]
    for f in faces:
        a=[points[i]for i in f];cross=max(v[0]for v in a)-min(v[0]for v in a)>.5
        out.extend((u+1 if cross and u<.5 else u,max(.5/HEIGHT,min(1-.5/HEIGHT,v)))for u,v in a)
    return out
def uv_install(m,points):
    u=m.uv_layers.new(name=UV_NAME);want=loop_uv([tuple(f.vertices)for f in m.polygons],points);assert len(want)==len(u.data)
    u.data.foreach_set('uv',[x for a in want for x in a])
def uv_verify(m,points):
    import struct
    uv=m.uv_layers[UV_NAME];want=loop_uv([tuple(f.vertices)for f in m.polygons],points)
    assert len(uv.data)==len(want)
    assert all(all(struct.pack('<f',x)==struct.pack('<f',y)for x,y in zip(a.uv,b))for a,b in zip(uv.data,want))
def material_field(bpy,B,material,ramp,driver,VA,VD):
    spec=B['bark_field'];tex=spec['tex'];im=bpy.data.images.new(ATLAS_NAME,width=WIDTH,height=HEIGHT,alpha=True,float_buffer=False)
    im.colorspace_settings.name='Non-Color';im.pixels.foreach_set((tex.astype(np.float32)/255.).ravel());im.pack();assert im.packed_file
    m,g,p=material('E3 genuinely patch-renewed smooth eucalyptus cork',(.16,.21,.08,1),.56)
    def mathn(op,a,b=None):
        n=g.nodes.new('ShaderNodeMath');n.operation=op
        for i,v in enumerate((a,b)):
            if v is None:continue
            if isinstance(v,(int,float)):n.inputs[i].default_value=v
            else:g.links.new(v,n.inputs[i])
        return n.outputs[0]
    attr=g.nodes.new('ShaderNodeAttribute');attr.attribute_name='bark_rest_position'
    uv=g.nodes.new('ShaderNodeUVMap');uv.uv_map=UV_NAME
    img=g.nodes.new('ShaderNodeTexImage');img.image=im;img.interpolation='Linear';img.extension='REPEAT';g.links.new(uv.outputs['UV'],img.inputs['Vector'])
    sep=g.nodes.new('ShaderNodeSeparateColor');sep.mode='RGB';g.links.new(img.outputs['Color'],sep.inputs[0]);red,green,edge=sep.outputs[:3]
    re=mathn('SUBTRACT',mathn('MULTIPLY',red,2),1);gi=mathn('SUBTRACT',mathn('MULTIPLY',green,2),1)
    phase=mathn('DIVIDE',mathn('ARCTAN2',gi,re),TAU)
    d=g.nodes.new('ShaderNodeMath');d.operation='ADD';g.links.new(phase,d.inputs[0]);driver(d.inputs[1],'default_value','d/365+1',VD);age=mathn('FRACT',d.outputs[0])
    # Muted *linear-light* values. Fresh green, older olive/bluegrey/mauve,
    # ochre/russet, matte chocolate old skin; no fluorescent pigment.
    cols=[(0.,(.076,.207,.051,1)),(.11,(.135,.236,.064,1)),(.22,(.19,.237,.101,1)),(.34,(.12,.174,.139,1)),(.46,(.135,.151,.184,1)),(.58,(.229,.165,.188,1)),(.70,(.31,.19,.095,1)),(.84,(.235,.105,.060,1)),(.999,(.133,.063,.047,1))]
    pigment=ramp(g,age,cols,'Local post-shed age: natural green, blue-grey, purple and old dull cork',(-400,220))
    def noise(scale,vec,detail=2.):
        n=g.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.64;g.links.new(vec,n.inputs['Vector']);return n.outputs['Fac']
    t=g.nodes.new('ShaderNodeVectorMath');t.operation='MULTIPLY';t.inputs[1].default_value=(11.,11.,1.7);g.links.new(attr.outputs['Vector'],t.inputs[0])
    grain=noise(14.5,t.outputs[0],2.3);fine=noise(205.,attr.outputs['Vector'],1.3)
    pores_vec=g.nodes.new('ShaderNodeVectorMath');pores_vec.operation='MULTIPLY';pores_vec.inputs[1].default_value=(1.,1.,.56);g.links.new(attr.outputs['Vector'],pores_vec.inputs[0])
    pores_node=g.nodes.new('ShaderNodeTexVoronoi');pores_node.voronoi_dimensions='3D';pores_node.feature='F1';pores_node.distance='EUCLIDEAN';pores_node.inputs['Scale'].default_value=91.;g.links.new(pores_vec.outputs[0],pores_node.inputs['Vector'])
    pores=mathn('MAXIMUM',0,mathn('SUBTRACT',1,mathn('DIVIDE',pores_node.outputs['Distance'],.142)))
    fade=mathn('SUBTRACT',mathn('ADD',.76,mathn('MULTIPLY',grain,.33)),mathn('MULTIPLY',pores,.085));weather=mathn('MULTIPLY',edge,.19)
    mix0=g.nodes.new('ShaderNodeMixRGB');mix0.blend_type='MULTIPLY';mix0.inputs[0].default_value=1.;g.links.new(pigment,mix0.inputs[1]);g.links.new(fade,mix0.inputs[2])
    edge_mix=g.nodes.new('ShaderNodeMixRGB');g.links.new(weather,edge_mix.inputs[0]);g.links.new(mix0.outputs[0],edge_mix.inputs[1]);edge_mix.inputs[2].default_value=(.18,.12,.075,1)
    young=g.nodes.new('ShaderNodeMixRGB');young.inputs[1].default_value=(.14,.213,.064,1);driver(young.inputs[0],'default_value','min(1,max(0,(a-2)/6))',VA);g.links.new(edge_mix.outputs[0],young.inputs[2])
    Z=g.nodes.new('ShaderNodeSeparateXYZ');g.links.new(attr.outputs['Vector'],Z.inputs[0]);soil=mathn('MULTIPLY',mathn('MINIMUM',1,mathn('MAXIMUM',0,mathn('DIVIDE',mathn('SUBTRACT',.37,Z.outputs['Z']),.42))),.84)
    base=g.nodes.new('ShaderNodeMixRGB');g.links.new(soil,base.inputs[0]);g.links.new(young.outputs[0],base.inputs[1]);base.inputs[2].default_value=(.108,.077,.038,1);g.links.new(base.outputs[0],p.inputs['Base Color'])
    rough=mathn('MINIMUM',.83,mathn('ADD',.43,mathn('ADD',mathn('MULTIPLY',age,.29),mathn('MULTIPLY',edge,.075))));g.links.new(rough,p.inputs['Roughness'])
    p.inputs['Specular IOR Level'].default_value=.23
    micro=mathn('SUBTRACT',mathn('ADD',mathn('MULTIPLY',grain,.68),mathn('MULTIPLY',fine,.32)),mathn('MULTIPLY',pores,.14));bump=g.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.0021;bump.inputs['Strength'].default_value=.34;g.links.new(micro,bump.inputs['Height']);g.links.new(bump.outputs[0],p.inputs['Normal'])
    fl,gn,pf=material('E3 old dry exfoliating sheet · thin curled cork',(.175,.093,.048,1),.76)
    geo=gn.nodes.new('ShaderNodeNewGeometry');n=gn.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=105.;n.inputs['Detail'].default_value=2.4;gn.links.new(geo.outputs['Position'],n.inputs['Vector'])
    c=ramp(gn,n.outputs['Fac'],[(0.,(.083,.053,.031,1)),(.45,(.155,.098,.050,1)),(1.,(.24,.167,.093,1))],'Dull fibrous old cork, never glossy',(-350,180));gn.links.new(c,pf.inputs['Base Color'])
    b=gn.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.39;b.inputs['Distance'].default_value=.0014;gn.links.new(n.outputs['Fac'],b.inputs['Height']);gn.links.new(b.outputs[0],pf.inputs['Normal'])
    return m,fl
def verify_image(bpy,B,mat):
    im=bpy.data.images[ATLAS_NAME];assert im.packed_file and tuple(im.size)==(WIDTH,HEIGHT) and im.colorspace_settings.name=='Non-Color'
    px=np.empty(WIDTH*HEIGHT*4,dtype=np.float32);im.pixels.foreach_get(px);raw=np.rint(px*255.).astype(np.uint8).tobytes()
    sha=hashlib.sha256(raw).hexdigest();assert sha==B['bark_field']['proof']['atlas_bytes_sha256'],(sha,B['bark_field']['proof']['atlas_bytes_sha256'])
    t=[n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE'];assert len(t)==1 and t[0].image==im and t[0].interpolation=='Linear'
    return sha
