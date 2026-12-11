import bpy, math, random, sys, json
from mathutils import Vector
from pathlib import Path
from math import sin, cos, pi
dst=Path(sys.argv[sys.argv.index("--")+1]); dst.mkdir(parents=True,exist_ok=True)
args=sys.argv[sys.argv.index("--")+1:]
age=float(args[1])
phase=args[2] if len(args)>2 else "bloom"
assert phase in ("dormant","bloom","leaf-out"), phase
res=int(args[3]) if len(args)>3 else 656
assert res==0 or 320<=res<=1200, res
engine=args[4] if len(args)>4 else "eevee"
assert engine in ("eevee","cycles-cpu"), engine
assert math.isfinite(age) and age>=.5, age
age_label=f"{age:g}-{phase}"
bpy.ops.wm.read_factory_settings(use_empty=True)
rng=random.Random(207031)
def rv(a,b): return rng.uniform(a,b)
def seed_id(text):
    # Stable namespace for organ schedules; independent of mesh construction.
    n=2166136261
    for b in text.encode("ascii"): n=((n^b)*16777619)&0xffffffff
    return n
def v(p): return Vector(p)
def mix(a,b,t): return a*(1-t)+b*t
def unitframe(z):
    u=z.cross(v((0,0,1)))
    if u.length<.01: u=z.cross(v((1,0,0)))
    u.normalize(); return u,z.cross(u).normalized()
def mat(name,rgb,rough):
    m=bpy.data.materials.new(name); m.diffuse_color=(*rgb,1); m.use_nodes=True; p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*rgb,1); p.inputs['Roughness'].default_value=rough; return m
bark=mat("Cherry warm gray bark",(.145,.093,.075),.75)
tw=mat("Fine reddish cherry branchlet",(.245,.131,.105),.66)
ped=mat("Oxblood green pedicel",(.211,.113,.068),.6)
white=mat("Expanded bluish ivory petals",(.87,.846,.864),.5)
rose=mat("Petal basal blush",(.48,.188,.235),.54)
yellow=mat("Pollen gold",(.535,.345,.096),.54)
calyx=mat("Muted rose sepals",(.238,.069,.071),.65)
leaf_mat=mat("Young Yoshino foliage",(.112,.295,.075),.56)
node=bark.node_tree.nodes; links=bark.node_tree.links
tex=node.new("ShaderNodeTexNoise"); tex.inputs['Scale'].default_value=12; tex.inputs['Detail'].default_value=4
coord=node.new('ShaderNodeTexCoord'); links.new(coord.outputs['Object'],tex.inputs['Vector'])
bump=node.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.26; bump.inputs['Distance'].default_value=.006
links.new(tex.outputs['Fac'],bump.inputs['Height']); links.new(bump.outputs['Normal'],node.get('Principled BSDF').inputs['Normal'])
def coll(name):
    c=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); return c
wood=coll("01 Woody organs"); stems=coll("02 Pedicels"); florets=coll("03 Single flowers"); leaves=coll("04 Alternate blades")
def mesh(name,vs,fs,mats,c):
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); me.update()
    for m in mats: me.materials.append(m)
    o=bpy.data.objects.new(name,me); c.objects.link(o)
    for f in me.polygons: f.use_smooth=True
    return o
def tube(name,points,r0,r1,c,m,facets=8,union=None):
    vs=[]; fs=[]
    distance=[0.0]
    for a,b in zip(points,points[1:]): distance.append(distance[-1]+(b-a).length)
    previous_tangent=previous_radial=None
    for i,p in enumerate(points):
        z=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
        if previous_tangent is None:
            u,w=unitframe(z)
        else:
            u=previous_tangent.rotation_difference(z) @ previous_radial
            u=(u-z*u.dot(z)).normalized()
            w=z.cross(u).normalized()
        previous_tangent,previous_radial=z,u
        t=distance[i]/max(distance[-1],1e-9)
        r=r1+(r0-r1)*(1-t)**1.27
        if union is not None:
            r*=1+.065*math.exp(-((p.z-union)/.021)**2)
        for j in range(facets):
            a=2*pi*j/facets
            vs.append(p+r*(cos(a)*u+sin(a)*w)*(1+.067*cos(3*a+i*.12)))
        if i:
            for j in range(facets):
                k=(j+1)%facets; q=(i-1)*facets; h=i*facets
                fs.append((q+j,q+k,h+k,h+j))
    fs.extend([tuple(reversed(range(facets))),tuple(range(len(vs)-facets,len(vs)))])
    o=mesh(name,vs,fs,[m],c)
    if union is not None:
        below=o.vertex_groups.new(name="Rootstock bark surface")
        above=o.vertex_groups.new(name="Scion bark surface")
        join=o.vertex_groups.new(name="Established graft union")
        for i,p in enumerate(points):
            ix=list(range(i*facets,(i+1)*facets))
            if p.z<=union+1e-6: below.add(ix,1.0,"REPLACE")
            if p.z>=union-1e-6: above.add(ix,1.0,"REPLACE")
            if abs(p.z-union)<.025: join.add(ix,1.0,"REPLACE")
    return o
