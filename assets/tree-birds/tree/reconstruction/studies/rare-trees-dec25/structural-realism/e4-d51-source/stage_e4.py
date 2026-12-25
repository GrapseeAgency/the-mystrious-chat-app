"""E4 source-only continuation from exact E3. New bark pigment transitions, attached
sheet lips, root-shoulder/soil anatomy. Existing E3 and all native files untouched."""
from pathlib import Path
import sys,hashlib,json,types,ast,dataclasses,math,argparse
BASE=Path('/workspace/shared/rare-trees-dec25');SRC=BASE/'rainbow-eucalyptus/revision-e3';OUT=BASE/'rainbow-eucalyptus/revision-e4'
PIN='84f6ee2d73319f1da36600e9483e55abcbb36507c81f5600054335568c4be1d3'
def sha(a):return hashlib.sha256(a).hexdigest()
def once(s,a,b):assert s.count(a)==1,a;return s.replace(a,b)
def check(src):
    m=src/'checks/source-checkpoint.json';assert sha(m.read_bytes())==PIN;rows=json.loads(m.read_text())['paths'];assert len(rows)==12
    for r in rows:
        p=src/r['path'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==r['bytes']and sha(p.read_bytes())==r['sha256']
def derive(src,bark):
    check(src);f={p.name:p.read_text()for p in(src/'Source').glob('*.py')};assert len(f)==8
    f['bark_field_e4.py']=bark
    g=f['root_ground.py']
    g=once(g,"TAU=2*math.pi","TAU=2*math.pi\nROOT_AZ=(.09946708240298374,.8712604569008027,1.701495527221998,2.4056841787618013,3.2376305097664604,4.066758154401394,4.54806349580111,5.336686424118972)")
    g=once(g,"return -.024+a*(.035*math.sin(1.51*x+.72*y)*math.cos(.96*y-.44*x)+.017*math.sin(3.7*x-2.8*y)+.006*math.sin(8.7*x+4.1*y))","z=-.024+a*(.041*math.sin(1.51*x+.72*y)*math.cos(.96*y-.44*x)+.018*math.sin(3.7*x-2.8*y)+.008*math.sin(8.7*x+4.1*y))\n    # Irregular localized earth around actual load-bearing root directions, no artificial circle.\n    th=math.atan2(y,x);r0=0.\n    for j,b in enumerate(ROOT_AZ):\n        u=(th-b+math.pi)%TAU-math.pi;long=d*math.cos(u);lat=d*math.sin(u)\n        if long>0:r0+=(.021+.011*math.sin(j*2.41+.7))*math.exp(-((long-.67)/.44)**2-(lat/(.17+.036*math.sin(j)))**2)\n    return z+r0*step(d/.35)")
    g=once(g,"if b.role!='root':continue\n        ox,oy,oz=P.xyz(b.id);ang=b.azimuth;","if b.role!='root':continue\n        assert key=='eucalyptus' and 26<=b.id<=33 and abs(b.azimuth-ROOT_AZ[b.id-26])<1e-12\n        ox,oy,oz=P.xyz(b.id);ang=b.azimuth;")
    g=once(g,"above=rr*(.42+.12*math.sin(math.pi*t))*(1-step((t-.43)/.47))-(.023+(.110 if trop else .035)*step((t-.69)/.31))*step((t-.52)/.48)","above=rr*(.23+.07*math.sin(math.pi*t))*(1-step((t-.16)/.28))-(.047+.098*step((t-.62)/.38))*step((t-.25)/.39)")
    g=once(g,"[i*.12 for i in range(-32,33)]","[i*.09 for i in range(-43,44)]")
    g=once(g,"rr=b.r0*(1-(j+t)/(len(b.points)-1))**1.42+b.r1","u0=(j+t)/(len(b.points)-1);rr=(b.r0*(1-u0)**1.42+b.r1)*(1+.65*(1-step(u0/.50)))")
    g=once(g,"for j in range(1650 if trop else 2150):\n        d=10.8*math.sqrt(rng.random());a=rng.uniform(0,TAU);x=d*math.cos(a);y=d*math.sin(a)","for j in range(2040):\n        d=(.72+2.9*math.sqrt(rng.random()))if j<520 else 10.8*math.sqrt(rng.random());a=rng.uniform(0,TAU);x=d*math.cos(a);y=d*math.sin(a)")
    g=once(g,"for j in range(470 if trop else 790):\n        d=3.9*math.sqrt(rng.random());a=rng.uniform(0,TAU);x=d*math.cos(a);y=d*math.sin(a)","for j in range(1140):\n        d=(.60+2.05*math.sqrt(rng.random()))if j<730 else 4.8*math.sqrt(rng.random());a=rng.uniform(0,TAU);x=d*math.cos(a);y=d*math.sin(a)\n        # Leaf-wash pockets rather than uniform dry isolated specks.\n        if j<730 and math.sin(3.2*x-2.1*y)+math.cos(1.7*x+2.9*y)<-.26:continue")
    g=once(g,"L=rng.uniform(.045,.15)if trop else rng.uniform(.014,.035);W=L*rng.uniform(.075,.15)if trop else rng.uniform(.00032,.00072)","L=rng.uniform(.073,.145);W=L*rng.uniform(.14,.23)")
    g=once(g,"(.045,.032,.020,1)),(.43,(.076,.058,.036,1)),(.60,(.12,.109,.052,1)),(.82,(.19,.22,.093,1))","(.023,.016,.011,1)),(.43,(.048,.035,.022,1)),(.60,(.087,.065,.035,1)),(.82,(.125,.137,.057,1))")
    g=once(g,"((.123,.081,.041,1),(.19,.121,.058,1),(.12,.107,.057,1))","((.109,.072,.037,1),(.184,.111,.053,1),(.104,.103,.047,1))")
    # Source proof: actual root tips remain buried and only localized shoulders
    # above true triangulated terrain; long root paths are mostly underground.
    g=once(g,"report.append(dict(id=b.id,reach_m=math.hypot(*b.points[-1][:2]),max_tip_above_grade_m=max(gaps),high_shoulder_above_grade_m=max_emerge))","visible=[]\n        for j in range(q['rings']):\n            pts=q['world'][j*ss:(j+1)*ss]\n            if max(p[2]-rasterz(p[0],p[1])[1]for p in pts)>.015:visible.append(j/(q['rings']-1))\n        assert visible and max(visible)<.68,(b.id,visible)\n        report.append(dict(id=b.id,reach_m=math.hypot(*b.points[-1][:2]),max_tip_above_grade_m=max(gaps),high_shoulder_above_grade_m=max_emerge,last_exposed_root_fraction=max(visible)))")
    f['root_ground.py']=g
    w=f['continuity_wood.py'];w=once(w,'import bark_field_e3 as BF','import bark_field_e4 as BF')
    w=once(w,"S=40 if trop else 32","S=64 if trop else 32")
    w=once(w,"h=max(0.,r['p'][2]);w=(1-step(h/(1.42 if trop else .58)))\n        ribs=sum(max(0.,1-angdist(theta,a)/.42)**2 for a in angles)\n        flare=1+w*((.105 if trop else .16)+(.17 if trop else .19)*min(1.,ribs))","h=max(0.,r['p'][2]);w=(1-step(h/1.16))\n        # Actual root-directed ridges are part of this one shared bole surface.\n        # Their depths, angular spread and heights differ for each living root.\n        ribs=0.\n        for j,a in enumerate(angles):\n            height= .83+.27*(.5+.5*math.sin(j*1.71+.4));fade=1-step(h/height)\n            width=.30+.09*(.5+.5*math.sin(j*1.94))+.13*w\n            strength=.26+.13*(.5+.5*math.sin(j*2.29+.8))\n            ribs+=strength*fade*max(0.,1-angdist(theta,a)/width)**1.70\n        flare=1+.055*w+ribs")
    w=once(w,"tex,labels=BF.field_atlas(R[-1]['s'],seeds,sheets)\n        atlas_check=BF.field_proof(R[-1]['s'],seeds,sheets,tex,labels)","tex,tex2,labels,stat=BF.atlas4(R[-1]['s'],seeds,sheets)\n        atlas_check=BF.field_proof(R[-1]['s'],seeds,sheets,tex,tex2,labels,stat)")
    w=once(w,"_,p0,_=BF.classify(sr,ang,seeds,sheets)","_,p0,_,_,_=BF.classify(sr,ang,seeds,sheets)")
    w=once(w,"field=dict(tex=tex,proof=atlas_check)","field=dict(tex=tex,tex2=tex2,proof=atlas_check)")
    w=once(w,"rs=40 if kind=='eucalyptus' else 32","rs=64 if kind=='eucalyptus' else 32")
    w=once(w,"collar=1+(.22 if b.role=='root' else .31)","collar=1+(.34 if b.role=='root' else .31)")
    w=once(w,"if b.role=='root':d=(d[0],d[1],d[2]*(.78 if kind=='eucalyptus' else .72))","if b.role=='root':\n                breadth=1+(.66+.22*math.sin(b.id*1.83))*(1-step(t/.52))\n                d=(d[0]*breadth,d[1]*breadth,d[2]*(.61+.12*step(t/.75)))")
    w=once(w,"BF.source_uv(B['rings'],40,B['rings'][-1]['s'])","BF.source_uv(B['rings'],64,B['rings'][-1]['s'])")
    w=once(w,"o['strip_clock_offset']=r['phase']*365.;o['actual_longitudinal_peel']=True","o['strip_clock_offset']=r['phase']*365.;o['actual_longitudinal_peel']=True\n        floatattr(o.data,'peel_lip',r['lip']);floatattr(o.data,'peel_phase',[r['phase']]*len(r['full']));vecattr(o.data,'bark_rest_position',r['full'])")
    w=once(w,"Embedded matched shaft and same bark field; no duplicated outer collar. Not Boolean-fused.","Root-directed ribs on the continuous bole plus broad buried overlap shoulders; no separate sleeve, not Boolean-fused.")
    f['continuity_wood.py']=w
    v=f['verify_continuity.py'];v=once(v,"import bark_field_e3 as BF","import bark_field_e4 as BF")
    v=once(v,"sides=40 if key==\"eucalyptus\" else 32","sides=64 if key==\"eucalyptus\" else 32")
    v=once(v,"Embedded matched shaft and same bark field; no duplicated outer collar. Not Boolean-fused.","Root-directed ribs on the continuous bole plus broad buried overlap shoulders; no separate sleeve, not Boolean-fused.")
    v=once(v,"assert BF.verify_image(bpy,B,trunk.data.materials[0])==B['bark_field']['proof']['atlas_bytes_sha256']","assert BF.verify_image(bpy,B,trunk.data.materials[0])==[B['bark_field']['proof']['primary_atlas_bytes_sha256'],B['bark_field']['proof']['neighbour_atlas_bytes_sha256']]")
    v=once(v,"assert abs(float(o[\"strip_clock_offset\"])-b[\"phase\"]*365)<1e-7","assert abs(float(o[\"strip_clock_offset\"])-b[\"phase\"]*365)<1e-7\n        assert all(f32(a.value)==f32(z)for a,z in zip(o.data.attributes['peel_lip'].data,b['lip']))\n        assert all(f32(a.value)==f32(b['phase'])for a in o.data.attributes['peel_phase'].data)\n        assert all(exact_vec(a.vector,z)for a,z in zip(o.data.attributes['bark_rest_position'].data,b['full']))")
    f['verify_continuity.py']=v
    b=f['build_tree.py'];b=once(b,"Rainbow Eucalyptus E3 | Irregular peeling cork and naturally planted roots","Rainbow Eucalyptus E4 | Weathered living cork and buried rib shoulders")
    f['build_tree.py']=b
    for n,s in f.items():ast.parse(s,n)
    return f
def module(n,s):
    m=types.ModuleType(n);sys.modules[n]=m;exec(compile(s,n+'.py','exec'),m.__dict__);return m
def prove(src,f):
    old={p.name:p.read_text()for p in(src/'Source').glob('*.py')}
    assert all(f[n]==old[n]for n in ('architecture.py','crown_modules.py','reopen_native.py','bark_field_e3.py'))
    module('bark_field_e3',old['bark_field_e3.py'])
    module('root_ground',old['root_ground.py']);A0=module('old_architecture',old['architecture.py']);O=A0.build('eucalyptus');W0=module('old_wood',old['continuity_wood.py']);B0=W0.blueprint(O,'eucalyptus')
    module('bark_field_e4',f['bark_field_e4.py']);G=module('root_ground',f['root_ground.py']);A=module('architecture',f['architecture.py']);P=A.build('eucalyptus');W=module('continuity_wood',f['continuity_wood.py'])
    changed=[]
    for x,y in zip(O.axes,P.axes):
        d0=dataclasses.asdict(x);d1=dataclasses.asdict(y)
        if x.role=='root':
            assert all(d0[k]==d1[k]for k in d0 if k!='points');changed.append(x.id)
        else:assert d0==d1
    assert len(O.axes)==len(P.axes)==1336 and changed==list(range(26,34))and P.main==O.main
    B=W.blueprint(P,'eucalyptus');assert B['rings']==B0['rings'] and len(B['ribbons'])==48 and len(B['full'])==64*336
    assert [(r['patch_id'],r['phase'])for r in B0['ribbons']]==[(r['patch_id'],r['phase'])for r in B['ribbons']]
    p0={};p1={};q=G.terrain_blueprint(P,'eucalyptus');root={}
    for b in P.axes:
        if not W.integrated_support(P,b):continue
        a=W0.branch_geometry(O,'eucalyptus',B0,O.axes[b.id],p0.get(b.parent));z=W.branch_geometry(P,'eucalyptus',B,b,p1.get(b.parent));p0[b.id]=a;p1[b.id]=z
        if b.role!='root':assert a['full']==z['full'] and a['thin']==z['thin']and a['faces']==z['faces']
        else:root[b.id]=z
    q['root_geo']=root;contact=G.contact_proof(P,'eucalyptus',q)
    age_observations=[]
    for age in P.ages[1:]:
        high=-1.
        for b in P.axes:
            if b.role!='root':continue
            Q=root[b.id];o=P.xyz(b.id);N=Q['sides'];growth=A.e((age-b.birth)/b.extension);x=min(1,age/27.5);gain=x*(.60+.40*x)
            for thin,full in zip(Q['thin'][-N:],Q['full'][-N:]):
                p=[o[i]+growth*(thin[i]*(1-gain)+full[i]*gain)for i in range(3)];high=max(high,p[2]-G.grade(*p[:2]))
        assert high<-.010,(age,high);age_observations.append(dict(age=age,max_root_tip_above_true_grade_m=high))
    assert len(p1)==122
    return dict(scope='E4 pure source geometry/material fields only, actual native/visual approval not claimed.',parent_source_manifest=PIN,all_nonroot_axis_rows_exact=True,changed_root_ids=changed,actual_same_26_leader_centrelines=True,unchanged_nonroot_proximal_mesh_shapes=114,old_E3_actual_peel_local_clocks_all_48_exact=True,actual_closed_bole=B['report'],actual_root_contact=contact,growing_root_contact=age_observations,ground_vertices=len(q['ground'][0]),grass_quads=len(q['grass'][1]),litter_actual_quads=len(q['litter'][1])),P.ledger()
def stage(src,out,f,proof,ledger):
    assert not out.exists()and not out.is_symlink();out.mkdir(mode=0o700);(out/'Source').mkdir();(out/'checks').mkdir()
    def write(p,s):
        with(out/p).open('x')as z:z.write(s)
    for n,s in f.items():write('Source/'+n,s)
    write('checks/wood-genome-final.json',json.dumps(ledger,indent=1)+'\n');write('checks/structural-source-proof.json',json.dumps(proof,sort_keys=True,indent=2)+'\n')
    q=json.loads((src/'checks/close-review-plan.json').read_text());q['scope']='Single future exact f261 matched optical review only after independently verified native E4 clean master';q['accept']='Natural color/weathering within and between irregular bark patches, a real attached feathered thin old peel lip, genuine integrated low root-directed bole ribs and buried root shoulders, damp uneven organic soil and leaf litter. E3 actual view failed; no new full-film production without actual optics.'
    q['comparison']='Exact actual E2 and E3 f261 prior camera, 432x832, 16 CPU OIDN, +.95 EV film-only; first E4 same view.'
    write('checks/close-review-plan.json',json.dumps(q,sort_keys=True,indent=2)+'\n')
    write('README.md','# E4 Rainbow Eucalyptus · weathered living cork and buried ribs\nAdditive exact E3 source; old masters untouched. E3 actual matched scout art was held. Dual true local phase pigments with mottled oxidation and torn-edge gradual mixture, physical partly attached asymmetrical old skin, higher resolution root-directed integrated shared bole ridges, broader lower buried root shoulders and actual damp soil/leaf litter. Same original 1,336 axes, all nonroot source rows/branch shape geometry/crown/organs/cameras/clocks, 48 original peeling offsets, tropical evergreen biology. Root/trunk overlaps are not Boolean welded. Pure source evidence only; no native scene or art acceptance yet. Botanical photo/morphology references NParks E. deglupta and Heritage Tree HT2003-53; Cernusak New Phytologist 2025 fig.1 (Cairns Botanic Gardens specimen), DOI10.1111/nph.20459. Source is original procedural artwork, no copied photo texture.\n')
    rows=[]
    for q in sorted(out.rglob('*')):
        if q.is_file():rows.append(dict(path=str(q.relative_to(out)),bytes=q.stat().st_size,sha256=sha(q.read_bytes())))
    m=json.dumps(dict(species='rainbow-eucalyptus',phase='revision-e4',parent_source_sha=PIN,scope='E4 structural art source-only candidate',paths=rows),indent=2,sort_keys=True)+'\n';write('checks/source-checkpoint.json',m);return sha(m.encode())
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('bark',type=Path);p.add_argument('--stage',action='store_true');a=p.parse_args();f=derive(SRC,a.bark.read_text());q,z=prove(SRC,f)
    if a.stage:print('STAGED',OUT,stage(SRC,OUT,f,q,z))
    print(json.dumps(q,sort_keys=True,indent=2))
