"""Flesh the same petiole at its two living joints; do not move either joint."""
from pathlib import Path
import sys, json, hashlib
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from first_green_utils import D,bpy,new,attach,op,vec,ramp,blend,paint,attr
BASE='50e002333bcd8e8dfc075a05ff527bd282aa1b87ffe1372d4cd68db033de06b2'
PARENT='f58289105c3c11dc1808a7af9ccf87d1d0b20bda'
OLD='Between the Lobes | An old leaf, a continuous petiole'
NS='Maple | At the Leaf Seat · '
LEAF='Lamina | two surfaces; mottled pigment and translucent edges'
DRY='Between the Lobes | Time in fallen leaves'
STALK='Between the Lobes | Living petiole cuticle'
def split(g,x,k,t,l=0):
    q=new(g,'ShaderNodeSeparateXYZ',t,k,l);attach(g,q,0,x);return q.outputs[:3]
def before(s):return s.links[0].from_socket if s.is_linked else tuple(s.default_value) if hasattr(s.default_value,'__len__') else s.default_value
def piece(g,t,a,b,c,d,k,x,label,y):
    up=ramp(g,t,a,b,0.,k,label+' rise',x,y)
    down=ramp(g,t,c,d,1.,0.,label+' taper',x,y-185)
    return op(g,'MULTIPLY',up,down,label,x+188,y)
def skin():
    o=D.materials[STALK];m=o.copy();m.name=NS+'Herbaceous stalk cuticle'
    t=m.node_tree
    fibre=next(n for n in t.nodes if n.type=='ATTRIBUTE'and n.attribute_name=='bl_fibre')
    x,y,u=split(t,fibre.outputs['Vector'],580,'Existing stalk meridians',820)
    base=ramp(t,u,0.,.37,.57,0.,'Soft green-brown at the wood seat',760,820)
    apex=ramp(t,u,.61,1.,0.,.52,'Muted color where the rays enter',760,565)
    sheen=ramp(t,y,-1.,1.,.88,1.0,'One faint darker side',770,340)
    climate=paint(t,'seat_local_annual',580,100).outputs['Fac']
    fall=ramp(t,climate,86.,139.,0.,1.,'Read the existing senescent window',777,20)
    vein=blend(t,fall,(.211,.175,.060,1.),(.271,.092,.023,1.),'Tint follows the same season',1060,20)
    n=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED' and n.outputs[0].is_linked)
    q=blend(t,op(t,'MULTIPLY',base,sheen,'Duller near the socket',986,795),
      before(n.inputs['Base Color']),(.231,.114,.040,1.),'A transition, not a line on bark',1210,765)
    q=blend(t,op(t,'MULTIPLY',apex,sheen,'Throat strength',1170,397),q,vein,'The stalk softens into the first veins',1410,765)
    k=op(t,'ADD',base,apex,'Fade the inner sheen near each end',956,410)
    r0=before(n.inputs['Roughness'])
    r=op(t,'ADD',r0,op(t,'MULTIPLY',k,op(t,'SUBTRACT',.735,r0,'Matte cuticle difference',1064,174),'Only at the two ends',1263,174),'Matte shoulder and blade throat',1465,174)
    attach(t,n,'Base Color',q);attach(t,n,'Roughness',r)
    n.location=(1637,789)
    for a in t.nodes:
        if a.type=='OUTPUT_MATERIAL':a.location=(1967,736)
    o.use_fake_user=True
    return m
def rays():
    o=D.materials[LEAF];m=o.copy();m.name=NS+'Lamina at the vascular fan'
    g=m.node_tree
    b=next(x for x in g.nodes if x.type=='ATTRIBUTE'and x.attribute_name=='sv_bands')
    _,rad,lamina=split(g,b.outputs['Vector'],4000,'Use the existing ray distance',1020)
    a=ramp(g,rad,.027,.214,.26,0.,'Soft only at the vascular fan',4260,1020)
    w=op(g,'MULTIPLY',a,lamina,'No pigment outside the actual blade',4498,1020)
    n=next(x for x in g.nodes if x.type=='BSDF_PRINCIPLED'and x.outputs[0].is_linked)
    old=before(n.inputs['Base Color'])
    tint=blend(g,1.,old,(1.14,.83,.64,1.),'Retain the old hue and darken its throat only',4690,808,'MULTIPLY')
    s=blend(g,w,old,tint,'A gradual palmate fan, not a dotted mark',4890,1020)
    attach(g,n,'Base Color',s)
    o.use_fake_user=True
    return m
def replace(g,geom,a,b,x,y,label):
    n=new(g,'GeometryNodeReplaceMaterial',label,x,y)
    attach(g,n,'Geometry',geom);attach(g,n,'Old',a);attach(g,n,'New',b)
    return n.outputs['Geometry']
