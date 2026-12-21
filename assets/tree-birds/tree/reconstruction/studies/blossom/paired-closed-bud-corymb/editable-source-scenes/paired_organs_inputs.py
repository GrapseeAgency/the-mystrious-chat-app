"""Exact canonical inputs for two distinct original local Yoshino organ templates."""
import hashlib,json,struct
MASTER="ebbbd3144909c9a2e656c332afa1f09de75bb9e6333f2da1fbd646edb5fd5053"
BUD_COMMIT="778fafb4197832bec777a5225475b96dd8f254df"
BLOOM_COMMIT="01494476c77c58774d739ded7fe72719e7ca5741"
DEFS=(
 ("Yoshino R11 | original closed bud","Closed bud 0","B | Rosy bud templates",0,"Yoshino-R11-original-closed-bud-0.ply",2853,"3d90c5a906addec4026738159d055fe157d1c318b405842e6a042841d03a4328",135,108,"paired-closed-bud.receipt.json","14a013d0a9b838ca79837914872ae0a41c1d227cffb585bba51dd2294f069bfa"),
 ("Yoshino R11 | original two-flower corymb","Cluster 08 | 2 flowers","C | Pedicel and flower templates",8,"Yoshino-R11-original-stored-two-flower-corymb.ply",115057,"cc78bb2516b1e76315ee97813c3263600e4303c72affeeff7a5c42a72f4769ef",5707,5024,"two-flower-corymb.receipt.json","cdafe4d83656ab35f79a48f4b76a815e29aaec45c44b8f6cbef315cda36e9d78"))
OUT="Yoshino-R11-Original-Closed-Bud-and-Two-Flower-Templates.blend"
def need(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def inputs(bud_dir,bloom_dir):
    stage=[]
    receipts=[]
    for s,folder in zip(DEFS,(bud_dir,bloom_dir)):
        scene,name,bank,idx,file,size,pin,nv,nf,rfile,rpin=s
        data=(folder/file).read_bytes()
        r=(folder/rfile).read_bytes()
        need((len(data),sha(data),sha(r))==(size,pin,rpin),"unrecognized canonical source PLY/receipt")
        r=json.loads(r); receipts.append(r)
        need(r["source_master_sha256"]==MASTER and r["artifact"]["sha256"]==pin,"mismatched original R11 lineage")
        start=data.index(b"end_header\n")+len(b"end_header\n")
        header=data[:start].decode("ascii").splitlines()
        need([x for x in header if not x.startswith("comment ")]==[
          "ply","format binary_little_endian 1.0",f"element vertex {nv}","property float x","property float y","property float z",
          f"element face {nf}","property list uchar ushort vertex_indices","end_header"],"wrong portable source layout")
        i=start+12*nv
        xyz=data[start:i]; faces=[]
        for _ in range(nf):
            n=data[i]; need(n>=3,"invalid original polygon")
            ring=struct.unpack_from("<"+"H"*n,data,i+1)
            need(all(v<nv for v in ring),"original polygon exceeds vertex span")
            faces.append(ring); i+=1+2*n
        need(i==len(data),"wrong original PLY size")
        stage.append((s,xyz,faces))
    b,f=receipts
    st=b["matched_station"]
    need((st["zero_based_raw_row"],st["young_spur_index"],st["internode"])==(2,43,5),"original authored station changed")
    need(b["linked_bloom_existing_commit"]==BLOOM_COMMIT and b["linked_bloom_existing_ply_sha256"]==DEFS[1][6],"wrong published bloom link")
    for s,k in zip(DEFS,("bud","bloom")):
        need((b[k]["template"],b[k]["collection"],b[k]["index"])==s[1:4],"wrong original bank entry")
    need(f["source_object"]==DEFS[1][1] and f["source_template_collection"]==DEFS[1][2],"wrong original corymb")
    return stage
