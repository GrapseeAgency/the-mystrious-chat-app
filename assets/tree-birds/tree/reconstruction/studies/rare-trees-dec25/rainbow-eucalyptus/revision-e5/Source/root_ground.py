"""E5 deterministic actual root contact, uneven humid soil and concentrated duff. No Blender import in pure plans."""
import math,random,hashlib,json
TAU=2*math.pi
ROOT_AZ=(.09946708240298374,.8712604569008027,1.701495527221998,2.4056841787618013,3.2376305097664604,4.066758154401394,4.54806349580111,5.336686424118972)
def step(t):t=max(0.,min(1.,t));return t*t*(3-2*t)
def grade(x,y):
    d=math.hypot(x,y);a=step(d/.55)
    # Broad soft soil undulations, with no pedestal or circular mound.
    z=-.024+a*(.041*math.sin(1.51*x+.72*y)*math.cos(.96*y-.44*x)+.018*math.sin(3.7*x-2.8*y)+.008*math.sin(8.7*x+4.1*y))
    # Irregular localized earth around actual load-bearing root directions, no artificial circle.
    th=math.atan2(y,x);r0=0.
    for j,b in enumerate(ROOT_AZ):
        u=(th-b+math.pi)%TAU-math.pi;long=d*math.cos(u);lat=d*math.sin(u)
        if long>0:r0+=(.021+.011*math.sin(j*2.41+.7))*math.exp(-((long-.67)/.44)**2-(lat/(.17+.036*math.sin(j)))**2)
    near=step(d/.34)*(1-step((d-4.)/6.))
    crumb=near*(.013*math.sin(12.7*x+9.2*y)*math.sin(7.8*x-13.1*y)+.010*math.cos(19.3*x+3.7*y-.8*math.sin(y*5.3))+.0045*math.sin(29*x-24*y))
    return z+r0*step(d/.35)+crumb
def roots(P,key):
    """Only the actual original root axes change. They keep sockets, IDs and time."""
    trop=key=='eucalyptus'
    for b in P.axes:
        if b.role!='root':continue
        assert key=='eucalyptus' and 26<=b.id<=33 and abs(b.azimuth-ROOT_AZ[b.id-26])<1e-12
        ox,oy,oz=P.xyz(b.id);ang=b.azimuth;old=math.hypot(*b.points[-1][:2]);q=old*(1.55 if trop else 1.65)+(.30 if trop else .18)
        r0=b.r0*(.98 if trop else .94);r1=b.r1*.85
        pts=[(0.,0.,0.)]
        for j in range(1,11):
            t=j/10.;a=ang+(.16*math.sin(b.id*1.84)+.055)*math.sin(math.pi*t)+.06*math.sin(t*6.+b.id)
            x=q*t*math.cos(a);y=q*t*math.sin(a)
            rr=r0*(1-t)**1.42+r1*t
            # Root shoulder above grade, then downward burial, rather than a tipped spike.
            above=rr*(.23+.07*math.sin(math.pi*t))*(1-step((t-.16)/.28))-(.047+.098*step((t-.62)/.38))*step((t-.25)/.39)
            ## Keep the identical original root compass/xy/reach/radii and actual clocks.
            # The visible load-bearing shoulder is now continuous bole skin.
            # Existing real root tubes continue underground outside it, rather
            # than leaving isolated exposed toe-like cut shapes.
            above-=max(.064,rr*.98)*step((t-.16)/.20)
            z=grade(ox+x,oy+y)+above-oz
            # Join existing exact root seat without a jump.
            pts.append((x,y,z*step(t/.22)))
        b.points=tuple(pts);b.r0=r0;b.r1=r1
    return P
