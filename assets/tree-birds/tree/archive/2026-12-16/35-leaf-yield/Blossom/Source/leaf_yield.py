"""Tiny compliant petioles on Living Seam's native, still-attached Yoshino blades."""
import sys,math,hashlib,json
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import bpy,np,arr,attribute,schema,Nodes,smooth
D=bpy.data;S=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:];out,receipt=map(Path,args[:2])
TAG='leaf_yield_hinge_weight';MOD='Leaf Yield | living petiole flex'
WIND=D.objects['Wind | prevailing breeze and crown habit'].data.shape_keys.animation_data.action
leaf=sorted(D.collections['D | Serrate blades with petiole'].objects,key=lambda x:x.name)
assert len(leaf)==22 and not D.libraries
A=json.loads(S['annual_windows'])
# During the old autumn flights all geometry and material must stay exactly
# as it was. The separately authored resting blades are never touched.
windows=[(1.,23.,4.0,5.5),*[(a+26.,a+65.,6.,7.)for a,_ in A[1:13]],
         (1389.,1469.,6.,10.),(1632.,1698.,6.,7.)]
def file_sha(p):
    with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert file_sha(Path(D.filepath)) in {
    '8c5bfe39d60c1cf3250bdf505518fc6d199e97c7278bcd1222187e8b9528bd9d',
    '3ad5b4fb8c3793b58bb4a4b735065200bea6ebbb7d0ed46a39f7c340ccb4a090'}
def fc(n):return WIND.fcurves.find('key_blocks["'+n+'"].value')
native={k:fc(n)for k,n in {
    'east':'02 | Prevailing wind','crown':'04 | Outer sprays','turn':'05 | Counter-current',
    'load':'06 | Seasonal weight','tip':'08 | A yielding young leader','cross':'09 | Crosswind from the lawn',
    'return':'10 | Return of the hanging sprays','ae':'Air | root-bound response 02','aa':'Air | root-bound response 04',
    'an':'Air | root-bound response 09','at':'Air | root-bound response 05'}.items()}
assert all(native.values())
def val(k,t):return float(native[k].evaluate(float(t)))
def season(t):
    for a,b,u,v in windows:
        if a<t<b:return float(smooth((t-a)/u)*smooth((b-t)/v))
    return 0.
def response():
    # The local petiole carries a slight lag against the already-authored
    # native branch load. No leaf/branch timing is inferred from a field date.
    x=y=0.;vals=[[],[],[],[]];record=[]
    F=np.arange(1.,1702.0001,.5)
    for t in F:
        ex=.66*(val('east',t-1.)+val('ae',t-1.))+.27*(val('crown',t-1.)+val('aa',t-1.))+.10*val('tip',t-1.)
        ey=.61*(val('cross',t-1.5)+val('an',t-1.5))+.25*(val('turn',t-1.5)+val('at',t-1.5))+.14*val('return',t-1.5)
        x+=.32*(np.clip(ex,-1.05,1.05)-x);y+=.28*(np.clip(ey,-1.05,1.05)-y)
        load=min(1.,math.hypot(x,y)*.86)
        moderation=1.-.24*float(smooth((load-.62)/.38))
        w=season(t)*moderation;sec=(t-1.)/24.
        vals[0].extend((t,x*w));vals[1].extend((t,y*w))
        # Quiet, differing release between template cohorts, not a replacement
        # for the distinct original blade's faster local rib torsion.
        vals[2].extend((t,math.sin(sec*9.1+.72)*w*(.30+.59*load)))
        vals[3].extend((t,math.cos(sec*10.65+1.47)*w*(.29+.61*load)))
        if t in (1,5,7,10,14,22,113,216,337,843,1403,1419,1456,1469,1522,1567,1632,1646,1685,1702):
            record.append([float(t),w, float(x),float(y)])
    return vals,record
