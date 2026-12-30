"""Fresh portable native whole Eucalyptus author/stock (root coordinated only).

Original E5 readable source and generated geometry/physical sheets are not
changed. The art variant replaces the broad material field, direct leaf
donor mesh, direction, and optical lighting. It is not the lost V776 master.
No internet or external assets. No renderer in this entry.
"""
from pathlib import Path
import argparse, collections, hashlib, json, math, sys
import numpy as np
import bpy

HERE=Path(__file__).resolve().parent; BASE=HERE.parent
SRC=BASE/'rainbow-eucalyptus/revision-e5/Source'
sys.path.insert(0,str(SRC));sys.dont_write_bytecode=True
import bark_field_e5 as BF

def H(b):return hashlib.sha256(b).hexdigest()
def F(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)
def require(x):assert x
def arr(key):
    a=np.empty((len(key.data),3),dtype='<f4');key.data.foreach_get('co',a.ravel());return a.tobytes()
def source_arr(a):return np.asarray(a,dtype='<f4').tobytes()

def load_source(cache, art):
    original=json.loads((cache/'replay-proof.json').read_bytes());raw=(cache/'source-expectations.json').read_bytes()
    assert H(raw)==original['actual_cache_sha256']
    q=json.loads(raw);B=q['blueprint'];p=json.loads((art/'artfield-proof.json').read_bytes())
    assert p['original_replay_cache_sha256']==original['actual_cache_sha256'] and p['original_geometry_sha256']==original['geometry_sha256']
    assert q['source_pins']==original['actual_source_pins'] and len(q['source_pins'])==12
    for n,h in q['source_pins'].items():assert F(SRC/n)==h
    assert len(q['branches'])==122 and len(B['full'])==22913 and len(B['ribbons'])==48
    if original.get('fresh_material_atlas_only'):
        assert original['actual_historical_geometry_digest_equal'] and original['actual_old_atlas_regenerated']==False and original['actual_artfield_proof_sha256']==F(art/'artfield-proof.json')
    for name,key,oldhash,newhash in [('phase-primary.raw','tex',original.get('primary_atlas_sha256'),p['primary_atlas_bytes_sha256']),('phase-neighbor.raw','tex2',original.get('neighbor_atlas_sha256'),p['neighbour_atlas_bytes_sha256'])]:
        if not original.get('fresh_material_atlas_only'):
            b=(cache/name).read_bytes();assert H(b)==oldhash
        b=(art/name).read_bytes();assert H(b)==newhash and len(b)==BF.HEIGHT*BF.WIDTH*4
        B['bark_field'][key]=np.frombuffer(b,'u1').reshape(BF.HEIGHT,BF.WIDTH,4)
    B['bark_field']['proof']=p
    q['source_ledger_sha256']=H(canonical(q['source_ledger']).encode())
    return q, original, p

def linear_hex(s):
    f=lambda x:x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
    return tuple(f(int(s[i:i+2],16)/255) for i in (0,2,4))+(1.,)

# Artist calibration based on the actual species' broad longitudinal bark
# age sequence. These are illustrative material values, not measured spectra.
PALETTE=[(0.,'64953d'),(.065,'91ad57'),(.15,'a6b776'),(.25,'789565'),(.36,'528879'),(.47,'617f99'),(.56,'89758f'),(.65,'bd8c77'),(.76,'bb8357'),(.88,'8d5740'),(.96,'a08b75'),(.999,'7b735f')]

def install_art_bark(bpy0,B,material,ramp,driver,VA,VD):
    # Reuse literal exact E5 UV and native packed image construction. The new
    # atlas has original sheet phase custody and is intentionally separate.
    old_palette=BF.PALETTE;BF.PALETTE=[(x,linear_hex(c)) for x,c in PALETTE]
    try:mat,flake=ORIGINAL_BARK(bpy0,B,material,ramp,driver,VA,VD)
    finally:BF.PALETTE=old_palette
    mat.name='Eucalyptus live cortex broad irregular age ribbons';flake.name='Eucalyptus aged paper weathered face'
    # Metric bark microrelief is shallow. The physical lifted sheet meshes,
    # their free margins and original clock are the visible real geometry.
    for n in mat.node_tree.nodes:
        if n.type=='BUMP':n.inputs['Distance'].default_value=.00058;n.inputs['Strength'].default_value=.56
        if n.type=='BSDF_PRINCIPLED':n.inputs['Specular IOR Level'].default_value=.34
        if n.type=='MIX_RGB':
            # E5 literal old-weather pigment and blanket brown blend. Replace
            # only that input with a pale warm grey weathered tissue colour.
            c=tuple(n.inputs[2].default_value)
            if max(abs(x-y) for x,y in zip(c,(.156,.128,.083,1)))<1e-5:n.inputs[2].default_value=linear_hex('b2a48b')
    # A retained old exfoliating skin is pale parchment on its outside, not
    # the brilliant freshly exposed live cortex underneath. Closed original
    # physical sheets receive separate outer/inner material slots later.
    for n in flake.node_tree.nodes:
        if n.type=='BUMP':n.inputs['Distance'].default_value=.00034;n.inputs['Strength'].default_value=.46
        if n.type=='VALTORGB':
            els=n.color_ramp.elements
            for e in els:
                c=linear_hex('b9aa92') if e.position<.55 else linear_hex('a18d72')
                e.color=c
    return mat,flake

