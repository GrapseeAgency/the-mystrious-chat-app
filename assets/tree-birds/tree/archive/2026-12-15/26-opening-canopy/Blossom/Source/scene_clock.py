"""Native time field for spring phase. No animation dependencies or Python in the saved file."""
import bpy
from geometry import Nodes,schema

def phase_clock(schedule):
    assert all((b-a)==43 for a,b in schedule[:-2])
    assert all(b-a==105 for a,b in zip([a for a,_ in schedule[:-3]],[a for a,_ in schedule[1:-2]]))
    assert [tuple(q)for q in schedule[-2:]]==[(1385,1442),(1626,1683)]
    phase=bpy.data.node_groups.new('Opening Canopy | Local spring phase','GeometryNodeTree')
    schema(phase,'Phase','NodeSocketFloat',io='OUTPUT')
    N=Nodes(phase)
    t=N.add('GeometryNodeInputSceneTime','Use the evaluated native frame, including subframes',-920,110).outputs['Frame']
    F=schedule[0][0]
    elapsed=N.math('SUBTRACT',t,F,'First post-planting spring',-700,110)
    yearly=N.math('FLOORED_MODULO',elapsed,105.,'Original 105-frame young season windows',-460,110)
    young=N.map(yearly,0.,43.,0.,1.,'Reduce to the existing young leaf-out interval',-200,110,curve='LINEAR')
    def sw(c,a,b,label,x,y):
        n=N.add('GeometryNodeSwitch',label,x,y);n.input_type='FLOAT'
        for key,src in (('Switch',c),('False',a),('True',b)):N.feed(src,n.inputs[key])
        return n.outputs[0]
    unplanted=N.math('LESS_THAN',t,F,'Leave the first planted leaves alone',-460,-100)
    young=sw(unplanted,young,1.,'Beginning already in leaf',40,110)
    phases=[]
    for j,(a,b) in enumerate(schedule[-2:]):
        y=-330-j*230
        p=N.map(t,a,b,0.,1.,'Longer mature spring',-200,y,curve='LINEAR')
        c=N.math('LESS_THAN',t,a,'Rest remains in the earlier material',-460,y)
        phases.append(sw(c,p,1.,'Nothing changes before the new leaves',40,y))
    gate=N.math('LESS_THAN',t,schedule[-1][0], 'Use the appropriate mature spring',275,-230)
    mature=sw(gate,phases[1],phases[0],'Mature return',505,-330)
    is_young=N.math('LESS_THAN',t,1327.,'Keep the two long cycles distinct',270,-25)
    V=sw(is_young,mature,young,'Exact native scene dates',725,110)
    q=N.add('NodeGroupOutput','0 starts the pulse; 1 returns the original blade',940,110);N.feed(V,q.inputs['Phase'])
    return phase
