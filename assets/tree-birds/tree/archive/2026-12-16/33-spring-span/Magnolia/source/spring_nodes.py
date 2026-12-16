"""Same existing leaf root, donor, length, clock and rotation; change only early span."""
import math
import bpy
GROUP='Spring Span | leaf width catches up to length'
MOD='Spring Span | original leaf-emitter branch'
def ramp():
    g=bpy.data.node_groups.new(GROUP,'GeometryNodeTree')
    for io,n,t in [('INPUT','Original length scale','NodeSocketFloat'),('INPUT','Days from original leaf start','NodeSocketFloat'),
                   ('INPUT','Existing leaf form','NodeSocketFloat'),('INPUT','Original start','NodeSocketFloat'),
                   ('OUTPUT','Original length, developing width','NodeSocketVector'),('OUTPUT','Width fraction','NodeSocketFloat')]:
        g.interface.new_socket(name=n,in_out=io,socket_type=t)
    N,L=g.nodes,g.links
    def n(t,name,x,y):
        a=N.new(t);a.name=a.label=name;a.location=(x,y);return a
    def set(v,s):
        if isinstance(v,bpy.types.NodeSocket):L.new(v,s)
        else:s.default_value=v
    def op(t,name,a,b,x,y):
        q=n('ShaderNodeMath',name,x,y);q.operation=t
        set(a,q.inputs[0]);set(b,q.inputs[1]);return q.outputs[0]
    src=n('NodeGroupInput','Existing individual leaf clock, no calendar change',-1110,315).outputs
    f=op('MULTIPLY','Small form-to-form rate difference',src['Existing leaf form'],1.73,-924,85)
    t=op('MULTIPLY','Keep native timing as a seed, not a random pulse',src['Original start'],.033,-923,-109)
    seed=op('ADD','Original leaf identity',f,t,-735,55)
    s=op('SINE','Repeatable per-planting variation',seed,0.,-553,29)
    a=op('ABSOLUTE','Positive variation',s,0.,-366,27)
    late=op('MULTIPLY_ADD','A 20.5–29 staged-day opening',a,8.5,-183,6)
    late.node.inputs[2].default_value=20.5
    early=op('MULTIPLY_ADD','The young width is only 57–72 percent of its proportional face',a,.15,-182,-218)
    early.node.inputs[2].default_value=.57
    q=n('ShaderNodeMapRange','Smooth to exactly the old full size',18,205)
    q.interpolation_type='SMOOTHSTEP';q.clamp=True
    set(src['Days from original leaf start'],q.inputs['Value'])
    set(0.,q.inputs['From Min']);set(late,q.inputs['From Max']);set(early,q.inputs['To Min']);set(1.,q.inputs['To Max'])
    frame=n('GeometryNodeInputSceneTime','Only within the published annual orchard',-184,-519).outputs['Frame']
    after=op('GREATER_THAN','Do not change the archived small-shoot and study views',frame,1144.5,15,-512)
    before=op('LESS_THAN','Do not rewrite any dates beyond the existing timeline',frame,9904.5,15,-711)
    gate=op('MULTIPLY','Calendar scope comes first',after,before,217,-542)
    offset=op('SUBTRACT','Zero change at the inherited mature width',q.outputs['Result'],1.,222,23)
    masked=op('MULTIPLY','Retain archived studies exactly',offset,gate,446,-220)
    w=op('ADD','Mature blade identical, pale young blade still opening',masked,1.,647,-94)
    width=op('MULTIPLY','Only across the leaf, not along its stalk',w,src['Original length scale'],851,276)
    V=n('ShaderNodeCombineXYZ','Keep the original X and Z, ease Y',1057,295)
    set(src['Original length scale'],V.inputs['X'])
    set(width,V.inputs['Y'])
    set(src['Original length scale'],V.inputs['Z'])
    O=n('NodeGroupOutput','Original writer still owns the leaf attachment',1292,290)
    set(V.outputs[0],O.inputs['Original length, developing width']);set(w,O.inputs['Width fraction'])
    return g
def span_factor(form,start,age):
    seed=abs(math.sin(1.73*form+.033*start))
    t=max(0.,min(1.,age/(20.5+8.5*seed)))
    return (.57+.15*seed)+(.43-.15*seed)*t*t*(3.-2.*t)
