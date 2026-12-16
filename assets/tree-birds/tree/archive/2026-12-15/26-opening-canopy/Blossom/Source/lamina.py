"""Optional true three-dimensional opening on the existing Yoshino blade meshes.

The source cages, lower petiole, summer/autumn shape keys and leaf seats are
not rewritten. The new deformation is carried on the original blade vertices.
"""
import bpy, math
import numpy as np
from geometry import Nodes, arr, attribute, schema, smooth

PREFIX='opening_canopy_'
def unit(a):
    assert np.linalg.norm(a)>1e-8
    return a/np.linalg.norm(a)

def analyse(o):
    m=o.data;p=arr(m.vertices,'co').astype('d')
    tip_id=int(o['blade_tip'])
    tip=p[tip_id]
    ax=unit(tip)
    longitudinal=p@ax
    side=p-np.outer(longitudinal,ax)
    W,V=np.linalg.eigh(side.T@side)
    across=unit(V[:,-1])
    normal=unit(np.cross(across,ax))
    if normal[1]>0:
        across=-across;normal=-normal
    s=p@across;h=p@normal
    L=float(longitudinal[tip_id])
    petiole=np.zeros(len(p),bool)
    # Authored material indices identify intact stalk surfaces, including their
    # seams. The source records the first explicitly authored stalk vertex.
    start=int(o['petiole_first'])
    protected={'Cherry | sap and cork','Cherry | nectary','Cherry | amber nectary lip'}
    for face in m.polygons:
        if m.materials[face.material_index].name in protected:
            petiole[list(face.vertices)]=True
    # Leaf-venation and hair additions also follow the lamina, including
    # vertices after the old 'petiole_first' array marker.
    sockets=arr(m.attributes['petiole_vertex'].data,'value',1,'i')[:,0]
    fixed=((sockets>=0)&(sockets<315))|((sockets>=2000)&(sockets<2144))|((sockets>=3000)&(sockets<3324))
    assert np.array_equal(petiole,fixed) and petiole.sum()==783,(o.name,int(fixed.sum()),int(petiole.sum()))
    root=float(np.clip(np.percentile(longitudinal[petiole],95),.08*L,.34*L))
    t=(longitudinal-root)/(L-root)
    g=smooth(t/.22)*(0.78+0.22*np.sin(np.pi*np.clip(t,0,1)))
    g[petiole]=0
    q=np.abs(s)
    max_angle=math.radians(65.0)
    theta=max_angle*g*(0.90+0.10*np.minimum(q/np.maximum(np.percentile(q,94),1e-8),1))
    pigment=smooth(t/.20);pigment[petiole]=0
    assert np.all(theta[petiole]==0)
    desc=dict(vertices=len(p),petiole_vertices=int(petiole.sum()),petiole_first=start,
              fixed_petiole_indices=np.flatnonzero(petiole).tolist(),blade_tip=tip_id,
              axial_length=L,across=[float(v) for v in across],normal=[float(v) for v in normal],
              template_x_width=float(np.ptp(p[:,0])),active_vertices=int(np.count_nonzero(theta)))
    return theta,pigment,desc

def skin_copy(m):
    k=bpy.data.materials.get('Opening Canopy | '+m.name)
    if k:return k
    k=m.copy();k.name='Opening Canopy | '+m.name
    g=k.node_tree
    p=next(q for q in g.nodes if q.type=='BSDF_PRINCIPLED')
    x,y=p.location
    f=g.nodes.new('ShaderNodeAttribute');f.label='Temporary colour, only on the opening blade';f.attribute_name=PREFIX+'pigment';f.location=(x-420,y+160)
    shade=Nodes(g)
    f=shade.math('MULTIPLY',f.outputs['Fac'],.58,'Keep the inherited veins visible',x-230,y+180)
    base=p.inputs['Base Color'];prior=base.links[0].from_socket if base.is_linked else tuple(base.default_value)
    m=shade.add('ShaderNodeMixRGB','Bronze-green to the original leaf skin',x-200,y+10)
    shade.feed(prior,m.inputs[1]);m.inputs[2].default_value=(.185,.128,.029,1.)
    shade.feed(f,m.inputs[0]);shade.feed(m.outputs[0],base)
    return k

