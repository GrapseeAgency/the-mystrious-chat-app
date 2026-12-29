"""V739 actual V736 full local annual terminal successor wood and root source.
Checks all 25 installed hypothetical annual successor generations per original
shared template. Old original parent/child wood interfaces preserved. Only
new added wood hazards are adjudicated; external V733 hold remains unchanged.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np

def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1e-14,np.linalg.norm(v))

def main(source,out):
    here=Path(__file__).resolve().parent;sys.path.insert(0,str(here.parent));from eucalyptus_linked_wood_prefix_v735 import faces_for_rings
    from spruce_actual_linked_needle_surface_r577 import tri_hits
    from maple_actual_decusssate_nodes_v196 import mesh,query,overlap
    data=source.read_bytes();assert H(data)=='133969f467c6534bad62e3e9d1237c28662235a0d2914fb20a177603811cc67e';D=json.loads(data);assert len(D['templates'])==2
    tests=0;allrows=[];totalroots=0;root_holds=[];global_min=1.;maxerr=0.
    for variant,template in enumerate(D['templates']):
        assert len(template)==11;meshes=[];rootmin=1.;rows=[];held=[];internal=[]
        for s in template:
            v=np.asarray(s['ring_vertices'],'f8');N=len(v)//6;assert N==79 and len(s['segments'])==25 and len(s['new_nodes'])==100;F=faces_for_rings(N);meshes.append(mesh(v,F))
            for r in s['new_nodes']:
                k=r['ring_sector'];j=r['root_ring'];f=r['edge_fraction'];i0=j*6+k;i1=(j+1)*6+k;seat=np.asarray(r['seat']);err=float(np.linalg.norm(seat-((1-f)*v[i0]+f*v[i1])));assert err<1e-12;maxerr=max(maxerr,err);dots=[];direction=np.asarray(r['axis']);normal=np.asarray(r['normal'])
                for p in ((k-1)%6,k):
                    ix=[j*6+p,j*6+(p+1)%6,(j+1)*6+(p+1)%6,(j+1)*6+p];Q=v[ix]
                    for face in (((0,1,2),(0,2,3)),((0,1,3),(1,2,3))):
                        found=False
                        for t in face:
                            if i0 in [ix[h]for h in t]and i1 in [ix[h]for h in t]:
                                a,b,c=Q[list(t)];n=unit(np.cross(b-a,c-a));dots.append(float(n@direction));found=True
                        assert found
                d=min(dots);rootmin=min(rootmin,d);global_min=min(global_min,d);totalroots+=1
                if d<=0:root_holds.append([variant,s['wood_id'],r['generation'],r['node'],r['opposed_side'],d])
        for i,a in enumerate(meshes):
            for j,b in enumerate(meshes):
                if j<=i or not overlap(a,b):continue
                rr=[]
                for d in (0,1):
                    X=a['Q'][d];Y=b['Q'][d];ix,jx=query(X,Y);tests+=len(ix);fa=X['face'][ix];fb=Y['face'][jx];# old-old known interface exempt only when both actual original side/base identities
                    n1=len(a['faces']);n2=len(b['faces']);newa=(fa>=18)&(fa!=n1-2);newb=(fb>=18)&(fb!=n2-2);ok=newa|newb;ix=ix[ok];jx=jx[ok]
                    if len(ix):
                        z=tri_hits(X['T'][ix],Y['T'][jx]);
                        if np.any(z):rr.append(dict(diagonal=d,actual_new_triangle_contacts=int(z.sum()),source_face_pairs=sorted(set((int(p),int(q))for p,q in zip(X['face'][ix[z]],Y['face'][jx[z]])))))
                if rr:held.append(dict(stem_pair=[i,j],holds=rr))
            # Within each complete welded chain, exclude only literal shared
            # vertex IDs and old-old source faces. No self-contact assumption.
            F=a['faces'];from maple_actual_decusssate_nodes_v196 import tri
            for d in (0,1):
                X=a['Q'][d];table,_=tri(F,d);ix,jx=query(X,X);tests+=len(ix);fi=X['face'][ix];fj=X['face'][jx];newi=(fi>=18)&(fi!=len(F)-2);newj=(fj>=18)&(fj!=len(F)-2);ok=(ix<jx)&(newi|newj)&~np.any(table[ix,:,None]==table[jx,None,:],axis=(1,2));ix=ix[ok];jx=jx[ok]
                if len(ix):
                    z=tri_hits(X['T'][ix],X['T'][jx]);
                    if np.any(z):internal.append(dict(stem=i,diagonal=d,actual_contacts=int(z.sum()),source_face_pairs=sorted(set((int(p),int(q))for p,q in zip(X['face'][ix[z]],X['face'][jx[z]])))))
        allrows.append(dict(variant=variant,actual_wood_stems=len(meshes),actual_successor_generation_count=25,actual_new_root_sites=len(template)*100,minimum_actual_root_outward_normal_direction_dot=rootmin,actual_wood_cross_contact_holds=held,actual_wood_self_contact_holds=internal));print('variant',variant,'wood cross holds',len(held),'wood self holds',len(internal),'root min',rootmin,flush=True)
    assert totalroots==2200
    q=dict(scope='actual V736 two complete local terminal successor wood stock and literal new leaf root seats; no new leaf body, cross-crown, wind, native or artistic acceptance. External V733 unchanged.',actual_source_sha256=H(data),actual_source_root_sites=totalroots,actual_max_root_edge_error_m=maxerr,minimum_incident_face_normal_direction_dot=global_min,actual_new_root_orientation_holds=root_holds,actual_narrow_aabb_triangle_candidates=tests,templates=allrows,prior_V733_hold_unchanged=True)
    out.write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='templates'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.source,a.out)