ORIGINAL_BARK=BF.material_field

def direct_leaf_mesh(k,mesh,source,F):
    # True two-sided closed leaf/petiole volume. Local +Z is the organ length
    # as in the original geometry-nodes instance. Adult ovate-lanceolate,
    # entire margin, small basal petiole; juvenile broader ovate. The inner
    # and outer surfaces of the actual blade are not flat alpha cards.
    juvenile=k=='eucjuvenile'; V=[];faces=[];sides=16
    sections=[(0.,.008,.007),(.045,.008,.007),(.103,.0068,.006),(.135,.039,.006),(.19,.129 if juvenile else .100,.0058),(.28,.245 if juvenile else .182,.0053),(.39,.315 if juvenile else .222,.0048),(.50,.326 if juvenile else .229,.0043),(.62,.282 if juvenile else .199,.004),(.74,.201 if juvenile else .150,.0035),(.86,.119 if juvenile else .091,.0028),(.94,.050 if juvenile else .047,.0017),(.986,.014,.0009),(.998,.0025,.0004)]
    for z,w,t in sections:
        for i in range(sides):
            a=i*2*math.pi/sides; x=w*math.cos(a)*(1+.035*math.sin(z*9+a));y=t*math.sin(a)
            if z>.13:
                # Saddle and subtle dorsal midrib, organically curved blade.
                y+=.057*math.sin(math.pi*z)*(1-(x/max(w,1e-8))**2)-.043*z*z+.008*math.sin(z*7)*(x/max(w,1e-8))
            V.append((x,y,z))
    for j in range(len(sections)-1):
        for i in range(sides):faces.append((j*sides+i,j*sides+(i+1)%sides,(j+1)*sides+(i+1)%sides,(j+1)*sides+i))
    faces.extend((tuple(range(sides-1,-1,-1)),tuple((len(sections)-1)*sides+i for i in range(sides))))
    e=collections.Counter(tuple(sorted((a,b)))for f in faces for a,b in zip(f,f[1:]+f[:1]));assert set(e.values())=={2} and len(V)-len(e)+len(faces)==2
    name='Juvenile opposite ovate closed leaf' if juvenile else 'Adult short petiole closed ovate lanceolate leaf'
    o=mesh(name,V,faces,source,F[k]);o.location=(1200,1200,1200)
    for f in o.data.polygons:f.use_smooth=True
    o['actual_closed_leaf']=True;o['leaf_length_axis']='local +Z';o['real_petiole_end_fraction']=.103
    return o

def art_finish(S,D,P,wood,yard,optic,driver,VA,VD,agekeys,material):
    # Exact actual existing physical 48 sheet meshes; keep all geometry and
    # growth/phase keys. Apply the pale outside and warm inside independently.
    outer=D.materials['Eucalyptus aged paper weathered face'];inside=outer.copy();inside.name='Eucalyptus paper inner warm fibre';inside.diffuse_color=linear_hex('997c52')
    for n in inside.node_tree.nodes:
        if n.type=='VALTORGB':
            for e in n.color_ramp.elements:e.color=linear_hex('99815e' if e.position<.6 else '80694a')
    old_count=0
    for o in wood.objects:
        if not o.name.startswith('Actual loose bark ribbon E '):continue
        assert len(o.data.vertices)==902;assert len(o.data.materials)==1 and o.data.materials[0]==outer
        o.data.materials.append(inside)
        # Original exact mesh emits inner then outer per source quad, and
        # then physical rim closure. This is the same face ordering.
        for i,f in enumerate(o.data.polygons):
            f.material_index=(1 if i%2==0 else 0) if i<800 else 1
        old_count+=1
    assert old_count==48
    # Outdoor illumination rather than a brown studio void. Keep exact old
    # terrain and camera hierarchy, only modify art lighting and add sky.
    g=S.world.node_tree;bg=g.nodes.get('Background');sky=g.nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_disc=False
    sky.sun_elevation=math.radians(42);sky.sun_rotation=math.radians(128);sky.air_density=.85;sky.dust_density=.75;sky.ozone_density=1.1
    g.links.new(sky.outputs[0],bg.inputs['Color']);bg.inputs['Strength'].default_value=.25
    for o in yard.objects:
        if o.type!='LIGHT':continue
        if o.data.type=='SUN':o.data.energy=1.65;o.data.angle=.045;o.data.color=(1.,.94,.82)
        elif 'Cool structural' in o.name:o.data.energy=620.;o.data.color=(.82,.92,1.)
        elif 'overstory' in o.name:o.data.energy=920.;o.data.color=(1.,.90,.73)
    S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.15
    S.name='Rainbow eucalyptus portable living trunk and tropical crown';S['fresh_portable_art_candidate']=True
    S['historical_native_recovered']=False;S['actual_prior_physical_sheet_count']=48
    S['source_lifecycle_note']='Illustrative tropical evergreen patchwise turnover; no four-season leaf loss. Original age and day clocks retained.'
    S.frame_set(423);bpy.context.view_layer.update()

