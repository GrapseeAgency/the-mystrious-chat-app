"""Verify or rejoin one published Wisteria ANXMGPU1 stage."""
import argparse,gzip,hashlib,io,json,struct
from pathlib import Path
def need(v,s):
    if not v:raise ValueError(s)
def sha(v):return hashlib.sha256(v).hexdigest()
def main(frame,out):
    base=Path(__file__).resolve().parent
    m=json.loads((base/"stages.json").read_text())
    s,=(s for s in m["stages"] if s["frame"]==frame)
    z=bytearray()
    for i,x in enumerate(s["parts"]):
        name=f"wisteria-f{frame}.meshbin.gz"+(f".part{i:02d}" if len(s["parts"])>1 else "")
        need(x["file"]==name and 0<x["bytes"]<=1228800,"part path/order")
        with (base/name).open("rb") as f:b=f.read(x["bytes"]+1)
        need(len(b)==x["bytes"] and sha(b)==x["sha256"],"part hash "+name)
        z.extend(b);need(len(z)<=16000000,"gzip cap")
    need(len(z)==s["gzip_bytes"] and sha(z)==s["gzip_sha256"],"whole gzip")
    with gzip.GzipFile(fileobj=io.BytesIO(z)) as f:d=f.read(27000001)
    need(len(d)<=27000000 and len(d)==s["decoded_bytes"] and sha(d)==s["decoded_sha256"],"decoded hash")
    magic,h,k=struct.unpack_from("<8sII",d)
    need(magic==b"ANXMGPU1" and len(d)==16+h+k and h==s["decoded_header_bytes"] and k==s["decoded_payload_bytes"],"wire layout")
    d=json.loads(d[16:16+h]);c=d["fixed_view"]
    need(d["schema"]==m["transport_schema"] and d["species"]==d["source"]["species"]==m["species"]=="wisteria"
         and d["source"]["frame"]==frame and d["source"]["source_grade"] is False and d["triangle_instances"]==s["triangle_instances"]
         and len(d["draws"])==s["draws"] and c["name"]==s["camera_name"] and c["raster"]==s["camera_raster"]
         and sha(struct.pack("<16f",*c["clip"]))==s["camera_clip_column_major_sha256"],"scope/camera")
    if out:
        with out.open("xb") as f:f.write(z)
    print(json.dumps(dict(frame=frame,gzip_bytes=len(z),gzip_sha256=sha(z),decoded_sha256=s["decoded_sha256"])))
if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("frame",type=int,choices=(217,420,832));a.add_argument("--write-gzip",type=Path)
    q=a.parse_args();main(q.frame,q.write_gzip)