def terrain_blueprint(P,key):
    trop=key=='eucalyptus';rng=random.Random(59027 if trop else 89257)
    # Fine near the trunk; broad outer terrain remains real and continuous, no plane horizon cut.
    xy=[-100.,-40.,-20.,-12.,-8.,-6.,-4.8,-4.0]+[i*.09 for i in range(-43,44)]+[4.,4.8,6.,8.,12.,20.,40.,100.]
    V=[(x,y,grade(x,y))for y in xy for x in xy];n=len(xy);F=[]
    for j in range(n-1):
        for i in range(n-1):
            k=j*n+i;F.append((k,k+1,k+n+1,k+n))
    axes=[b for b in P.axes if b.role=='root']
    def root_clear(x,y):
        d=math.hypot(x,y);theta=math.atan2(y,x)
        if d<(.68 if trop else .29):return False
        if trop:
            for n,b in enumerate(axes):
                a=b.at(.70);o=P.xyz(b.id);th=math.atan2(a[1]+o[1],a[0]+o[0]);reach=math.hypot(*b.points[-1][:2])*(.75+.085*math.sin(n*1.43+.34));ridge=math.exp(-((theta-th+math.pi)%TAU-math.pi)**2/.29**2)
                if d<.68+max(.0,reach-.68)*ridge+.035:return False
        for b in axes:
            o=P.xyz(b.id)
            for j,(v,w) in enumerate(zip(b.points,b.points[1:])):
                u=(v[0]+o[0],v[1]+o[1]);z=(w[0]+o[0],w[1]+o[1]);dx=z[0]-u[0];dy=z[1]-u[1];t=max(0,min(1,((x-u[0])*dx+(y-u[1])*dy)/max(1e-12,dx*dx+dy*dy)))
                u0=(j+t)/(len(b.points)-1);rr=(b.r0*(1-u0)**1.42+b.r1)*(1+.65*(1-step(u0/.50)))
                if (x-u[0]-t*dx)**2+(y-u[1]-t*dy)**2<(rr+.028)**2:return False
        return True
    gv=[];gf=[];gm=[]
    # Fine curved, tapering grass/sedges in irregular small groups, denser beyond rooting plate.
    for j in range(1960):
        d=(.72+2.9*math.sqrt(rng.random()))if j<520 else 10.8*math.sqrt(rng.random());a=rng.uniform(0,TAU);x=d*math.cos(a);y=d*math.sin(a)
        if d<3.4 and not root_clear(x,y):continue
        if math.sin(x*1.46+y*.81)+math.cos(x*.67-y*1.19)<(-.48 if trop else -.74):continue
        for k in range(rng.randrange(2,6)):
            ph=a+k*2.34+rng.uniform(-1.3,1.3);h=rng.uniform(.052,.235)*(1.0 if trop else .83);w=rng.uniform(.0023,.0095 if (j%6==0 or j%9==1) else .0052)
            bend=rng.uniform(.34,.88);dx=math.cos(ph);dy=math.sin(ph);start=len(gv);idx=rng.randrange(4)
            for i in range(7):
                t=i/6.;s=bend*h*t*t;X=x+dx*s;Y=y+dy*s;Z=grade(x,y)+.001+h*(t-.27*t*t);W=w*(1-.96*t**1.3)
                gv.extend(((X-dy*W,Y+dx*W,Z),(X+dy*W,Y-dx*W,Z)))
                if i:gf.append((start+2*i-2,start+2*i-1,start+2*i+1,start+2*i));gm.append(idx)
    lv=[];lf=[];lm=[]
    # Scattered dropped blades/needle litter. Real size, modest curled centreline.
    for j in range(2080):
        d=(.62+2.55*math.sqrt(rng.random()))if j<1520 else 5.1*math.sqrt(rng.random());a=rng.uniform(0,TAU);x=d*math.cos(a);y=d*math.sin(a)
        # Leaf-wash pockets rather than uniform dry isolated specks.
        if j<1520 and math.sin(3.2*x-2.1*y)+math.cos(1.7*x+2.9*y)<-.42:continue
        if not root_clear(x,y):continue
        ph=rng.uniform(0,TAU);dx=math.cos(ph);dy=math.sin(ph)
        L=rng.uniform(.073,.145);W=L*rng.uniform(.14,.23)
        k0=len(lv);idx=rng.randrange(3)
        for i in range(6):
            t=i/5.;s=L*(t-.5);c=.12*L*math.sin(math.pi*t)*math.sin(j);X=x+s*dx-c*dy;Y=y+s*dy+c*dx;w=W*(.04+.96*math.sin(math.pi*t)**.80)
            for k in (-1,0,1):
                p=X-k*w*dy;q=Y+k*w*dx
                lv.append((p,q,grade(p,q)+.002+.013*L*math.sin(math.pi*t)+.12*w*(1-abs(k))))
            if i:
                for k in (0,1):lf.append((k0+3*(i-1)+k,k0+3*i+k,k0+3*i+k+1,k0+3*(i-1)+k+1));lm.append(idx)
    return dict(ground=(V,F),grass=(gv,gf,gm),litter=(lv,lf,lm))
