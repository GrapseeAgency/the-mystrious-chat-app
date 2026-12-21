"""Static independent GLB and same-frame basal skin-edge seating audit, no Blender."""
import argparse,json,struct
from pathlib import Path
import numpy as np
from pygltflib import GLTF2
from emit_first_wood_stipule import AXIS,CAPTURE,extract_capture,iarr,need,sha

PIN="8a89f2fb74dced9d088942ed6a4acc402b944eafc74a73e6051933d37b9b60b5"

def hits(segments,vertices,triangles):
    # Two independently supplied diagonals are checked by the caller.
    lo=triangles.min(axis=1);hi=triangles.max(axis=1);out={}
    for k,(a,b) in segments:
        s=vertices[a];d=vertices[b]-s;e=s+d
        ix=np.where(np.all(hi>=np.minimum(s,e)-1e-10,axis=1)&np.all(lo<=np.maximum(s,e)+1e-10,axis=1))[0]
        T=triangles[ix];u=T[:,1]-T[:,0];v=T[:,2]-T[:,0]
        h=np.cross(d,v);det=np.einsum('ij,ij->i',u,h)
        keep=np.abs(det)>1e-16
        ix,T,u,v,h,det=ix[keep],T[keep],u[keep],v[keep],h[keep],det[keep]
        r=s-T[:,0];bu=np.einsum('ij,ij->i',r,h)/det;q=np.cross(r,u)
        bv=q@d/det;t=np.einsum('ij,ij->i',v,q)/det
        good=np.where((bu>1e-7)&(bv>1e-7)&(bu+bv<1-1e-7)&(t>1e-7)&(t<1-1e-7))[0]
        if len(good):
            u=good[0];out[k]={"owner_face":int(ix[u]//2),"intersection_world_m":list(s+t[u]*d)}
    return out

def verify(glb,capture,receipt):
    b=glb.read_bytes();need(len(b)==1441140 and sha(b)==PIN,"exact supplied asset")
    D=extract_capture(capture,receipt)
    g=GLTF2().load_binary(str(glb));bin=g.binary_blob()
    need(g.scene==0 and len(g.scenes)==2 and len(g.meshes)==3 and len(g.cameras)==2
         and not g.animations and not g.materials and not g.images
         and g.extras["source_detached_capture_sha256"]==CAPTURE and g.extras["narrative_frame"]==1258
         and g.extras["review_cameras_author_added"],"three native mesh IDs, no other scene content")
    need([a.nodes for a in g.scenes]==[[0,4],[5,9]] and g.nodes[0].matrix==g.nodes[5].matrix==AXIS
         and g.nodes[0].children==[1,2,3] and g.nodes[5].children==[6,7,8]
         and g.nodes[4].camera==0 and g.nodes[9].camera==1,"both views of precisely the same meshes only")
    def view(i,n):
        d=g.bufferViews[i];o=d.byteOffset or 0
        need(d.buffer==0 and o%4==0 and d.byteLength==n and o+n<=len(bin),"exact buffer extent")
        return bin[o:o+n]
    def attr(i,comp,typ,stride):
        a=g.accessors[i]
        need((a.componentType,a.type)==(comp,typ) and not a.byteOffset and not a.sparse,"source accessor transport")
        return view(a.bufferView,a.count*stride)
    parsed={}
    for i,(k,r) in enumerate(D.items()):
        m=g.meshes[i];p,=m.primitives;raw=r["raw"]
        need(p.mode==4 and p.material is None and not p.targets,"display triangles only")
        v=attr(p.attributes.POSITION,5126,"VEC3",12);idx=attr(p.indices,5123,"SCALAR",2)
        need(v==raw["vertices"],"exact original float32 source position bytes")
        refs=m.extras["source_archive_bufferViews"]
        need(set(refs)==set(raw)-{"vertices"} and all(view(n,len(raw[f]))==raw[f] for f,n in refs.items()),
             "exact native signed index, face slot and polygon topology bytes")
        offs=iarr(raw["offsets"]);corners=iarr(raw["loops_verts"]);faces=[corners[a:b] for a,b in zip(offs,offs[1:])]
        tri=[t for f in faces for z in range(1,len(f)-1) for t in (f[0],f[z],f[z+1])]
        need(idx==struct.pack("<"+"H"*len(tri),*tri) and m.extras["lineage"]==r["lineage"]
             and m.extras["archived_material_slots_only"]==r["materials"],"exact source polygon-fan and owner/role")
        R=r["matrix"]
        mat=[R[a][c] for c in range(4) for a in range(4)]
        A,B=g.nodes[1+i],g.nodes[6+i]
        need(A.mesh==B.mesh==i and A.matrix==B.matrix==mat and m.extras["source_matrix_f32_row_major"]==R,
             "original affine, no refit or axis rounding")
        points=np.frombuffer(v,"<f4").reshape(-1,3).astype(float);M=np.asarray(R)
        parsed[k]=(points,points@M[:3,:3].T+M[:3,3],faces,raw)
    _,stem,F,_=parsed["stem"]
    need(all(len(f)==4 for f in F),"native stem quads")
    def split(tri):return stem[np.asarray([[f[i] for i in q] for f in F for q in tri])]
    ta=split(((0,1,2),(0,2,3)));tb=split(((0,1,3),(1,2,3)));contact={}
    for k,counts in (("half_a",(607,18,19,17)),("half_b",(619,29,29,29))):
        L,V,F,r=parsed[k]; fm=iarr(r["face_material"])
        allowed={tuple(sorted((a,b))) for f,m in zip(F,fm) if m==0 for a,b in zip(f,f[1:]+f[:1])}
        edges=[(i,(a,b)) for i,(a,b) in enumerate(struct.iter_unpack("<2i",r["edges"]))
               if tuple(sorted((a,b))) in allowed and max(L[a,0],L[b,0])<=.003]
        A,B=hits(edges,V,ta),hits(edges,V,tb); common=sorted(A.keys()&B.keys())
        need((len(edges),len(A),len(B),len(common))==counts,"strict original basal edge proof")
        contact[k]={"eligible_basal_skin_edges":len(edges),"diagonal_a_crossings":len(A),"diagonal_b_crossings":len(B),
                    "common_original_edges":len(common),"strict_both_diagonal_edge_ids":common,
                    "sample_stem_polygon_and_intersection":A[common[0]]}
    return {"glb_sha256":PIN,"glb_bytes":len(b),"decoder":"pygltflib 1.16.5 and exact archived source buffers",
            "source_geometry_and_affines_exact":True,"archived_skin_role":"Velvet / tawny stipule",
            "branch":"original captured trunk, not an inferred twig","measure":"static basal skin edge vs same-capture original stem surface, fibers excluded",
            "crossings":contact,"no_floor_or_bloom_or_mobile_claim":True}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("glb","exact_detached_capture","capture_receipt"):p.add_argument(n,type=Path)
    a=p.parse_args();print(json.dumps(verify(a.glb,a.exact_detached_capture,a.capture_receipt),ensure_ascii=False,indent=2,sort_keys=True))
