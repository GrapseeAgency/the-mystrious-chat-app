"""E4 pigmented living bark: two-phase softened tissue mosaic, mottled oxidation,
and asymmetrically attached thin peel lips. Source-only; no native launch.
"""
import math,hashlib,collections
import numpy as np
import bark_field_e3 as V3
TAU=V3.TAU;WIDTH=V3.WIDTH;HEIGHT=V3.HEIGHT
ATLAS_NAME='E4 primary exposed tissue and interphase weathered margin'
ATLAS_2='E4 neighbouring tissue and mottled oxidation'
UV_NAME=V3.UV_NAME
source_uv=V3.source_uv;projected_uv=V3.projected_uv;loop_uv=V3.loop_uv;uv_install=V3.uv_install;uv_verify=V3.uv_verify
seed_plan=V3.seed_plan;sheet_border=V3.sheet_border
def classify(s,t,seeds,sheets):
    z,w=V3.warp(s,t);shape=np.broadcast(z,w).shape;d=np.full(shape,np.inf);d2=d.copy();lab=np.zeros(shape,np.int32);ph=np.zeros(shape);ph2=np.zeros(shape)
    lo,hi=float(np.min(s)),float(np.max(s))
    for a in sorted(seeds,key=lambda q:abs(q['s']-(lo+hi)*.5)):
        low=max(0.,lo-a['s']-.17,a['s']-hi-.17)/a['length']
        if low*low>float(np.max(d2)):continue
        delta=(w-a['theta']+math.pi)%TAU-math.pi;v=((z-a['s'])/a['length'])**2+(delta/a['width'])**2
        win=v<d;second=(~win)&(v<d2)
        ph2=np.where(win,ph,np.where(second,a['phase'],ph2));d2=np.where(win,d,np.minimum(d2,v))
        d=np.where(win,v,d);lab=np.where(win,a['id'],lab);ph=np.where(win,a['phase'],ph)
    # Interlocking patches have actual local post-shed phases; pigment mixing
    # near the torn edge uses both neighbouring ages, *not* averaged rainbow age.
    blend=.5*np.exp(-1.27*np.maximum(0.,d2-d))
    weather=np.clip(.43+.17*np.sin(17.1*t+3.2*s)+.12*np.sin(31*t-7.7*s)+.09*np.sin(7*t+19.1*s)+.15*blend,0,1)
    sheet_score=np.full(shape,np.inf)
    for a in sheets:
        lo1=a['s']-a['length']/2;hi1=a['s']+a['length']/2
        if lo1>hi+.045 or hi1<lo-.045:continue
        q=(s-lo1)/a['length'];mid,l,r=sheet_border(a,q);turn=(t-mid+math.pi)%TAU-math.pi
        score=np.abs(turn)/np.where(turn<0,l,r)
        # Fine old pigment halo beyond the *physical* strip's torn edge. It
        # merges with existing surrounding pigment rather than a glued brown decal.
        qs=np.maximum(0.,np.maximum(-q,q-1.));metric=np.maximum(score,1+qs*7.6)
        core=(q>=0)&(q<=1)&(score<=1)&(score<sheet_score)
        sheet_score=np.where(core,score,sheet_score)
        near=(q>=-.055)&(q<=1.055)&(score<1.29)
        softness=np.clip((1.29-score)/.49,0,1)
        softness=softness*softness*(3-2*softness)*np.clip((.055+np.minimum(q,1-q))/.055,0,1)
        # At inner sheet core the same exact original skin phase covers the footprint;
        # peripheral pigment weathering blends to the neighbour's true exposure age.
        if np.any(near):
            old=ph.copy();ph2=np.where(near,old,ph2);ph=np.where(near,a['phase'],ph);blend=np.where(near,1-softness,blend);weather=np.where(near,np.maximum(weather,.48+.38*(1-softness)),weather)
        lab=np.where(core,a['id'],lab)
    return lab,ph,ph2,np.clip(blend,0,1),weather