def contact_proof(P,key,Q):
    """Compare mature physical root tip vertices to triangulated terrain, not just analytic grade."""
    verts,faces=Q['ground'];n=math.isqrt(len(verts));xy=[v[0]for v in verts[:n]]
    import bisect
    def rasterz(x,y):
        i=max(0,min(n-2,bisect.bisect_right(xy,x)-1));j=max(0,min(n-2,bisect.bisect_right(xy,y)-1))
        a,b=(x-xy[i])/(xy[i+1]-xy[i]),(y-xy[j])/(xy[j+1]-xy[j]);z=[verts[k][2]for k in (j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i)]
        # Both possible quad triangulations: conservative interval.
        h1=z[0]*(1-a)+z[1]*(a-b)+z[2]*b if a>=b else z[0]*(1-b)+z[2]*a+z[3]*(b-a)
        h2=z[0]*(1-a-b)+z[1]*a+z[3]*b if a+b<=1 else z[2]*(a+b-1)+z[1]*(1-b)+z[3]*(1-a)
        return min(h1,h2),max(h1,h2)
    report=[]
    for b in P.axes:
        if b.role!='root':continue
        o=P.xyz(b.id);q=Q['root_geo'][b.id];ss=q['sides'];tip=q['world'][-ss:];gaps=[p[2]-rasterz(p[0],p[1])[0]for p in tip]
        max_emerge=max(p[2]-rasterz(p[0],p[1])[1]for p in q['world'][ss:-ss])
        assert max(gaps)<-.015,(b.id,max(gaps));assert max_emerge>.025,(b.id,max_emerge)
        visible=[]
        for j in range(q['rings']):
            pts=q['world'][j*ss:(j+1)*ss]
            if max(p[2]-rasterz(p[0],p[1])[1]for p in pts)>.015:visible.append(j/(q['rings']-1))
        assert visible and max(visible)<.68,(b.id,visible)
        report.append(dict(id=b.id,reach_m=math.hypot(*b.points[-1][:2]),max_tip_above_grade_m=max(gaps),high_shoulder_above_grade_m=max_emerge,last_exposed_root_fraction=max(visible)))
    return report

