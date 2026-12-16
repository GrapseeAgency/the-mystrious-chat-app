"""Extend the exact published Imprint. Eight originals in each planting, no new organ."""
import bpy,sys,math,hashlib,json
import numpy as np
from pathlib import Path
r=sys.argv[sys.argv.index('--')+1:]
C,D=(Path(p).resolve()for p in r[:2])
D.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lamina_nodes import layer,BODY,TENDER,LAYER
FROM='ce52f93f3154062230f9d826e4ab5cc2a8c70b883b27086f81c4a25a64984240'
COMMIT='b3150203d4b993196309df06317e2075b17fb2d5'
def sha(p):
    with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(bpy.data.filepath)==FROM
def xyz(seq):
    a=np.empty(len(seq)*3,'f');seq.foreach_get('co',a);return a.reshape(-1,3).astype('d')
def set_a(me,k,a):
    assert k not in me.attributes
    p=me.attributes.new(k,'FLOAT_VECTOR','POINT');p.data.foreach_set('vector',a.astype('f').ravel())
    me.update()
def ramp(x,lo,hi):
    z=np.clip((x-lo)/(hi-lo),0.,1.);return z*z*(3.-2*z)
def tissue(me,j):
    p=xyz(me.vertices);x,y,z=p.T;xmin=float(x.min());L=float(np.ptp(x));W=float(np.ptp(y))*.5
    t=(x-xmin)/L
    assert L>.020 and W>.004 and L<.25,(me.name,L,W)
    # Old leaf sockets and the proximal tissue are byte-for-byte evaluation witnesses.
    # Broadest part is slightly beyond midpoint; there is no added notch/serration.
    protect=max(.016,L*.22)
    tail=np.sin(np.pi*np.clip((x-protect)/(x.max()-protect),0,1))
    trans=ramp(x,protect,protect+L*.145)
    last=1.-ramp(t,.90,.998)
    arch=trans*tail*last
    ridge=np.minimum(1.,abs(y)/(W*.90+1e-12))
    d=np.zeros(p.shape);E=np.zeros_like(d)
    side=np.sign(y)
    fibre=math.sin(j*1.798)-.30*math.cos(j*3.15)
    # Smooth reallocation of a few millimetres along the broad body. X stays
    # unchanged: the same leaf lengths, petioles, veins and distal tips remain.
    broad=(.29*np.exp(-((t-.64)/.26)**2)-.033*np.exp(-((t-.30)/.115)**2))
    d[:,1]=y*arch*(broad+.036*side*fibre)
    # A shallow bowed blade with asymmetry, not a flat stiff triangle.
    curl=trans*last*(.065+.06*t)
    d[:,2]=-(.072+.048*t)*W*arch*ridge**1.7+curl*y*(.16+.16*fibre)
    d[:,2]+=W*.019*arch*ridge**2.*np.sin(t*12.+j*.64)
    # At first green/bronze opening, the two edges relax unevenly. Derived
    # only from source positions; the original Folded in the bud remains.
    E[:,1]=-y*arch*(.142+.058*side*fibre)
    E[:,2]=abs(y)*arch*(.229+.054*side*fibre)
    mask=x<=protect;assert np.all(d[mask]==0.) and np.all(E[mask]==0.)
    assert np.count_nonzero(abs(d[:,1])>2e-5)>.06*len(x)
    set_a(me,BODY,d);set_a(me,TENDER,E)
    return dict(mesh=me.name,protected_X=protect,count_protected=int(mask.sum()),xyz_controls=len(x),body_ratio_high=float(np.max(abs(d[:,1])/(abs(y)+1e-12))),
                maximum_body_offset_local_mm=float(np.linalg.norm(d,axis=1).max()*1000),
                maximum_tender_offset_local_mm=float(np.linalg.norm(E,axis=1).max()*1000))
S=json.loads((C/'first-lamina-survey.json').read_text())
assert S['master']==FROM
G=layer()
K={n.name:n.identifier for n in G.interface.items_tree if getattr(n,'in_out',None)=='INPUT'}
seen={};auth={}
for tag,rows in S['scenes'].items():
    sc=next(s for s in bpy.data.scenes if s.name.startswith(tag));out=[]
    for h in rows:
        j=h['index'];o=sc.objects[h['object']]
        assert o.data.name==h['mesh'] and len(o.data.vertices)==h['vertex_n']
        if h['mesh']not in seen:seen[h['mesh']]=tissue(o.data,j)
        assert not any(not q.show_render for q in o.modifiers)
        g=o.modifiers.new(LAYER,'NODES');g.node_group=G
        w=.87+.13*math.sin((j+1)*1.76)**2
        t=.66+.31*math.cos(j*2.71)**2
        settings={'First visible':float(h['published_opening_frame']),'Original release':float(h['published_drop_frame']),
                  'Expansion weight':w,'Tender weight':t}
        for k,v in settings.items():g[K[k]]=float(v)
        o['Lamina | scope']='Existing first leaf; appearance only. Shared Afterlight rest donor has no Lamina layer.'
        out.append(dict(object=o.name,release=h['published_drop_frame'],original_last_visible=h['published_last_visible'],
                        visible=h['published_opening_frame'],settings=settings,**seen[h['mesh']]))
    auth[tag]=out
    sc['Lamina parent SHA256']=FROM;sc['Lamina parent Git commit']=COMMIT
    sc['Edition']='Lamina | saucer magnolia'
for sc in bpy.data.scenes:
    if sc.name[:2] not in ('01','04'):continue
    old=[o for o in sc.objects if 'Afterlight / settled blade' in o.name]
    assert len(old)==8 and all(not o.modifiers.get(LAYER) for o in old)
n=bpy.data.texts.new('Magnolia | Lamina on living first leaves')
n.write("""Lamina continues published Imprint b3150203d4b993196309df06317e2075b17fb2d5.
Sixteen existing editable objects, eight real first leaves in each planting, each using the same old original shape keys, animation, petiole seat and surfaces. The new last-stage tissue modifier rounds the body and eases asymmetry as the first fold opens. X is unmodified; the protected proximal leaf positions are untouched. Influence is zero two frames before the original release, so the original flight and transfer to Afterlight are exact. The original high-age foliage and Imprint's marks are not changed. The shape is an authored model inferred from species descriptions, not measured individual foliage.""")
bpy.context.preferences.filepaths.save_version=0
file=D/'Magnolia-Lamina.blend'
assert not file.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True)
receipt=dict(name='Magnolia Lamina',parent_SHA256=FROM,published_parent_commit=COMMIT,master_SHA256=sha(file),master_bytes=file.stat().st_size,
            layer=LAYER,protected_X_dimension=True,objects=auth,unique_native_blade_meshes=len(seen),
            focus='Same living first-year leaves; botanical blade silhouette and maturation only. History after release left unmodified.')
(D/'lamina-authoring.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n')
assert file.stat().st_size<=104857600
print('Saved Lamina',receipt['master_SHA256'],file.stat().st_size,flush=True)
