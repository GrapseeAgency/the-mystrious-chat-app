"""D5.1 source-only derivation from exact sealed D5, no Blender launch.
Adds bark attributes and shader graph; all previous geometry/roots/crown/clocks remain untouched.
"""
from pathlib import Path
import sys,hashlib,json,types,ast,dataclasses,argparse
BASE=Path('/workspace/shared/rare-trees-dec25');SRC=BASE/'colorado-blue-spruce/revision-d5';OUT=BASE/'colorado-blue-spruce/revision-d5-1'
PIN='54d5828cd1a1228b4e25690cb02a647390b131036137b350d7efcbec75d8dd6b'
def sha(a):return hashlib.sha256(a).hexdigest()
def once(s,a,b):assert s.count(a)==1,a;return s.replace(a,b)
def check(src):
    m=src/'checks/source-checkpoint.json';assert sha(m.read_bytes())==PIN;rows=json.loads(m.read_text())['paths'];assert len(rows)==11
    for r in rows:
        p=src/r['path'];assert not p.is_symlink()and p.is_file()and p.stat().st_size==r['bytes']and sha(p.read_bytes())==r['sha256'],r
def derive(src,mod):
    check(src);F={p.name:p.read_text()for p in (src/'Source').glob('*.py')};assert len(F)==7
    F['spruce_bark_maturity.py']=mod;c=F['crown_modules.py']
    c=once(c,' native_twig_length:float=0.',' native_twig_length:float=0.\n bark_radii:list=field(default_factory=list)\n bark_centers:list=field(default_factory=list)')
    c=once(c,'for i in range(sides):self.vertices.append(add(p,mul(ring(v,w,i*T/sides),r)))','for i in range(sides):self.vertices.append(add(p,mul(ring(v,w,i*T/sides),r)));self.bark_radii.append(r);self.bark_centers.append(p)')
    c=once(c,'for k in range(4):self.vertices.append(add(p,mul(ring(v,w,.77+k*T/4),q)))','for k in range(4):self.vertices.append(add(p,mul(ring(v,w,.77+k*T/4),q)));self.bark_radii.append(0.);self.bark_centers.append(p)')
    c=once(c,'d=(k-2)/2;self.vertices.append(add(add(cent,mul(v,half*d)),mul(w,L*.026*(1-d*d)*math.sin(math.pi*t))))','d=(k-2)/2;self.vertices.append(add(add(cent,mul(v,half*d)),mul(w,L*.026*(1-d*d)*math.sin(math.pi*t))));self.bark_radii.append(0.);self.bark_centers.append(cent)')
    F['crown_modules.py']=c
    b=F['build_tree.py'];b=once(b,'from architecture import build,e','from architecture import build,e\nimport spruce_bark_maturity as SB')
    b=once(b,'Colorado Blue Spruce D4 | Continuous living whorls','Colorado Blue Spruce D5.1 | Locally maturing living bark')
    a=b.index('def bark():');e=b.index('BM=bark()',a);b=b[:a]+"def bark():\n return SB.make_material(bpy,material,driver,VA,ramp)\n"+b[e:]
    b=once(b,' V=[];T=[];A=[]\n for j in range(N):',' V=[];T=[];A=[];bark_centers=[]\n for j in range(N):')
    b=once(b,'V.append(tuple(p+qv));T.append(tuple(p+qv*.018));A.append(b)','V.append(tuple(p+qv));T.append(tuple(p+qv*.018));A.append(b);bark_centers.append(tuple(p))')
    b=once(b,"floatattr(o.data,'bark_stage',[1. if b.role in ('leader','root') else (.70 if b.role in ('whorl arm','lateral scaffold')else .12)]*len(V))","floatattr(o.data,'bark_stage',[1. if b.role in ('leader','root') else (.70 if b.role in ('whorl arm','lateral scaffold')else .12)]*len(V))\n SB.put(o.data,SB.fields_tube(P,b,V,bark_centers,N,sides),floatattr,vecattr)")
    b=once(b,"floatattr(o.data,'bark_stage',[.22]*len(template.vertices));o.location=(1200,1200,1200);o.hide_render=True;o.hide_viewport=True","floatattr(o.data,'bark_stage',[.22]*len(template.vertices));o.location=(1200,1200,1200);o.hide_render=True;o.hide_viewport=True\n SB.put(o.data,SB.fields_template(template),floatattr,vecattr)")
    b=once(b,"o['shared_distal_site_owner']=b.id;o['shared_distal_site_index']=i;o['shared_distal_template_variant']=variant","o['shared_distal_site_owner']=b.id;o['shared_distal_site_index']=i;o['shared_distal_template_variant']=variant\n  o[SB.CLOCK_PROP]=start")
    F['build_tree.py']=b
    w=F['continuity_wood.py'];w=once(w,'TAU=2*math.pi','TAU=2*math.pi\nimport spruce_bark_maturity as SB')
    w=once(w,"floatattr(trunk.data,'bark_stage',[1.]*len(B['full']));floatattr(trunk.data,'local_bark_phase',B['phase']);vecattr(trunk.data,'bark_rest_position',B['full'])","floatattr(trunk.data,'bark_stage',[1.]*len(B['full']));floatattr(trunk.data,'local_bark_phase',B['phase']);vecattr(trunk.data,'bark_rest_position',B['full'])\n    if not trop:SB.put(trunk.data,SB.fields_trunk(P,B),floatattr,vecattr)")
    w=once(w,"vecattr(o.data,'bark_rest_position',Q['world'])","vecattr(o.data,'bark_rest_position',Q['world'])\n        if not trop:SB.put(o.data,SB.fields_support(P,b,Q,b.parent in previous),floatattr,vecattr)")
    F['continuity_wood.py']=w
    v=F['verify_continuity.py'];v=once(v,'from root_ground import verify_terrain','from root_ground import verify_terrain\nimport spruce_bark_maturity as SB')
    v=once(v,'    assert len(trunk.data.shape_keys.key_blocks)==2','    SB.check_rows(trunk.data,SB.fields_trunk(P,B))\n    assert len(trunk.data.shape_keys.key_blocks)==2')
    v=once(v,"        assert o.data.materials[0]==trunk.data.materials[0]","        assert o.data.materials[0]==trunk.data.materials[0]\n        SB.check_rows(o.data,SB.fields_support(P,b,q,b.parent in prior))")
    v=once(v,"    planted_proof=verify_terrain(bpy,P,key,B,branch_geometry)","    planted_proof=verify_terrain(bpy,P,key,B,branch_geometry)\n    skin_proof=SB.verify_other_skin(bpy,P,C,trunk,by)")
    v=once(v,'        phases.append(row)','        if f in (43,85,241,423):row["D5.1_actual_live_skin_radius_and_age"]=SB.native_pose_measure(bpy,P,B,trunk,by,prior,rig,dg,age)\n        phases.append(row)')
    v=once(v,'actual_reopened_root_terrain=planted_proof,actual_closed_native_mesh=True','actual_reopened_root_terrain=planted_proof,local_skin_age_and_radius=skin_proof,actual_closed_native_mesh=True')
    F['verify_continuity.py']=v
    for n,s in F.items():ast.parse(s,n)
    return F
