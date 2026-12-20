"""Count exact frustum-contained and provisional front/small Maple occurrences."""
import hashlib,json,math
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull, distance

ROOT=Path(__file__).resolve().parent
NATIVE=ROOT/"authored-camera-census"
FAR=ROOT/"native-views"/"views.json"
FACTS=NATIVE/"native-census.json"
CUBE=np.array([[1,0,0,1],[-1,0,0,1],[0,1,0,1],[0,-1,0,1],[0,0,1,1],[0,0,-1,1]],float)
BINS=(1,2,4,6,8,12,24,48)
ANGLE_BINS=(0,10,20,30,45,65,80,90,115)

def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def polygon_clips(q):
    # Sutherland-Hodgman on actual triangle edges in homogeneous clip volume.
    poly=list(q)
    for plane in CUBE:
        if not poly:return False
        new=[];start=poly[-1];d0=float(start@plane)
        for end in poly:
            d1=float(end@plane)
            if (d0>=0)!=(d1>=0):
                new.append(start+(end-start)*(d0/(d0-d1)))
            if d1>=0:new.append(end)
            start=end;d0=d1
        poly=new
    if len(poly)<3:return False
    v=np.asarray(poly)
    if np.any(v[:,3]<=0):return False
    p=v[:,:2]/v[:,3,None]
    return abs(float(np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])))>1e-13

def classify(q,t):
    f=q@CUBE.T
    outside=f<0
    if not outside.any():return "full_frustum"
    mask=np.sum(outside*np.array([1,2,4,8,16,32],dtype=np.int32),axis=1)
    if np.any(mask==0):return "partial_frustum"
    candidates=t[np.bitwise_and.reduce(mask[t],axis=1)==0]
    if any(polygon_clips(q[i]) for i in candidates):return "partial_frustum"
    return "outside_frustum"

def hull_diameter(p):
    # Distance max of convex-hull vertices equals diameter of all projected
    # geometry vertices. Perspective edges remain lines when in front of near plane.
    if len(p)<3:return float(distance.pdist(p).max()) if len(p)>1 else 0.
    try:h=p[ConvexHull(p).vertices]
    except Exception:h=p
    return float(distance.pdist(h).max()) if len(h)>1 else 0.

def hist(v,edges):
    c=Counter(str(e) for e in edges)
    c.clear()
    for x in v:c[str(next((e for e in edges if x<=e),">"+str(edges[-1])))]+=1
    return dict(c)

def quant(v):
    if not v:return {}
    return dict(zip(("min","p10","median","p90","max"),(float(x) for x in np.percentile(v,[0,10,50,90,100]))))

def measure(m,p,tri,view,project,W,H,right,up,camera):
    if not np.isfinite(m).all() or np.max(np.abs(m[:3,:3]))<1e-10:
        return dict(frustum="degenerate",angle=None,screen_diameter_px=None,nominal_face_on_px=None)
    wh=(p@m[:3,:3].T)+m[:3,3]
    centroid=wh.mean(axis=0)
    pp=np.column_stack((wh,np.ones(len(p))))
    V=pp@view.T
    Q=V@project.T
    center_depth=float(-(np.r_[centroid,1.]@view.T)[2])
    f=classify(Q,tri)
    normal=np.cross(m[:3,:3]@right,m[:3,:3]@up);ln=np.linalg.norm(normal)
    ray=camera-centroid;rn=np.linalg.norm(ray)
    if ln<1e-12 or rn<1e-10:
        return dict(frustum="degenerate",angle=None,screen_diameter_px=None,nominal_face_on_px=None)
    cosine=float(np.dot(normal,ray)/(ln*rn))
    deg=float(math.degrees(math.acos(np.clip(cosine,-1.,1.))))
    near_f=float(np.min(Q[:,3]))
    d=None
    # Only intact, positive depth polygons have a well-defined full footprint.
    # The conservative eligibility requires full clip visibility anyway.
    if near_f>1e-8:
        xy=(Q[:,:2]/Q[:,3,None])*np.array([W/2.,H/2.])
        d=hull_diameter(xy)
    chord=float(np.ptp((p-p.mean(axis=0))@right))*np.linalg.norm(m[:3,:3]@right)
    n=chord*float(project[0,0])*W*.5/center_depth if center_depth>0 else None
    return dict(frustum=f,angle=deg,screen_diameter_px=d,nominal_face_on_px=n)