def atlas4(length,seeds,sheets):
    tex1=np.empty((HEIGHT,WIDTH,4),np.uint8);tex2=np.empty_like(tex1);ids=np.empty((HEIGHT,WIDTH),np.int32)
    t=(np.arange(WIDTH)[None,:]+.5)*TAU/WIDTH;transition=0;weather_sum=0.
    for a in range(0,HEIGHT,48):
        b=min(HEIGHT,a+48);s=(np.arange(a,b)[:,None]+.5)*length/HEIGHT
        lab,p1,p2,z,w=classify(s,t,seeds,sheets);ids[a:b]=lab
        for tex,p,v in ((tex1,p1,z),(tex2,p2,w)):
            tex[a:b,:,0]=np.rint(127.5+127.5*np.cos(TAU*p)).astype(np.uint8);tex[a:b,:,1]=np.rint(127.5+127.5*np.sin(TAU*p)).astype(np.uint8);tex[a:b,:,2]=np.rint(255*v).astype(np.uint8);tex[a:b,:,3]=255
        transition+=np.count_nonzero((z>.16)&(z<.84));weather_sum+=float(np.sum(w))
    return tex1,tex2,ids,dict(transition_fraction=transition/(WIDTH*HEIGHT),average_weather_amount=weather_sum/(WIDTH*HEIGHT))
def field_proof(length,seeds,sheets,tex1,tex2,ids,statistics):
    unique=np.unique(ids);assert len(unique)>300 and all(a['id']in unique for a in sheets)
    core=[]
    for a in sheets:
        s=np.linspace(a['s']-.40*a['length'],a['s']+.40*a['length'],17);q=(s-a['s'])/a['length']+.5;mid,l,r=sheet_border(a,q);k=np.linspace(-.62,.62,7)[None,:];turn=mid[:,None]+k*np.where(k<0,l[:,None],r[:,None])
        ids0,p1,p2,z,w=classify(s[:,None],turn,seeds,sheets);mine=(ids0==a['id'])&(np.abs(p1-a['phase'])<1e-10)&(z<.13);core.append(float(np.mean(mine)))
    assert min(core)>.91,min(core)
    assert .10<statistics['transition_fraction']<.68,statistics
    assert .20<statistics['average_weather_amount']<.80
    return dict(primary_atlas_bytes_sha256=hashlib.sha256(tex1.tobytes()).hexdigest(),neighbour_atlas_bytes_sha256=hashlib.sha256(tex2.tobytes()).hexdigest(),atlas_pixels=[WIDTH,HEIGHT],actual_visible_patch_ids=len(unique),two_phase_soft_transition_fraction=statistics['transition_fraction'],mottled_oxidation_mean=statistics['average_weather_amount'],minimum_physical_sheet_core_phase_fraction=min(core),physical_peel_phase_offsets_days=[a['phase']*365 for a in sheets],scope='Dual exact persistent local phase fields with torn-edge tissue blending. Not measured individual tree pigment values or actual rendered acceptance.')
def new_ribbons(R,V,S,seeds,sheets):
    result=[]
    for a in sheets:
        N=31;W=9;M=N*W;full=[];thin=[];curl=[];own=[];lip=[];faces=[];points=[]
        side=-1 if a['patch_id']%8==0 else 1
        for j in range(N):
            q=j/(N-1);s=a['s']+(q-.5)*a['length'];mid,l,r=sheet_border(a,q)
            for k in range(W):
                f=2*k/(W-1)-1;theta=float(mid+f*(l if f<0 else r))
                p,d,n,id0=V3.sample_mesh(R,V,S,s,theta)
                # Most outer skin sits on *the same* actual curved wood surface.
                # Only one ragged free side gradually rolls inward and lifts.
                e=max(0.,side*f);lip0=e**2.2*(.23+.77*math.sin(math.pi*q)**.65)*(.22+.78*q)
                clearance=.00125+.0006*e+.00035*math.sin(q*21+a['patch_id'])
                lift=.016*a['curl']*lip0
                rolled=theta-side*.031*lip0
                p2,d2,n2,_=V3.sample_mesh(R,V,S,s,rolled)
                def pos(p,d,n,x,v):return tuple(a+x*b+v*c for a,b,c in zip(p,d,n))
                points.append((pos(p,d,n,1,clearance),pos(p,d,n,.018,.00024),pos(p2,d2,n2,1,clearance+lift),n,n2,id0,lip0))
        for layer in (0,1):
            for a0,b0,c0,n,n2,i,m in points:
                e=-.00085 if layer==0 else 0.
                full.append(tuple(x+e*y for x,y in zip(a0,n)));thin.append(tuple(x+e*.018*y for x,y in zip(b0,n)));curl.append(tuple(x+e*y for x,y in zip(c0,n2)));own.append(i);lip.append(m)
        for j in range(N-1):
            for k in range(W-1):
                i=j*W+k;f=(i,i+1,i+W+1,i+W);faces.extend((tuple(reversed(f)),tuple(x+M for x in f)))
        rim=list(range(W))+[j*W+W-1 for j in range(1,N)]+[(N-1)*W+k for k in range(W-2,-1,-1)]+[j*W for j in range(N-2,0,-1)]
        for i,j in zip(rim,rim[1:]+rim[:1]):faces.append((i,j,j+M,i+M))
        e=collections.Counter(tuple(sorted((i,j)))for f in faces for i,j in zip(f,f[1:]+f[:1]));assert all(n==2 for n in e.values())
        assert sum(x<.10 for x in lip)>.60*len(lip) and max(lip)>.20
        result.append(dict(full=full,thin=thin,curl=curl,owner=own,faces=faces,phase=a['phase'],patch_id=a['patch_id'],lip=lip))
    return result
