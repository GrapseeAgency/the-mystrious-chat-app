"""Calculate f52 original Profile raw Cycles ID coverage and luminance."""
import json, math, re, struct, sys
from collections import Counter
from hashlib import file_digest,sha256
from pathlib import Path

def sha(path):
    with path.open("rb") as f: return file_digest(f,"sha256").hexdigest()

def read(path):
    data=path.read_bytes()
    def unpack(fmt,p): return struct.unpack_from('<'+fmt,data,p)
    def string(p):
        end=data.index(0,p);return data[p:end].decode(),end+1
    magic, version=unpack('II',0)
    assert magic==20000630 and (version & ~0x4ff)==0,version
    attr={};p=8
    while data[p]:
        key,p=string(p);typ,p=string(p);n,=unpack('I',p);p+=4
        attr[key]=typ,p,n;p+=n
    p+=1
    assert data[attr['compression'][1]]==0
    x,y,X,Y=unpack('iiii',attr['dataWindow'][1]);w,h=X-x+1,Y-y+1
    assert 1<=w<=780 and 1<=h<=1688
    fields=[];q=attr['channels'][1]
    while data[q]:
        key,q=string(q);ptype,=unpack('i',q);xs,ys=unpack('ii',q+8);q+=16
        assert xs==ys==1
        fmt,size={0:('I',4),1:('e',2),2:('f',4)}[ptype]
        fields.append((key,fmt,size))
    channels={key:[None]*h for key,_,_ in fields}
    for offset in unpack(str(h)+'Q',p):
        row,n=unpack('iI',offset);q=offset+8
        assert y<=row<=Y and n==w*sum(t[2] for t in fields)
        for key,fmt,z in fields:
            channels[key][row-y]=unpack(str(w)+fmt,q);q+=w*z
    return [x,y,X,Y],channels