def mload(n,s):
    m=types.ModuleType(n);sys.modules[n]=m;exec(compile(s,n+'.py','exec'),m.__dict__);return m
def prove(src,F):
    old={p.name:p.read_text()for p in (src/'Source').glob('*.py')}
    assert all(F[n]==old[n]for n in ('architecture.py','root_ground.py','reopen_native.py'))
    # Source geometry AST exact, not geometry hashes asserted by mere claim.
    def node(s,n):
        q=ast.parse(s);return next(x for x in q.body if isinstance(x,ast.FunctionDef) and x.name==n)
    for n in ('blueprint','branch_geometry','integrated_support'):
        assert ast.dump(node(old['continuity_wood.py'],n))==ast.dump(node(F['continuity_wood.py'],n))
    # Erase only the additive bark fields/material/title edits, and verify exact old
    # code text is reproduced outside those scope-local changes.
    # Original native source key planes, old driver expressions, clock/scene camera,
    # and physical foliage constructors are unchanged. Verify actual template arrays.
    for n in ('section','prototype','geom_group','populate','taper_s','spawn','cone_model','camera'):
        assert ast.dump(node(old['build_tree.py'],n))==ast.dump(node(F['build_tree.py'],n)),n
    R=mload('root_ground',F['root_ground.py']);P0=mload('architecture',F['architecture.py']);P=P0.build('spruce')
    SB=mload('spruce_bark_maturity',F['spruce_bark_maturity.py'])
    A=mload('old_continuity_wood',old['continuity_wood.py']);W=mload('continuity_wood',F['continuity_wood.py'])
    B=A.blueprint(P,'spruce');Q=W.blueprint(P,'spruce');assert B==Q and B['report']['geometry_sha256']=='65421a994fa57605676a74f84980d86cf3ec974c4e7f773517891e816e90cd5f'
    oldbranches={};newbranches={}
    for b in P.axes:
        if not A.integrated_support(P,b):continue
        a=A.branch_geometry(P,'spruce',B,b,oldbranches.get(b.parent));q=W.branch_geometry(P,'spruce',Q,b,newbranches.get(b.parent));assert a==q
        oldbranches[b.id]=a;newbranches[b.id]=q
        fields=SB.fields_support(P,b,q,b.parent in newbranches);assert len(fields)==len(q['full'])
        for age in (2.8,6.2,13.2,34.2):
            if b.birth>=age:continue
            scale=P0.e((age-b.birth)/b.extension);v=SB.state(fields[0],age,scale);assert v['bump_distance_m']<=.003
    OC=mload('old_crown_modules',old['crown_modules.py']);NC=mload('crown_modules',F['crown_modules.py'])
    templates=[];template_proof=[]
    for i in (0,1):
        a=OC.module('spruce',i);b=NC.module('spruce',i)
        assert a.vertices==b.vertices and a.faces==b.faces and a.material==b.material and a.leaf_count==b.leaf_count and a.shoot_count==b.shoot_count and a.organ_lengths==b.organ_lengths and a.native_twig_length==b.native_twig_length
        assert len(b.bark_radii)==len(b.vertices)==len(b.bark_centers)
        for v,r,c in zip(b.vertices,b.bark_radii,b.bark_centers):
            if r>0:assert abs(SB.dist(v,c)-r)<1e-11
        templates.append(b);template_proof.append(dict(variant=i,actual_unchanged_vertices=len(b.vertices),actual_unchanged_faces=len(b.faces),unchanged_source_geometry_sha256=sha(json.dumps([b.vertices,b.faces,b.material],separators=(',',':')).encode()),wood_radius_max_m=max(b.bark_radii)))
    n=0
    for a in P.axes:
        x=OC.stations('spruce',a);y=NC.stations('spruce',a);assert x==y;n+=len(x)
    assert n==5488 and len(oldbranches)==281
    B0=SB.pure_receipt(P,B,newbranches,templates)
    return dict(scope='Pure source geometry/clock/skin law proof. NO native execution or art acceptance.',exact_D5_parent_manifest=PIN,unchanged_original_genome_sha256=sha((src/'checks/wood-genome-final.json').read_bytes()),actual_same_bole_geometry_sha256=B['report']['geometry_sha256'],actual_unchanged_root_branch_native_source_meshes=len(oldbranches),unchanged_distal_site_records=n,unchanged_two_templates=template_proof,skin_maturity=B0,all_D5_architecture_ground_clock_and_existing_driver_paths_unchanged=True)