branches=[]
def add(key,parent,points,r0,r1,start,end,rank):
    b=dict(id=key,parent=parent,P=points,r0=r0,r1=r1,born=start,end=end,rank=rank)
    branches.append(b); return b
def pt(b,t):
    x=max(0,min(1,t))*(len(b["P"])-1); i=min(int(x),len(b["P"])-2); return mix(b["P"][i],b["P"][i+1],x-i)
def path(p,d,l,torsion,up):
    out=[p]; u,w=unitframe(d)
    for i in range(1,8):
        t=i/7
        q=p+d*l*t+u*l*t*t*torsion+v((0,0,up*l*t*t))+w*l*.034*sin(t*pi*1.65)
        out.append(q)
    return out
lead=[v(x) for x in [(0,0,0),(.025,-.01,.48),(-.045,.025,1.0),(.05,.09,1.58),(.225,.135,2.13),(.25,.29,2.69),(.08,.32,3.16),(-.04,.28,3.54)]]
root=add('TRUNK','',lead,.109,.012,0.0,5.0,0)
for j,(attach,ang,length,z) in enumerate([(.39,2.76,2.02,.43),(.45,.32,1.82,.52),(.54,4.5,1.62,.51),(.61,1.64,1.9,.45),(.68,3.31,1.57,.62),(.75,5.72,1.43,.56),(.82,.8,1.26,.64),(.89,2.10,.94,.79)]):
    d=v((cos(ang),sin(ang),z)).normalized(); birth=max(2.0,5*attach+rv(.25,.62)); p=pt(root,attach); stem=add(f'B{j+1:02d}',root["id"],path(p,d,length,rv(-.17,.15),rv(.14,.29)),rv(.031,.05),.0045,birth,birth+2.2,1)
    for k,t in enumerate(sorted([rv(.30,.44),rv(.48,.64),rv(.66,.80),rv(.84,.95)])):
        a=ang+rv(.44,1.19)*(-1 if k%2 else 1)+rv(-.14,.20)
        d2=v((cos(a),sin(a),rv(.24,.89))).normalized(); born=birth+2.2*t+rv(.47,.83)
        child=add(f'{stem["id"]}.{k+1}',stem["id"],path(pt(stem,t),d2,length*rv(.34,.66)*(1.09-.4*t),rv(-.18,.16),rv(.04,.22)),rv(.009,.017),.0015,born,born+1.55,2)
        for n,frac in enumerate(sorted([rv(.26,.48),rv(.51,.71),rv(.74,.96)])):
            a2=a+rv(.50,1.3)*(-1 if n%2 else 1)
            d3=v((cos(a2),sin(a2),rv(.09,.88))).normalized(); b3=born+1.55*frac+rv(.28,.64)
            add(f'{child["id"]}.{n+1}',child["id"],path(pt(child,frac),d3,rv(.25,.59),rv(-.14,.16),rv(-.04,.24)),rv(.0039,.0063),.00086,b3,b3+1.12,3)
# Additive older-young crown study: low arching extensions plus prior-season side twigs.
# Existing V3 branches and their authored geometry are left untouched.
def radiate(point,tangent,angle,zlift):
    if point.xy.length>0.08:
        phi=math.atan2(point.y,point.x)
    else:
        phi=math.atan2(tangent.y,tangent.x)
    return v((cos(phi+angle),sin(phi+angle),zlift)).normalized()

def arch(p,d,length,curve,droop):
    u,w=unitframe(d)
    return [p+d*length*(i/7)+u*length*curve*(i/7)**2
            +v((0,0,length*droop*(i/7)**2))+w*length*.012*sin(pi*i/7)
            for i in range(8)]

