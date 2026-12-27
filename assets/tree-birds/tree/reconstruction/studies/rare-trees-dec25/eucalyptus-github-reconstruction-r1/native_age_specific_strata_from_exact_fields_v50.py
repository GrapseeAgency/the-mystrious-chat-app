"""New native-ready material source for fresh exact E5 replay only.
Requires actual readable pure-source metric strata receipt and exact local
source fields; retains original 2 circular phase images, all old source
clocks and native geometry. No native launch or artistic claim here.
"""
import hashlib,json,math,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(BASE/'rainbow-eucalyptus/revision-e5/Source'))
import bark_field_e5 as E

# V50 exposed living cortex pigment values, distinct from preserved original E5
# source palette. Real Eucalyptus deglupta progresses green -> blue/purple ->
# rusty copper/maroon. This palette limits chroma without losing categories.
V50_PALETTE=[(0.,(.075,.151,.046,1)),(.075,(.094,.177,.058,1)),(.17,(.137,.174,.092,1)),(.29,(.079,.135,.105,1)),(.42,(.091,.118,.140,1)),(.55,(.123,.101,.122,1)),(.65,(.190,.124,.090,1)),(.77,(.234,.145,.076,1)),(.88,(.148,.073,.045,1)),(.999,(.088,.058,.044,1))]

def H(b):return hashlib.sha256(b).hexdigest()
def packed_image(bpy,name,data):
    assert bpy.data.images.get(name)is None and len(data)==3072*768*4
    p=bpy.data.images.new(name,width=768,height=3072,alpha=True,float_buffer=False);p.colorspace_settings.name='Non-Color';p.alpha_mode='CHANNEL_PACKED';p.pixels.foreach_set(np.frombuffer(data,'u1').astype('f4')/255.);p.pack();assert p.packed_file;return p

def helpers(g):
    def mathn(op,a,b=None):
        q=g.nodes.new('ShaderNodeMath');q.operation=op
        for i,v in enumerate((a,b)):
            if v is None:continue
            if isinstance(v,(int,float)):q.inputs[i].default_value=v
            else:g.links.new(v,q.inputs[i])
        return q.outputs[0]
    def mix(a,b,f,blend='MIX'):
        q=g.nodes.new('ShaderNodeMixRGB');q.blend_type=blend
        for i,v in enumerate((f,a,b)):
            if isinstance(v,(int,float,tuple)):q.inputs[i].default_value=v
            else:g.links.new(v,q.inputs[i])
        return q.outputs[0]
    def sm(v,a,b):
        x=mathn('MINIMUM',1.,mathn('MAXIMUM',0.,mathn('DIVIDE',mathn('SUBTRACT',v,a),b-a)));return mathn('MULTIPLY',mathn('MULTIPLY',x,x),mathn('SUBTRACT',3.,mathn('MULTIPLY',x,2.)))
    def stretch(v,a):
        q=g.nodes.new('ShaderNodeVectorMath');q.operation='MULTIPLY';q.inputs[1].default_value=a;g.links.new(v,q.inputs[0]);return q.outputs[0]
    def noise(v,a,detail=2.):
        q=g.nodes.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=a;q.inputs['Detail'].default_value=detail;q.inputs['Roughness'].default_value=.64;g.links.new(v,q.inputs['Vector']);return q.outputs['Fac']
    def tex(im,uv,inter):
        q=g.nodes.new('ShaderNodeTexImage');q.image=im;q.interpolation=inter;q.extension='REPEAT';g.links.new(uv,q.inputs['Vector']);s=g.nodes.new('ShaderNodeSeparateColor');s.mode='RGB';g.links.new(q.outputs['Color'],s.inputs[0]);return (*s.outputs[:3],q.outputs['Alpha'])
    def field(name,kind='Fac'):
        q=g.nodes.new('ShaderNodeAttribute');q.attribute_name=name;q.attribute_type='GEOMETRY';return q.outputs[kind]
    return mathn,mix,sm,stretch,noise,tex,field

