"""Derive exact additive E3/D5 source closures from E2/D4, never launches native. Default dry-run."""
from pathlib import Path
import argparse,sys,json,hashlib,types,ast,time,dataclasses,math
BASE=Path('/workspace/shared/rare-trees-dec25')
PIN={'eucalyptus':('rainbow-eucalyptus','revision-e2','revision-e3','7734169655018ee2fe2c41344c546da61c4227d5a44588698386dda77d38d7f9'),
     'spruce':('colorado-blue-spruce','revision-d4','revision-d5','467bb9a3db48d760bdeed8b6c7c40d1f743298cfb8b57ee7563f74fa06960478')}
def sha(a):return hashlib.sha256(a).hexdigest()
def once(s,a,b):assert s.count(a)==1,a;return s.replace(a,b)
def parent(base,key):
    slug,rev,new,pin=PIN[key];p=base/slug/rev;m=p/'checks/source-checkpoint.json';assert sha(m.read_bytes())==pin
    rows=json.loads(m.read_bytes())['paths'];assert len(rows)==10
    for r in rows:
        v=p/r['path'];assert not v.is_symlink() and v.is_file() and v.stat().st_size==r['bytes'] and sha(v.read_bytes())==r['sha256'],r
    return p
def derive(base,key,ground,bark):
    p=parent(base,key);f={q.name:q.read_text()for q in (p/'Source').glob('*.py')};assert len(f)==6
    f['root_ground.py']=ground
    f['architecture.py']=once(f['architecture.py']," return {'spruce':spruce,'eucalyptus':eucalyptus}[key]()"," from root_ground import roots\n return roots({'spruce':spruce,'eucalyptus':eucalyptus}[key](),key)")
    t=f['build_tree.py'];i=t.index('def terrain():');j=t.index('def light(',i)
    t=t[:i]+"from root_ground import install_terrain\ninstall_terrain(P,K,yard,mesh,material,ramp)\n"+t[j:]
    if key=='eucalyptus':
        t=once(t,"Rainbow Eucalyptus E2 | Continuous living shoulders","Rainbow Eucalyptus E3 | Irregular peeling cork and naturally planted roots")
        f['bark_field_e3.py']=bark
    else:t=once(t,"TITLE='Rainbow Eucalyptus","TITLE='Rainbow Eucalyptus") if False else t
    f['build_tree.py']=t
    w=f['continuity_wood.py']
    w=once(w,"flare=1+w*((.28 if trop else .38)+(.16 if trop else .21)*min(1.,ribs))","flare=1+w*((.105 if trop else .16)+(.17 if trop else .19)*min(1.,ribs))")
    w=once(w,"r=(1-t)*b.r0+t*b.r1","r=(1-t)*b.r0+t*b.r1\n        if b.role=='root':r=b.r0*(1-t)**1.42+t*b.r1")
    w=once(w,"collar=1+(.42 if b.role=='root' else .31)","collar=1+(.22 if b.role=='root' else .31)")
    w=once(w,"if b.role=='root':collar*=1+.10*(1-step(t/.72))","if b.role=='root':collar*=1+.045*(1-step(t/.72))")
    w=once(w,"V.append(add(p,d));T.append(add(p,mul(d,.018)));wp=add(origin,V[-1]);world.append(wp);phase.append(surface_phase(wp))","if b.role=='root':d=(d[0],d[1],d[2]*(.78 if kind=='eucalyptus' else .72))\n            V.append(add(p,d));T.append(add(p,mul(d,.018)));wp=add(origin,V[-1]);world.append(wp);phase.append(surface_phase(wp))")
    if key=='eucalyptus':
        w=once(w,"TAU=2*math.pi","TAU=2*math.pi\nimport bark_field_e3 as BF\nimport numpy as np")
        w=once(w,"O.append(r['owner']);A.append(phase(r['s'],a))","O.append(r['owner']);A.append(.5)")
        i=w.index('    ribbons=[]\n    if trop:');j=w.index('\ndef integrated_support',i)
        w=w[:i]+'''    ribbons=[];field=None;atlas_check=None
    if trop:
        seeds,sheets=BF.seed_plan(R[-1]['s'],patch)
        tex,labels=BF.field_atlas(R[-1]['s'],seeds,sheets)
        atlas_check=BF.field_proof(R[-1]['s'],seeds,sheets,tex,labels)
        del labels
        sr=np.asarray([r['s']for r in R])[:,None];ang=np.arange(S)[None,:]*TAU/S
        _,p0,_=BF.classify(sr,ang,seeds,sheets);A=p0.reshape(-1).tolist()
        ribbons=BF.new_ribbons(R,V,S,seeds,sheets)
        field=dict(tex=tex,proof=atlas_check)
    result=dict(full=V,thin=B,faces=F,owner=O,phase=A,rings=R,ribbons=ribbons,report=dict(rings=len(R),vertices=len(V),faces=len(F),edges=len(edge),boundary_edges=0,internal_annual_caps=0,leader_axis_ids=len(set(O)),basal_root_dirs=len(roots),patches=atlas_check['actual_visible_patch_ids']if trop else 0,actual_peeling_mesh_count=len(ribbons),geometry_sha256=digest([V,F,O,A]),existing_leader_chain=P.main.copy()))
    if trop:result['bark_field']=field;result['report']['irregular_bark_field']=atlas_check
    return result
'''+w[j:]
        w=once(w,"return dict(full=V,thin=T,faces=Fa,phase=phase,world=world,centers=center,sides=S,rings=N,parent_surface_radius=host_r)","result=dict(full=V,thin=T,faces=Fa,phase=phase,world=world,centers=center,sides=S,rings=N,parent_surface_radius=host_r)\n    if kind=='eucalyptus':\n        uv=BF.projected_uv(RR,world,candidates)\n        if continuation and previous is not None:uv[:S]=previous['uv'][-S:]\n        result['uv']=uv\n    return result")
        i=w.index('    if trop:\n        bm,g,p=material(');j=w.index('    else:bm=BM;flake=None',i)
        w=w[:i]+"    if trop:bm,flake=BF.material_field(bpy,B,material,ramp,driver,VA,VD)\n"+w[j:]
        w=once(w,"shape(trunk,B['full'],B['thin']);hook(trunk,B['owner']);","if trop:BF.uv_install(trunk.data,BF.source_uv(B['rings'],40,B['rings'][-1]['s']))\n    shape(trunk,B['full'],B['thin']);hook(trunk,B['owner']);")
        w=once(w,"vecattr(o.data,'bark_rest_position',Q['world'])","vecattr(o.data,'bark_rest_position',Q['world'])\n        if trop:BF.uv_install(o.data,Q['uv'])")
        w=once(w,"o.data.materials[0]=bm;floatattr(o.data,'local_bark_phase',ph);vecattr(o.data,'bark_rest_position',world)","o.data.materials[0]=bm;floatattr(o.data,'local_bark_phase',ph);vecattr(o.data,'bark_rest_position',world)\n            BF.uv_install(o.data,BF.projected_uv(B['rings'],world))")
    f['continuity_wood.py']=w
    v=f['verify_continuity.py'];v=once(v,"from continuity_wood import blueprint, integrated_support, branch_geometry","from continuity_wood import blueprint, integrated_support, branch_geometry\nfrom root_ground import verify_terrain")
    v=once(v,"    phases=[];mx=","    planted_proof=verify_terrain(bpy,P,key,B,branch_geometry)\n    phases=[];mx=")
    v=once(v,"return dict(static_blueprint=B[\"report\"],actual_closed_native_mesh=True","return dict(static_blueprint=B[\"report\"],actual_reopened_root_terrain=planted_proof,actual_closed_native_mesh=True")
    if key=='eucalyptus':
        v=once(v,"from root_ground import verify_terrain","from root_ground import verify_terrain\nimport bark_field_e3 as BF")
        v=once(v,"    assert len(trunk.data.shape_keys.key_blocks)==2","    assert BF.verify_image(bpy,B,trunk.data.materials[0])==B['bark_field']['proof']['atlas_bytes_sha256']\n    BF.uv_verify(trunk.data,BF.source_uv(R,sides,R[-1]['s']))\n    assert len(trunk.data.shape_keys.key_blocks)==2")
        v=once(v,"        assert o.data.materials[0]==trunk.data.materials[0]","        assert o.data.materials[0]==trunk.data.materials[0]\n        BF.uv_verify(o.data,q['uv'])")
        v=once(v,"and 'bark_rest_position' in o.data.attributes for o in scars)","and 'bark_rest_position' in o.data.attributes for o in scars)\n        for o in scars:\n            origin=P.xyz(int(o.parent['native_axis_id']));world=[tuple(x+y for x,y in zip(origin,v.co))for v in o.data.shape_keys.key_blocks[-1].data]\n            BF.uv_verify(o.data,BF.projected_uv(R,world))")
        v=once(v,"        assert all(tuple(f.vertices)==tuple(z)for f,z in zip(o.data.polygons,b[\"faces\"]))","        assert all(tuple(f.vertices)==tuple(z)for f,z in zip(o.data.polygons,b[\"faces\"]))\n        e=collections.Counter(tuple(sorted((a,z)))for f in b['faces']for a,z in zip(f,f[1:]+f[:1]));assert all(k==2 for k in e.values()) and len(e)==len(o.data.edges)")
    f['verify_continuity.py']=v
    for n,s in f.items():ast.parse(s,n)
    return f