def summary(rows):
    full=[x for x in rows if x["frustum"]=="full_frustum"]
    sizes=[x for x in full if x["screen_diameter_px"] is not None and x["screen_diameter_px"]<=6]
    face=[x for x in full if x["angle"] is not None and x["angle"]<=20]
    angular=[x for x in rows if x["angle"] is not None and x["angle"]<=20]
    both=[x for x in full if x["eligible_screen"]]
    dual=[x for x in both if x["nominal_face_on_px"] is not None and x["nominal_face_on_px"]<=6]
    anywhere=[x for x in rows if x["eligible_if_ignoring_framing"]]
    occ=Counter()
    for x in both:occ[x["owner"]]+=1
    all_status=Counter(x["frustum"] for x in rows)
    assert len(rows)==sum(all_status.values())
    return dict(total_occurrences=len(rows),active_world_front_angle_le_20_any_framing=len(angular),
        frustum_counts=dict(all_status),full_frustum_diameter_px_distribution=quant([x["screen_diameter_px"] for x in full if x["screen_diameter_px"] is not None]),
        full_frustum_angle_degree_distribution=quant([x["angle"] for x in full if x["angle"] is not None]),
        full_frustum_size_histogram_upper_px=hist([x["screen_diameter_px"] for x in full if x["screen_diameter_px"] is not None],BINS),
        full_frustum_angle_histogram_upper_degrees=hist([x["angle"] for x in full if x["angle"] is not None],ANGLE_BINS),
        full_frustum_small_enough_only=len(sizes),full_frustum_front_enough_only=len(face),
        screen_and_front_ignoring_framing=len(anywhere),screen_and_front_ignoring_framing_by_status=dict(Counter(x["frustum"] for x in anywhere)),
        eligible_geometry_only_upper_bound=len(both),eligible_geometry_only_by_owner=dict(occ),
        conservative_also_nominal_unforeshortened_chord_le_6=len(dual),
        geometric_eligibility_fraction_of_layer=len(both)/len(rows) if rows else None)

def main():
    facts=json.loads(FACTS.read_text());card=json.loads(FAR.read_text())
    assert facts["frame"]==2897 and facts["archive_sha256"]==card["master_archive_sha256"]
    p0=NATIVE/"exact-actor-camera.npz"
    assert sha(p0)==facts["numeric_source_includes_transforms_sha256"]
    with np.load(p0,allow_pickle=False) as f:
        p=f["xyz"].astype(float);tri=f["tri"];default=f["inventory_instances"];portrait=f["portrait_instances"]
    H,W=float(facts["assumed_composition_height_px"]),float(facts["assumed_composition_width_px"])
    right=np.asarray(card["front_plane"]["H"]);up=np.asarray(card["front_plane"]["U"])
    assert p.shape==(3965,3) and tri.shape==(7006,3) and np.unique(tri).size==len(p)
    layers=facts["layers"];proofs={};cache={}
    for name,M in (("ViewLayer",default),("Maple portrait · first fork to crown",portrait)):
        cam=layers[name];assert cam["camera"]=="F · From the first fork"
        v=np.array(cam["world_to_camera"]);j=np.array(cam["project_4x4"]);c=np.array(cam["camera_world"])[:3,3]
        output=[]
        for k,m in zip(cam["keys"],M,strict=True):
            idtag=(k[0],tuple(k[1]),m.tobytes(),v.tobytes(),j.tobytes())
            q=cache.get(idtag)
            if q is None:q=measure(m,p,tri,v,j,W,H,right,up,c);cache[idtag]=q
            ok=q["angle"] is not None and q["angle"]<=20. and q["screen_diameter_px"] is not None and q["screen_diameter_px"]<=6.
            output.append(dict(**q,owner=k[0],persistent_id=k[1],eligible_if_ignoring_framing=ok,
                               eligible_screen=ok and q["frustum"]=="full_frustum"))
        proofs[name]=dict(summary=summary(output),occurrences=output)
    receipt=dict(schema="maple-r11-far-authored-camera-geometric-eligibility/1",
        approved_archive_sha256=facts["archive_sha256"],master_commit=facts["native_master_commit"],
        far_reference_views_sha256=sha(FAR),authored_native_input_receipt_sha256=sha(FACTS),
        exact_native_instances_sha256=sha(p0),real_camera=layers["Maple portrait · first fork to crown"]["camera"],
        frame=facts["frame"],assumed_height_px=H,assumed_width_px=W,composition="Preserves exact 480x361 native photo aspect at 168px assumed panel height; not live Profile dimensions",
        provisional_size_max_actual_mesh_diameter_px=6,provisional_max_front_view_deg=20,perspective=True,
        views=proofs,limits="Per-instance facing at centroid, using deformed prototype transform and camera. Full mesh projected diameter from convex hull, no perspective occlusion or screen overlap, alpha, material, alpha-to-coverage, actual touchscreen density, moving camera/sun/wind, culling or app draw cost. Eligibility is an upper bound on use under these geometry rules, not permission to use card or a forecast of savings.")
    wp=NATIVE/"projection.receipt.json";assert not wp.exists()
    wp.write_text(json.dumps(receipt,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:v["summary"] for k,v in proofs.items()},indent=2,sort_keys=True))
if __name__=="__main__":main()
