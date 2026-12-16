"""Foot-to-wood fit on the exact First Leader Blender bodies.

An appended, editable Geometry Nodes modifier reads the deformed stock and
scion used by the original file. Nothing in either woody donor is translated.
It only lowers an exposed rim, trusting neither a cut-face hit nor a distant
back-side hit. It removes the old microscopic collapsed strip in mature poses.
"""
from pathlib import Path
import sys,hashlib,json
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import bpy,np,arr,attribute,Nodes,schema
D=bpy.data;S=bpy.context.scene
T,O,B=[D.objects[n]for n in ('TRUNK','Scion | extending apical tip','Yoshino | first leader integration')]
MOD='Living Seam | soft shoulders on evaluated wood'
TAG='living_seam_course'
PREP='Living Seam | quiet original ring taper'
TAPER='living_seam_radial_taper'
args=sys.argv[sys.argv.index('--')+1:];out,receipt=map(Path,args[:2])
assert len(B.data.vertices)==176 and len(O.data.vertices)==66 and len(T.data.vertices)==374
assert MOD not in B.modifiers
assert B.parent==T.parent==O.parent
assert np.max(np.abs(np.array(B.matrix_world)-np.array(T.matrix_world)))<1e-7
assert [m.type for m in B.modifiers]==['SUBSURF','LATTICE']
def digest(f):
    with open(f,'rb')as a:return hashlib.file_digest(a,'sha256').hexdigest()