crown_roles={}
legacy=tuple(branches)
outer=[]
for i,b in enumerate(q for q in legacy if q["rank"]==1):
    rr=random.Random(seed_id("older-scaffold:"+b["id"]))
    for j in range(2):
        t=(.51 if j==0 else .76)+rr.uniform(-.027,.047)
        p=pt(b,t); parental=pt(b,t+.03)-pt(b,t-.03)
        a=rr.uniform(.48,.98)*(-1 if (j+i)%2 else 1)
        upward=rr.uniform(.15,.38)-(max(0,p.z-2.3)*.25)
        d=radiate(p,parental,a,upward)
        length=rr.uniform(.76,1.36)*(1.05-.19*j)
        birth=9.12+i*.047+j*.36+rr.uniform(-.06,.08)
        stem=add(b["id"]+f".A{j+1}",b["id"],arch(p,d,length,rr.uniform(-.086,.088),rr.uniform(-.12,-.045)),rr.uniform(.010,.018),.00175,birth,birth+1.4,2)
        crown_roles[stem["id"]]="post-8.9 arching lateral"; outer.append(stem)
for b in outer:
    rr=random.Random(seed_id("older-laterals:"+b["id"]))
    for j in range(5):
        t=.25+.151*j+rr.uniform(-.035,.035)
        p=pt(b,t); parent=pt(b,t+.03)-pt(b,t-.03)
        angle=rr.uniform(.56,1.22)*(-1 if j%2 else 1)
        d=radiate(p,parent,angle,rr.uniform(-.04,.62))
        length=rr.uniform(.23,.69)*(1.06-.28*t)
        birth=b["born"]+(b["end"]-b["born"])*t+rr.uniform(.53,.87)
        ch=add(b["id"]+f".L{j+1}",b["id"],arch(p,d,length,rr.uniform(-.12,.14),rr.uniform(-.177,-.03)),rr.uniform(.0038,.0066),.00086,birth,birth+.98,3)
        crown_roles[ch["id"]]="alternate lateral branchlet"
# Short shoots originate from marked alternate nodes on prior growth; no flower scaling.
for b in (q for q in legacy+tuple(branches[len(legacy):]) if q["rank"]==3):
    rr=random.Random(seed_id("older-spurs:"+b["id"]))
    if rr.random()>.79: continue
    for j in range(rr.randint(1,3)):
        t=.22+.25*j+rr.uniform(-.055,.06)
        p=pt(b,t); parent=(pt(b,t+.03)-pt(b,t-.03)).normalized()
        u,w=unitframe(parent); a=.75+j*pi+rr.uniform(-.35,.35)
        d=(parent*rr.uniform(.35,.88)+u*cos(a)+w*sin(a)).normalized()
        birth=max(9.16,b["end"]+rr.uniform(.83,1.23))+rr.uniform(0,.9)
        length=rr.uniform(.035,.142)
        ch=add(b["id"]+f".S{j+1}",b["id"],arch(p,d,length,rr.uniform(-.11,.12),rr.uniform(-.06,.08)),rr.uniform(.0017,.0027),.00067,birth,birth+.75,4)
        crown_roles[ch["id"]]="short shoot on prior branchlet"

def cut_points(b,t):
    if t>=1:return b["P"]
    x=t*(len(b["P"])-1)
    a=b["P"][:int(x)+1]
    end=pt(b,t)
    return a+[end] if (end-a[-1]).length>1e-9 else a