def verify(S,D,q,art,source_master=None):
    B=q['blueprint'];trunk=D.objects['Wood continuous bole · shared annual rings'];ks=trunk.data.shape_keys.key_blocks
    assert len(ks)==3 and arr(ks[0])==source_arr(B['thin']) and arr(ks[1])==source_arr(B['full']) and arr(ks[2])==source_arr(B['root_full'])
    p=trunk.data.polygons;f=[tuple(x.vertices) for x in p];assert f==[tuple(x) for x in B['faces']]
    sheet=[]
    for i,r in enumerate(B['ribbons']):
        o=D.objects[f'Actual loose bark ribbon E {i:03d}'];k=o.data.shape_keys.key_blocks
        assert len(k)==3 and arr(k[0])==source_arr(r['thin']) and arr(k[1])==source_arr(r['full']) and arr(k[2])==source_arr(r['curl'])
        assert [tuple(x.vertices)for x in o.data.polygons]==[tuple(x)for x in r['faces']]
        assert len(o.data.materials)==2 and abs(float(o['strip_clock_offset'])-r['phase']*365)<1e-9
        sheet.append([r['patch_id'],H(arr(k[2])),len(o.data.polygons)])
    for n,h in ((BF.ATLAS_NAME,art['primary_atlas_bytes_sha256']),(BF.ATLAS_2,art['neighbour_atlas_bytes_sha256'])):
        im=D.images[n];assert im.packed_file and tuple(im.size)==(BF.WIDTH,BF.HEIGHT)
        a=np.empty(BF.WIDTH*BF.HEIGHT*4,np.float32);im.pixels.foreach_get(a);assert H(np.rint(a*255).astype(np.uint8).tobytes())==h
    leaves=[]
    for n in ['Adult short petiole closed ovate lanceolate leaf','Juvenile opposite ovate closed leaf']:
        o=D.objects[n];edges=collections.Counter(tuple(sorted((a,b)))for f in o.data.polygons for a,b in zip(tuple(f.vertices),tuple(f.vertices)[1:]+tuple(f.vertices)[:1]));assert set(edges.values())=={2} and len(o.data.vertices)-len(edges)+len(o.data.polygons)==2
        leaves.append(dict(name=n,vertices=len(o.data.vertices),faces=len(o.data.polygons),manifold=True))
    rig=D.objects['Clock · plant age apart from local weather'];old=[x for x in D.objects if 'native_axis_id' in x];assert len(old)==1336
    assert S.frame_start==1 and S.frame_end==696 and S['historical_native_recovered']==False
    # Exact original axis identity and parent/source clocks retained.
    actors=q['source_ledger']['genome_axes'];index={int(x['native_axis_id']):x for x in old}
    for x in actors:
        o=index[x['id']];assert int(o['native_parent_id'])==x['parent'] and float(o['birth_year'])==x['birth'] and float(o['own_growth_years'])==x['extension']
    return dict(actual_editable_whole_candidate=True,actual_original_source_axes=len(old),actual_original_bole_geometry_sha256=H(arr(ks[1])),actual_original_root_shape_sha256=H(arr(ks[2])),actual_48_physical_sheet_custody=sheet,actual_new_packed_material_hashes=[art['primary_atlas_bytes_sha256'],art['neighbour_atlas_bytes_sha256']],actual_closed_direct_leaf_geometry=leaves,actual_animated_age_day_wind_clock=rig.name,scope='Static independent data custody of fresh full editable Blender scene; no matched optics or full continuous contact/artistic acceptance yet',historical_native_recovered=False)