CONTROL_IDS={"helper":27777,"skin":27778,"bark":27779}
ORIG_RECEIPT="c9af7500503c74e8d21c73b631a83a29ff804984873011b818b853a3ccf2897a"
def gate(folder,mode):
    data=folder/(mode+".exr")
    meta=folder/(mode+".json"); s=json.loads(meta.read_bytes())
    assert sha(data)==s["exr_sha256"] and s["sample"]==mode and s["current_exact_camera"]=="Yoshino | Age-fit portrait companion"
    assert s["native_default_unchanged_from_input"]=="Profile | 390 × 844" and s["view_layer"]=="ViewLayer"
    assert s["id"]==CONTROL_IDS and s["helper_hide_render"] and s["bone_shape_refs"]==11 and s["actual_skin_hide_render"]==(mode=="young")
    assert s["no_file_saved_no_display_boost_no_material_edit"] and s["original_camera_axis_matches"]
    v=json.loads((folder/"helper-native-cold.json").read_bytes())
    assert s["master_sha256"]==v["exact_cold_verified_candidate_sha256"]
    window,ch=read(data)
    def col(p):
        key,=[k for k in ch if re.fullmatch(r'ViewLayer\.'+p,k)]
        return [x for line in ch[key] for x in line]
    ids,z=col(r'IndexOB\.[A-Z]'),col(r'Depth\.[A-Z]')
    rgba=[col(r"Combined\."+c) for c in "RGBA"]
    luma=[.2126*r+.7152*g+.0722*b for r,g,b in zip(*rgba[:3],strict=True)]
    W,H=s["size_px"]; x0,y0,x1,y1=s["border_xyxy_bottom_left_px"]
    w,h=x1-x0,y1-y0
    assert len(ids)==len(z)==len(luma)==w*h and window[2]-window[0]+1==w and window[3]-window[1]+1==h
    assert all(math.isfinite(x) and round(x)==x for x in ids)
    assert all(math.isfinite(x) for a in rgba for x in a)
    inds={k:[i for i,q in enumerate(ids) if q==n] for k,n in CONTROL_IDS.items()}
    assert not inds["helper"],"native ID still hits the supposedly render-hidden custom shape"
    def prove(k,min_count):
        p=inds[k]; assert len(p)>=min_count,(mode,k,len(p))
        assert all(.09999<=z[i]<=1000 and rgba[3][i]>.5 for i in p)
        positive=[i for i in p if luma[i]>1e-6]
        assert len(positive)>=min_count,(mode,k,"blank positive control")
        uv=[((x0+i%w+.5)/W,(y1-i//w-.5)/H) for i in p]
        if k=="skin":
            lo,hi=s["projected_actual_skin_full_aperture_uvz"]
            assert all(lo[0]-2/W<=u<=hi[0]+2/W and lo[1]-2/H<=v<=hi[1]+2/H for u,v in uv)
            assert lo[2]-.102<=min(z[i] for i in p)<=max(z[i] for i in p)<=hi[2]+.102
        return {"object_id_pixels":len(p),"positive_RGB_luma_pixels":len(positive),"min_max_depth_m":[min(z[i] for i in p),max(z[i] for i in p)]}
    if mode=="young":
        assert (W,H,x0,y0,x1,y1,s["frame"])==(390,844,0,0,390,844,203) and window==[0,0,389,843]
        assert not inds["skin"]
        control=prove("bark",15)
    else:
        assert (W,H,s["frame"])==(780,1688,1385)
        control=prove("skin",3)
    return {"exact_raw_EXR_sha256":sha(data),"native_render":s,"verified_helper_pixels":0,
            "positive_ID_depth_RGB_control":control,"region_pixels_scanned":w*h}
def dump(path,x):
    with path.open("x") as f:json.dump(x,f,sort_keys=True,indent=2)
JSON_CAP=32768

def canonical_sha(value):
    return sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def compact_native_invariants(n):
    """Summarize the *already checked* cold facts with whole and field hashes."""
    hashes=("raw_original_scene","raw_original_object_manifest_sha256","raw_original_collection_manifest_sha256",
            "raw_mesh_manifest_sha256","raw_material_graph_manifest_sha256","raw_referenced_action_manifest_sha256",
            "optional_camera_signature")
    counts=("raw_original_object_count","raw_mesh_count","raw_referenced_action_count")
    fields={k:n[k] for k in (*hashes,*counts)}
    assert all(re.fullmatch(r"[a-f0-9]{64}",fields[k]) for k in hashes)
    assert all(isinstance(fields[k],int) and fields[k]>0 for k in counts)
    assert n["helper_dedicated_hide_render"] is True and len(n["preserved_helper_bone_refs"])==11
    fields["cold_render_helper_hidden"]=True
    fields["preserved_helper_bone_refs"]=n["preserved_helper_bone_refs"]
    fields["raw_protected_meshes"]=n["raw_protected_meshes"]
    fields["original_scene_settings_sha256"]=canonical_sha(n["raw_original_scene_settings"])
    fields["entire_native_cold_invariants_sha256"]=canonical_sha(n)
    poses=n["sampled_native_poses"]
    assert [p["frame"] for p in poses]==[203,1385,1498,1545]
    fields["sampled_native_poses"]=[{
        "frame":p["frame"],"skin_vertex_count":p["skin_vertex_count"],"skin_render_visibility":p["skin_render_visibility"],
        "native_skin_geometry_sha256":p["skin_geometry_native"],"native_rig_bone_pose_sha256":p["rig_bone_pose"],
        "helper_hide_render":p["gizmo_render_hidden_in_viewport_graph"],
        "native_skin_world_sha256":canonical_sha(p["native_skin_world"]), "mount_world_sha256":canonical_sha(p["mount_world"]),
        "gizmo_world_sha256":canonical_sha(p["gizmo_world"]),
        "protected_bark_world_sha256":canonical_sha(p["protected_bark_world"]),
        "whole_pose_sha256":canonical_sha(p),
    } for p in poses]
    return fields

def dump_admitted(path,value):
    payload=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    assert len(payload)<=JSON_CAP,("compact receipt cap exceeded",len(payload),JSON_CAP)
    with path.open("xb") as f:f.write(payload)

def main(folder,cmd):
    d=folder
    p=d/"helper-packed-author.json";c=d/"helper-native-cold.json";source=d/"master.blend"
    r,v=(json.loads(x.read_bytes()) for x in (p,c))
    assert r["candidate_out_sha256"]==v["exact_cold_verified_candidate_sha256"]==sha(source)
    assert r["candidate_bytes"]==v["candidate_bytes"]==source.stat().st_size and r["candidate_bytes"]<104857600
    assert r["lossless_pack"]["decoded_stream_byte_equality"] and r["exact_prior_f203_report"]==ORIG_RECEIPT
    assert v["native_pose_and_raw_data_invariants"]["helper_dedicated_hide_render"] is True
    pass_file=d/"profile-helper-fixed-young-accepted.json"
    if cmd=="young":
        young=gate(d,"young")
        dump(pass_file,{"stage":"young-only evidence, not eligible for master release","prior_defect_receipt_sha256":ORIG_RECEIPT,
          "prior_f203_helper_pixels":{"original":119,"unmodified_optional":23526},"young_fixed_companion":young})
        print("YOSHINO_PROFILE_FIXED_YOUNG_ADMITTED",sha(pass_file),young["positive_ID_depth_RGB_control"],flush=True)
    elif cmd in ("adult","limited"):
        out=d/"Yoshino-Profile-Helper-Fix-Native-Proof.json"
        assert pass_file.is_file()
        receipt=json.loads(pass_file.read_bytes()); receipt.pop("stage")
        receipt["cold_variant_native_sha256"]=sha(c)
        receipt["packed_variant_author_receipt_sha256"]=sha(p)
        receipt["exact_published_profile_sha256"]=r["published_source"]
        receipt["hosted_reproduced_optional_input_sha256"]=r["unchanged_unsafe_optional_scratch_source"]
        receipt["cold_verified_packed_candidate_sha256"]=v["exact_cold_verified_candidate_sha256"]
        receipt["cold_verified_packed_candidate_bytes"]=v["candidate_bytes"]
        receipt["cold_native_digest_summary"]=compact_native_invariants(v["native_pose_and_raw_data_invariants"])
        receipt["packed_archive"]=r["lossless_pack"]
        receipt["no_asset_published_by_this_workflow"]=True
        if cmd=="adult":
            adult=gate(d,"adult");receipt["adult_fixed_companion"]=adult
            receipt["result"]="both required native pixel controls passed; subject to later independent publication authorization"
            print("YOSHINO_PROFILE_FIXED_ADULT_ADMITTED",adult["positive_ID_depth_RGB_control"],flush=True)
        else:
            err=(d/"adult.exit").read_text().strip()
            if err=="0":assert not (d/"adult-verified").exists()
            receipt["adult_gate_exit_code"]=int(err)
            receipt["result"]="limited young-only evidence; adult positive native bird ID/depth/RGB was not verified, no candidate release"
        dump_admitted(out,receipt);print("YOSHINO_PROFILE_FIXED_RECEIPT",sha(out),out.stat().st_size,flush=True)
if __name__=="__main__":main(Path(sys.argv[1]),sys.argv[2])