def flower(name,p,z,rad,phase):
    x,y=unitframe(z); vs=[]; fs=[]; base_sections=[]
    for k in range(5):
        a=phase+k*2*pi/5+rv(-.09,.09); u=cos(a)*x+sin(a)*y; w=-sin(a)*x+cos(a)*y
        shift=len(vs); rr=rad*rv(.94,1.06)
        for row in range(5):
            t=row/4; width=[.093,.27,.39,.38,.19][row]*rr
            for j in range(5):
                s=(j-2)/2; tip=.071*rr*abs(s) if row==4 else 0
                vs.append(p+u*(rr*(.09+.91*t)+tip)+w*(width*s)+z*rr*(.18*t*t+.13*s*s*t))
        for a1 in range(4):
            for j in range(4):
                q=shift+a1*5+j; idx=len(fs); fs.append((q,q+1,q+6,q+5))
                if a1==0: base_sections.append(idx)
    o=mesh(name,vs,fs,[white,rose],florets)
    for j in base_sections: o.data.polygons[j].material_index=1
    o["petals"]=5
    # Individual editable flower object plus slender pollen filaments and dangling sepals.
    q=[]; f=[]
    for j in range(13):
        a=j*2.39996; u=x*cos(a)+y*sin(a); w=x*(-sin(a))+y*cos(a)
        d=u*rv(.003,.005); h=rv(.0036,.0068); b=p+u*.00035; t=p+d+z*h
        k=len(q); q.extend([b-w*.00016,b+w*.00016,t+w*.00022,t-w*.00022,t+z*.00048,t+w*.00048,t-z*.00019,t-w*.00048])
        f.extend([(k,k+1,k+2,k+3),(k+4,k+5,k+6,k+7),(k+2,k+4,k+3)])
    s=mesh(name+'.stamens',q,f,[yellow],stems)
    t=mesh(name+'.calyx',[p-z*.0037]+[p+(x*cos(j*2*pi/5)+y*sin(j*2*pi/5))*.0034 for j in range(5)],[(0,j+1,(j+1)%5+1) for j in range(5)],[calyx],stems)
    for x1 in (s,t): x1["flower_id"]=name
    return o
records=[]; counts={}
for b in branches:
    frac=max(0,min(1,(age-b["born"])/(b["end"]-b["born"]))); q=cut_points(b,frac) if frac>.006 else None
    if not q: continue
    formed=max(0,age-b["born"])
    # Artwork allometry. Keep first stems slender, then thicken existing organs.
    r=b["r0"]*(.078+.922*min(1,formed/(9 if b["rank"]==0 else 5))**1.43)
    tip=min(r*.92,max(b["r1"]*.72,r*(1-frac)**1.2))
    if b["rank"]==0:
        union_z=.11
        anchor=pt(b,union_z/.48/(len(b["P"])-1))
        if q[-1].z>union_z and q[1].z>union_z:
            ring=[anchor*(z/union_z) for z in (.085,union_z,.135) if z<q[1].z-1e-8]
            q=q[:1]+ring+q[1:]
        o=tube(b["id"],q,r,tip,wood,bark,11,union=union_z)
        o["propagation"]="Established nursery graft: rootstock and clonally selected Yoshino scion"
        o["graft_union_height_m"]=union_z
    else:
        o=tube(b["id"],q,r,tip,wood,bark if b["rank"]<2 else tw,6)
    o["persistent_id"]=b["id"]; o["parent_id"]=b["parent"]; o["birth_model_year"]=b["born"]
    if b["id"] in crown_roles:
        o["scaffold_role"]=crown_roles[b["id"]]
    counts[b["rank"]]=counts.get(b["rank"],0)+1
    records.append({"id":b["id"],"parent":b["parent"],"birth":round(b["born"],6),"length_m":round(sum((q[i]-q[i-1]).length for i in range(1,len(q))),6),"base_radius_m":round(r,6)})
def reproductive_schedule(b):
    if b["rank"]<2: return []
    rr=random.Random(seed_id("schedule:"+b["id"]))
    # Supported branch node must have formed during the previous growing cycle.
    n=(rr.randint(1,3) if b["rank"]==2 else rr.randint(2,5)) if b["rank"]!=4 else rr.choice([1,1,2])
    rows=[]
    for k in range(n):
        t=.22+.68*((k+.32+rr.uniform(-.2,.25))/n)
        node_birth=mix(b["born"],b["end"],t)
        # This discrete synthetic clock represents bloom next spring at earliest.
        first_spring=max(5,math.ceil(node_birth+.82))
        number=rr.choices([2,3,4,5],[1,6,4,1])[0]
        rows.append((k,t,first_spring,number))
    return rows
