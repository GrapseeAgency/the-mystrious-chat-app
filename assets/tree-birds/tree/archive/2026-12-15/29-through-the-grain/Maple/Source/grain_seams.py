"""A surface-only continuation across already aligned, consecutive native leader rings."""
import bpy,sys
from first_green_utils import *
from seats import Nodes
NS='Maple | Through the Grain · '
FIELDS=(('bark_birth','FLOAT'),('bark_light','FLOAT'),('grey_branch','FLOAT'),('outer_grain','FLOAT_VECTOR'))
PLANTS=('1c73bbb','7928c74','69992a4','21eb964','2e31c1c')
def references(S,axes):
    c=D.collections.new(NS+'Evaluated stem readbacks only')
    S.collection.children.link(c);c.hide_render=True
    D0={}
    for o in axes:
        ghost=o.copy();ghost.data=o.data
        ghost.name=NS+'Exact unretouched readback '+o.name.split()[-1][:7]
        c.objects.link(ghost)
        if ghost.animation_data and ghost.animation_data.action:
            a=ghost.animation_data.action.copy()
            for f in list(a.fcurves):
                if f.data_path in ('hide_viewport','hide_render'):a.fcurves.remove(f)
            ghost.animation_data.action=a
        ghost.hide_render=True;ghost.hide_viewport=False
        ghost.hide_set(True)
        D0[o.name]=ghost
    return c,D0
def exact_center(K,mesh,start,label):
    # A full sixteen-sector mean keeps an irregular old bark ring from
    # nudging the true axis while its surface tangent is joined.
    vs=[K.spot(mesh,start+j,label+' native sector '+str(j))for j in range(16)]
    while len(vs)>1:vs=[K.add(vs[j],vs[j+1],label+' sector sum')for j in range(0,len(vs),2)]
    return K.mul(vs[0],1./16.,label+' exact mean')