def module(n,s):
    m=types.ModuleType(n);sys.modules[n]=m;exec(compile(s,n+'.py','exec'),m.__dict__);return m
def proof(base,key,files):
    p=parent(base,key);old=module('old_architecture',(p/'Source/architecture.py').read_text());G=module('root_ground',files['root_ground.py'])
    if key=='eucalyptus':module('bark_field_e3',files['bark_field_e3.py'])
    a=module('architecture',files['architecture.py']);w=module('continuity_wood',files['continuity_wood.py']);c=module('crown_modules',files['crown_modules.py'])
    P=a.build(key);O=old.build(key);assert P.main==O.main and len(P.axes)==len(O.axes)
    changed=[];organs=0
    for x,y in zip(O.axes,P.axes):
        d0=dataclasses.asdict(x);d1=dataclasses.asdict(y)
        if x.role=='root':
            assert all(d0[k]==d1[k]for k in d0 if k not in ('points','r0','r1'));changed.append(x.id)
        else:assert d0==d1,(x.id,x.role)
    assert len(changed)==(8 if key=='eucalyptus' else 7)
    z=P.ledger();oz=O.ledger()
    for x,y in zip(z['age_witnesses'],oz['age_witnesses']):
        assert all(x[k]==y[k]for k in x if k not in ('root_extent_m','crown_vertical_extent_m')),(x,y)
    B=w.blueprint(P,key);q=G.terrain_blueprint(P,key);q['root_geo']={b.id:w.branch_geometry(P,key,B,b)for b in P.axes if b.role=='root'}
    contact=G.contact_proof(P,key,q)
    # All old non-root source support shapes survive except existing bole/root's new moderate blend
    # and bark phase coordinates (visual field only); prior whorls/canopy/foliage/clock source unchanged.
    if key=='eucalyptus':
        old_wood=module('old_continuity_wood',(p/'Source/continuity_wood.py').read_text());old_b=old_wood.blueprint(O,key)
        assert len(B['ribbons'])==48 and B['report']['actual_peeling_mesh_count']==48
        assert [(r['patch_id'],r['phase'])for r in old_b['ribbons']]==[(r['patch_id'],r['phase'])for r in B['ribbons']]
    # Static evaluated radial/axial growth witness (wind-free); actual readback uses native transforms and terrain raycast.
    early=[]
    for age in P.ages[1:]:
        m0=-1.
        for b in P.axes:
            if b.role!='root':continue
            R=q['root_geo'][b.id];orig=P.xyz(b.id);N=R['sides'];growth=a.e((age-b.birth)/b.extension);x=min(1,age/(27.5 if key=='eucalyptus' else 34.2));gain=x*(.60+.40*x)
            for thin,full in zip(R['thin'][-N:],R['full'][-N:]):
                d=[orig[i]+growth*(thin[i]*(1-gain)+full[i]*gain)for i in range(3)];m0=max(m0,d[2]-G.grade(*d[:2]))
        assert m0<-.010,(age,m0);early.append(dict(age=age,max_root_tip_above_analytic_grade_m=m0))
    return dict(scope='Pure geometry and field evidence only; no native author, reopen or rendered pixels.',exact_parent_manifest_sha256=PIN[key][3],stable_axes=len(P.axes),changed_root_ids=changed,all_nonroot_rows_exact=True,clock_and_crown_source_exact_except_ground_material=True,actual_root_tip_contact=contact,source_growing_root_tip_contacts=early,ground_vertices=len(q['ground'][0]),grass_actual_quads=len(q['grass'][1]),litter_actual_quads=len(q['litter'][1]),bole=B['report']),z