schedule=[(b,k,t,spring,number) for b in branches for k,t,spring,number in reproductive_schedule(b)]
first_reproductive_spring=min(row[3] for row in schedule)
cluster_rows=[]; flower_fit=[]; local_rng=rng
for b,k,t,first_spring,flowers in schedule:
    if phase!="bloom" or math.floor(age)<first_spring: continue
    key=f'{b["id"]}:F{k+1:02d}'
    rng=random.Random(seed_id("pose:"+key))
    p=pt(b,t); d=(pt(b,t+.02)-pt(b,t-.02)).normalized()
    u,w=unitframe(d); phi=rv(-pi,pi); aim=(u*cos(phi)+w*sin(phi)).normalized()
    r_at=max(b["r1"]*.72,b["r0"]*((1-t)**1.27))*.77
    base=p+aim*r_at; axis=(aim*.64+v((0,0,-.65))+d*.31).normalized(); xi,eta=unitframe(axis)
    stalk=base+axis*rv(.010,.023)
    year_key=f'{key}:Y{math.floor(age):02d}'
    tube(year_key+'.cluster', [base,mix(base,stalk,.53)+d*.002,stalk],.00135,.00083,stems,ped,5)
    cluster_rows.append({"cluster_site":key,"cohort":year_key,"branch":b["id"],"flowers":flowers,"first_eligible_spring_year":first_spring})
    spread=rv(.023,.033)
    for j in range(flowers):
        a=phi+j*2*pi/flowers+rv(-.17,.19); side=xi*cos(a)+eta*sin(a)
        p2=stalk+side*spread+axis*rv(.009,.022)+d*rv(-.005,.006)
        faxis=(axis*.46+side*rv(.37,1.21)+v((0,0,rv(-.36,.41)))).normalized()
        fid=f'{year_key}.{j+1}'
        tube(fid+'.pedicel',[stalk,mix(stalk,p2,.48)+axis*.004,p2],.00069,.00050,stems,ped,5)
        radius=rv(.0120,.0150)
        f=flower(fid,p2,faxis,radius,rv(-pi,pi))
        flower_fit.append((fid,p2,radius*1.18))
        f["persistent_id"]=fid; f["cluster_site_id"]=key; f["woody_branch_id"]=b["id"]
rng=local_rng
leaf_rows=[]
for b in branches:
    if phase!="leaf-out" or b["rank"]<2: continue
    rng=random.Random('blade:'+b["id"]); n=rng.randint(3,6)
    sign=rng.choice([-1,1])
    for j in range(n):
        t=.19+.76*(j+.4+rv(-.14,.14))/n
        if age<mix(b["born"],b["end"],t)+.14: continue
        p=pt(b,t); d=(pt(b,t+.02)-pt(b,t-.02)).normalized(); u,w=unitframe(d)
        psi=(j*pi+rv(-.53,.53))*sign
        ray=(u*cos(psi)+w*sin(psi)+d*rv(.16,.58)).normalized()
        p1=p+ray*rv(.014,.023)+d*.004
        site=f'{b["id"]}:L{j+1:02d}'
        k=f'{site}:Y{math.floor(age):02d}'
        tube(k+'.petiole',[p,mix(p,p1,.55)+d*.002,p1],.00067,.00048,leaves,ped,5)
        crosswise=(ray.cross(v((0,0,1)))).normalized()
        if crosswise.length<.2: crosswise=u
        face=crosswise.cross(ray).normalized()
        width=rv(.017,.029); length=rv(.057,.108); vs=[]; fs=[]
        for sidx in range(1,12):
            g=sidx/12; span=width*(sin(pi*g)**.82)*(1.0-.46*g)*(1.0+.12*(sidx%2))
            for nidx in range(5):
                h=(nidx-2)/2
                vs.append(p1+ray*length*g+crosswise*span*h+face*(.006*sin(pi*g)*h*h-.011*g*g))
        for zidx in range(10):
            for xidx in range(4):
                f0=zidx*5+xidx; fs.append((f0,f0+1,f0+6,f0+5))
        a0=len(vs); vs.extend([p1,p1+ray*length-face*.011])
        for j0 in range(4):
            fs.extend([(a0,j0+1,j0),(a0+1,50+j0,51+j0)])
        ob=mesh(k,vs,fs,[leaf_mat],leaves)
        ob["persistent_id"]=k; ob["site_id"]=site; ob["woody_branch_id"]=b["id"]; leaf_rows.append(k)
rng=local_rng
# Candidate broad phase only: flower pairs with overlapping petal envelope spheres.
# A hit says "look closer"; it does not prove surface intersection.
cells={}; candidate_pairs=0; minimum_ratio=None; worst_pair=None; cell=.038
for fid, p, r in flower_fit:
    idx=tuple(math.floor(x/cell) for x in p)
    for dx in (-1,0,1):
        for dy in (-1,0,1):
            for dz in (-1,0,1):
                for target_id, target, rad in cells.get((idx[0]+dx,idx[1]+dy,idx[2]+dz),[]):
                    ratio=(p-target).length/(r+rad)
                    if ratio<1:
                        candidate_pairs+=1
                        if minimum_ratio is None or ratio<minimum_ratio:
                            minimum_ratio=ratio; worst_pair=(target_id,fid)
    cells.setdefault(idx,[]).append((fid,p,r))
