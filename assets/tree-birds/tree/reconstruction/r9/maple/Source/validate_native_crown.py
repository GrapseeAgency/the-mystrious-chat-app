"""Sample actual Maple R8 mature/juvenile wood through the reversible R9 field.

No .blend save and no full render. Tests the true stored shape keys and native
wood/lattice graph on a small isolated dependency scene. This is not the
matched fixed-camera review or a complete seed/attachment audit.
"""
from hashlib import file_digest
from pathlib import Path
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
import numpy as np
from air_between_the_boughs import MASTER, SCENE, GROUND_GUARD, delta, make_graph, require

def coords(obj, dg):
    x=obj.evaluated_get(dg)
    mesh=x.to_mesh()
    a=np.empty((len(mesh.vertices),3),np.float32)
    mesh.vertices.foreach_get("co",a.ravel())
    m=np.asarray(x.matrix_world,dtype=float)
    result=(a.astype(float)@m[:3,:3].T+m[:3,3])
    x.to_mesh_clear()
    return result

def main(out):
    d=bpy.data
    with Path(d.filepath).open("rb") as f:
        require(file_digest(f,"sha256").hexdigest()==MASTER,"wrong native R8 master")
    require(not out.exists(),"will not overwrite an audit")
    native=d.scenes[SCENE]
    # Rank the inherited upper wood in the active mature summer pose, not
    # in the saved startup scene or at an unevaluated early frame.
    bpy.context.window.scene=native
    native.frame_set(2897)
    bpy.context.view_layer.update()
    root=native.objects["Wood "+native["tree_root_id"]]
    wood=[o for o in native.objects if o.type=="MESH" and o.name.startswith("Wood ")]
    by_id={str(o["source_organ_id"]):o for o in wood}
    branches=sorted((o for o in wood if o.get("source_parent_id") in by_id and
                     o.matrix_world.translation.z>2.35),key=lambda o:(-float(o.get("supported_leaf_area_proxy",0)),o.name))
    print("MAPLE NATIVE SOURCE CROWN",native.name,native.frame_current,len(branches),"original upper branches",flush=True)
    require(len(branches)>=12,"not enough original upper branches")
    # Wide seed of actual native branches in all four quadrants, not cherry-picked
    # by a result. Include their actual stored parent and the rooted low control.
    chosen=[]
    for q in ((1,1),(-1,1),(1,-1),(-1,-1)):
        chosen.extend([o for o in branches if q[0]*o.location.x>=0 and q[1]*o.location.y>=0][:3])
    require(len(set(chosen))>=8,"expected upper bough representatives in both tree faces")
    chosen=list(dict.fromkeys(chosen))
    pairs=[(by_id[str(o["source_parent_id"])],o) for o in chosen]
    s=d.scenes.new("Unsaved Maple native differential observation")
    bpy.context.window.scene=s
    clones={}
    def copy(o):
        if o in clones:return clones[o]
        c=o.copy();c.name="Probe only | "+o.name
        s.collection.objects.link(c)
        clones[o]=c
        c.hide_viewport=False;c.hide_render=False;c.hide_set(False)
        if o.parent:c.parent=copy(o.parent)
        for orig,dup in zip(o.modifiers,c.modifiers):
            tar=getattr(orig,"object",None)
            if tar is not None and dup.type=="LATTICE":dup.object=copy(tar)
        for orig,dup in zip(o.constraints,c.constraints):
            tar=getattr(orig,"target",None)
            if tar is not None:dup.target=copy(tar)
        return c
    named=sorted({root}|{o for pair in pairs for o in pair},key=lambda o:o.name)
    for o in named:copy(o)
    frames={"juvenile":760,"spring":2846,"summer":2897,"autumn":2972,"winter":3004}
    def poses():
        saved={}
        for k,frame in frames.items():
            s.frame_set(frame)
            dg=bpy.context.evaluated_depsgraph_get()
            saved[k]={o.name:coords(clones[o],dg) for o in named}
        return saved
    before=poses()
    g=make_graph()
    for o in named:clones[o].modifiers.new("Probe only R9 field","NODES").node_group=g
    after=poses()
    results={}; max_pair_gap=0.
    for k,base in before.items():
        levels={}
        for name,p in base.items():
            actual=after[k][name]
            require(actual.shape==p.shape,(k,name,"topology changed"))
            if not len(p):continue
            residual=float(np.max(np.abs(actual-(p+delta(p)))))
            require(residual<9e-5,(k,name,"native displacement differs from reference",residual))
            safe=p[:,2]<=GROUND_GUARD-1e-5
            require(np.allclose(actual[safe],p[safe],rtol=0,atol=3e-6),(k,name,"root/lower sample drift"))
            levels[name]=dict(vertex_count=len(p),max_error_m=residual,max_offset_m=float(np.linalg.norm(actual-p,axis=1).max()))
        # Same field is evaluated on native source positions on both sides.
        # Check nearby parent-surface/child-ring sample changes (not a weld claim).
        ratios=[]
        for a,b in pairs:
            p=base[a.name]; q=base[b.name]
            if len(p)<16 or len(q)<16:continue
            ring=q[:16]
            dd=np.linalg.norm(p[None,:,:]-ring[:,None,:],axis=-1)
            inds=np.argmin(dd,axis=-1); initial=dd[np.arange(16),inds]
            upper=(ring[:,2]>GROUND_GUARD)&(initial<.06)
            if not np.any(upper):continue
            final=np.linalg.norm(after[k][a.name][inds]-after[k][b.name][:16],axis=-1)
            worst=float(np.abs(final[upper]-initial[upper]).max())
            max_pair_gap=max(max_pair_gap,worst)
            require(worst<.015,(k,a.name,b.name,"large movement across local seat",worst))
            ratios.append(dict(parent=a.name,child=b.name,nearby_native_pairs=int(upper.sum()),delta_mm=worst*1000))
        results[k]=dict(source_frame=frames[k],samples=levels,near_joint_observations=ratios)
    summer=results["summer"]["samples"]
    require(any(x["max_offset_m"]>.10 for x in summer.values()),"the candidate does not open the mature fan in native data")
    report=dict(version="R9 reconstruction",scope=__doc__,source_sha256=MASTER,
                samples=results,wood_probes=len(named),max_near_joint_change_mm=max_pair_gap*1000)
    with out.open("x",encoding="utf-8") as f:
        json.dump(report,f,ensure_ascii=False,indent=2)
        f.write("\n")
    print("MAPLE NATIVE SAMPLE",len(named),"actual wood probes, five ages/seasons, near joint max shift",max_pair_gap*1000,"mm")

if __name__=="__main__":
    (p,)=sys.argv[sys.argv.index("--")+1:]
    main(Path(p))
