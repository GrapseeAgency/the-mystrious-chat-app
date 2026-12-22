#!/usr/bin/env python3
"""Read the produced bytes as a bounded renderer envelope, without running the app."""
from pathlib import Path
import argparse, gzip, hashlib, json, struct
import numpy as np

if not __debug__:
    raise SystemExit("Do not disable input/output guards with Python -O.")
argv=argparse.ArgumentParser(description=__doc__)
argv.add_argument("--out",required=True,type=Path,help="Working directory containing the regenerated binary")
base=argv.parse_args().out.resolve(strict=True)
packet=Path(__file__).resolve().parent
reference=json.loads((packet/"source-and-output-pins.json").read_text())["reference_output"]
p=base/"magnolia-summer-profile.meshbin.gz"
r=json.loads((base/"geometry-diagnostic.json").read_bytes())
digest=lambda b:hashlib.sha256(b).hexdigest()
z=p.read_bytes();d=gzip.decompress(z)
assert len(z)==r["gzip_bytes"] and digest(z)==r["gzip_sha256"]
assert len(d)==r["geometry_bytes"] and digest(d)==r["geometry_sha256"]
assert len(d)==reference["decoded_bytes"] and digest(d)==reference["decoded_sha256"]
assert len(z)==reference["gzip_bytes"] and digest(z)==reference["gzip_sha256"]
assert len(z)<16_000_000 and len(d)<27_000_000 and d[:8]==b"ANXMGPU1"
hd,n=struct.unpack_from("<II",d,8);assert hd<=750_000 and 16+hd+n==len(d)
m=json.loads(d[16:16+hd]);payload=memoryview(d)[16+hd:]
assert m["schema"]=="anuxeve.magnolia.specimen.gpu.v1" and m["source"]["frame"]==9721
assert m["source"]["source_sha256"]==r["author_master"] and m["source"]["actor_rows_sha256"]==r["canonical_rows_sha256"]
assert m["fixed_view"]==r["fixed_camera"] and m["fixed_view"]["max_dpr"]==2
assert len(m["draws"])==r["draws"]==134 and len(m["meshes"])==r["mesh_count"]==48
table=m["batch_tables"];assert 0<table["matrix_rows"]<4096 and 0<table["palette_rows"]<128
alloc=0;all_ranges=[]
def take(offset,length):
    global alloc
    assert 0<=offset<n and length>0 and offset+length<=n
    all_ranges.append((offset,offset+length));alloc+=length
    return payload[offset:offset+length]

maps=np.frombuffer(take(table["matrix_offset"],64*table["matrix_rows"]),dtype="<f4")
paint=np.frombuffer(take(table["palette_offset"],16*table["palette_rows"]),dtype="<f4")
assert np.isfinite(maps).all() and np.isfinite(paint).all()
aggregated={};instances=0
for ix,a in enumerate(m["meshes"]):
    count,indices,stride,width=a["n"],a["k"],a.get("stride",24),a["width"]
    assert 3<=count<=1_200_000 and 3<=indices<=3_000_000 and indices%3==0
    assert stride in (24,32) and width in (2,4)
    v=take(a["v"],count*stride); ixbuf=take(a["i"],indices*width)
    if stride==32:
        f=np.ndarray((count,6),dtype="<f4",buffer=v,strides=(stride,4))
        tags=np.ndarray((count,2),dtype="<u4",buffer=v,offset=24,strides=(stride,4))
        assert tags[:,0].max()<table["matrix_rows"] and tags[:,1].max()<table["palette_rows"]
    else: f=np.frombuffer(v,dtype="<f4")
    assert np.isfinite(f).all()
    assert int(np.frombuffer(ixbuf,dtype="<u"+str(width)).max())<count
    aggregated[ix]=(indices,stride)
triangles=0
for a in m["draws"]:
    idx,stride=aggregated[a["m"]]
    first,count,num=a["first"],a["k"],a["n"];instances+=num
    assert first%3==count%3==0 and 0<=first and 3<=count and first+count<=idx and num>=1
    if a.get("batched"):
        assert stride==32 and num==1
    else:
        assert stride==24 and np.isfinite(np.frombuffer(take(a["t"],64*num),dtype="<f4")).all()
    triangles+=num*(count//3)
ordered=sorted(all_ranges)
assert ordered[0][0]==0 and ordered[-1][1]==n and all(x[1]==y[0] for x,y in zip(ordered,ordered[1:]))
assert n==alloc==r["GPU_bytes"]<=48_000_000
assert triangles==m["triangle_instances"]==r["candidate_whole_mesh_triangles"]==6447793 and instances<=200000
seat=max(abs(x["low_mesh_seat_gap_delta_upper_px"]) for x in r["diagnostics"])
assert seat<=0.10 and all(x["native_stalk_tip_ids"]==[2719,2730] for x in r["diagnostics"])
assert len(r["diagnostics"])==17 and r["all_leaf_placements"]==29570
sealed=dict(frame=9721,binary=p.name,bytes=len(z),gzip_sha256=digest(z),decoded_bytes=len(d),
            decoded_sha256=digest(d),GPU_buffer_bytes=alloc,draws=len(m["draws"]),draw_instances=instances,
            total_triangles=triangles,still_below_mobile_guard_by=6_500_000-triangles,
            source_triangles=r["original_full_triangles"],optical_cap="authored Grove ortho, 168 CSS px, DPR 2, no zoom/orbit",
            sampled_seat_abs_delta_px=seat,sampled_support_direction_px=r["max_sampled_direction_support_px"],
            source_vertex_nearest_proxy_upper_px=r["max_node_motion_upper_px"],
            likely_transport_chunks_at_48KiB=(len(z)+49151)//49152,
            renderer_status="scratch intermediate only; existing app does not admit summer and no renderer was started",
            producer_sha256=digest((packet/"build_candidate.py").read_bytes()),
            geometry_receipt_sha256=digest((base/"geometry-diagnostic.json").read_bytes()))
(base/"sealed-handoff.json").write_text(json.dumps(sealed,indent=2)+"\n")
print(json.dumps(sealed,indent=2))