def author(out,cache,art,receipt):
    assert not out.exists() and not receipt.exists();q,orig,p=load_source(cache,art)
    src=SRC/'build_tree.py';t=src.read_text()
    old='from load_e5_cache import load as load_source_cache\nEXPECTED=load_source_cache(ARGS[2],ARGS[3],R)';assert t.count(old)==1;t=t.replace(old,'EXPECTED=FRESH_EXPECTED')
    key='def prototype(k):\n';assert t.count(key)==1;t=t.replace(key,key+" if k in ('euc','eucjuvenile'):return FRESH_DIRECT_LEAF(k,mesh,source,F)\n")
    # Actual leaf direction now follows its literal source radial rather than
    # the original independent azimuth. Keep original RNG draws/stations,
    # organ sizes, birth and retirement. This is a directional art variant,
    # not a claim of new global continuous contact qualification.
    old='direction=Vector((math.cos(az),math.sin(az),rng.uniform(-.20,.36))).normalized()\n   side=(v*math.cos(ph)+w*math.sin(ph)).normalized()'
    new='tilt=rng.uniform(-.20,.36)\n   side=(v*math.cos(ph)+w*math.sin(ph)).normalized()\n   direction=(side*.88+u*.20+Vector((0.,0.,tilt))).normalized()'
    assert t.count(old)==1;t=t.replace(old,new)
    anchor='bpy.ops.wm.save_as_mainfile(filepath=str(OUT.resolve()),compress=True,check_existing=False)';assert t.count(anchor)==1;t=t.replace(anchor,'FRESH_ART_FINISH(S,D,P,wood,yard,optic,driver,VA,VD,ages,material)\nFRESH_NATIVE_FACT=FRESH_VERIFY(S,D,EXPECTED,FRESH_ART_PROOF)\n'+anchor)
    BF.material_field=install_art_bark
    sys.argv=[sys.argv[0],'--','eucalyptus',str(out),str(cache),q['source_ledger_sha256']]
    ctx=dict(__name__='__main__',__file__=str(src),FRESH_EXPECTED=q,FRESH_DIRECT_LEAF=direct_leaf_mesh,FRESH_ART_FINISH=art_finish,FRESH_VERIFY=verify,FRESH_ART_PROOF=p)
    try:exec(compile(t,str(src),'exec'),ctx)
    finally:BF.material_field=ORIGINAL_BARK
    fact=ctx['FRESH_NATIVE_FACT'];assert out.is_file();fact.update(mode='author',native_file_sha256=F(out),native_file_bytes=out.stat().st_size,original_cache_sha256=orig['actual_cache_sha256'],new_artfield_proof_sha256=F(art/'artfield-proof.json'),native_author_source_sha256=F(Path(__file__)))
    receipt.write_text(json.dumps(fact,sort_keys=True,indent=2)+'\n');print(json.dumps({'actual_author':True,'master_sha256':fact['native_file_sha256'],'report_sha256':F(receipt)},sort_keys=True))

def stock(out,cache,art,receipt,author_receipt):
    assert out.is_file() and author_receipt.is_file() and not receipt.exists();old=json.loads(author_receipt.read_bytes());assert F(out)==old['native_file_sha256']
    q,orig,p=load_source(cache,art);assert Path(bpy.data.filepath).resolve()==out.resolve()
    fact=verify(bpy.context.scene,bpy.data,q,p)
    for k,v in fact.items():assert old[k]==v,(k,old[k],v)
    fact.update(mode='stock',actual_independent_native_reopen=True,native_file_sha256=F(out),native_file_bytes=out.stat().st_size,author_receipt_sha256=F(author_receipt),new_artfield_proof_sha256=F(art/'artfield-proof.json'))
    receipt.write_text(json.dumps(fact,sort_keys=True,indent=2)+'\n');print(json.dumps({'actual_independent_reopen':True,'master_sha256':fact['native_file_sha256'],'stock_report_sha256':F(receipt)},sort_keys=True))

if __name__=='__main__':
    assert bpy.app.version==(4,3,2) and not bpy.context.preferences.filepaths.use_scripts_auto_execute
    p=argparse.ArgumentParser();p.add_argument('mode',choices=('author','stock'));p.add_argument('out',type=Path);p.add_argument('cache',type=Path);p.add_argument('art',type=Path);p.add_argument('receipt',type=Path);p.add_argument('--author-receipt',type=Path);p.add_argument('--permit',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert a.permit=='ROOT_COORDINATED_EUC_DEC30_PORTABLE_WHOLE_'+a.mode.upper()+'_ONCE'
    if a.mode=='author':author(a.out,a.cache,a.art,a.receipt)
    else:stock(a.out,a.cache,a.art,a.receipt,a.author_receipt)