# Fixed view and muted background for direct comparisons at each age.
back=mat("Off-neutral studio soil",(.136,.164,.128),.98)
bpy.ops.mesh.primitive_plane_add(size=200)
bpy.context.object.name="Neutral matte ground"; bpy.context.object.data.materials.append(back)
def aim(o,p): o.rotation_euler=(v(p)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(6.8,-12.2,5.0))
cam=bpy.context.object; aim(cam,(0,0,1.82)); cam.data.type="ORTHO"; cam.data.ortho_scale=5.55
s=bpy.context.scene; s.camera=cam
def lamp(name,co,p,energy,size,color):
    bpy.ops.object.light_add(type='AREA',location=co); o=bpy.context.object; o.name=name
    o.data.energy=energy; o.data.shape='DISK'; o.data.size=size; o.data.color=color; aim(o,p)
lamp('Broad side daylight',(1.3,-3.0,7.2),(0,0,1.9),1550,4.6,(1,.91,.86))
lamp('Blue sky fill',(-5,-2,4.2),(0,0,2),720,5,(.81,.87,1))
lamp('Fine translucent rim',(2,5,5.4),(0,0,2.2),1080,3.1,(.87,.93,1))
s.world=bpy.data.worlds.new("Muted sky"); s.world.color=(.28,.30,.32)
s.render.engine='BLENDER_EEVEE_NEXT' if engine=="eevee" else "CYCLES"
if engine=="cycles-cpu":
    s.cycles.device='CPU'; s.cycles.samples=12
    s.cycles.use_denoising=False
s.render.resolution_x=res or 656;s.render.resolution_y=res or 656;s.render.resolution_percentage=100
s.render.image_settings.file_format="PNG"; s.render.filepath=str(dst/f"yoshino-start-{age_label}.png")
if phase!="bloom" or age<first_reproductive_spring: assert not cluster_rows
if phase=="bloom" and age>=first_reproductive_spring: assert cluster_rows
assert phase=="leaf-out" or not leaf_rows
assert all(2<=x["flowers"]<=5 for x in cluster_rows)
counts_by_organ={o["persistent_id"]:o for o in list(wood.objects)+list(florets.objects)}
assert len(counts_by_organ)==len(wood.objects)+len(florets.objects)
assert all((not w["parent_id"] or w["parent_id"] in counts_by_organ) for w in wood.objects)
assert len(bpy.data.objects["TRUNK"].vertex_groups)==3
assert sum(x["flowers"] for x in cluster_rows)==len(florets.objects)
assert phase!="leaf-out" or age<first_reproductive_spring or leaf_rows
assert all(o["woody_branch_id"] in counts_by_organ for o in florets.objects)
assert all(o["woody_branch_id"] in counts_by_organ for o in leaves.objects if "woody_branch_id" in o)
bpy.ops.wm.save_as_mainfile(filepath=str(dst/f"yoshino-start-{age_label}.blend"),compress=True)
report={"age_synthetic_years":age,"camera":list(cam.location),"orthographic_metres":cam.data.ortho_scale,"woody_counts":counts,"wood":records,"scaffold_additions":{x["id"]:crown_roles[x["id"]] for x in records if x["id"] in crown_roles},"clusters":cluster_rows,"flowers":sum(x["flowers"] for x in cluster_rows),"petals_per_flower":5,"first_reproductive_spring":first_reproductive_spring,"propagation":"Established nursery graft, not a true-to-type seedling","graft_union_height_m":.11,"render_engine":engine,"petal_sphere_candidates":candidate_pairs,"closest_candidate_ratio":minimum_ratio,"closest_candidate_ids":worst_pair,"blades":leaf_rows,"phenology":phase,"notice":"Structural study only, not maturity, annual growth calibration, collision or full phenology evidence. Three explicit seasonal samples, not clock-calibrated."}
(dst/f"receipt-{age_label}.json").write_text(json.dumps(report,indent=2))
if res: bpy.ops.render.render(write_still=True)