PALETTE=[(0.,(.091,.182,.075,1)),(.11,(.135,.206,.088,1)),(.22,(.181,.207,.119,1)),(.34,(.136,.177,.147,1)),(.46,(.162,.175,.184,1)),(.58,(.206,.170,.180,1)),(.70,(.255,.183,.105,1)),(.84,(.223,.125,.072,1)),(.999,(.135,.075,.052,1))]
def material_field(bpy,B,material,ramp,driver,VA,VD):
    spec=B['bark_field']
    images=[]
    for name,tex in ((ATLAS_NAME,spec['tex']),(ATLAS_2,spec['tex2'])):
        im=bpy.data.images.new(name,width=WIDTH,height=HEIGHT,alpha=True,float_buffer=False);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set((tex.astype(np.float32)/255.).ravel());im.pack();assert im.packed_file
        images.append(im)
    m,g,p=material('E4 living eucalyptus tissue · mottled weathered torn cork',(.147,.175,.100,1),.61)
    def helpers(g):
        def mathn(op,a,b=None):
            n=g.nodes.new('ShaderNodeMath');n.operation=op
            for i,v in enumerate((a,b)):
                if v is None:continue
                if isinstance(v,(int,float)):n.inputs[i].default_value=v
                else:g.links.new(v,n.inputs[i])
            return n.outputs[0]
        def noise(scale,vec,detail=2.):
            n=g.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.64;g.links.new(vec,n.inputs['Vector']);return n.outputs['Fac']
        def mix(a,b,x,blend='MIX'):
            n=g.nodes.new('ShaderNodeMixRGB');n.blend_type=blend
            for i,v in enumerate((x,a,b)):
                if isinstance(v,(float,int,tuple)):n.inputs[i].default_value=v
                else:g.links.new(v,n.inputs[i])
            return n.outputs[0]
        return mathn,noise,mix
    mathn,noise,mix=helpers(g)
    attr=g.nodes.new('ShaderNodeAttribute');attr.attribute_name='bark_rest_position';uv=g.nodes.new('ShaderNodeUVMap');uv.uv_map=UV_NAME
    c=[]
    day=g.nodes.new('ShaderNodeValue');day.label='Same local annual bark day';driver(day.outputs[0],'default_value','d/365+1',VD)
    for im in images:
        node=g.nodes.new('ShaderNodeTexImage');node.image=im;node.interpolation='Linear';node.extension='REPEAT';g.links.new(uv.outputs['UV'],node.inputs['Vector'])
        sep=g.nodes.new('ShaderNodeSeparateColor');sep.mode='RGB';g.links.new(node.outputs['Color'],sep.inputs[0]);r,b,z=sep.outputs[:3]
        re=mathn('SUBTRACT',mathn('MULTIPLY',r,2),1);gi=mathn('SUBTRACT',mathn('MULTIPLY',b,2),1)
        phase=mathn('DIVIDE',mathn('ARCTAN2',gi,re),TAU);age=mathn('FRACT',mathn('ADD',phase,day.outputs[0]))
        pigment=ramp(g,age,PALETTE,'Actual local strip exposure age with quiet natural pigments',(-500,120));c.append((pigment,z,age))
    pig=mix(c[0][0],c[1][0],c[0][1]);weather=c[1][1]
    # Broad mottle within each retained tissue phase, finer than the old stripes.
    stretch=g.nodes.new('ShaderNodeVectorMath');stretch.operation='MULTIPLY';stretch.inputs[1].default_value=(3.6,3.6,1.1);g.links.new(attr.outputs['Vector'],stretch.inputs[0])
    broad=noise(7.,stretch.outputs[0],3.4);fine=noise(89.,attr.outputs['Vector'],2.0)
    fade=mathn('ADD',.65,mathn('MULTIPLY',broad,.42));pig=mix(pig,fade,1.,'MULTIPLY')
    weather_mix=mathn('MINIMUM',.69,mathn('ADD',mathn('MULTIPLY',weather,.43),mathn('MULTIPLY',broad,.21)))
    pig=mix(pig,(.19,.158,.112,1),weather_mix)
    young=g.nodes.new('ShaderNodeMixRGB');young.inputs[1].default_value=(.14,.204,.081,1);driver(young.inputs[0],'default_value','min(1,max(0,(a-2)/6))',VA);g.links.new(pig,young.inputs[2])
    Z=g.nodes.new('ShaderNodeSeparateXYZ');g.links.new(attr.outputs['Vector'],Z.inputs[0])
    damp=mathn('MINIMUM',1.,mathn('MAXIMUM',0.,mathn('DIVIDE',mathn('SUBTRACT',.62,Z.outputs['Z']),.64)))
    dampcolor=ramp(g,broad,[(0.,(.039,.035,.027,1)),(.5,(.071,.058,.043,1)),(1.,(.126,.098,.065,1))],'Dark damp lower-bole cork and soil-stained roots',(-240,-120))
    colour=mix(young.outputs[0],dampcolor,mathn('MULTIPLY',damp,.93));g.links.new(colour,p.inputs['Base Color'])
    rough=mathn('MINIMUM',.84,mathn('ADD',.48,mathn('ADD',mathn('MULTIPLY',weather,.21),mathn('MULTIPLY',c[0][2],.13))));g.links.new(rough,p.inputs['Roughness']);p.inputs['Specular IOR Level'].default_value=.20
    micro=mathn('ADD',mathn('MULTIPLY',broad,.38),mathn('MULTIPLY',fine,.62));bump=g.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.0032;bump.inputs['Strength'].default_value=.38;g.links.new(micro,bump.inputs['Height']);g.links.new(bump.outputs[0],p.inputs['Normal'])
    # The physical skin uses precisely the same phase colours on the attached
    # face. Only the free curled side gains fibrous, dull dry weathering.
    fl,gn,pf=material('E4 peeling skin · same old pigment attached, dry free lip',(.135,.080,.048,1),.73);mn,no,mi=helpers(gn)
    a=gn.nodes.new('ShaderNodeAttribute');a.attribute_name='peel_phase';l=gn.nodes.new('ShaderNodeAttribute');l.attribute_name='peel_lip';pos=gn.nodes.new('ShaderNodeAttribute');pos.attribute_name='bark_rest_position'
    d=gn.nodes.new('ShaderNodeValue');driver(d.outputs[0],'default_value','d/365',VD);age=mn('FRACT',mn('ADD',a.outputs['Fac'],d.outputs[0]));colour=ramp(gn,age,PALETTE,'Existing local skin phase, matching substrate',(-430,220))
    n=no(74.,pos.outputs['Vector'],2.8);base=mi(colour,(.173,.132,.089,1),mn('ADD',.28,mn('MULTIPLY',l.outputs['Fac'],.45)))
    base=mi(base,mn('ADD',.70,mn('MULTIPLY',n,.33)),1.,'MULTIPLY');gn.links.new(base,pf.inputs['Base Color'])
    gn.links.new(mn('ADD',.65,mn('MULTIPLY',l.outputs['Fac'],.18)),pf.inputs['Roughness'])
    b=gn.nodes.new('ShaderNodeBump');b.inputs['Distance'].default_value=.0012;b.inputs['Strength'].default_value=.24;gn.links.new(n,b.inputs['Height']);gn.links.new(b.outputs[0],pf.inputs['Normal'])
    return m,fl
def verify_image(bpy,B,mat):
    s=B['bark_field']['proof'];out=[]
    for n,h in ((ATLAS_NAME,s['primary_atlas_bytes_sha256']),(ATLAS_2,s['neighbour_atlas_bytes_sha256'])):
        im=bpy.data.images[n];assert im.packed_file and tuple(im.size)==(WIDTH,HEIGHT)and im.colorspace_settings.name=='Non-Color'
        px=np.empty(WIDTH*HEIGHT*4,np.float32);im.pixels.foreach_get(px);sha=hashlib.sha256(np.rint(px*255).astype(np.uint8).tobytes()).hexdigest();assert sha==h;out.append(sha)
    t=[n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE'];assert len(t)==2 and {n.image.name for n in t}=={ATLAS_NAME,ATLAS_2}and all(n.interpolation=='Linear'for n in t)
    return out