track,r= response()
def group():
    G=D.node_groups.new(MOD,'GeometryNodeTree');G.description='Small crosswise flex starting above the original pinned seat and following the old rigid-body breeze.'
    schema(G,'Geometry');schema(G,'Geometry',io='OUTPUT')
    ins={}
    for key,typ,d in [('Cross axis','Vector',(1.,0.,0.)),('Socket index','Int',0),('East weight','Float',0.),
          ('North weight','Float',0.),('Release east','Float',0.),('Release north','Float',0.),('Lamina length','Float',.10)]:
        ins[key]=schema(G,key,'NodeSocket'+typ,default=d).identifier
    N=Nodes(G);i=N.add('NodeGroupInput','Same blade, veins and old local wind',-1050,630)
    geo=i.outputs['Geometry'];P=N.add('GeometryNodeInputPosition','Live unfurled or folded shape',-1050,320).outputs[0]
    A=G.animation_data_create();cur=D.actions.new('Leaf Yield | sampled original breeze');A.action=cur
    acc=[]
    for j,(nm,f)in enumerate(zip(('In-plane load E','In-plane load N','Damped recoil A','Damped recoil B'),track)):
        n=N.add('ShaderNodeValue',nm,-1020,50-j*155)
        c=cur.fcurves.new(n.outputs[0].path_from_id('default_value'),index=0);c.keyframe_points.add(len(f)//2)
        c.keyframe_points.foreach_set('co',f)
        for p in c.keyframe_points:p.interpolation='LINEAR'
        c.update();acc.append(n.outputs[0])
    factor=[N.math('MULTIPLY',p,i.outputs[s],'Native leaf seat orientation',-680,80-j*145)for j,(p,s)in enumerate(zip(acc,('East weight','North weight','Release east','Release north')))]
    a=N.math('ADD',factor[0],factor[1],'Resolve shared wind pressure across the stalk',-440,40)
    b=N.math('ADD',factor[2],factor[3],'A little unsynchronized return',-440,-275)
    q=N.math('ADD',a,b,'Current stalk bending angle in radians',-175,80)
    q=N.math('MAXIMUM',N.math('MINIMUM',q,.116,'Do not lift the canopy silhouette',15,0),-.116,'Bound both bend directions',184,0)
    mask=N.attr(TAG,'No extra motion at the exact original seat',-510,242)
    ang=N.math('MULTIPLY',mask,q,'Tapered petiole alignment above the twig',375,65)
    at=N.add('GeometryNodeSampleIndex','The actual base point from the current old mesh',-558,398)
    at.data_type='FLOAT_VECTOR';at.domain='POINT'
    for j,k in ((geo,'Geometry'),(P,'Value'),(i.outputs['Socket index'],'Index')):N.feed(j,at.inputs[k])
    rotate=N.add('ShaderNodeVectorRotate','Carry the leaf through the downwind curve',593,439);rotate.rotation_type='AXIS_ANGLE'
    for j,k in [(P,'Vector'),(at.outputs[0],'Center'),(i.outputs['Cross axis'],'Axis'),(ang,'Angle')]:N.feed(j,rotate.inputs[k])
    pos=N.add('GeometryNodeSetPosition','Leave the native seat and leaf counts untouched',850,630)
    sel=N.math('GREATER_THAN',N.math('ABSOLUTE',ang,0.0,'Actual nonzero tissue bend',565,163),1.e-7,'Never round or move a protected point',766,125)
    for k,h in [('Geometry',geo),('Position',rotate.outputs[0]),('Selection',sel)]:N.feed(h,pos.inputs[k])
    end=N.add('NodeGroupOutput','Living blade on same leaf socket',1050,650);N.feed(pos.outputs[0],end.inputs[0])
    return G,ins
G,ids=group();data=[]
for j,o in enumerate(leaf):
    m=o.data;k=m.shape_keys
    assert k.use_relative and 'Rib torsion | local wind' in k.key_blocks and TAG not in m.attributes
    P=arr(k.key_blocks[0].data,'co').astype('d')
    tip=P[int(o['blade_tip'])];length=float(np.linalg.norm(tip));ax=tip/length
    a=P@ax;side=P-np.outer(a,ax); _,V=np.linalg.eigh(side.T@side);across=V[:,-1]
    if across[0]<0:across=-across
    s=a/length
    # First cross sections are pinned. Continuity is spread along the living
    # stalk before the inherited, already-moving blade is carried with it.
    confidence=smooth((s-.075)/.25)*(.72+.28*smooth((s-.36)/.61))
    protected=(s<=.075);assert np.all(confidence[protected]==0)
    root=int(np.argmin(np.linalg.norm(P,axis=1)));assert protected[root]
    attribute(m,TAG,confidence)
    m0=o.modifiers.new(MOD,'NODES');m0.node_group=G
    theta=2*math.pi*((j*.61803398875+.205)%1)
    gain=.90+.13*math.sin(j*1.93+.4)
    C={
       'Cross axis':list(across),'Socket index':root,'East weight':.107*gain*math.cos(theta),
       'North weight':.107*gain*math.sin(theta),'Release east':.0165*math.cos(theta*1.3+.2),
       'Release north':.0145*math.sin(theta*1.2+.8),'Lamina length':length}
    for label,val_ in C.items():m0[ids[label]]=val_
    data.append(dict(template=o.name,vertices=len(m.vertices),protected_seat_vertices=int(protected.sum()),
          root_index=root,hinge_weights_sha256=hashlib.sha256(confidence.astype('f').tobytes()).hexdigest(),
          native_rib_action=k.animation_data.action.name,variables=C))
src=Path(D.filepath);h=file_sha(src)
S.frame_set(S.frame_current,subframe=S.frame_subframe);bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0;out.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,check_existing=False)
receipt.write_text(json.dumps(dict(input_name=src.name,input_sha256=h,output=out.name,output_sha256=file_sha(out),output_bytes=out.stat().st_size,
        method='Do not replace existing rib torsion. Bend the native already-deployed leaf in the petiole above a protected socket. The branch wind remains exact.',
        inherited_breeze=WIND.name,guarded_living_windows=windows,breeze_samples=r,templates=data,opening_and_fall_unmodified=True,
        reference='https://doi.org/10.1098/rsif.2018.0010'),indent=2,ensure_ascii=False)+'\n')
print('LEAF YIELD EDITABLE SAVED',out.name,len(data),flush=True)
if len(args)>2:
    import runpy
    src=Path(__file__).resolve().with_name('capture.py')
    sys.argv=[str(src),'--',args[2],'loupe-back@7','stem@216','near@1456','near@1646']
    runpy.run_path(str(src),run_name='__main__')