def install_terrain(P,key,yard,mesh,material,ramp,expected):
    trop=key=='eucalyptus';assert trop and expected is not None;B=expected['terrain']
    m,g,p=material('E5 uneven humid forest loam and leaf duff'if trop else'Uneven conifer duff and fine grass',(.067,.043,.027,1),.86)
    geo=g.nodes.new('ShaderNodeNewGeometry');tex=g.nodes.new('ShaderNodeTexNoise');g.links.new(geo.outputs['Position'],tex.inputs['Vector']);tex.inputs['Scale'].default_value=5.9;tex.inputs['Detail'].default_value=5.0;tex.inputs['Roughness'].default_value=.73
    pts=[(.12,(.018,.012,.008,1)),(.37,(.035,.024,.016,1)),(.59,(.069,.046,.027,1)),(.83,(.095,.073,.040,1))] if trop else [(.18,(.041,.032,.024,1)),(.48,(.095,.072,.044,1)),(.69,(.13,.139,.069,1)),(.83,(.19,.20,.095,1))]
    c=ramp(g,tex.outputs['Fac'],pts,'Soil, duff, small living moss clusters',(-300,168));fine=g.nodes.new('ShaderNodeTexNoise');g.links.new(geo.outputs['Position'],fine.inputs['Vector']);fine.inputs['Scale'].default_value=54.;fine.inputs['Detail'].default_value=3.3
    grain=ramp(g,fine.outputs['Fac'],[(.1,(.026,.017,.010,1)),(.52,(.064,.042,.026,1)),(.88,(.112,.070,.039,1))],'Fine damp leaf litter speckle',(-230,10));mix=g.nodes.new('ShaderNodeMixRGB');mix.inputs[0].default_value=.28;g.links.new(c,mix.inputs[1]);g.links.new(grain,mix.inputs[2]);g.links.new(mix.outputs[0],p.inputs['Base Color'])
    b=g.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.44;b.inputs['Distance'].default_value=.0058;g.links.new(fine.outputs['Fac'],b.inputs['Height']);g.links.new(b.outputs[0],p.inputs['Normal'])
    o=mesh('Uneven continuous terrain under and beyond real roots',*B['ground'],yard,m)
    for f in o.data.polygons:f.use_smooth=True
    o['analytic_grade']='V3 shared root-grade terrain';o['surface_vertices']=len(B['ground'][0])
    for name,tag,colors in [('Fine curved rooted ground blades','grass',((.035,.075,.021,1),(.068,.122,.030,1),(.105,.153,.040,1),(.142,.121,.042,1))),('Individual curved fallen eucalyptus leaves'if trop else'Individual fallen spruce needles','litter',((.067,.036,.021,1),(.138,.074,.034,1),(.063,.074,.025,1)))]:
        v,f,mi=B[tag];r=mesh(name,v,f,yard)
        for i,c in enumerate(colors):r.data.materials.append(material(name+' '+str(i),c,.78)[0])
        for poly,idx in zip(r.data.polygons,mi):poly.material_index=idx;poly.use_smooth=True
    return o
def verify_terrain(bpy,P,key,blue,root_geometry):
    import struct
    q=terrain_blueprint(P,key);q['root_geo']={b.id:root_geometry(P,key,blue,b)for b in P.axes if b.role=='root'}
    def f32(x):return struct.pack('<f',x)
    for n,tag in [('Uneven continuous terrain under and beyond real roots','ground'),('Fine curved rooted ground blades','grass'),('Individual curved fallen eucalyptus leaves'if key=='eucalyptus'else'Individual fallen spruce needles','litter')]:
        o=bpy.data.objects[n];a=q[tag];v,f=a[:2]
        assert len(o.data.vertices)==len(v) and len(o.data.polygons)==len(f)
        assert all(all(f32(x)==f32(y)for x,y in zip(a.co,b))for a,b in zip(o.data.vertices,v))
        assert all(tuple(a.vertices)==tuple(b)for a,b in zip(o.data.polygons,f))
        if tag!='ground':assert all(a.material_index==b for a,b in zip(o.data.polygons,q[tag][2]))
    from mathutils import Vector
    S=bpy.context.scene;original=S.frame_current;ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots'];root_objects={o['replacement_support_id']:o for o in S.objects if 'replacement_support_id'in o and P.axes[int(o['replacement_support_id'])].role=='root'}
    assert len(root_objects)==len(q['root_geo'])
    observation=[]
    try:
        for f in (43,85,241,423):
            S.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();geo=ground.evaluated_get(dg);highest=-1.
            for i,o in root_objects.items():
                ev=o.evaluated_get(dg);m=ev.to_mesh()
                try:
                    n=q['root_geo'][i]['sides']
                    for v in list(m.vertices)[-n:]:
                        w=ev.matrix_world@v.co;hit,p,normal,idx=geo.ray_cast(Vector((w.x,w.y,4.)),Vector((0,0,-1.)),distance=9.)
                        assert hit;highest=max(highest,w.z-p.z)
                finally:ev.to_mesh_clear()
            assert highest<.006,(f,highest)
            observation.append(dict(frame=f,max_evaluated_root_tip_above_real_terrain_m=highest))
    finally:S.frame_set(original)
    return dict(native_evaluated_root_grade_over_growth_and_season=observation,root_grade_contact=contact_proof(P,key,q),actual_terrain_vertices=len(q['ground'][0]),actual_curved_grass_quads=len(q['grass'][1]),actual_litter_quads=len(q['litter'][1]))