def shape(skinmat,blademat):
    source=D.node_groups[OLD];g=source.copy();g.name=NS+'One continuous petiole'
    old=g.nodes['A fine sheath along the evaluated connection'].outputs[0]
    join=g.nodes['The inherited lamina and refined petiole']
    blade=g.nodes['Retain blade and hairs without the old petiole'].outputs[0]
    for l in list(join.inputs[0].links):g.links.remove(l)
    f=attr(g,'bl_fibre','FLOAT_VECTOR',630,-222)
    _,_,t=split(g,f,820,'Fraction of the same 19-ring stalk',-220)
    root=piece(g,t,.013,.112,.155,.36,.44,1340,'Small basal shoulder',-30)
    tip=piece(g,t,.741,.842,.918,.993,.225,1340,'Soft widening below the blade',-497)
    amount=op(g,'ADD',root,tip,'Flesh only near each joint',1720,-50)
    pos=new(g,'GeometryNodeInputPosition','Every evaluated native ring',765,-686).outputs['Position']
    ix=new(g,'GeometryNodeInputIndex','Original 19 × 8 order',770,-919).outputs[0]
    ring=op(g,'FLOOR',op(g,'DIVIDE',ix,8.,'Each ring',960,-955),None,'Original ring index',1167,-953)
    mer=op(g,'FLOORED_MODULO',op(g,'ADD',ix,4.,'Opposite meridian',967,-1139),8.,'Antipodal vertex',1168,-1137)
    antipode=op(g,'ADD',op(g,'MULTIPLY',ring,8.,'First ring vertex',1365,-945),mer,'Opposite within the same ring',1561,-945)
    q=new(g,'GeometryNodeSampleIndex','Preserve the native centre of every ring',1770,-856)
    q.data_type='FLOAT_VECTOR';q.domain='POINT';q.clamp=False
    for k,v in [('Geometry',old),('Index',antipode),('Value',pos)]:attach(g,q,k,v)
    r=vec(g,'SUBTRACT',pos,q.outputs['Value'],'Across the original meridians',1983,-907)
    s=vec(g,'SCALE',r,op(g,'MULTIPLY',amount,.5,'A symmetric expansion',1984,-381),'No centreline change',2177,-934)
    n=new(g,'GeometryNodeSetPosition','The same two precise seats and a softer shoulder',2378,770)
    attach(g,n,'Geometry',old);attach(g,n,'Offset',s)
    year=new(g,'GeometryNodeInputSceneTime','Read the original calendar, do not change it',1893,-100).outputs['Frame']
    year=op(g,'FLOORED_MODULO',op(g,'ADD',year,51.,'The same dormant boundary',2101,120),180.,'The inherited annual phase',2301,100)
    a=new(g,'GeometryNodeStoreNamedAttribute','Carry phase into the local stalk pigment only',2607,770)
    a.domain='POINT';a.data_type='FLOAT'
    attach(g,a,'Name','seat_local_annual');attach(g,a,'Geometry',n.outputs['Geometry']);attach(g,a,'Value',year)
    bath=replace(g,a.outputs['Geometry'],D.materials[STALK],skinmat,2827,770,'Living cuticle only')
    rays0=replace(g,blade,D.materials[LEAF],blademat,2827,1615,'Soften the start of the original rays')
    g.links.new(rays0,join.inputs[0]);g.links.new(bath,join.inputs[0])
    join.location=(3051,1555);g.nodes['Further along'].location=(3277,1555)
    source.use_fake_user=True
    g['original_geometry_group']=OLD;g['preserved_rings']='0 and 18, with every existing ring centre, blade, two ends and other seasons unchanged'
    return g
def baseline_sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if __name__=='__main__':
    out,receipt=map(Path,sys.argv[sys.argv.index('--')+1:])
    source=Path(D.filepath);assert baseline_sha(source)==BASE and not out.exists()
    scenes=[(s.name,s.frame_end,s.frame_current,s.camera.name if s.camera else None)for s in D.scenes]
    m,v=skin(),rays(); g=shape(m,v)
    O=D.collections['07 | Inherited leaf palette · hidden in scene']
    objects=[]
    for leaf in sorted(O.objects,key=lambda x:x.name):
        if leaf.type!='MESH':continue
        mod=leaf.modifiers[-1];assert mod.node_group.name==OLD
        mod.node_group=g;objects.append(leaf.name)
    assert len(objects)==19 and D.node_groups[DRY]
    S=D.scenes['Maple | Between the Lobes'];O0=D.scenes['Maple | Where the Wing Fell · origin']
    S['leaf_seat_parent_sha256']=BASE
    receipt0=dict(previous_main=PARENT,source_sha256=BASE,objects=objects,old_group=OLD,new_group=g.name,dry_group_untouched=DRY,
        materials=[m.name,v.name],source_scenes=scenes,vertical_season_rotation='same existing frame+51 mod 180, observed only by pigmentation',
        scope='Only 19 native living leaf templates on the established plant. No woody geometry, original socket, dry-leaf touchpoints, camera, age, origin, season, wind or previous fall graph is moved.',
        native_anchors='Exact t=0,t=1 rings and every existing meridian centre; only the little proximal and distal relief with thin-tissue tone.')
    D.texts.new(NS+'Start here').from_string('''Keep the same mature and young wood, leaves and recurring seasons. Right after the living petiole seats against the branch, it has a very small natural shoulder rather than a thin wire. Toward the blade, it grows gently into the old palm of veins. Both old seats and the whole blade remain registered; no change was made to the root, buds, stems, fallen blades or the annual cycles.''')
    D.texts.new(NS+'Native ledger').from_string(json.dumps(receipt0,indent=2,ensure_ascii=False))
    D.texts.new(NS+'leaf_seat.py').from_string((HERE/'leaf_seat.py').read_text())
    assert scenes==[(s.name,s.frame_end,s.frame_current,s.camera.name if s.camera else None)for s in D.scenes]
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.edit.use_global_undo=False
    bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
    receipt.write_text(json.dumps(receipt0,indent=2,ensure_ascii=False))
    print('LEAF SEAT SAVED',out.stat().st_size,len(objects),len(g.nodes),flush=True)
