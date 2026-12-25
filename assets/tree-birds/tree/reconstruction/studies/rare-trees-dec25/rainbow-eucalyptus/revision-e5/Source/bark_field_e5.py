"""E5 Rainbow Eucalyptus: physically scaled torn exposure islands, explicit
narrow weathered boundaries, fine longitudinal surface variation and genuine
irregular lifted strip skin. Same 48 E4 original peel offsets/IDs. Source only.
"""
import math,random,hashlib,collections
import numpy as np
import bark_field_e3 as V3
import bark_field_e4 as OLD
TAU=V3.TAU;WIDTH=V3.WIDTH;HEIGHT=V3.HEIGHT
ATLAS_NAME='E5 living cork · first local exposed phase and torn margins'
ATLAS_2='E5 neighbouring exposure phase · natural weather and overlap'
UV_NAME=V3.UV_NAME
source_uv=V3.source_uv;projected_uv=V3.projected_uv;loop_uv=V3.loop_uv;uv_install=V3.uv_install;uv_verify=V3.uv_verify
def smooth(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)
def angle(x):return (x+math.pi)%TAU-math.pi
def warp(s,t):
    # Axial twist is low-amplitude, irregular and continuous; not a fence of
    # identical long parallel strips or an annual section color assignment.
    return (s+.071*np.sin(4*t+3.8*s)+.043*np.sin(13*t-8.4*s)+.021*np.sin(31*t+19.7*s),
            t+.074*np.sin(7*t+2.21*s)+.034*np.sin(17*t-5.14*s)+.018*np.sin(43*t+12.9*s))
def sheet_border(a,q):
    t=np.clip(q,0,1);p=a['patch_id']*.719
    mid=a['theta']+a['sway']*(.8*np.sin(6.2*t+p)+.42*np.sin(15.7*t-p))+.023*np.sin(33*t+p)+.008*np.sin(83*t-p)
    # Broad torn endpoints, not symmetric narrow-pointed leaf silhouettes.
    # Two different edges; only short ends taper and each remains ragged.
    le=.30+.70*smooth(t/.12)*smooth((1-t)/.07);re=.41+.59*smooth(t/.065)*smooth((1-t)/.16)
    wa=a['width']
    l=wa*le*(.77+.18*np.sin(11.4*t+p)+.12*np.sin(29.1*t-p)+.065*np.sin(71.3*t+p))
    r=wa*re*(.68+.23*np.sin(8.3*t-p)+.14*np.sin(23.7*t+p)+.075*np.sin(63.7*t+p))
    return mid,np.maximum(wa*.16,l),np.maximum(wa*.17,r)
def overlap(a,b):
    lo=max(a['s']-a['length']/2,b['s']-b['length']/2);hi=min(a['s']+a['length']/2,b['s']+b['length']/2)
    if lo>hi:return False
    z=np.linspace(lo,hi,81);u=(z-a['s'])/a['length']+.5;v=(z-b['s'])/b['length']+.5
    x,l,r=sheet_border(a,u);y,L,R=sheet_border(b,v);a0=angle(y-x)
    return bool(np.any((a0<r+L+.012)&(a0>-(l+R+.012))))
