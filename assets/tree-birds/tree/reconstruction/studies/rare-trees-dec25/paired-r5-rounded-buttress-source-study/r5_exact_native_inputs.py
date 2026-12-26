"""Pinned exact native original topology and R4 source reader for either
stock NumPy 2.2.4/system libzstd or managed NumPy 2.3.5/SciPy contact replay.
No Blender launch. Actual same current master bytes/readback required.
"""
import sys,json,hashlib
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;B=HERE.parent;C=B/"paired-primary-collar-birth-seat-c1-source-study"
sys.path.insert(0,str(C))
if np.__version__=="2.2.4":
 import paired_primary_collar_stock_zstd as zs
 sys.modules["zstandard"]=zs
else:
 import zstandard as zs
 assert np.__version__=="2.3.5" and zs.__version__=="0.25.0"
AGES=(0.,.038,.083,.13,.18,.236,.29,.345,.404,.46,.516,.576,.635,.691,.748,.807,.86,.906,.955,1.)
PINS={
 "ginkgo":{"old_dir":"autumn-gold-ginkgo-v51-cambial-crown","cache":"autumn-gold-ginkgo-v51-exact-source-cache","parent_dir":"autumn-gold-ginkgo-v52r3-garden-native-author-first","master":"Autumn-Gold-Ginkgo-Fine-Root-Garden-v5.2r3.blend","readback_dir":"autumn-gold-ginkgo-v52r3-garden-native-reopen-first","proof":"Ginkgo-V52-Source-Proof.json","proof_sha":"f8e6dd4c1e1bc5a174e7ea9da2ea577bbaebac71449e9b472e88e2b726dc6109","encoded_bytes":64488917,"encoded_sha":"58a5302b56d16a2502281ccec23a930b5e3fdd624ffc2f3f45ae008c2a663201","decoded_bytes":209088678,"frames":262,"vertices":529964,"readback_sha":"3ff5e10d6cbcb3f09de87cfa8a9eb1e3a399dc22b33b728a9104b7c9549a0c06"},
 "sweetgum":{"old_dir":"american-sweetgum-v4-cambial-crown","cache":"sweetgum-v41-exact-old-topology-inputs","parent_dir":"american-sweetgum-v41r3-garden-native-author-first","master":"American-Sweetgum-Fine-Root-Garden-v4.1r3.blend","readback_dir":"american-sweetgum-v41r3-garden-native-reopen-first","proof":"Sweetgum-V41-Source-Proof.json","proof_sha":"31a3d104c512862d3a5398eec1b8059736b3e3985903ebdb72a2d791907b92ca","encoded_bytes":40650820,"encoded_sha":"18af429ff92c0146223255be5d71261286950eb10746e64aadb37e19721cb703","decoded_bytes":125181512,"frames":174,"vertices":290447,"readback_sha":"45788edf529553600f18b73307dc6fa960df19e9f7b7f56a0e412462d203f43d"}
}
def dig(b):return hashlib.sha256(b).hexdigest()
def info(p):b=p.read_bytes();return {"bytes":len(b),"sha256":dig(b)}
def pinned(p,h):b=p.read_bytes();assert dig(b)==h;return b
def read_inputs(base,k):
 p=PINS[k];old=base/p["old_dir"];ground=base/"grounded-cambial-pair-v52-v41-source";r3=base/"paired-fine-root-garden-r3-source-study";asym=base/"asymmetric-grounded-root-bark-source-study"
 sys.path[:0]=[str(HERE),str(C),str(old),str(ground),str(r3),str(asym),str(base/"paired-r4-curvilinear-root-source-study"),str(base/"grounded-living-meadow-source-study"),str(base/"cambial-optional-ground-source-study")]
 from botanical_presets import SPEC
 pp=json.loads(pinned(ground/p["proof"],p["proof_sha"]));cache=base/p["cache"]
 if k=="ginkgo":
  mf=json.loads(pinned(cache/"Exact-Ginkgo-Cambial-Cache-Manifest.json",pp["existing_cache_sha256"]));members=mf["members"];assert len(members)==34 and tuple(mf["keyages"])==AGES
 else:
  members=pp["original_topology_members"];assert len(members)==6
 def member(n):
  x=(cache/n).read_bytes();v=members[n];assert len(x)==v["bytes"] and dig(x)==v["sha256"];return x
 meta=json.loads(member("Geometry-Metadata.json"));dense=np.frombuffer(member("Dense-Vertex-Map.i32le"),"<i4");off=np.frombuffer(member("Face-Offsets.i32le"),"<i4");flat=np.frombuffer(member("Face-Indices.i32le"),"<i4");roles=np.frombuffer(member("Face-Material-Roles.i32le"),"<i4")
 hosts=np.unique(np.asarray([q["host"] for group in json.loads(member("Original-Organ-Rows.json")) for q in group],np.int32))
 assert len(hosts)==pp["original_organ_hosts"] and int(dense.max())+1==p["vertices"] and len(roles)==len(off)-1
 master=base/p["parent_dir"]/p["master"];rb=base/p["readback_dir"]/"Native-Lifecycle-Readback.json"
 return master,rb,meta,dense,off,flat,roles,hosts,SPEC[k]

R3=PINS
R4={
"ginkgo":{"parent_dir":"autumn-gold-ginkgo-v52r4-root-grain-native-author-first","master":"Autumn-Gold-Ginkgo-Root-and-Grain-v5.2r4.blend","readback_dir":"autumn-gold-ginkgo-v52r4-root-grain-native-reopen-first","encoded_bytes":72107285,"encoded_sha":"4a98be675bbcfb4cc24d778a724f573fec9d22049a7f74b1eb379e8db78de72e","decoded_bytes":230963446,"frames":293,"vertices":529964,"readback_sha":"ea15997b52aefd6211617ca6a78a16b20e9ce5b4af9088a38ffd85cdcae22f11"},
"sweetgum":{"parent_dir":"american-sweetgum-v41r4-root-grain-native-author-first","master":"American-Sweetgum-Root-and-Grain-v4.1r4.blend","readback_dir":"american-sweetgum-v41r4-root-grain-native-reopen-first","encoded_bytes":47809440,"encoded_sha":"013fe0820ab4f9345fb704efdef22e08112a0ded44fa879e18a6c00f77a04a79","decoded_bytes":143163496,"frames":201,"vertices":290447,"readback_sha":"220a348f99df861e19a797348a33614a9218ec67e4de0a2ba4b10a284e2ec5c4"}}

def actual_r4(species,indices):
 r3m,r3b,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,species)
 from selective_native_key_read import extract_keys
 from grounded_root_relief import source_arrays
 q=R4[species];m=B/q["parent_dir"]/q["master"];rb=B/q["readback_dir"]/"Native-Lifecycle-Readback.json"
 keys,w=extract_keys(m,rb,q,list(indices));roots,rids,trunk,_=source_arrays(meta,dense,off,flat)
 return keys,w,roots,rids,trunk,meta,dense,off,flat,roles,hosts,spec,m,rb