def group_for(o,phase_clock,material_pairs,lag,amplitude,start_phase,end_phase,info):
    G=bpy.data.node_groups.new('Opening Canopy | '+o.name.split(' | ')[0],'GeometryNodeTree')
    schema(G,'Geometry');schema(G,'Geometry',io='OUTPUT')
    schema(G,'Fold intensity','NodeSocketFloat',default=amplitude)
    schema(G,'Start phase','NodeSocketFloat',default=start_phase+lag)
    schema(G,'Expansion phase','NodeSocketFloat',default=end_phase+lag)
    N=Nodes(G)
    i=N.add('NodeGroupInput','Existing leaf anatomy',-930,120)
    p=N.add('GeometryNodeGroup','Original annual dates, copied as an editable clock',-920,-110);p.node_tree=phase_clock
    phase=p.outputs['Phase']
    t=N.map(phase,i.outputs['Start phase'],i.outputs['Expansion phase'],1.,0.,'Each cohort opens gradually',-690,-110)
    ready=N.map(phase,.001,.18,0.,1.,'A quiet start before an exposed blade',-680,-310)
    bb=N.add('GeometryNodeBoundBox','Measure the live leaf before adding any fold',-920,370)
    N.feed(i.outputs['Geometry'],bb.inputs['Geometry'])
    width=[]
    for j,side in enumerate(('Max','Min')):
        v=N.add('ShaderNodeSeparateXYZ',side+' native crosswise extent',-695,510-j*190)
        N.feed(bb.outputs[side],v.inputs[0]);width.append(v.outputs['X'])
    span=N.math('SUBTRACT',width[0],width[1],'Actual width of this animated prototype',-455,450)
    W=info['template_x_width']
    available=N.map(span,W*.40,W*.79,0.,1.,'Leave an already folded original blade alone',-230,430)
    fold=N.math('MULTIPLY',t,i.outputs['Fold intensity'],'Blade deployment',-460,-105)
    fold=N.math('MULTIPLY',fold,ready,'Return to the original surface',-230,-115)
    fold=N.math('MULTIPLY',fold,available,'Do not add a second fold to a closed blade',0,120)
    pos0=N.add('GeometryNodeInputPosition','Current vertices, not the later flat reference',-459,-315).outputs['Position']
    a=tuple(info['across']);b=tuple(info['normal'])
    q=N.vector('DOT_PRODUCT',pos0,a,'Signed distance of the live blade from its fold axis',-225,-296)
    qabs=N.math('ABSOLUTE',q,0.,'Mirror the two margins',0,-422)
    th=N.attr(PREFIX+'angle','Retained petiole and glands carry zero angle',-220,-545)
    angle=N.math('MULTIPLY',fold,th,'Angle around the live longitudinal contour',0,-600)
    h=N.math('COSINE',angle,0.,'Crosswise component',193,-332)
    h=N.math('SUBTRACT',h,1.,'Only draw a margin inward from its present position',380,-332)
    h=N.math('MULTIPLY',q,h,'Crosswise displacement',565,-333)
    z0=N.math('SINE',angle,0.,'Raise the two blade margins',203,-600)
    v=N.math('MULTIPLY',qabs,z0,'Local elevation follows actual remaining width',420,-590)
    A=N.vector('SCALE',a,h,'Toward the midrib',750,-330)
    B=N.vector('SCALE',b,v,'Above the original face',750,-570)
    off=N.vector('ADD',A,B,'One continuous surface',940,-330)
    pos=N.add('GeometryNodeSetPosition','Unfold without changing the petiole',1180,120)
    N.feed(i.outputs['Geometry'],pos.inputs['Geometry']);N.feed(off,pos.inputs['Offset'])
    mask=N.math('GREATER_THAN',fold,1e-6,'Bypass native geometry outside the opening interval',950,-100)
    N.feed(mask,pos.inputs['Selection'])
    g=pos.outputs['Geometry']
    pg=N.attr(PREFIX+'lamina','Pick out blade tissue, never the leaf seat',750,-810)
    c=N.math('MULTIPLY',fold,pg,'Local flush fades away',940,-810)
    g=N.store(g,PREFIX+'pigment',c,'Temporary pigment in this lamina',1410,120)
    for j,(m,km) in enumerate(material_pairs):
        s=N.add('GeometryNodeMaterialSelection','Only the original blade skin',1430,-180-j*130);s.inputs['Material'].default_value=m
        use=N.math('MULTIPLY',mask,s.outputs[0],'Smoothly match the original skin at zero',1640,-200-j*130)
        n=N.add('GeometryNodeSetMaterial','Remains reversible',1845+j*220,120);n.inputs['Material'].default_value=km
        N.feed(g,n.inputs['Geometry']);N.feed(use,n.inputs['Selection']);g=n.outputs['Geometry']
    z=N.add('NodeGroupOutput','Exact inherited leaf after expansion',2095+len(material_pairs)*220,120);N.feed(g,z.inputs['Geometry'])
    k=o.modifiers.new('Opening Canopy | lamina and new growth','NODES');k.node_group=G
    return G,k
