"""Yoshino: the first cinnamon bark breathes across the twig, not along it.

Only original nursery spur templates in the exact R9 Studio lineage
are eligible. Add a material-local chart; no topology, seats, transforms, growth
keys, shared bark material, mature shaders, or cameras are rewritten. No save by
default; use --master for a separate output after validating the Studio result.
The University of Florida and Missouri State describe Yoshino's transverse
lenticels; the ratio and contrast here are authored art scales, not measured
species-wide prevalence or literal dimensions for every posed instance:
https://ask.ifas.ufl.edu/publication/ST523
https://ag.missouristate.edu/PBTrewatha/yoshino-cherry.htm
"""
from __future__ import annotations
from array import array
from hashlib import file_digest
from math import pi
from pathlib import Path
from statistics import median
import argparse
import json
import re
import sys

BASE_SHA={
    "b8ee1d0b313a1464782108d3d0900dc16a09b67219842f8ba9ce43c6b0b6e25f":"Studio",
}
COLLECTION="A | Flexing spur templates"
BASE_MATERIAL="One-year wood | cinnamon"
MATERIAL="Yoshino | Cinnamon cork across the grain"
TISSUE="Yoshino_Cinnamon_Tissue"
RINGS=9
AROUND=5
# Scale is in the normalized rest template's cylinder chart, before original
# instance growth transforms. Physical dimensions are measured on template
# surfaces only. The closed sine/cos circle has identical 0/1 seam coordinates.
CIRCULAR_CHART_RADIUS=.34
AXIS_CELLS=170.
EDGE=(.142,.215)
PROTECTED=(.035,.087,.755,.935)
SLIT_DARKEN=.38
TINT=(.52,.40,.37,1.)

def digest(p):
    with Path(p).open("rb") as f:
        return file_digest(f,"sha256").hexdigest()

def bound_coords(values):
    return [min(values),median(values),max(values)]

