"""Maple | Air Between the Boughs, a new editable reconstruction from exact R8.

Provisional source checkpoint: full native validation and visual acceptance are pending.

The existing timeline, fixed cameras, coordinates, mesh/key datablocks, and
per-leaf occurrence and seed flight actions stay authored as before. A single
additive continuous field after their existing stacks moves the visible
crown tissue, buds, flying leaves and fruit together. The field is exactly
zero at exposed roots, the low fork, and grass height.
"""
import argparse
from collections import Counter
from hashlib import file_digest
import json
from pathlib import Path
import sys

import bpy
import numpy as np

MASTER="8390cacdf609c9b590521bf9754dda123ef452071ff66724d57c5cd96b8d9a8d"
COMMIT="e296f72819ddd423cef80e3402069a67ca5f6fdc"
NS="Maple R9 | Air Between the Boughs"
SCENE="Maple | Between the Lobes"
ORIGIN="Maple | Where the Wing Fell · origin"
R8_NOTE="Maple | Five and Seven reconstruction"
LEAF_LEDGER="Maple | Staying with the Moss · Edit ledger"
GROUND_GUARD=1.62
PADDING=.28
# These are exactly named groups in the native mature scene, not all meshes.
EXACT=("Source woody axes","Editable leaf organs","Recorded compact buds","Permanent leaf scars")
PREFIX=("05 | Annual extensions","06 | Leaf stations","10 | Bole and pendant bough",
        "13 | Scaffold","15 | Nursery","16 | Leaf load","17 | Laterals","18 | Under the leaves",
        "22 | First green","26 | Opposite","29 | After the Rain","32 | Under Silver Wood",
        "Maple | The Same Fork")
# One fork opening in two directions, with a soft lower secondary fan and
# light-dependent upper tier. Units metres in the original whole-tree frame.
EASE=((GROUND_GUARD,2.77),(2.10,3.18),(2.75,4.12),(3.45,4.45))
SIDE=(-.76,1.04)
DRIFT=(-1.35,1.35)

def require(v,msg):
    if not v: raise RuntimeError(msg)

def ease(x,a,b):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)

def delta(p):
    p=np.asarray(p,dtype=float)
    x,y,z=np.moveaxis(p,-1,0)
    reach=ease(z,*EASE[0])
    side=ease(.88*x+.475*y,*SIDE)
    depth=ease(-.34*x+.94*y,*DRIFT)
    middle=ease(z,*EASE[1])*(1-ease(z,*EASE[3]))
    upper=ease(z,*EASE[2])
    bias=2*side-1
    lean=reach*(.075+.20*upper)*bias
    lift=reach*(.39*upper*(.31+.69*side)-.18*middle*(1-side))
    return np.stack((.88*lean,.475*lean+.15*reach*upper*(2*depth-1),lift),axis=-1)

def math_audit():
    x,y,z=np.meshgrid(np.linspace(-4,4,33),np.linspace(-4,4,33),np.linspace(-.25,5.7,52),indexing="ij")
    p=np.stack((x,y,z),axis=-1)
    a=delta(p)
    eps=1e-4; eye=np.eye(3)
    derivative=np.stack([(delta(p+eps*k)-delta(p-eps*k))/(2*eps) for k in eye],axis=-1)
    j=np.linalg.det(eye+derivative)
    low=p[...,2]<=GROUND_GUARD
    require(np.array_equal(a[low],np.zeros_like(a[low])), "low wood/ground guard is not exact")
    require(np.all(np.isfinite(a)) and float(j.min())>.66, "crown field folds or diverges")
    return dict(field_envelope_m=[a.reshape(-1,3).min(0).tolist(),a.reshape(-1,3).max(0).tolist()],
                sample_count=int(j.size),min_det=float(j.min()),max_det=float(j.max()),guard_m=GROUND_GUARD)

