"""One source-defined f132 sample between original f128/f136; no native load."""
import hashlib
from pathlib import Path
import sys

# The exact already-published upper fork producer is an explicit dependency.
PAIR_SHA="3922571a4317bacdc4b73fb98eb02674e798713f3a798c7303626e20e623665d"

def main():
    if len(sys.argv)!=3:
        raise SystemExit("usage: make_authored_f132.py PINNED_PAIR_PRODUCER.py PINNED_R11.blend")
    raw=Path(sys.argv[1]).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PAIR_SHA:
        raise ValueError("wrong published f128/f136 producer")
    src=raw.decode()

    def edit(old,new):
        nonlocal src
        if src.count(old)!=1:
            raise ValueError("published producer layout mismatch")
        src=src.replace(old,new,1)

    # Keep the pinned producer's exact archive/visibility/world transforms, ancestry,
    # polygon/edge gates, and GLB builder. Change only its selected authored pose.
    edit(
        '    key="Visible phase · "+str(t)\n'
        '    assert world_shape(n,t)[1]=={key:1.}\n'
        '    v,=(x["ar"] for x in shape[n].values() if x["name"]==key)\n',
        '''    assert t==132
    source_weights={"Visible phase · 128":0.5,"Visible phase · 136":0.5}
    original=action_curves[n+" [shape]"]
    for key,edge_values in zip(source_weights,((1.,0.),(0.,1.))):
        path='key_blocks["'+key+'"].value'
        ac=original[path]
        between=[(float(p[1][0]),float(p[1][1]),int(ipo)) for p,ipo in ac if 128<=p[1][0]<=136]
        # Blender 4.3.2 BEZT_IPO_LIN==1 (not a fitted or inferred curve).
        assert between==[(128.,edge_values[0],1),(136.,edge_values[1],1)]
    assert not any(x["name"]=="Visible phase · 132" for x in shape[n].values())
    v,weights=world_shape(n,t)
    assert weights==source_weights
''')
    edit('scope="Original Maple upper fork, origin f128 and f136 discrete pre-modifier shape samples. Separate poses, no tween, mesh foliage, soil, native render, or contact after modifiers."',
         'scope="One exact source-defined relative-key sample at origin f132 before modifiers. Original f128/f136 keys, both weight 0.5 via stored LINEAR actions; no independent f132 mesh key, fabricated pose, baked animation, foliage, soil, native render, or evaluated attachment."')
    edit('for t in (128,136):','for t in (132,):')
    edit('            "shape":"Visible phase · "+str(t),"coefficient":1.0}})',
         '''            "authored_relative_shape_coefficients":{"Visible phase · 128":0.5,"Visible phase · 136":0.5},
            "authored_curve_interpolation":"LINEAR","has_independent_f132_mesh_key":False}})''')
    edit('increment=late[1]["leader_tip_z_mm"]-late[0]["leader_tip_z_mm"]\n'
         'assert 26<increment<28 and abs(late[1]["lateral_tip_z_mm"]-late[0]["lateral_tip_z_mm"])<.05',
         '''assert len(late)==1 and 397.97<late[0]["leader_tip_z_mm"]<397.99
assert 342.62<late[0]["lateral_tip_z_mm"]<342.64''')
    edit('"leader_z_increment_mm":increment,"poses":late',
         '"frame":132,"shape_weights":{"Visible phase · 128":0.5,"Visible phase · 136":0.5},"poses":late')
    # The unchanged pinned parser accepts the master as its sole positional input.
    sys.argv=[sys.argv[0],sys.argv[2]]
    exec(compile(src,"pinned_upper_fork_producer.py","exec"),{"__name__":"__main__"})

if __name__=="__main__":
    main()
