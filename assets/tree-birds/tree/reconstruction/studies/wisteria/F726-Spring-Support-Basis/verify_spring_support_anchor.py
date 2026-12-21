"""Check the published f726 anchor from numeric source controls and captured origins."""
import argparse, hashlib, json, math
from pathlib import Path
C="7af1ba1e0fc0c3223eb2bfe4045e5d0859314b395b158e946331249e7eff91fb"
def need(ok,reason):
    if not ok:raise ValueError(reason)
def load(path):
    b=path.read_bytes();return json.loads(b),hashlib.sha256(b).hexdigest()
def mult(a,b):
    return [[sum(x*y for x,y in zip(row,col)) for col in zip(*b)] for row in a]
def pose(e,p):
    x,y,z=e
    a,b,c=map(math.cos,e);d,f,g=map(math.sin,e)
    R=mult(mult([[c,-g,0],[g,c,0],[0,0,1]],[[b,0,f],[0,1,0],[-f,0,b]]),[[1,0,0],[0,a,-d],[0,d,a]])
    return [[*v,w] for v,w in zip(R,p)]+[[0,0,0,1]]
def cube(c,t):
    r=1-t
    return r**3*c[0]+3*r*r*t*c[1]+3*r*t*t*c[2]+t**3*c[3]
def rebuild(a,cap):
    need(a["frame"]==cap["frame"]==726 and a["source_master_sha256"]==cap["master_sha256"],"wrong source stage")
    need(a["lineage"]["A · arm2.side0"]==a["lineage"]["A · arm2.side2"]==a["lineage"]["A · arm2.side2.shoot1"]=="Shoulder 2 · support pivot"
         and a["lineage"]["Shoulder 2 · support pivot"]=="Fork 2 · training hinge","wrong shared transform owner")
    arm=a["side0_actual_world_matrix_f726"]; offset=a["shared_mesh_parent_inverse_translation"]
    need(len(arm)==4 and all(len(r)==4 for r in arm) and arm[3]==[0,0,0,1],"wrong witness matrix")
    shoulder=mult(arm,pose([0.,0.,0.],[-x for x in offset]))
    fork=pose(a["fork2_saved_euler_xyz"],a["fork2_saved_location"])
    form=[]
    for crv in a["shoulder2_bezier_721_733_controls_xy"]:
        x,y=list(zip(*crv))
        need(x==(721,725,729,733),"unexpected time handles")
        u=(726-721)/(733-721)
        need(abs(cube(x,u)-726.)<1e-12,"original Bezier time check failed")
        form.append(cube(y,u))
    forward=mult(mult(fork,pose(form,[0.,0.,0.])),pose([0.,0.,0.],offset))
    err=max(abs(x-y) for r,s in zip(forward,arm) for x,y in zip(r,s))
    need(err<9e-7,"forward stored controls do not independently match side0 witness")
    origin=[arm[i][3] for i in range(3)]
    for n in ("A · arm2.side2","A · arm2.side2.shoot1"):
        row=[v for v in cap["actors"] if v["name"]==n]
        need(len(row)==1 and list(row[0]["parent_chain"])==["Shoulder 2 · support pivot","Fork 2 · training hinge"]
             and row[0]["world_origin"]==origin==a["observed_side2_and_shoot_world_origin_f726"],"published spring origin/lineage mismatch")
    shoulder_err=math.dist(a["fork2_saved_location"],[r[3] for r in shoulder[:3]])
    need(shoulder_err<1e-7,"forward/reverse origin mismatch")
    exclusions={}
    for n,x in a["visibility_exclusions"].items():
        if "hide_viewport_and_render_step_keys" in x:
            states=x["hide_viewport_and_render_step_keys"]
            need(all(f<g for (f,u),(g,v) in zip(states,states[1:])) and all(v in (0.,1.) for _,v in states),"invalid visibility controls")
            exclusions[n]=bool(next(v for t,v in reversed(states) if t<=726))
    need(exclusions=={"A · arm2":True,"A · arm2.bridge":True,"A · arm2.bridge.spur":False},"invalid f726 visibility witness")
    return dict(frame=726,shoulder2_recovered_matrix=shoulder,forward_sibling_world_matrix=forward,
                forward_vs_observed_matrix_max_component_abs=err,reverse_shoulder_origin_vs_fixed_fork_m=shoulder_err,
                identical_published_spring_origins=2,replay_hidden_f726=exclusions,
                limitations="basis only; no physical contact or visible upstream support geometry")
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("anchor",type=Path);p.add_argument("published_f726_capture",type=Path);a=p.parse_args()
    j,_=load(a.anchor);cap,h=load(a.published_f726_capture)
    need(h==C==j["spring_capture_sha256"],"wrong exact published capture")
    print(json.dumps(rebuild(j,cap),indent=2,ensure_ascii=False,allow_nan=False))