def seed_plan(length,old_patches):
    _,original=V3.seed_plan(length,old_patches)
    rng=random.Random(530291);seeds=[];n=max(24,int(length/.295))
    # Persistent primary shapes: changing axial length and angle width, some
    # elongated, others squat; non-grid center jitter and variable lean.
    for j in range(n):
        count=12+(j%4==1)
        for k in range(count):
            tall=rng.random()<.24
            s=length*(j+rng.uniform(.035,.965))/n
            t=(k*TAU/count+j*1.472+rng.uniform(-.29,.29))%TAU
            seeds.append(dict(id=len(seeds),tier=0,s=s,theta=t,width=rng.uniform(.085,.240)if tall else rng.uniform(.13,.34),length=rng.uniform(.62,1.28)if tall else rng.uniform(.145,.55),slant=rng.uniform(-.27,.28),phase=rng.random(),edge=rng.random()*TAU))
    # Small offset-age islands interrupt longer tissue without making confetti.
    # Their physical-scale extents have independent ragged local boundaries.
    n2=max(35,int(length/.185))
    for j in range(n2):
        for k in range(13):
            if rng.random()>.53:continue
            s=length*(j+rng.uniform(.02,.98))/n2;t=(k*TAU/13+j*2.145+rng.uniform(-.23,.23))%TAU
            seeds.append(dict(id=len(seeds),tier=1,s=s,theta=t,width=rng.uniform(.045,.16),length=rng.uniform(.075,.39),slant=rng.uniform(-.42,.41),phase=rng.random(),edge=rng.random()*TAU))
    sheets=[]
    for a in original:
        # Preserve exact original offset, axial center, angular center and
        # native lifecycle identity, original location as anatomical anchor. Only
        # width/tearing morphology changes except tiny documented conflict-free offsets.
        q=dict(a,id=len(seeds)+len(sheets))
        chosen=None
        for scale in (1.,.92,.82,.73,.64,.56,.47):
            for dz,da in ((0.,0.),(.035,0.),(-.035,0.),(0.,.035),(0.,-.035),(.065,.065),(-.065,-.065),(.065,-.065),(-.065,.065),(.10,.085),(-.10,.085),(.10,-.085),(-.10,-.085),(.12,.12),(-.12,.12),(.12,-.12),(-.12,-.12)):
                z=dict(q,width=q['width']*scale,s=q['s']+dz,theta=(q['theta']+da)%TAU,original_center_s=q['s'],original_center_theta=q['theta'])
                if z['s']-z['length']/2<.185 or z['s']+z['length']/2>length-.04:continue
                if all(not overlap(z,o)for o in sheets):chosen=z;break
            if chosen is not None:break
        assert chosen is not None,(a['patch_id'],a['s'])
        sheets.append(chosen)
    assert len(sheets)==48 and [(q['patch_id'],q['phase'])for q in sheets]==[(q['patch_id'],q['phase'])for q in original]
    assert max(abs(q['s']-q['original_center_s'])for q in sheets)<=.120000001 and max(abs(float(angle(q['theta']-q['original_center_theta'])))for q in sheets)<=.120000001
    return seeds,sheets
def classify(s,t,seeds,sheets):
    z,w=warp(s,t);shape=np.broadcast(z,w).shape;d=np.full(shape,np.inf);d2=d.copy();lab=np.zeros(shape,np.int32);ph=np.zeros(shape);ph2=np.zeros(shape)
    lo,hi=float(np.min(s)),float(np.max(s));mid=(lo+hi)*.5
    # Primary local nearest field. The axial-only lower bound is conservative
    # for full anisotropic metric; the finite warp and perturbation bounded.
    for a in sorted((q for q in seeds if q['tier']==0),key=lambda q:abs(q['s']-mid)):
        lower=max(0.,lo-a['s']-.15,a['s']-hi-.15)/a['length']
        if lower*lower-.18>float(np.max(d2)):continue
        zz=(z-a['s'])/a['length'];aa=angle(w-a['theta']-a['slant']*(z-a['s']))/a['width'];p=a['edge']
        value=zz*zz+aa*aa+.09*np.sin(11.7*zz+2.1*aa+p)+.07*np.sin(3.9*zz-13.3*aa-p)
        win=value<d;second=(~win)&(value<d2)
        ph2=np.where(win,ph,np.where(second,a['phase'],ph2));d2=np.where(win,d,np.minimum(d2,value));d=np.where(win,value,d);lab=np.where(win,a['id'],lab);ph=np.where(win,a['phase'],ph)
    # Jittered unequal islands have finite area. Preserve clear local age
    # inside a tissue patch and only mix real neighbouring pigment along its
    # actual torn boundary; the former E4 half-frame pastel mix is avoided.
    blend=.5*np.exp(-5.8*np.maximum(0.,d2-d))
    best=np.full(shape,np.inf);small=np.zeros(shape,np.int32);sp=np.zeros(shape)
    for a in seeds:
        if a['tier']!=1:continue
        if a['s']+a['length']*1.40<lo-.16 or a['s']-a['length']*1.40>hi+.16:continue
        zz=(z-a['s'])/a['length'];aa=angle(w-a['theta']-a['slant']*(z-a['s']))/a['width'];p=a['edge']
        q=np.abs(zz)**1.55+np.abs(aa)**1.85+.13*np.sin(11.9*zz+7.1*aa+p)+.09*np.sin(4.3*zz-16.3*aa-p)
        win=(q<best)&(q<1.13);best=np.where(win,q,best);sp=np.where(win,a['phase'],sp);small=np.where(win,a['id'],small)
    sel=best<1.13;strength=smooth((1.13-best)/.32)
    ph2=np.where(sel,ph,ph2);ph=np.where(sel,sp,ph);blend=np.where(sel,1-strength,blend);lab=np.where(best<.98,small,lab)
    # Metric multiscale local weather and subtle mottling; not altered phase.
    weather=np.clip(.24+.15*np.sin(21.1*t+6.2*s)+.13*np.sin(43*t-9.1*s)+.12*np.sin(11*t+33.4*s)+.07*np.sin(87*t+54.3*s),0,1)
    score0=np.full(shape,np.inf)
    for a in sheets:
        a0=a['s']-a['length']/2;b0=a['s']+a['length']/2
        if a0>hi+.04 or b0<lo-.04:continue
        q=(s-a0)/a['length'];mid,l,r=sheet_border(a,q);turn=angle(t-mid);score=np.abs(turn)/np.where(turn<0,l,r)
        core=(q>=0)&(q<=1)&(score<=1)&(score<score0);score0=np.where(core,score,score0)
        near=(q>=-.023)&(q<=1.023)&(score<1.18);soft=smooth((1.18-score)/.36)*smooth((.023+np.minimum(q,1-q))/.023)
        ph2=np.where(near,ph,ph2);ph=np.where(near,a['phase'],ph);blend=np.where(near,1-soft,blend);weather=np.where(near,np.maximum(weather,.23+.26*(1-soft)),weather);lab=np.where(core,a['id'],lab)
    return lab,ph,ph2,np.clip(blend,0,1),weather