def stage(src,out,F,proof):
    assert not out.exists()and not out.is_symlink();out.mkdir(mode=0o700);(out/'Source').mkdir();(out/'checks').mkdir()
    def write(path,s):
        with(out/path).open('xb')as f:f.write(s.encode() if isinstance(s,str)else s)
    for k,s in F.items():write('Source/'+k,s)
    write('checks/wood-genome-final.json',(src/'checks/wood-genome-final.json').read_bytes())
    write('checks/structural-source-proof.json',json.dumps(proof,indent=2,sort_keys=True)+'\n')
    p=json.loads((src/'checks/close-review-plan.json').read_text());p['accept']='Same D5 tree, with pale subtle juvenile bark and gradual old gray/red-brown scales by actual local age and live radius; shallow relief only, no painted pole/deep sapling cracks. Root and branch optics still need native actual art review.'
    p['bark_age_scopes']=[dict(frame=43,expected='juvenile slim pale/smooth tissue and subtle fine scale'),dict(frame=85,expected='gradually established tissue, no abrupt old bark'),dict(frame=241,expected='mature base broken gray-brown shallow scales, young upper cambium still quiet'),dict(frame=423,expected='same bark age pattern in season; evergreen needles and roots unchanged')]
    write('checks/close-review-plan.json',json.dumps(p,indent=2,sort_keys=True)+'\n')
    write('README.md','# Blue Spruce D5.1 · locally maturing cork\nExact additive D5 bark material/point-field revision. D5 geometry, native root/branch/source crown, clocks, all 5,488 site records and both real needle mesh templates remain intact. Actual measured radial law will be independently compared to native evaluated vertex radii at four dates. Source pure proof only, native/art acceptance not yet performed. Botanical references: USDA NRCS Blue Spruce plant guide; Colorado State Forest Service Blue Spruce; Ohio DNR Trees of Ohio field guide; USDA Silvics shallow roots. Maturity age/radius threshold is artistic, not measured botanical timing.\n')
    rows=[]
    for q in sorted(out.rglob('*')):
        if q.is_file():rows.append(dict(path=str(q.relative_to(out)),bytes=q.stat().st_size,sha256=sha(q.read_bytes())))
    m=json.dumps(dict(species='colorado-blue-spruce',phase='revision-d5-1',parent_source_sha=PIN,scope='D5.1 bark maturity only source candidate',paths=rows),indent=2,sort_keys=True)+'\n';write('checks/source-checkpoint.json',m)
    return sha(m.encode())
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('material_helper',type=Path);a.add_argument('--stage',action='store_true');x=a.parse_args()
    F=derive(SRC,x.material_helper.read_text());pr=prove(SRC,F)
    if x.stage:print('STAGED',OUT,stage(SRC,OUT,F,pr))
    print(json.dumps(pr,indent=2,sort_keys=True))