def r_node(o,side,proxy):
    g,i,out=group(NS+'Follow both sides of '+o.name.split()[-1][:7],[('Signed native shaft','Geometry')],[('Native shaft and uninterrupted skin','Geometry')],-1975,3300)
    g.is_modifier=True;K=Nodes(g);K.point();geo=i.outputs[0]
    idx=K.node('GeometryNodeInputIndex','Original 16 point section order').outputs['Index']
    ring=K.m('FLOOR',K.m('DIVIDE',idx,16.,'Sixteen points in each old ring'),None,'Original section number')
    angle=K.m('MODULO',idx,16.,'Same original phase on both sides')
    t=K.clock();live=K.ramp(t,24.,104.,0.,1.,'Leave the origin and handoff exact; mature incrementally')
    offsets=[];all_fields={name:[]for name,kind in FIELDS}
    size=len(o.data.vertices)//16
    true_cur=K.info(proxy[o.name],'RELATIVE','Original unretouched local shaft')['Geometry']
    for pc,below in side:
        peer=K.info(proxy[pc.name],'RELATIVE','Other already-existing axial section')['Geometry']
        current_x=(size-1)*16 if below else 0
        peer_x=0 if below else len(pc.data.vertices)-16
        final_ring=K.m('SUBTRACT',size-1.,ring,'Distance to the last original section') if below else ring
        influence=K.m('MULTIPLY',live,K.ramp(final_ring,0.,3.25,1.,0.,'Feather over the next few real rings'),'Carry the join into adjacent tissue')
        ja=K.m('ADD',current_x,angle,'Live point on this side')
        jb=K.m('ADD',peer_x,angle,'Same living phase on the neighbour')
        A=K.spot(true_cur,ja,'The original unretouched vertex')
        B=K.spot(peer,jb,'Where the next living section meets it')
        nearA=current_x+(-16 if below else 16);nearB=peer_x+(16 if below else -16)
        Va=K.spot(true_cur,K.m('ADD',nearA,angle,'The local next full sector'),'The actual nearby cortex')
        Vb=K.spot(peer,K.m('ADD',nearB,angle,'The matching other next sector'),'The actual nearby continuation')
        CA=exact_center(K,true_cur,current_x,'This unchanged cylinder centre')
        CB=exact_center(K,peer,peer_x,'The old neighbouring centre')
        NA=exact_center(K,true_cur,nearA,'Centre of the true adjacent ring')
        NB=exact_center(K,peer,nearB,'Centre of the old adjacent neighbour')
        La=K.dist(CA,NA,'Actual axial separation a')
        Lb=K.dist(CB,NB,'Actual axial separation b')
        RA=K.sub(A,CA,'Surface vector of this ring without its centreline')
        RB=K.sub(B,CB,'Surface vector of the same neighbouring section')
        Va0=K.sub(Va,NA,'Local adjacent surface vector')
        Vb0=K.sub(Vb,NB,'Other adjacent surface vector')
        pos_local=-1. if below else 1.
        ta=K.mul(K.sub(Va0,RA,'How the actual radius changes'),K.m('DIVIDE',pos_local,K.m('MAXIMUM',La,.000001,'Keep the true ring separation'),'Original surface derivative a'),'This side’s native radial taper')
        tb=K.mul(K.sub(Vb0,RB,'How the actual other radius changes'),K.m('DIVIDE',-pos_local,K.m('MAXIMUM',Lb,.000001,'Keep the other true ring separation'),'Original surface derivative b'),'Other side’s native radial taper')
        tangent=K.mul(K.add(ta,tb,'Make the two bark tangents agree'),.5,'Shared radial derivative across the join')
        shared=K.mul(K.add(RA,RB,'Same shape across the junction'),.5,'Matched radial surface vector')
        nextR=K.add(shared,K.mul(tangent,K.m('MULTIPLY',La,pos_local,'Actual adjoining distance'),'Match both radial tangents'),'The same taper beyond the border')
        oldDelta=K.sub(B,A,'Only the old inter-ring difference')
        base=K.mul(oldDelta,K.m('MULTIPLY',influence,.5,'Share the tiny correction equally'),'Skin correction at the junction')
        aj=K.ramp(final_ring,0.,1.,0.,1.,'No change of tangent correction on the common ring')
        aj=K.m('MULTIPLY',aj,K.ramp(final_ring,1.,3.07,1.,0.,'Short native tangent correction beyond the shared ring'),'Both sides share the nearby taper')
        base1=K.mul(K.sub(RB,RA,'Subtract the original radial offset already applied'),.5*(1.-(1./3.25)**2*(3.-2./3.25)),'Do not apply the same radial change twice')
        next_change=K.sub(K.sub(nextR,Va0,'Match the native radial tangent only'),base1,'Additional tangent effect')
        offsets.append(K.add(base,K.mul(next_change,K.m('MULTIPLY',live,aj,'Only the active neighbouring rings'),'Keep a natural tangent beyond the seam'),'Continuous cortex and normal slope'))
        for attr,kind in FIELDS:
            a=K.att(attr,kind)
            v0=K.sample(true_cur,ja,a,kind,'Unedited local '+attr)
            v1=K.sample(peer,jb,a,kind,'Same cortex phase across the join '+attr)
            amp=K.m('MULTIPLY',influence,.5,'Equal tissue transition for '+attr)
            delta=(K.mul(K.sub(v1,v0,attr+' direction'),amp,attr+' mix')
                   if kind=='FLOAT_VECTOR' else K.m('MULTIPLY',amp,K.m('SUBTRACT',v1,v0,attr+' seam difference'),attr+' blend'))
            all_fields[attr].append(delta)
    of=offsets[0]
    for p in offsets[1:]:of=K.add(of,p,'Separate ends, one native surface')
    q=geo
    for attr,kind in FIELDS:
        u=K.att(attr,kind)
        for v in all_fields[attr]:
            u=K.add(u,v,'Continue the original '+attr) if kind=='FLOAT_VECTOR' else K.m('ADD',u,v,'Continue the original '+attr)
        if attr in ('bark_light','grey_branch'):u=K.m('MINIMUM',1.,K.m('MAXIMUM',u,0.,'Non-negative original cortex intensity'),'Cortex signal remains bounded')
        q=K.st(q,attr,u,kind)
    # Do not remove or add any of the source axis vertices, and do not move the
    # core through the ground. The ordinary source profile optics are untouched.
    setp=K.node('GeometryNodeSetPosition','The same centreline seen through a continuous surface')
    K.put(setp,'Geometry',q);K.put(setp,'Offset',of)
    caps=[]
    polygons=[p for p in o.data.polygons if len(p.vertices)==16]
    assert len(polygons)==2
    face=K.node('GeometryNodeInputIndex','Original faces, including the original modelling caps').outputs['Index']
    for p,below in side:
        expected=16*(size-1)if below else 0
        cap,=[f for f in polygons if min(f.vertices)==expected]
        caps.append(cap.index)
    active=K.m('GREATER_THAN',t,103.999,'Only after the two real rim positions coincide')
    choices=[K.m('LESS_THAN',K.m('ABSOLUTE',K.m('SUBTRACT',face,c0,'Own original cap polygon'),None,'Face difference'),.01,'Only that inside cap')for c0 in caps]
    select=choices[0]
    for n in choices[1:]:select=K.m('MAXIMUM',select,n,'Only the two meeting interior faces')
    n=K.node('GeometryNodeDeleteGeometry','Suppress an internal cut cap after the rings meet')
    n.domain='FACE';n.mode='ONLY_FACE'
    K.put(n,'Geometry',setp.outputs[0]);K.put(n,'Selection',K.m('MULTIPLY',active,select,'Only the hidden original cap'))
    K.put(out,0,n.outputs['Geometry'])
    o.modifiers.new(NS+'Live cortex along the original timeline','NODES').node_group=g
    return dict(axis=o.name,reference=proxy[o.name].name,suppressed_inner_caps=caps,
                neighbours=[dict(axis=p.name,join_end='top'if b else'bottom')for p,b in side])
def main(S):
    axes=[next(o for o in D.collections['Source woody axes'].objects if o.name.startswith('Wood '+t))for t in PLANTS]
    for p,c in zip(axes,axes[1:]):
        assert c['source_parent_id']==p['source_organ_id'] and c['attachment_along']==1.0 and len(p.data.vertices)%16==len(c.data.vertices)%16==0
    col,refs=references(S,axes)
    # The object depsgraph includes these exact unmodified references despite
    # them being kept out of the render and excluded as selectable actors.
    entries=[]
    for j,x in enumerate(axes):
        side=[]
        if j:side.append((axes[j-1],False))
        if j+1<len(axes):side.append((axes[j+1],True))
        entries.append(r_node(x,side,refs))
    return dict(reference_collection=col.name,hidden_source_reference_count=len(refs),phase_shift=[0]*4,preserved_stems=entries,
                correction_starts_after=24,fully_joined_by=104,matched_surface_tangents=True,hidden_inside_caps_by=104,cortex_fields=[k for k,v in FIELDS],eligible_sections=4,
                basis_unchanged=True)
