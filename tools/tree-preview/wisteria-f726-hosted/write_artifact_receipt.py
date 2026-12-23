"""Audit the final copied capture and create the sole accompanying receipt."""
from pathlib import Path
import hashlib,json,runpy,sys,time
base=Path(__file__).resolve().parent
out=Path(sys.argv[1]).resolve()
arc=out/"Wisteria-R10-f726-exact-source.zip"
assert sorted(p.name for p in out.iterdir())==[arc.name]
cam=json.loads((base/"f726-fixed-original-camera.json").read_bytes())
mod=runpy.run_path(str(base/"v2-stream/f726_component_stream.py"))
idn=dict(source_sha256=cam["master_sha256"],scene=cam["scene"],mode="VIEWPORT",
 source_roster_sha256="0f7a05862b88af46395c4e084a92d63fa458dd12c0fc5e9d3728320398c69734",
 source_hide_sha256="2a8b93907d07ad742efef99db9f8404a7ba6b558d7836a58444a6f0fbd72570c",
 source_camera_sha256="9896c15a8944417960339a138213a0b5401a41f4b1ccea52f5eaaa6f9bc42ef9",
 camera=dict(owning_scene_camera=cam["original_camera"],inspection_camera=cam["original_camera"],
             raster=cam["stored_raster"],world=cam["matching_evaluated_f832_world_reference"],
             projection=cam["matching_evaluated_f832_projection_reference"]))
data=mod["audit"](arc,time.monotonic()+45,idn)
with arc.open("rb") as f:h=hashlib.file_digest(f,"sha256").hexdigest()
rec=dict(schema="anuxeve.wisteria.f726.hosted-capture-receipt.v1",frame=726,sha256=h,
 archive=arc.name,master_sha256=idn["source_sha256"],camera=cam["original_camera"],
 raster=cam["stored_raster"],renderer_used=False,scope="Original fixed-camera geometry only; no full-lifecycle, photorealism, soil, or asset/app integration claim.",**data)
with (out/"receipt.json").open("x") as fp:json.dump(rec,fp,indent=2,sort_keys=True);fp.write("\n")
print("F726_FINAL_AUDITED",h,data["packed"],flush=True)