def atlas4(length,seeds,sheets):
    tex1=np.empty((HEIGHT,WIDTH,4),np.uint8);tex2=np.empty_like(tex1);ids=np.empty((HEIGHT,WIDTH),np.int32)
    t=(np.arange(WIDTH)[None,:]+.5)*TAU/WIDTH;edges=0;weather=0.;areas=0
    for a in range(0,HEIGHT,48):
        b=min(HEIGHT,a+48);s=(np.arange(a,b)[:,None]+.5)*length/HEIGHT
        lab,p1,p2,z,w=classify(s,t,seeds,sheets);ids[a:b]=lab
        for tex,p,v in ((tex1,p1,z),(tex2,p2,w)):
            tex[a:b,:,0]=np.rint(127.5+127.5*np.cos(TAU*p)).astype(np.uint8);tex[a:b,:,1]=np.rint(127.5+127.5*np.sin(TAU*p)).astype(np.uint8);tex[a:b,:,2]=np.rint(255*v).astype(np.uint8);tex[a:b,:,3]=255
        edges+=int(np.count_nonzero((z>.16)&(z<.84)));weather+=float(np.sum(w));areas+=int(np.count_nonzero(np.isin(lab,[q['id']for q in seeds if q['tier']==1])))
    return tex1,tex2,ids,dict(transition_fraction=edges/(WIDTH*HEIGHT),average_weather_amount=weather/(WIDTH*HEIGHT),small_island_fraction=areas/(WIDTH*HEIGHT))
def field_proof(length,seeds,sheets,tex1,tex2,ids,stat):
    unique=np.unique(ids);assert len(unique)>650 and all(q['id']in unique for q in sheets)
    cov=[]
    for q in sheets:
        s=np.linspace(q['s']-.39*q['length'],q['s']+.39*q['length'],19);u=(s-q['s'])/q['length']+.5;mid,l,r=sheet_border(q,u);k=np.linspace(-.55,.55,9)[None,:];t=mid[:,None]+k*np.where(k<0,l[:,None],r[:,None])
        i,p1,p2,z,w=classify(s[:,None],t,seeds,sheets);cov.append(float(np.mean((i==q['id'])&(np.abs(p1-q['phase'])<1e-10)&(z<.12))))
    assert min(cov)>.91,min(cov)
    assert .025<stat['transition_fraction']<.42 and .07<stat['small_island_fraction']<.55 and .07<stat['average_weather_amount']<.58,stat
    # Actual matched front azimuth from already rendered E4 camera, sampled
    # across the physical lower 4.7m. Quantify real local multi-scale breaks.
    s=np.linspace(.22,4.70,250)[:,None];theta=np.linspace(-2.75,.05,192)[None,:];la,p1,p2,z,w=classify(s,theta,seeds,sheets)
    run=[]
    for k in range(la.shape[1]):
        a=la[:,k];ix=np.r_[0,np.flatnonzero(a[1:]!=a[:-1])+1,len(a)];run.extend(np.diff(ix).tolist())
    run=np.asarray(run)*float(s[1,0]-s[0,0])
    assert np.quantile(run,.90)<.75 and len(np.unique(la))>38
    return dict(primary_atlas_bytes_sha256=hashlib.sha256(tex1.tobytes()).hexdigest(),neighbour_atlas_bytes_sha256=hashlib.sha256(tex2.tobytes()).hexdigest(),atlas_pixels=[WIDTH,HEIGHT],actual_visible_patch_ids=len(unique),two_phase_soft_transition_fraction=stat['transition_fraction'],mottled_oxidation_mean=stat['average_weather_amount'],actual_small_island_fraction=stat['small_island_fraction'],minimum_physical_sheet_core_phase_fraction=min(cov),physical_peel_phase_offsets_days=[q['phase']*365 for q in sheets],max_overlap_avoidance_axial_shift_m=max(abs(q['s']-q['original_center_s'])for q in sheets),max_overlap_avoidance_angle_shift_rad=max(abs(float(angle(q['theta']-q['original_center_theta'])))for q in sheets),actual_matched_front_multiscale_patch_count=len(np.unique(la)),actual_matched_front_axial_run_p90_m=float(np.quantile(run,.90)),actual_matched_front_axial_run_max_m=float(np.max(run)),scope='Exact asymmetric local exposure field in actual matched lower-bole coordinates. Source model; no optical acceptance or natural chronometry claim.')