def tissue_chart(obj):
    mesh=obj.data
    assert len(mesh.vertices)==RINGS*AROUND and len(mesh.polygons)==(RINGS-1)*AROUND+2,(obj.name,len(mesh.vertices),len(mesh.polygons))
    ring=[[mesh.vertices[i*AROUND+j].co.copy() for j in range(AROUND)] for i in range(RINGS)]
    center=[sum(row[1:],row[0].copy())/AROUND for row in ring]
    assert all(center[i+1].z>center[i].z for i in range(RINGS-1)),obj.name
    length=[(center[j+1]-center[j]).length for j in range(RINGS-1)]
    assert min(length)>1e-3 and .98<sum(length)<1.22,(obj.name,length)
    arc=[0.]+[sum(length[:j+1])/sum(length) for j in range(RINGS-1)]
    circ=[sum((row[(j+1)%AROUND]-row[j]).length for j in range(AROUND)) for row in ring]
    assert .045<circ[0]<.095 and all(c>0.001 for c in circ), (obj.name,circ)
    chart=array('f',[0.]*(2*len(mesh.loops)))
    seams=caps=0
    for face in mesh.polygons:
        ix=[mesh.loops[j].vertex_index for j in face.loop_indices]
        rings={v//AROUND for v in ix}; sides={v%AROUND for v in ix}
        if len(ix)==AROUND and len(rings)==1:
            assert next(iter(rings)) in (0,RINGS-1) and sides==set(range(AROUND)),(obj.name,ix)
            caps+=1
        else:
            assert len(ix)==4 and len(rings)==len(sides)==2 and max(rings)-min(rings)==1,(obj.name,ix)
            assert max(sides)-min(sides)==1 or sides=={0,AROUND-1},(obj.name,ix)
            assert {(v//AROUND,v%AROUND) for v in ix}=={(r,s) for r in rings for s in sides},(obj.name,ix)
        seam=len(ix)==4 and sides=={0,AROUND-1}
        seams+=int(seam)
        for l,v in zip(face.loop_indices,ix,strict=True):
            j=v%AROUND
            chart[l*2]=1. if seam and j==0 else j/AROUND
            chart[l*2+1]=arc[v//AROUND]
    assert seams==RINGS-1 and caps==2,(obj.name,seams,caps)
    # Model nominal half-density footprint on the full small cork area at
    # the 50% distance contour. Low-poly ring circumference is real data.
    # This is not a claim about a particular world-space deformed lenticel.
    d=sum(EDGE)/2
    width=[2*d*c/(2*pi*CIRCULAR_CHART_RADIUS) for c in circ]
    height=2*d*sum(length)/AXIS_CELLS
    return chart,{"object":obj.name,"surface_rings":RINGS,"side_quads":(RINGS-1)*AROUND,
                  "wrapped_faces":seams,"rest_axis_length":sum(length),
                  "circumference_mm_base_mid_tip":[1000*circ[i] for i in (0,4,8)],
                  "nominal_tangential_to_axial_ratio_base_mid_tip":[width[i]/height for i in (0,4,8)]}

def node_patch(old):
    from bpy.types import NodeSocket
    out=old.copy()
    out.name=MATERIAL
    out.diffuse_color=old.diffuse_color
    nodes=out.node_tree.nodes; links=out.node_tree.links
    bsdf,=[n for n in nodes if n.bl_idname=="ShaderNodeBsdfPrincipled"]
    native_color,=bsdf.inputs["Base Color"].links
    native_normal,=bsdf.inputs["Normal"].links
    assert native_color.from_node.label=="Sun and sheltered twig surfaces"
    assert native_normal.from_node.label=="Thin cork"
    color_in=native_color.from_socket
    normal_in=native_normal.from_socket
    links.remove(native_color);links.remove(native_normal)
    frame=nodes.new("NodeFrame")
    frame.name="Yoshino young cork study"
    frame.label="Short transverse lenticels · first cinnamon bark"
    def add(typ,label,x,y):
        n=nodes.new(typ);n.label=label;n.parent=frame;n.location=(x,y);return n
    def feed(v,socket):
        if isinstance(v,NodeSocket):links.new(v,socket)
        else:socket.default_value=v
    def math_node(op,a,b,label,x,y):
        n=add("ShaderNodeMath",label,x,y);n.operation=op
        feed(a,n.inputs[0])
        if b is not None:feed(b,n.inputs[1])
        return n.outputs[0]
    def sstep(a,b,c,u,v,label,x,y):
        n=add("ShaderNodeMapRange",label,x,y)
        n.clamp=True;n.interpolation_type="SMOOTHERSTEP"
        for k,w in zip(("Value","From Min","From Max","To Min","To Max"),(a,b,c,u,v),strict=True):
            feed(w,n.inputs[k])
        return n.outputs["Result"]
    uv=add("ShaderNodeUVMap","Exact nursery loop chart, not tracked XYZ",0,0)
    uv.uv_map=TISSUE
    xyz=add("ShaderNodeSeparateXYZ","Circumference and original curved axis",190,0)
    feed(uv.outputs["UV"],xyz.inputs[0])
    theta=math_node("MULTIPLY",xyz.outputs["X"],2*pi,"Close the seam",390,0)
    Cos=math_node("COSINE",theta,None,"Periodic around the young wood",570,20)
    Sin=math_node("SINE",theta,None,"Periodic around the young wood",570,-140)
    x=math_node("MULTIPLY",Cos,CIRCULAR_CHART_RADIUS,"Cross-axis footprint",760,20)
    y=math_node("MULTIPLY",Sin,CIRCULAR_CHART_RADIUS,"Cross-axis footprint",760,-140)
    z=math_node("MULTIPLY",xyz.outputs["Y"],AXIS_CELLS,"Narrow across growth direction",760,-300)
    seed=add("ShaderNodeObjectInfo","Per-instance phase, no uniform painted bands",185,-420)
    phase=math_node("MULTIPLY",seed.outputs["Random"],83.,"Shift the axial pattern only",385,-428)
    zs=math_node("ADD",z,phase,"Unrepeatable along adjacent twigs",940,-300)
    chart=add("ShaderNodeCombineXYZ","Closed-chart anisotropic tissue",1120,0)
    for k,value in enumerate((x,y,zs)):feed(value,chart.inputs[k])
    cells=add("ShaderNodeTexVoronoi","Scattered lenticel centers",1310,0)
    cells.voronoi_dimensions="3D";cells.feature="F1";cells.distance="EUCLIDEAN"
    cells.inputs["Scale"].default_value=1.
    cells.inputs["Randomness"].default_value=1.
    feed(chart.outputs["Vector"],cells.inputs["Vector"])
    shape=sstep(cells.outputs["Distance"],*EDGE,1.,0.,"Soft, short pores without drawn stripes",1510,0)
    basal=sstep(xyz.outputs["Y"],PROTECTED[0],PROTECTED[1],0.,1.,"Leave collar wood untouched",1310,-360)
    distal=sstep(xyz.outputs["Y"],PROTECTED[2],PROTECTED[3],1.,0.,"Fade to fresh tip",1310,-555)
    live=math_node("MULTIPLY",basal,distal,"Only developed tissue",1680,-475)
    mask=math_node("MULTIPLY",shape,live,"Seated lenticel envelope",1870,0)
    opacity=math_node("MULTIPLY",mask,SLIT_DARKEN,"Maximum contrast constrained",2060,-25)
    tint=add("ShaderNodeMixRGB","Cinnamon kept behind the slit",2240,-25)
    tint.blend_type="MULTIPLY"
    feed(opacity,tint.inputs[0]);feed(color_in,tint.inputs[1]);feed(TINT,tint.inputs[2])
    Relief=add("ShaderNodeBump","Shallow, no geometric offsets",2240,-250)
    Relief.invert=True
    Relief.inputs["Strength"].default_value=.24
    Relief.inputs["Distance"].default_value=.000075
    feed(mask,Relief.inputs["Height"]);feed(normal_in,Relief.inputs["Normal"])
    feed(tint.outputs[0],bsdf.inputs["Base Color"])
    feed(Relief.outputs["Normal"],bsdf.inputs["Normal"])
    return out

def mesh_identity(obj):
    mesh=obj.data
    return (
        [tuple(v.co) for v in mesh.vertices],
        [tuple(e.vertices) for e in mesh.edges],
        [tuple(p.vertices) for p in mesh.polygons],
        [p.material_index for p in mesh.polygons],
        [tuple(x) for x in obj.matrix_basis],
        [(m.name,m.type) for m in obj.modifiers],
        obj.animation_data,
    )

def main():
    import bpy
    ap=argparse.ArgumentParser()
    ap.add_argument("--receipt",type=Path,required=True)
    ap.add_argument("--master",type=Path)
    args=ap.parse_args(sys.argv[sys.argv.index("--")+1:])
    p=Path(bpy.data.filepath)
    sha=digest(p)
    assert sha in BASE_SHA and bpy.app.version==(4,3,2)
    assert not args.receipt.exists()
    if args.master:
        assert args.master.suffix==".blend" and not args.master.exists()
    c=bpy.data.collections[COLLECTION]
    authored=bpy.data.node_groups["Yoshino • 01 • Flowering spurs"]
    references=[n for n in authored.nodes if n.bl_idname=="GeometryNodeCollectionInfo"
                and n.inputs["Collection"].default_value==c and not n.inputs["Collection"].is_linked]
    assert [n.label for n in references]==["Native editable geometry"]
    obs=sorted([o for o in c.objects if re.fullmatch(r"Spur \d\d",o.name)],key=lambda o:o.name)
    assert [o.name for o in obs]==[f"Spur {i:02}" for i in range(28)]
    assert len({o.data for o in obs})==len(obs)
    old=bpy.data.materials[BASE_MATERIAL]
    assert MATERIAL not in bpy.data.materials
    eligible=set(obs)
    outsiders=sorted(o.name for o in bpy.data.objects if o not in eligible
                   and o.type=="MESH" and any(s.material==old for s in o.material_slots))
    assert "Short shoots | nursery forks" in outsiders,outsiders
    assert all(o.type=="MESH" and o.data.users==1 and len(o.data.materials)==1
               and len(o.material_slots)==1 and o.material_slots[0].link=="DATA"
               and o.material_slots[0].material==old and not o.data.uv_layers for o in obs)
    assert len(bpy.data.collections["01 Woody organs"].objects)==1503
    orig_camera_state=[(s.name,s.camera.name if s.camera else "",s.frame_current,s.frame_subframe) for s in bpy.data.scenes]
    states=[mesh_identity(o) for o in obs]
    prepared=[tissue_chart(o) for o in obs]
    # All eligible topology must pass before any in-memory change.
    result=[a for _,a in prepared]
    new=node_patch(old)
    for o,(uv,_) in zip(obs,prepared,strict=True):
        m=o.data
        layer=m.uv_layers.new(name=TISSUE,do_init=False)
        assert layer.name==TISSUE
        # Blender's UV corner accessor is version-specific; exact round-trip.
        layer.uv.foreach_set("vector",uv)
        reread=array('f',[0.]*len(uv))
        layer.uv.foreach_get("vector",reread)
        assert reread==uv,o.name
        m.materials[0]=new
        assert o.material_slots[0].material==new
    assert states==[mesh_identity(o) for o in obs]
    assert outsiders==sorted(o.name for o in bpy.data.objects if o not in eligible
        and o.type=="MESH" and any(s.material==old for s in o.material_slots))
    assert orig_camera_state==[(s.name,s.camera.name if s.camera else "",s.frame_current,s.frame_subframe) for s in bpy.data.scenes]
    assert digest(p)==sha
    result_summary={"source_sha256":sha,"form":BASE_SHA[sha],"blender":bpy.app.version_string,
        "actual_native_templates":result,"templates":len(obs),"protected_base_material_users":outsiders,
        "geometry_coordinate_topology_transform_native_equality":True,"protected_cameras_and_frames":True,
        "unchanged_source_collection_info":{"group":authored.name,"node":references[0].label,"input":c.name},
        "uv_wrap_faces":sum(x["wrapped_faces"] for x in result),"common_original_material":old.name,"new_separate_material":new.name,
        "median_tangential_to_axial_estimate_base_mid_tip":[median(r["nominal_tangential_to_axial_ratio_base_mid_tip"][i] for r in result) for i in (0,1,2)],
        "contrast_maximum":SLIT_DARKEN,"displacement":False,"native_beauty_evaluated":False,"master_saved":False}
    if args.master:
        bpy.context.preferences.filepaths.save_version=0
        assert bpy.ops.wm.save_as_mainfile(filepath=str(args.master.resolve()),compress=True)=={"FINISHED"}
        result_summary.update(master_saved=True,output_bytes=args.master.stat().st_size,output_sha256=digest(args.master))
    with args.receipt.open("x",encoding="utf-8") as f:
        json.dump(result_summary,f,sort_keys=True,indent=2)
    print("YOSHINO_NURSERY_TISSUE_NATIVE_OK",json.dumps({k:v for k,v in result_summary.items() if k!="actual_native_templates"},sort_keys=True),flush=True)

if __name__=="__main__":
    main()
