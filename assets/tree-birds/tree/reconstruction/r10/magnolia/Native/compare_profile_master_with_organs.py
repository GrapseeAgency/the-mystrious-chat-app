
"""Compare two actual cold, exact-file Magnolia readbacks without Blender."""
import argparse,ast,hashlib,importlib.util,json
from pathlib import Path
import sys
import numpy as np

sys.dont_write_bytecode=True
ap=argparse.ArgumentParser()
for flag in ("source","r9","r10"):
    ap.add_argument("--"+flag,type=Path,required=True)
p=ap.parse_args()
spec=importlib.util.spec_from_file_location("published_magnolia_profile_r10",p.source)
a=importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)

def unpack(path):
    lines=path.read_text().splitlines()
    assert any(x=="MAGNOLIA COLD PROBE COMPLETE" for x in lines)
    identifier="MAGNOLIA MASTER "
    m=json.loads(next(x[len(identifier):] for x in lines if x.startswith(identifier)))
    id2="MAGNOLIA TIMELINE "
    data={}
    for line in lines:
        if line.startswith(id2):
            d=json.loads(line[len(id2):]); key=(d.pop("scene"),d.pop("frame"))
            assert key not in data
            data[key]=d
    return m,data

def unwarp(old,frame):
    """Invert the previously verified strictly increasing R9 Z mapping to
    identify which original height each *actual cold* R9 point occupies.
    Since its XY scaling is independent of XY, the other inverse is exact.
    """
    old=np.asarray(old,dtype=float)
    if not len(old):
        return old.reshape(-1,3)
    z=old[:,2]
    zl=z.copy()
    zh=z+4.0
    trial=np.zeros_like(old)
    for _ in range(48):
        m=(zl+zh)/2.
        trial[:,2]=m
        k=m+a.offset(trial,frame,old=True)[:,2] < z
        zl=np.where(k,m,zl)
        zh=np.where(k,zh,m)
    zz=(zl+zh)/2.
    trial[:,2]=zz
    trial[:,:2]=1.
    gains=1.+a.offset(trial,frame,old=True)[:,:2]
    result=np.c_[old[:,:2]/gains,zz]
    assert np.max(np.abs(result+a.offset(result,frame,old=True)-old)) < 2.e-8
    return result

r9, before=unpack(p.r9)
r10, after=unpack(p.r10)
assert r9["sha256"]==a.PARENT_SHA!=r10["sha256"]
assert r9["mode"]=="r9" and r10["mode"]=="r10"
assert r9["source"]==r10["source"]
assert before.keys()==after.keys()
frames=[]
max_err=0.
worst=0
max_organ_error=0.
organ_samples=0
preserved_floor_samples=0
organ_parents={"Profile / Nursery flush","Profile / Young tips","P / Flower • before leaves",
               "Profile / Early cups","P / Bud • winter casing","P / Leaf • living calendar",
               "Profile / Soft terminal leaves","Profile / Spur casings"}
exact=[]
for (scene,f),l in before.items():
    r=after[(scene,f)]
    o=scene.startswith("01 ")
    assert l["cam"]==r["cam"],(scene,f,"camera")
    assert l["visible_roster"]==r["visible_roster"],(scene,f,"wood visibility")
    assert l["donor_count"]==r["donor_count"] and l["donor_roster_and_rotation_sha"]==r["donor_roster_and_rotation_sha"],(scene,f,"donor roster or orientation")
    assert l["bird"]==r["bird"],(scene,f,"bird")
    assert l["axes"].keys()==r["axes"].keys()
    if o or f<=a.START or f>=a.END:
        assert l==r,(scene,f,"untouched endpoint or Orchard")
        exact.append([scene,f])
        continue
    assert l["sample_donor_centers"].keys()==r["sample_donor_centers"].keys()
    for id, xyz in l["sample_donor_centers"].items():
        carrier=ast.literal_eval(id)[0]
        got=np.asarray(r["sample_donor_centers"][id])
        if carrier=="04 · Afterlight / annual floor record":
            assert np.array_equal(xyz,got),(f,id)
            preserved_floor_samples+=1
        else:
            assert carrier in organ_parents,(f,id)
            raw=unwarp([xyz],f)[0]
            organ_error=float(np.max(np.abs(raw+a.offset(raw,f)-got)))
            assert organ_error < 1.e-5,(f,id,organ_error)
            max_organ_error=max(max_organ_error,organ_error)
            organ_samples+=1
    used=0
    per=0.
    for key, prior in l["axes"].items():
        nxt=r["axes"][key]
        for k in ("flags","topology","count"):
            assert prior[k]==nxt[k],(scene,f,key,k)
        if prior["flags"][0] or not prior["points"]:
            continue
        coords=unwarp(prior["points"],f)
        tgt=coords+a.offset(coords,f)
        err=float(np.max(np.abs(tgt-np.asarray(nxt["points"]))))
        assert err < 1.e-5,(scene,f,key,err)
        used+=len(tgt);per=max(per,err)
    assert used>0,(scene,f)
    pl,pr=(np.asarray(x["axes"][a.LOWER_SCAFFOLD_ID]["points"]) for x in (l,r))
    dz=float(np.mean(pr[:16,2]-pl[:16,2]))
    if f==6250:
        assert abs(dz-(-.5942197144031535)) < 1.e-5
    if per>max_err:
        worst,max_err=f,per
    frames.append({"frame":f,"sampled_points":used,"scaffold_vertical_delta_m":dz,"max_world_error_m":per,
                   "native_donors_with_equal_roster_and_orientation":l["donor_count"]})
by={x["frame"]:x for x in frames}
changes=[abs(by[i+1]["scaffold_vertical_delta_m"]-by[i]["scaffold_vertical_delta_m"]) for i in (6249,6250)]
assert max(changes)<.004,changes
print("MAGNOLIA R10 COLD ACCEPT "+json.dumps({"schema":"anuxeve.magnolia-r10-cold-reopen.v1",
     "source_matches_original_raw_cages_rig_material_and_scene_inventory":r9["source"],
     "candidate_sha256":r10["sha256"],"candidate_bytes":r10["bytes"],"parent_sha256":r9["sha256"],
     "continuous_native_samples":frames,"exact_samples":exact,"worst_error_frame":worst,
     "max_native_reopen_prediction_error_m":max_err,"max_adjacent_f6250_scaffold_residual_jump_m":max(changes),
     "cold_organ_centers_follow_same_field_samples":organ_samples,
     "exact_stationary_floor_donors_samples":preserved_floor_samples,
     "max_cold_organ_position_prediction_error_m":max_organ_error,
     "scope":"Cold native samples, not all frames. No beauty render, APK/iOS builds, app change, or physical deployment."},
     sort_keys=True))