def new_ribbons(R,V,S,seeds,sheets):
    result=[]
    for a in sheets:
        N=41;W=11;M=N*W;full=[];thin=[];curl=[];own=[];lip=[];faces=[];points=[]
        side=-1 if a['patch_id']%8==0 else 1
        for j in range(N):
            q=j/(N-1);s=a['s']+(q-.5)*a['length'];mid,l,r=sheet_border(a,q)
            for k in range(W):
                f=2*k/(W-1)-1;theta=float(mid+f*(l if f<0 else r))
                p,d,n,i=V3.sample_mesh(R,V,S,s,theta)
                e=max(0.,side*f);bend=(.16+.84*smooth((q-.07)/.20)*smooth((.98-q)/.19))*(.68+.32*math.sin(12.7*q+a['patch_id'])**2)
                lip0=float(e**2.5*bend);clearance=.00086+.00046*e+.00028*math.sin(37*q+a['patch_id'])
                lift=(.010+.011*a['curl'])*lip0
                # A narrow free edge curls sideways; attached inner surface
                # remains within the same original continuous cambial skin.
                rolled=theta-side*(.022+.018*math.sin(9*q+a['patch_id']))*lip0
                p2,d2,n2,_=V3.sample_mesh(R,V,S,s,rolled)
                def pos(p,d,n,x,v):return tuple(a+x*b+v*c for a,b,c in zip(p,d,n))
                points.append((pos(p,d,n,1,clearance),pos(p,d,n,.018,.00016),pos(p2,d2,n2,1,clearance+lift),n,n2,i,lip0))
        for layer in (0,1):
            for a0,b0,c0,n,n2,i,m in points:
                e=-.00065 if layer==0 else 0.
                full.append(tuple(x+e*y for x,y in zip(a0,n)));thin.append(tuple(x+e*.018*y for x,y in zip(b0,n)));curl.append(tuple(x+e*y for x,y in zip(c0,n2)));own.append(i);lip.append(m)
        for j in range(N-1):
            for k in range(W-1):
                i=j*W+k;f=(i,i+1,i+W+1,i+W);faces.extend((tuple(reversed(f)),tuple(x+M for x in f)))
        rim=list(range(W))+[j*W+W-1 for j in range(1,N)]+[(N-1)*W+k for k in range(W-2,-1,-1)]+[j*W for j in range(N-2,0,-1)]
        for i,j in zip(rim,rim[1:]+rim[:1]):faces.append((i,j,j+M,i+M))
        edge=collections.Counter(tuple(sorted((a,b)))for f in faces for a,b in zip(f,f[1:]+f[:1]));assert all(x==2 for x in edge.values())
        assert sum(x<.12 for x in lip)>.65*len(lip)and max(lip)>.31
        result.append(dict(full=full,thin=thin,curl=curl,owner=own,faces=faces,phase=a['phase'],patch_id=a['patch_id'],lip=lip))
    assert len(result)==48
    return result
