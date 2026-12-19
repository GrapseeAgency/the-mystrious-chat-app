"""Magnolia Open Dome follow-up: establish lower boughs before the apex.

This changes only the age controls inside the existing world-coordinate crown
field. The bank, source Mesh/Keys, rest geometry, roots, donor shapes, native
phenology/wind, exact adult silhouette, and winter perch are not rewritten.
The timing is an art decision, not a reconstruction of plant measurements.

Default runs a dense numerical fixture. Blender --python ... -- --inspect-rig
installs the editable nodes in memory on the exact published R9 input only.
This development step never saves a candidate or edits a published master.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

BASE_SHA256 = "61e0f1f45b70030829708edb10c8402cfbeed3c1d295446fa70cff6ce155529b"
FLOOR = .58
START, END = 4200., 8650.
ZONES = (.85, 5.10)  # Height above the exact inherited collar, in world metres.
WINDOWS = {
    "Spread": ((4200., 7900.), (4930., 8650.)),
    "Settle": ((4480., 8100.), (5300., 8650.)),
}
FORMS = {
    "orchard": ((.23, 2.6, 4.55, .115, .075), 1034),
    "profile": ((.65, 4.8, 6.3, .210, .135), 1033),
}
MODIFIER = "R9 Open Dome | long branches beneath the crown"
CROWN = {"Spread": "Mature shoulder weight", "Settle": "Age-weighted lowering"}
OLD_CLOCK = "Spreading begins after juvenile growth"
MARK = "R9 Magnolia | staggered bough growth"


def smooth(t):
    t = np.clip(t, 0., 1.)
    return t*t*(3.-2.*t)


def age(q, frames, key):
    """Smooth start and end dates are blended by real height above the collar."""
    (lo0, lo1), (hi0, hi1) = WINDOWS[key]
    h = smooth((q - ZONES[0]) / (ZONES[1] - ZONES[0]))
    a = lo0 + (hi0-lo0)*h
    b = lo1 + (hi1-lo1)*h
    return smooth((frames - a) / (b - a))


def integral(q, a, b):
    t = np.clip((q-a)/(b-a), 0., 1.)
    return (b-a)*(t**3-.5*t**4) + np.maximum(q-b, 0.)


def fixture():
    z = np.linspace(0., 13., 1301)[None,:]
    q = np.maximum(z - FLOOR, 0.)
    frames = np.concatenate(([1222., 1258., 3770.], np.linspace(4200.,8650.,1781),[9552.,9564.,9580.,9893.]))[:,None]
    sc, st = age(q,frames,"Spread"),age(q,frames,"Settle")
    assert not np.any(sc[frames[:,0]<=START]) and not np.any(st[frames[:,0]<=START])
    assert np.all(sc[frames[:,0]>=END]==1.) and np.all(st[frames[:,0]>=END]==1.)
    assert np.all(np.diff(sc,axis=0)>=0) and np.all(np.diff(st,axis=0)>=0)
    assert np.all(sc>=st)
    seq = {k:age(np.array([.85,5.10]),6250.,k).tolist() for k in WINDOWS}
    assert all(row[0]-row[1]>.15 for row in seq.values())
    report = {}
    for name, ((gain, a, b, dx, dy), _) in FORMS.items():
        drop = -gain*(integral(q,0.,.78)-integral(q,a,b))
        shoulder = smooth(q/1.80)*(1.-.45*smooth((q-5.40)/3.))
        znew = z + st*drop
        xscale,yscale = 1.+dx*sc*shoulder,1.+dy*sc*shoulder
        jz = np.diff(znew,axis=1)/np.diff(z,axis=1)
        if np.min(jz) < 1.-gain-1e-9 or np.min(xscale)<1. or np.min(yscale)<1.:
            raise AssertionError(f"{name}: the candidate field folds or inverts spatially")
        collar = z[0]<=FLOOR
        assert np.array_equal(znew[:,collar],np.broadcast_to(z[:,collar],znew[:,collar].shape))
        assert np.all(xscale[:,collar]==1.) and np.all(yscale[:,collar]==1.)
        report[name]={"vertical_local_scale_min":float(jz.min()),
                      "radial_scale_min":float(min(xscale.min(),yscale.min()))}
    return {"age_lower_upper_f6250":seq,"field_shape_samples":int(sc.size),"forms":report}


def install():
    import bpy
    if bpy.app.version[:3]!=(4,3,2):
        raise ValueError("use Blender 4.3.2, as in the original author gate")
    with Path(bpy.data.filepath).open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=BASE_SHA256:
            raise ValueError("this development fixture requires the exact published R9 parent")
    groups = {}
    for form, (_, total) in FORMS.items():
        name = f"R9 Magnolia | {form} | protected collar"
        g = bpy.data.node_groups.get(name)
        targets = [o for o in bpy.data.objects if o.modifiers.get(MODIFIER)
                   and o.modifiers[MODIFIER].node_group == g]
        if not g or len(targets)!=total:
            raise ValueError(f"{form}: published crown roster changed")
        n = g.nodes
        old, q, clock = n[OLD_CLOCK],n["Only above the soil collar"],n["Original phenology clock"]
        if any(len(n[target].inputs[1].links)!=1 or
               n[target].inputs[1].links[0].from_node!=old for target in CROWN.values()):
            raise ValueError(f"{form}: age ports no longer match the published graph")
        groups[form]=(g,old,q,clock)
    for form, (g,old,q,clock) in groups.items():
        n, link = g.nodes,g.links.new
        panel = n.new("NodeFrame");panel.name=panel.label=MARK
        panel.location=(-1400.,-600.)
        def wire(value,socket):
            if isinstance(value,bpy.types.NodeSocket):
                link(value,socket)
            else:
                socket.default_value=value
        def node(kind,label,x,y):
            o=n.new(kind);o.name=o.label=label;o.parent=panel;o.location=(x,y)
            return o
        def smoothmap(value,a,b,label,x,y):
            o=node("ShaderNodeMapRange",label,x,y)
            o.data_type="FLOAT";o.interpolation_type="SMOOTHSTEP";o.clamp=True
            for k,v in (("Value",value),("From Min",a),("From Max",b),
                        ("To Min",0.),("To Max",1.)):
                wire(v,o.inputs[k])
            return o.outputs["Result"]
        def shift(early,late,h,label,x,y):
            o=node("ShaderNodeMath",label,x,y);o.operation="MULTIPLY_ADD"
            wire(h,o.inputs[0]);o.inputs[1].default_value=late-early;o.inputs[2].default_value=early
            return o.outputs[0]
        altitude=smoothmap(q.outputs[0],*ZONES,"Lower shoulder to upright apex",0,0)
        for idx,(key, ((start_lo,end_lo),(start_hi,end_hi))) in enumerate(WINDOWS.items()):
            y=-460*idx
            a=shift(start_lo,start_hi,altitude,key+" starts lower first",235,y)
            b=shift(end_lo,end_hi,altitude,key+" finishes lower first",235,y-220)
            w=smoothmap(clock.outputs["Frame"],a,b,key+" weight by age and height",480,y)
            wire(w,n[CROWN[key]].inputs[1])
        if old.outputs["Result"].is_linked:
            raise ValueError(f"{form}: unexpected original age-node consumer")
        n.remove(old)
    return {name:total for name,(_,total) in FORMS.items()}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--inspect-rig",action="store_true")
    args=ap.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:])
    out=fixture()
    if args.inspect_rig:
        out["in_memory_graph_targets"]=install()
    print("MAGNOLIA STAGGERED GROWTH "+json.dumps(out,sort_keys=True),flush=True)


if __name__=="__main__":
    main()