# A material-attached longitudinal coordinate; subdivision interpolates this
# exact cage attribute before the fit reads it. It is not calendar time.
def cage_taper():
    """Reduce the local shoulder, not its old shaft centre or any Key."""
    A=D.node_groups.new(PREP,'GeometryNodeTree')
    A.description='The unchanged eight old ring centrelines; just a more gradual wrap in their radius.'
    schema(A,'Geometry');schema(A,'Geometry',io='OUTPUT')
    U=Nodes(A);g=U.add('NodeGroupInput','Original 176-vertex animated cage',-1000,620).outputs[0]
    p=U.add('GeometryNodeInputPosition','Position at the actual old age',-1000,390).outputs[0]
    idx=U.add('GeometryNodeInputIndex','Eight existing rows',-998,130).outputs[0]
    ring=U.math('FLOOR',U.math('DIVIDE',idx,22.,'Original 22-point row',-810,120),0.,'Actual same ring',-600,110)
    off=U.math('MULTIPLY',ring,22.,'Beginning of that old ring',-384,105)
    total=None
    for j in range(22):
        q=U.add('GeometryNodeSampleIndex',f'Read existing ring point {j:02d}',-130+(j//11)*190,-130-(j%11)*105)
        q.data_type='FLOAT_VECTOR';q.domain='POINT'
        for a,b in ((g,'Geometry'),(p,'Value'),(U.math('ADD',off,float(j),f'Address {j:02d}',-374,-140-j*91),'Index')):
            U.feed(a,q.inputs[b])
        total=q.outputs[0]if total is None else U.vector('ADD',total,q.outputs[0],'Part of the exact ring mean',250+j*48,-110-j*88)
    c=U.vector('SCALE',total,1/22.,'Preserve the native ring axis',1490,-720)
    rad=U.vector('SUBTRACT',p,c,'Only the radius of the existing section',1620,-630)
    attr=U.attr(TAPER,'Quiet radial shoulder profile',1510,455)
    diff=U.math('SUBTRACT',attr,1.,'Weight differs only where the old ridge rises',1730,455)
    time=U.add('GeometryNodeInputSceneTime','Same age already used by this tree',1530,165).outputs['Frame']
    ease=U.map(time,1.,6.,0.,1.,'Leave the established opening pose unchanged',1740,160)
    diff=U.math('MULTIPLY',diff,ease,'Follow first extension instead of popping in',1890,420)

    move=U.add('GeometryNodeSetPosition','Flatten the heel around its own axis',2010,640)
    U.feed(g,move.inputs['Geometry'])
    U.feed(U.vector('SCALE',rad,diff,'Local inward taper',1860,190),move.inputs['Offset'])
    out=U.add('NodeGroupOutput','Same animated cage, gentler heel',2200,640);U.feed(move.outputs[0],out.inputs[0])
    mod=B.modifiers.new(PREP,'NODES');mod.node_group=A;B.modifiers.move(len(B.modifiers)-1,0)

attribute(B.data,TAG,np.repeat(np.linspace(0.,1.,8),22))
taper=[.96,.81,.88,.957,.95,.966,.982,.98]
attribute(B.data,TAPER,np.repeat(taper,22))
cage_taper()
G=D.node_groups.new(MOD,'GeometryNodeTree')
G.description='Follows both original evaluated wood donors; the older model and wind stay in place.'
schema(G,'Geometry');schema(G,'Geometry',io='OUTPUT')
N=Nodes(G)
g=N.add('NodeGroupInput','Original mature-dated join',-1000,900).outputs[0]
outnode=N.add('NodeGroupOutput','One continuous taper',1770,900)
P=N.add('GeometryNodeInputPosition','Actual wind-evaluated strip',-1000,600).outputs[0]
normal=N.add('GeometryNodeInputNormal','Original surface normal',-1000,450).outputs[0]
# Suppress the steep upward/downward normals of a ridge; avoid reading a
# nearly axial hit into the endgrain when trying to measure the host radius.
direct=N.vector('NORMALIZE',N.vector('MULTIPLY',normal,(1.,1.,.23),'Shaft-side direction',-780,420),None,'Unit side direction',-575,420)
layout=N.attr(TAG,'Continuous eight-ring coordinate',-1000,180)
before=N.vector('SCALE',direct,.006,'From just outside',-580,660)
p0=N.vector('ADD',P,before,'Ray starts outside the cortex',-350,660)
d0=N.vector('SCALE',direct,-1.,'Inbound towards the fitted shaft',-360,395)
stock_weight=N.map(layout,.32,.57,1.,0.,'Leave the central overlap unchanged',-785,100)
scion_weight=N.map(layout,.60,.93,0.,1.,'Treat only the old upper tip contact',-780,-160)
# Deliberate contact envelope, measured in meters. At the outboard ends the
# seam finishes just inside the original flank and disappears gracefully.
stock_max=N.map(layout,.18,.47,-.00012,.00022,'Left taper runs into the stock',-785,-450)
scion_max=N.map(layout,.63,.97,.00012,-.000075,'Run under the upper tube',-775,-710)
def solve(donor,weight,envelope,offset,label):
    o=N.add('GeometryNodeObjectInfo',label,-550,offset)
    o.transform_space='RELATIVE';o.inputs['Object'].default_value=donor;o.inputs['As Instance'].default_value=False
    u=N.add('GeometryNodeRaycast','Use the evaluated outer flank',-294,offset)
    u.data_type='FLOAT'
    for w,k in [(o.outputs['Geometry'],'Target Geometry'),(p0,'Source Position'),(d0,'Ray Direction'),(.014,'Ray Length')]:
        N.feed(w,u.inputs[k])
    x=u.outputs['Hit Distance']
    side=N.vector('DOT_PRODUCT',direct,u.outputs['Hit Normal'],'Reject cut faces and the rear wall',-20,offset)
    a=N.map(side,.29,.79,0.,1.,'Only a plausible outer flank',175,offset)
    dist=N.map(x,.0007,.0024,0,1,'Reject remote ridges',-11,offset-180)
    deep=N.map(x,.0084,.0115,1,0,'Reject the far side of the shaft',172,offset-180)
    # A farther hit means the donor lies inward: Q = P + N*(off-distance).
    rel=N.math('SUBTRACT',.006,x,'Donor point relative to the strip',-52,offset-370)
    rel=N.math('ADD',rel,envelope,'Allowed sliver over the woody flank',165,offset-370)
    rel=N.math('MINIMUM',rel,0.,'Only remove excess; never build a shelf',392,offset-370)
    rel=N.math('MAXIMUM',rel,-.00158,'Conservative measured limit',593,offset-370)
    use=N.math('MULTIPLY',a,N.math('MULTIPLY',dist,deep,'Only near the same woody skin',408,offset-105),'Near aligned side only',610,offset)
    use=N.math('MULTIPLY',use,u.outputs['Is Hit'],'Require actual outer contact',805,offset)
    use=N.math('MULTIPLY',use,weight,'Only in the supported transition',1005,offset)
    return N.math('MULTIPLY',rel,use,'Feather back towards the native donor',1215,offset)
lo=solve(T,stock_weight,stock_max,-60,'Original moving stock')
hi=solve(O,scion_weight,scion_max,-650,'Original extending shoot')
# The masks overlap only weakly. Taking minimum rather than adding can never
# double-pull an ambiguous shoulder.
both=N.math('MINIMUM',lo,hi,'Softest applicable native tuck',1150,390)
# Clean sparse face changes without moving any original host geometry.
blur=N.add('GeometryNodeBlurAttribute','Mellow individual ridges',1150,-1110)
blur.data_type='FLOAT';blur.inputs['Iterations'].default_value=2;blur.inputs['Weight'].default_value=.48
N.feed(both,blur.inputs['Value'])
a=N.math('MULTIPLY',both,.53,'Keep measured outer envelope',1295,360)
b=N.math('MULTIPLY',blur.outputs['Value'],.47,'Smooth changing shear',1342,220)
delta=N.math('ADD',a,b,'Continuous contour correction',1490,390)
time=N.add('GeometryNodeInputSceneTime','Same native opening calendar',1275,-988).outputs['Frame']
weight=N.map(time,1.,6.,0.,1.,'Keep the planted opening pose exactly',1490,-936)
delta=N.math('MULTIPLY',delta,weight,'Blend the correction into the original growth',1670,470)

move=N.add('GeometryNodeSetPosition','Nothing else on the tree moves',1430,790)
N.feed(g,move.inputs['Geometry']);N.feed(N.vector('SCALE',direct,delta,'Along local side only',1480,566),move.inputs['Offset'])
# The previous shape keys collapse to a point. A robust bbox test prevents
# numerical fragments at years with no visible joining tissue.
box=N.add('GeometryNodeBoundBox','Recognize the original collapse',1040,1040);N.feed(g,box.inputs['Geometry'])
size=N.vector('DISTANCE',box.outputs['Min'],box.outputs['Max'],'Total visible extent',1260,1050)
gone=N.math('LESS_THAN',size,.00015,'No surface after the original handover',1435,1055)
cut=N.add('GeometryNodeDeleteGeometry','Remove subpixel collapsed triangles',1650,1040);cut.domain='POINT'
N.feed(move.outputs['Geometry'],cut.inputs['Geometry']);N.feed(gone,cut.inputs['Selection'])
N.feed(cut.outputs['Geometry'],outnode.inputs[0])
m=B.modifiers.new(MOD,'NODES');m.node_group=G
B['Living Seam']='Native ring taper and a post-wind contour fit, not a new shoot. Reads both originals and leaves the mature wood untouched.'
S.frame_set(S.frame_current,subframe=S.frame_subframe);bpy.context.view_layer.update()
q=dict(incoming_sha256=digest(bpy.data.filepath),incoming_name=Path(bpy.data.filepath).name,published_base='047d1e80408dcc375c4ac43914675e5a71b55ee1',
    original_join=B.name,course_attr=TAG,fit_modifier=MOD,radial_modifier=PREP,radial_profile=taper,cage_points=176,protected_donors=[T.name,O.name],
    ray_off_m=.006,ray_length_m=.014,max_tuck_m=.00158,collapse_bbox_m=.00015,unchanged_opening_frame=1,full_strength_frame=6,
    retained_original_shapes=True,method='Winds original fixed cage, then feathers only exposed end shoulders over the actual deformed stock/scion and drops the collapsed remnant.')
out.parent.mkdir(parents=True,exist_ok=True);receipt.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,check_existing=False)
q['output_sha256']=digest(out);q['output_bytes']=out.stat().st_size
receipt.write_text(json.dumps(q,indent=2,ensure_ascii=False)+'\n')
print('LIVING SEAM EDITABLE SAVED',out,len(B.data.vertices),flush=True)
if len(args)>2:
    import runpy
    src=Path(__file__).resolve().with_name('capture.py')
    sys.argv=[str(src),'--',args[2],'loupe-back@7','loupe-back@40','shoot@1']
    runpy.run_path(str(src),run_name='__main__')