PALETTE=[(0.,(.035,.235,.026,1)),(.10,(.080,.270,.043,1)),(.20,(.168,.243,.055,1)),(.32,(.048,.168,.122,1)),(.43,(.044,.128,.187,1)),(.55,(.107,.069,.128,1)),(.65,(.235,.109,.067,1)),(.77,(.328,.126,.027,1)),(.88,(.196,.046,.026,1)),(.999,(.087,.039,.028,1))]
def material_field(bpy,B,material,ramp,driver,VA,VD):
    spec=B['bark_field'];images=[]
    for name,tex in ((ATLAS_NAME,spec['tex']),(ATLAS_2,spec['tex2'])):
        im=bpy.data.images.new(name,width=WIDTH,height=HEIGHT,alpha=True,float_buffer=False);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set((tex.astype(np.float32)/255.).ravel());im.pack();assert im.packed_file;images.append(im)
    def helpers(g):
        def mathn(op,a,b=None):
            n=g.nodes.new('ShaderNodeMath');n.operation=op
            for i,v in enumerate((a,b)):
                if v is None:continue
                if isinstance(v,(int,float)):n.inputs[i].default_value=v
                else:g.links.new(v,n.inputs[i])
            return n.outputs[0]
        def noise(sz,vec,detail=2.,rough=.61):
            n=g.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sz;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=rough;g.links.new(vec,n.inputs['Vector']);return n.outputs['Fac']
        def stretch(vec,f):
            n=g.nodes.new('ShaderNodeVectorMath');n.operation='MULTIPLY';n.inputs[1].default_value=f;g.links.new(vec,n.inputs[0]);return n.outputs[0]
        def mix(a,b,x,blend='MIX'):
            n=g.nodes.new('ShaderNodeMixRGB');n.blend_type=blend
            for i,v in enumerate((x,a,b)):
                if isinstance(v,(int,float,tuple)):n.inputs[i].default_value=v
                else:g.links.new(v,n.inputs[i])
            return n.outputs[0]
        return mathn,noise,stretch,mix
    def grain(g,vec,mathn,noise,stretch):
        # All amplitudes metric on stationary original rest-position data.
        # Coarser color grain remains visible in the same 5m close image,
        # while 1–3mm porous relief is visible at a genuine closer distance.
        streak=noise(9.8,stretch(vec,(4.8,4.8,.52)),3.8)
        patch=noise(14.,stretch(vec,(1.5,1.5,.75)),3.5)
        fine=noise(155.,stretch(vec,(1.5,1.5,.62)),2.3)
        q=g.nodes.new('ShaderNodeTexVoronoi');q.feature='F1';q.inputs['Scale'].default_value=82.;g.links.new(stretch(vec,(1.,1.,.63)),q.inputs['Vector'])
        pore=mathn('MAXIMUM',0.,mathn('SUBTRACT',1.,mathn('DIVIDE',q.outputs['Distance'],.16)))
        return streak,patch,fine,pore
    m,g,p=material('E5 Rainbow eucalyptus · torn live tissue and longitudinal weather',(.12,.19,.07,1),.56);mn,no,stretch,mix=helpers(g)
    at=g.nodes.new('ShaderNodeAttribute');at.attribute_name='bark_rest_position';uv=g.nodes.new('ShaderNodeUVMap');uv.uv_map=UV_NAME;vec=at.outputs['Vector']
    day=g.nodes.new('ShaderNodeValue');day.label='Original local humid cycle';driver(day.outputs[0],'default_value','d/365+1',VD);c=[]
    for im in images:
        n=g.nodes.new('ShaderNodeTexImage');n.image=im;n.interpolation='Linear';n.extension='REPEAT';g.links.new(uv.outputs['UV'],n.inputs['Vector'])
        sep=g.nodes.new('ShaderNodeSeparateColor');sep.mode='RGB';g.links.new(n.outputs['Color'],sep.inputs[0]);r,b,z=sep.outputs[:3]
        ph=mn('DIVIDE',mn('ARCTAN2',mn('SUBTRACT',mn('MULTIPLY',b,2),1),mn('SUBTRACT',mn('MULTIPLY',r,2),1)),TAU)
        age=mn('FRACT',mn('ADD',ph,day.outputs[0]));pig=ramp(g,age,PALETTE,'Actual irregular local exposure: green blue purple rust',(-500,120));c.append((pig,z,age))
    pig=mix(c[0][0],c[1][0],c[0][1]);weather=c[1][1];st,pt,fi,po=grain(g,vec,mn,no,stretch)
    shade=mn('ADD',.54,mn('ADD',mn('MULTIPLY',st,.45),mn('MULTIPLY',pt,.27)))
    pig=mix(pig,shade,1.,'MULTIPLY');weather_mix=mn('MINIMUM',.39,mn('ADD',mn('MULTIPLY',weather,.33),mn('MULTIPLY',pt,.09)))
    pig=mix(pig,(.156,.128,.083,1),weather_mix)
    young=g.nodes.new('ShaderNodeMixRGB');young.inputs[1].default_value=(.106,.221,.070,1);driver(young.inputs[0],'default_value','min(1,max(0,(a-2)/6))',VA);g.links.new(pig,young.inputs[2])
    z=g.nodes.new('ShaderNodeSeparateXYZ');g.links.new(vec,z.inputs[0]);damp=mn('MINIMUM',1.,mn('MAXIMUM',0.,mn('DIVIDE',mn('SUBTRACT',.30,z.outputs['Z']),.34)))
    soilcol=ramp(g,pt,[(.1,(.037,.026,.015,1)),(.52,(.083,.058,.037,1)),(.90,(.125,.096,.064,1))],'Moist lower cambium and irregular soil staining',(-240,-120))
    color=mix(young.outputs[0],soilcol,mn('MULTIPLY',damp,.73));g.links.new(color,p.inputs['Base Color'])
    rough=mn('MINIMUM',.78,mn('ADD',.42,mn('ADD',mn('MULTIPLY',weather,.23),mn('MULTIPLY',pt,.15))));g.links.new(rough,p.inputs['Roughness']);p.inputs['Specular IOR Level'].default_value=.28
    relief=mn('ADD',mn('MULTIPLY',st,.40),mn('ADD',mn('MULTIPLY',fi,.48),mn('MULTIPLY',po,.12)));bu=g.nodes.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.0028;bu.inputs['Strength'].default_value=.53;g.links.new(relief,bu.inputs['Height']);g.links.new(bu.outputs['Normal'],p.inputs['Normal'])
    fl,gn,pf=material('E5 thin dry peeling edge · same exposed skin and local grain',(.14,.071,.034,1),.64);n1,no1,st1,mi=helpers(gn)
    a=gn.nodes.new('ShaderNodeAttribute');a.attribute_name='peel_phase';l=gn.nodes.new('ShaderNodeAttribute');l.attribute_name='peel_lip';v=gn.nodes.new('ShaderNodeAttribute');v.attribute_name='bark_rest_position';vv=v.outputs['Vector']
    d=gn.nodes.new('ShaderNodeValue');driver(d.outputs[0],'default_value','d/365',VD);age=n1('FRACT',n1('ADD',a.outputs['Fac'],d.outputs[0]));col=ramp(gn,age,PALETTE,'Same actual local post-shed pigment',(-430,220))
    st,pt,fi,po=grain(gn,vv,n1,no1,st1)
    col=mi(col,n1('ADD',.61,n1('ADD',n1('MULTIPLY',st,.37),n1('MULTIPLY',pt,.24))),1.,'MULTIPLY')
    col=mi(col,(.155,.085,.041,1),n1('ADD',.09,n1('MULTIPLY',l.outputs['Fac'],.35)))
    gn.links.new(col,pf.inputs['Base Color']);gn.links.new(n1('ADD',.55,n1('MULTIPLY',l.outputs['Fac'],.24)),pf.inputs['Roughness'])
    bu=gn.nodes.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.00125;bu.inputs['Strength'].default_value=.37;gn.links.new(n1('ADD',n1('MULTIPLY',st,.54),n1('MULTIPLY',fi,.46)),bu.inputs['Height']);gn.links.new(bu.outputs['Normal'],pf.inputs['Normal'])
    return m,fl
def verify_image(bpy,B,mat):
    s=B['bark_field']['proof'];out=[]
    for name,h in ((ATLAS_NAME,s['primary_atlas_bytes_sha256']),(ATLAS_2,s['neighbour_atlas_bytes_sha256'])):
        im=bpy.data.images[name];assert im.packed_file and tuple(im.size)==(WIDTH,HEIGHT)and im.colorspace_settings.name=='Non-Color'
        px=np.empty(WIDTH*HEIGHT*4,np.float32);im.pixels.foreach_get(px);q=hashlib.sha256(np.rint(px*255).astype(np.uint8).tobytes()).hexdigest();assert q==h;out.append(q)
    t=[n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE'];assert len(t)==2 and {n.image.name for n in t}=={ATLAS_NAME,ATLAS_2}and all(n.interpolation=='Linear'for n in t)
    return out