def make_graph():
    g=bpy.data.node_groups.new(NS,"GeometryNodeTree")
    g.is_modifier=True
    for way in ("INPUT","OUTPUT"):
        g.interface.new_socket(name="Geometry",in_out=way,socket_type="NodeSocketGeometry")
    counter=0
    def n(kind,label):
        nonlocal counter
        b=g.nodes.new(kind);b.label=label;b.name=label
        b.location=((counter//7)*230,-(counter%7)*180)
        counter+=1
        return b
    def plug(pin,val):
        if isinstance(val,bpy.types.NodeSocket):g.links.new(val,pin)
        else:pin.default_value=val
    def m(op,a,b,label):
        q=n("ShaderNodeMath",label);q.operation=op
        plug(q.inputs[0],a);plug(q.inputs[1],b)
        return q.outputs[0]
    def A(a,b,l):return m("ADD",a,b,l)
    def X(a,b,l):return m("MULTIPLY",a,b,l)
    def M(a,b,l):return m("SUBTRACT",a,b,l)
    def ramp(value,ab,label):
        q=n("ShaderNodeMapRange",label)
        q.clamp=True;q.interpolation_type="SMOOTHSTEP"
        plug(q.inputs["Value"],value)
        plug(q.inputs["From Min"],ab[0]);plug(q.inputs["From Max"],ab[1])
        plug(q.inputs["To Min"],0.);plug(q.inputs["To Max"],1.)
        return q.outputs["Result"]
    src=n("NodeGroupInput","Inherited branch or moving tissue")
    dest=n("NodeGroupOutput","Same living tissue with separated tiers")
    self=n("GeometryNodeSelfObject","Original source object without realization")
    info=n("GeometryNodeObjectInfo","Original local-to-world basis")
    info.transform_space="ORIGINAL";plug(info.inputs["Object"],self.outputs[0])
    matrix=info.outputs["Transform"]
    p=n("GeometryNodeInputPosition","Inherited point and instance origin")
    space=n("FunctionNodeTransformPoint","Read the shared world seat")
    plug(space.inputs[0],p.outputs[0]);plug(space.inputs[1],matrix)
    xyz=n("ShaderNodeSeparateXYZ","Coordinates with actual inherited motion")
    plug(xyz.inputs[0],space.outputs[0])
    x,y,z=list(xyz.outputs)
    reach=ramp(z,EASE[0],"Leave the low fork exactly as it was")
    side=ramp(A(X(x,.88,"Out to the near fork"),X(y,.475,"Original lateral heading"),"Across both fans"),SIDE,"Upper branches take different light")
    depth=ramp(A(X(x,-.34,"Cross the branch fan"),X(y,.94,"Direction into the clearing"),"Front and back lanes"),DRIFT,"Offset the overlapping distant fan")
    mid=X(ramp(z,EASE[1],"Build lower tiers only above the fork"),
          M(1.,ramp(z,EASE[3],"Leave the top rim free"),"Middle tier attenuation"),"Shoulder tier")
    hi=ramp(z,EASE[2],"Open the older tall branch fans")
    bias=M(X(side,2.,"Two faces"),1.,"Which fork")
    lean=X(X(reach,A(.075,X(.20,hi,"Extra lateral feature in the upper tier"),"Natural basal spread"),"Gentle inherited width"),bias,"Space between the original upper fans")
    lift=X(reach,M(X(X(.39,hi,"Sunward tier amplitude"),A(.31,X(.69,side,"Prefer the light side"),"Opposite side receives some light"),"Open high space"),
                    X(X(.18,mid,"Lower secondary fan settles"),M(1.,side,"Shaded side"),"Small lower dip"),"Balance the two channels"),"Same rooted tree")
    dx=X(.88,lean,"Original first lateral direction")
    dy=A(X(.475,lean,"Original second lateral direction"),
         X(X(X(.15,reach,"Only in the crown"),hi,"Only upper depth"),M(X(2.,depth,"Opposed near and far"),1.,"Both sides in depth"),"Air behind the branches"),"Depth spread")
    comb=n("ShaderNodeCombineXYZ","Evaluated crown displacement in metres")
    for i,v in enumerate((dx,dy,lift)):plug(comb.inputs[i],v)
    inv=n("FunctionNodeInvertMatrix","Re-use exact original object basis")
    plug(inv.inputs[0],matrix)
    loc=n("FunctionNodeTransformDirection","Return displacement to local space")
    plug(loc.inputs[0],comb.outputs[0]);plug(loc.inputs[1],inv.outputs[0])
    setp=n("GeometryNodeSetPosition","Same motion; one continuous field on joined tissues")
    plug(setp.inputs["Geometry"],src.outputs["Geometry"])
    plug(setp.inputs["Offset"],loc.outputs[0])
    plug(dest.inputs["Geometry"],setp.outputs["Geometry"])
    return g

def high_static(o):
    # A mover or parented fruit can be above the guard later despite its
    # saved-frame origin. Do not cull those from a static bounding box.
    if o.parent or o.constraints or (o.animation_data and (o.animation_data.action or o.animation_data.drivers)):
        return True
    frame=np.asarray(o.matrix_world,dtype=float)
    pos_z=frame[2,:3]; base_z=frame[2,3]
    layers=[o.data.vertices]
    if o.data.shape_keys:layers.extend(key.data for key in o.data.shape_keys.key_blocks)
    for a in layers:
        p=np.empty((len(a),3),np.float32)
        a.foreach_get("co",p.ravel())
        if len(p) and float((p@pos_z+base_z).max())>GROUND_GUARD-PADDING:return True
    return False

def targets(s):
    d=bpy.data; anchor=set()
    for name in EXACT:
        require(name in s.collection.children,"published Maple source group missing: "+name)
        anchor.update(s.collection.children[name].all_objects)
    for prefix in PREFIX:
        check=[c for c in s.collection.children if c.name.startswith(prefix)]
        require(len(check)==1,"published Maple source group ambiguous: "+prefix)
        anchor.update(check[0].all_objects)
    # Some later leaf banks are in anatomy-specific collections; use the
    # exact R8 event ledger, never generic scene-wide material guesses.
    rows=json.loads(d.texts[LEAF_LEDGER].as_string())["actors"]
    require(len(rows)==12,"published R8 leaf bank count changed")
    actors={s.objects[r["actor"]] for r in rows}
    fruit=set(next(c for c in s.collection.children if c.name.startswith("18 | Under the leaves")).all_objects)
    chosen=sorted((o for o in anchor|actors if o.type=="MESH" and
                   (o in actors or o in fruit or high_static(o))),key=lambda o:o.name)
    return chosen,actors,fruit

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt",type=Path)
    parser.add_argument("output",nargs="?",type=Path)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    d=bpy.data
    with Path(d.filepath).open("rb") as f: h=file_digest(f,"sha256").hexdigest()
    require(h==MASTER and d.texts.get(R8_NOTE) is not None,"Open the exact released Maple R8 master")
    require(not args.receipt.exists() and (not args.output or not args.output.exists()),"Never overwrite an editable master")
    require(d.node_groups.get(NS) is None and d.texts.get(NS) is None,"Reconstruction is already installed")
    s=d.scenes[SCENE]; origin=d.scenes[ORIGIN]
    chosen,actors,fruit=targets(s)
    require(100<=sum(o.name.startswith("Wood ") for o in chosen),"not enough original Maple anatomy such as the upper boughs")
    require(not any(o in origin.objects.values() for o in chosen),"isolated native seedling scene must stay exact")
    audit=math_audit()
    g=make_graph()
    counts=Counter()
    for o in chosen:
        m=o.modifiers.new(NS,"NODES");m.node_group=g
        require(o.modifiers[-1]==m,"must follow original native action and shape stack")
        if o in actors:kind="original_leaf_banks"
        elif o in fruit:kind="bloom_and_seed_objects"
        elif o.name.startswith("Wood "):kind="source_wood_axes"
        else:kind="companion_tissue"
        counts[kind]+=1
    require(counts["original_leaf_banks"]==12 and counts["bloom_and_seed_objects"]>100,"incomplete attachment coverage")
    ledger=dict(input_commit=COMMIT,input_sha256=h,root_id=s["tree_root_id"],
                edited_object_classes=dict(counts),targets=[o.name for o in chosen],
                unchanged="Independent origin scene, action tracks, original leaf and seed source data, original cameras, ground and root guard.",
                intended="Same branch, seed and leaf attachments are mapped together; independent native evaluation of matched optics and seed starts/landings is a separate acceptance gate.",
                analytic_field=audit,scope="New reconstruction. Not the lost original R9.")
    d.texts.new(NS).from_string(json.dumps(ledger,ensure_ascii=False,indent=2))
    if args.output:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(args.output.resolve()),compress=True)
        with args.output.open("rb") as f:ledger["output_sha256"]=file_digest(f,"sha256").hexdigest()
    with args.receipt.open("x",encoding="utf-8") as f:
        json.dump(ledger,f,ensure_ascii=False,indent=2);f.write("\n")
    print("MAPLE AIR BETWEEN THE BOUGHS",dict(counts),audit)

if __name__=="__main__":
    main()