def add_mats(bpy,material,ramp,driver,VA,VD,fields_dir,cache_dir,expected):
    fp=Path(fields_dir)/'source-proof.json';p=json.loads(fp.read_bytes());cache=json.loads((Path(cache_dir)/'replay-proof.json').read_bytes());data=(Path(fields_dir)/'cortex-field.raw').read_bytes();assert H(data)==p['actual_local_cortex_fields_sha256']and p['actual_original_primary_phase_bytes_sha256']==cache['primary_atlas_sha256']and p['actual_original_neighbor_phase_bytes_sha256']==cache['neighbor_atlas_sha256']and p['actual_phase_and_palette_unchanged']
    recipe=p['actual_color_recipe'];im0=bpy.data.images[E.ATLAS_NAME];im1=bpy.data.images[E.ATLAS_2];assert im0.packed_file and im1.packed_file;fieldim=packed_image(bpy,'Replayed actual phase-boundary mineral fibre and rind weather',data)
    old_living=bpy.data.objects['Wood continuous bole · shared annual rings'].data.materials[0];old_peel=bpy.data.objects['Actual loose bark ribbon E 000'].data.materials[0];assert old_living.name.startswith('E5 Rainbow eucalyptus · torn live tissue') and old_peel.name.startswith('E5 thin dry peeling edge · same exposed skin')
    m,g,p0=material('Replayed physical rainbow cortex age strata',(.115,.145,.084,1),.73);mn,mix,sm,st,no,tex,attr=helpers(g);vec=attr('bark_rest_position','Vector');uv=g.nodes.new('ShaderNodeUVMap');uv.uv_map=E.UV_NAME;uv=uv.outputs['UV'];day=g.nodes.new('ShaderNodeValue');driver(day.outputs[0],'default_value','d/365+1',VD)
    c=[]
    for im in (im0,im1):
        a,b,_,_=tex(im,uv,'Closest');ph=mn('DIVIDE',mn('ARCTAN2',mn('SUBTRACT',mn('MULTIPLY',b,2.),1.),mn('SUBTRACT',mn('MULTIPLY',a,2.),1.)),math.tau);age=mn('FRACT',mn('ADD',ph,day.outputs[0]));color=ramp(g,age,V50_PALETTE,'Ordered green blue purple copper local living cortex',(-500,120));c.append((age,color))
    _,_,weight,_=tex(im0,uv,'Linear');_,_,weather,_=tex(im1,uv,'Linear');edge,fiber,ridge,powder=tex(fieldim,uv,'Linear');f=mn('ADD',mn('MULTIPLY',.94,sm(weight,.43,.57)),mn('MULTIPLY',.06,weight));age=mn('ADD',mn('MULTIPLY',c[0][0],mn('SUBTRACT',1.,f)),mn('MULTIPLY',c[1][0],f));color=mix(c[0][1],c[1][1],f)
    # A phase wrap between old .99 and fresh .01 is not medium-age .5.
    # Apply age-dependent physiology separately to real source phase islands,
    # blend optical probabilities only after computing each local cohort.
    def cohort(a,b):return mn('ADD',mn('MULTIPLY',sm(c[0][0],a,b),mn('SUBTRACT',1.,f)),mn('MULTIPLY',sm(c[1][0],a,b),f))
    shade=mn('ADD',.83,mn('ADD',mn('MULTIPLY',weather,.20),mn('MULTIPLY',fiber,.14)));color=mix(color,shade,1.,'MULTIPLY');older=cohort(.24,.82);fresh=mn('SUBTRACT',1.,cohort(.035,.16));oxide=ramp(g,powder,[(0.,(.067,.049,.035,1)),(.45,(.146,.113,.076,1)),(1.,(.281,.233,.166,1))],'Localized real old mineral weather',(-400,330));oz=mn('MULTIPLY',older,mn('MULTIPLY',mn('ADD',.045,mn('ADD',mn('MULTIPLY',powder,.20),mn('MULTIPLY',weather,.11))),mn('ADD',.42,mn('MULTIPLY',.58,sm(powder,.20,.80)))));oz=mn('ADD',oz,mn('MULTIPLY',mn('POWER',edge,2.),mn('MULTIPLY',mn('ADD',.026,mn('MULTIPLY',.070,powder)),mn('SUBTRACT',1.,mn('MULTIPLY',.8,fresh)))));oz=mn('MINIMUM',.28,oz);color=mix(color,oxide,oz)
    diff=mn('ABSOLUTE',mn('SUBTRACT',mn('FRACT',mn('ADD',mn('SUBTRACT',c[0][0],c[1][0]),.5)),.5));rim=mn('MULTIPLY',ridge,mn('MULTIPLY',sm(diff,.055,.23),mn('MULTIPLY',cohort(.25,.84),mn('MULTIPLY',mn('MINIMUM',.48,mn('ADD',recipe['rim'],mn('MULTIPLY',edge,.28))),mn('ADD',.52,mn('MULTIPLY',.48,powder))))));d=ramp(g,powder,[(0.,(.043,.029,.020,1)),(.5,(.123,.086,.055,1)),(1.,(.228,.187,.133,1))],'Thin broken old cortex boundary, not outline',(20,160));color=mix(color,d,rim)
    # Physical weathered cortex is not another bright painted stripe:
    # only older tissue and actual source torn margin have bleach/grey-buff
    # mineral exposure. Patch-scale powder and real longitudinal fibre
    # break the weathering into irregular discontinuous islands.
    oxid=cohort(.24,.76)
    # Actual physical older outer cortex: broad but uneven pale dry rind
    # can persist alongside newly exposed green/blue tissue. Color source
    # clocks untouched; gray-buff weathering masks reflect actual tissue
    # age plus source local powder/fibres, no uniform saturation boost.
    pale=ramp(g,powder,[(0.,(.122,.109,.090,1)),(.34,(.209,.193,.158,1)),(.67,(.329,.300,.246,1)),(1.,(.285,.273,.239,1))],'Sparse old living cortex oxidation; actual pale old rind supplied by physical laminae',(-80,420))
    patch=no(st(vec,(1.75,1.75,.45)),5.3,2.7);grain=no(st(vec,(5.2,5.2,.41)),18.5,3.4)
    microdry=mn('MULTIPLY',sm(powder,.12,.76),mn('ADD',.66,mn('MULTIPLY',.24,sm(patch,.20,.73))))
    broad=mn('MULTIPLY',oxid,mn('ADD',.06,mn('MULTIPLY',.22,microdry)))
    tornbleach=mn('MULTIPLY',sm(edge,.09,.67),mn('MULTIPLY',cohort(.18,.75),mn('MULTIPLY',sm(fiber,.17,.79),.24)))
    weathering=mn('MINIMUM',.92,mn('ADD',broad,tornbleach));color=mix(color,pale,weathering)
    paleTexture=mn('ADD',.91,mn('ADD',mn('MULTIPLY',.10,patch),mn('MULTIPLY',.10,grain)));color=mix(color,paleTexture,mn('MULTIPLY',weathering,.64),'MULTIPLY')
    # Real young cortex and true source grade attribute, no false glossy
    # plastic/paint sheen. Very fine metric longitudinal fibres on new rind.
    young=g.nodes.new('ShaderNodeMixRGB');young.inputs[1].default_value=(.105,.184,.067,1);driver(young.inputs[0],'default_value','min(1,max(0,(a-2)/6))',VA);g.links.new(color,young.inputs[2]);h=attr('Replayed source actual local grade height');damp=mn('SUBTRACT',1.,sm(mn('ADD',h,mn('MULTIPLY',mn('SUBTRACT',weather,.5),.045)),.003,.125));soil=ramp(g,weather,[(0.,(.032,.022,.014,1)),(.52,(.069,.049,.031,1)),(1.,(.126,.094,.061,1))],'Irregular mineral root damp grade',(230,140));color=mix(young.outputs[0],soil,mn('MULTIPLY',damp,.70));g.links.new(color,p0.inputs['Base Color']);rough=mn('MINIMUM',.96,mn('ADD',.54,mn('ADD',mn('MULTIPLY',oxid,.24),mn('ADD',mn('MULTIPLY',weathering,.16),mn('ADD',mn('MULTIPLY',fiber,.11),mn('MULTIPLY',damp,.09))))));g.links.new(rough,p0.inputs['Roughness']);p0.inputs['Specular IOR Level'].default_value=.14
    fine=no(st(vec,(3.9,3.9,.63)),55.,2.4);micro=no(st(vec,(1.9,1.9,2.5)),120.,2.);relief=mn('ADD',mn('MULTIPLY',ridge,.42),mn('ADD',mn('MULTIPLY',fiber,.17),mn('ADD',mn('MULTIPLY',rim,.18),mn('MULTIPLY',weathering,mn('ADD',mn('MULTIPLY',grain,.29),mn('MULTIPLY',patch,.24))))));bu=g.nodes.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.0058;g.links.new(mn('ADD',.14,mn('ADD',mn('MULTIPLY',oxid,.36),mn('MULTIPLY',weathering,.45))),bu.inputs['Strength']);g.links.new(relief,bu.inputs['Height']);q=g.nodes.new('ShaderNodeBump');q.inputs['Distance'].default_value=.0018;g.links.new(mn('ADD',.13,mn('ADD',mn('MULTIPLY',oxid,.34),mn('MULTIPLY',weathering,.40))),q.inputs['Strength']);g.links.new(bu.outputs['Normal'],q.inputs['Normal']);g.links.new(mn('ADD',mn('MULTIPLY',fine,.70),mn('MULTIPLY',micro,.30)),q.inputs['Height']);g.links.new(q.outputs['Normal'],p0.inputs['Normal'])
    # Physical same rolled sheet: aged outer paper, pale fibrous underside,
    # narrow torn edge. Only actual old face-side roles, not a color pattern.
    def flake(name,basecol,dry,dist):
        M,G,P=material(name,basecol,.84);a,mm,sm0,st0,no0,tt,fr=helpers(G);v=fr('bark_rest_position','Vector');lip=fr('peel_lip');ph=fr('peel_phase');day=G.nodes.new('ShaderNodeValue');driver(day.outputs[0],'default_value','d/365+1',VD);age=a('FRACT',a('ADD',ph,day.outputs[0]));col=ramp(G,age,V50_PALETTE,'Same actual local exposed skin clock coherent pigment',(-300,100));fib=no0(st0(v,(4.3,4.3,.70)),21.,3.);tiny=no0(st0(v,(1.8,1.8,2.8)),100.,2.);col=mm(col,basecol,dry);col=mm(col,a('ADD',.90,a('MULTIPLY',fib,.20)),1.,'MULTIPLY');col=mm(col,(.33,.296,.232,1),a('MULTIPLY',sm0(lip,.30,.93),a('ADD',.15,a('MULTIPLY',fib,.35))));G.links.new(col,P.inputs['Base Color']);P.inputs['Roughness'].default_value=.92;P.inputs['Specular IOR Level'].default_value=.10;bu=G.nodes.new('ShaderNodeBump');bu.inputs['Distance'].default_value=dist;bu.inputs['Strength'].default_value=.72;G.links.new(a('ADD',a('MULTIPLY',fib,.75),a('MULTIPLY',tiny,.25)),bu.inputs['Height']);G.links.new(bu.outputs['Normal'],P.inputs['Normal']);return M
    out=flake('Replayed dry old outer physical paper rind',(.257,.229,.178,1),.87,.0024);ins=flake('Replayed pale fibrous real paper underside',(.435,.385,.300,1),.92,.0014);edgeM=flake('Replayed oxidized thin torn edge',(.229,.183,.119,1),.81,.00079)
    # Assign only original living body users and exact old 48 actual ribbons.
    # Exact same actual source terrain triangle lower interpolation using
    # ndarray only; stock Blender runtime need not have SciPy installed.
    V0=np.array(expected['terrain']['ground'][0],dtype='f8');n=math.isqrt(len(V0));assert n*n==len(V0);Z=V0[:,2].reshape(n,n);X=V0[:n,0];Y=V0[::n,1];assert np.array_equal(X,Y)
    def grade(XY):
        XY=np.asarray(XY,dtype='f8');x,y=XY[:,0],XY[:,1];i=np.clip(np.searchsorted(X,x,'right')-1,0,n-2);j=np.clip(np.searchsorted(Y,y,'right')-1,0,n-2);u=(x-X[i])/(X[i+1]-X[i]);v=(y-Y[j])/(Y[j+1]-Y[j]);a,b,c,d=Z[j,i],Z[j,i+1],Z[j+1,i+1],Z[j+1,i];h0=np.where(u>=v,a*(1-u)+b*(u-v)+c*v,a*(1-v)+c*u+d*(v-u));h1=np.where(u+v<=1,a*(1-u-v)+b*u+d*v,c*(u+v-1)+b*(1-v)+d*(1-u));return np.minimum(h0,h1),np.maximum(h0,h1)
    # Preserve source graph originals through the fresh author save.
    old_living.use_fake_user=True;old_peel.use_fake_user=True
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        mats=o.data.materials
        if old_living in list(mats):
            aa=o.data.attributes.get('bark_rest_position');assert aa and aa.domain=='POINT' and aa.data_type=='FLOAT_VECTOR'
            # Creating a mesh attribute invalidates earlier RNA collection
            # handles in Blender. Snapshot actual pre-existing vector data
            # FIRST; the new attribute never reads an invalidated handle.
            nv=len(o.data.vertices);assert nv>0 and len(aa.data)==nv
            xyz=np.empty(nv*3,'f4');aa.data.foreach_get('vector',xyz);xyz=xyz.astype('f8').reshape(nv,3);assert np.isfinite(xyz).all()
            vals=xyz[:,2]-grade(xyz[:,:2])[0];assert len(vals)==nv and np.isfinite(vals).all()
            height=o.data.attributes.new('Replayed source actual local grade height','FLOAT','POINT');assert len(height.data)==nv;height.data.foreach_set('value',vals.astype('f4'))
            read=np.empty(nv,'f4');height.data.foreach_get('value',read);assert np.array_equal(read,vals.astype('f4'))
            for i,x in enumerate(mats):
                if x==old_living:mats[i]=m
    for i,r0 in enumerate(expected['blueprint']['ribbons']):
        o=bpy.data.objects[f'Actual loose bark ribbon E {i:03d}'];assert list(o.data.materials)==[old_peel]and len(o.data.polygons)==len(r0['faces'])and all(tuple(x.vertices)==tuple(z)for x,z in zip(o.data.polygons,r0['faces']))
        o.data.materials[0]=out;o.data.materials.append(ins);o.data.materials.append(edgeM);N=2*40*10
        for j,poly in enumerate(o.data.polygons):poly.material_index=int(j%2==0)if j<N else 2
    return dict(actual_two_exact_original_phase_images_retained=True,actual_pigment_cohort_masks_evaluated_independently_before_optical_blend=True,actual_weathered_palette=V50_PALETTE,actual_source_cortex_fields_sha256=H(data),actual_new_material_names=[m.name,out.name,ins.name,edgeM.name],actual_exact_48_physical_paper_face_roles_assigned=True,actual_native_or_art_approval=False)