def stage(base,key,files,check,ledger):
    p=parent(base,key);slug,rev,new,pin=PIN[key];out=base/slug/new
    assert not out.exists() and not out.is_symlink();out.mkdir(mode=0o700);(out/'Source').mkdir();(out/'checks').mkdir()
    def write(name,data):
        q=out/name
        with q.open('x')as f:f.write(data)
    for n,s in files.items():write('Source/'+n,s)
    write('checks/wood-genome-final.json',json.dumps(ledger,indent=1)+'\n');write('checks/structural-source-proof.json',json.dumps(check,indent=2,sort_keys=True)+'\n')
    plan=json.loads((p/'checks/close-review-plan.json').read_text());plan['accept']='Real ground contact: tapered curving roots disappear beneath irregular actual soil; no plastic vertical bark strips or block-step color edges; actual clear close optics and previous grounded portrait before acceptance.'
    plan['scope']='SOURCE ONLY, one future native scout per authorized scope'
    if key=='eucalyptus':plan['peel']['camera']='Same original matched f261 lower bole/grade camera first; then one actual local sheet curl phase before/after as separate authorized scope. Jagged natural irregular interlocking patches, dry sheets, real grain. No fresh bulk render.'
    write('checks/close-review-plan.json',json.dumps(plan,sort_keys=True,indent=2)+'\n')
    write('README.md',f'# {slug} {new}\nAdditive exact {rev} source. Root IDs/clocks remain intact; non-root ancestry/crown/cameras/phenology unchanged. Native author/reopen/optics are NOT YET RUN. Eucalyptus bark field is generated, not copied from a photo. Botanical references: NParks E. deglupta species and Heritage Trees HT2003-53; PROSEA E. deglupta; Cernusak New Phytologist 246:416–418 (2025), DOI 10.1111/nph.20459, actual Cairns tree photograph; IUCN Global Tree Assessment specimen photos. Real morphology inspiration, not exact individual measurements.\n')
    paths=[]
    for q in sorted(out.rglob('*')):
        if q.is_file():paths.append(dict(path=str(q.relative_to(out)),bytes=q.stat().st_size,sha256=sha(q.read_bytes())))
    write('checks/source-checkpoint.json',json.dumps(dict(species=slug,phase=new,parent_source_sha=pin,scope='source-only E3 or D5 structural art candidate',paths=paths),indent=2,sort_keys=True)+'\n')
    return out,sha((out/'checks/source-checkpoint.json').read_bytes())
def main():
    q=argparse.ArgumentParser();q.add_argument('key',choices=PIN);q.add_argument('ground',type=Path);q.add_argument('bark',type=Path);q.add_argument('--stage',action='store_true');x=q.parse_args()
    f=derive(BASE,x.key,x.ground.read_text(),x.bark.read_text());checked,ledger=proof(BASE,x.key,f)
    if x.stage:print('STAGED',*stage(BASE,x.key,f,checked,ledger))
    print(json.dumps(checked,indent=2,sort_keys=True))
if __name__=='__main__':main()
