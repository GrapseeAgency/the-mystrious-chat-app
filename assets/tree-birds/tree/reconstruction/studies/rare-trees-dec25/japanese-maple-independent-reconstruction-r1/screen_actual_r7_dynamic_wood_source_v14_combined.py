"""Strict actual produced source wood triangle collision screen at ages.
Same R6 independent geometry + live parent aperture and closed front data.
No native/continuous-between-dates or visual claim; hold actual crossings.
"""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from maple_source_live_closed_growth_front_v14 import lookup,visible
from maple_source_age_pose_and_organ_clock_v14 import pose
from screen_actual_mature_wood_intersections import intersections

def H(x):return hashlib.sha256(x).hexdigest()
def js(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def screen(V,F,O):
    T=[];owner=[]
    for f,o in zip(F,O):
        for j in range(1,len(f)-1):T.append([f[0],f[j],f[j+1]]);owner.append(o)
    T=np.array(T,dtype=np.int32);owner=np.array(owner,dtype=np.int32);P=V[T];c=P.mean(1);bb0=P.min(1);bb1=P.max(1);rad=np.linalg.norm(P-c[:,None,:],axis=2).max(1);tree=cKDTree(c);rmax=rad.max();hit=[];tested=0
    for lo in range(0,len(P),1024):
        hi=min(len(P),lo+1024);cands=tree.query_ball_point(c[lo:hi],rad[lo:hi]+rmax);I=[];J=[]
        for a,ls in enumerate(cands,lo):
            for b in ls:
                if b<=a:continue
                I.append(a);J.append(b)
        if not I:continue
        I=np.asarray(I,dtype=np.int32);J=np.asarray(J,dtype=np.int32);ok=(np.sqrt(np.sum((c[I]-c[J])**2,axis=1))<=rad[I]+rad[J]);ok&=np.all(bb1[I]>=bb0[J],axis=1)&np.all(bb1[J]>=bb0[I],axis=1);I=I[ok];J=J[ok];share=np.any(T[I,:,None]==T[J,None,:],axis=(1,2));I=I[~share];J=J[~share];tested+=len(I)
        if not len(I):continue
        q=intersections(P[I],P[J])|intersections(P[J],P[I]);hit.extend((int(a),int(b),int(owner[a]),int(owner[b]))for a,b in zip(I[q],J[q]))
    pair={}
    for i,j,a,b in hit:pair.setdefault(tuple(sorted((a,b))),[]).append([i,j])
    return dict(actual_active_triangles=len(T),actual_tested_strict_pairs=tested,actual_strict_nonshared_crossings=len(hit),actual_axis_pairs=[dict(axes=list(k),strict_cross_count=len(v),first_example_triangle_pair=v[0])for k,v in pair.items()])
def main(cache,out):
    assert not out.exists();raw=(cache/'source-geometry-plan.json').read_bytes();prior=json.loads((cache/'source-proof.json').read_bytes());assert H(raw)==prior['actual_local_source_geometry_sha256'];D=json.loads(raw);L=lookup(D);r=[]
    for age in (.82,.85,.87,1.05,1.4,2.42,2.8,4.66,4.7,4.74,6.0,6.1,6.2,6.3,6.4,7.85,7.95,8.,8.05,8.15,11.8,11.9,12.,12.1,12.2,17.,21.,27.5):
        z=visible(D,L,age);assert z['actual_closed_oriented'];V,_,_=pose(D,age);k=screen(V,z['source_faces'],z['source_face_owners']);k['age']=age;r.append(k);print(json.dumps({x:y for x,y in k.items()if x!='actual_axis_pairs'}),flush=True)
    out.mkdir(mode=0o700);proof=dict(scope='Actual strict nonshared source wood triangle collision over 28 original and additional near-failure actual source poses, includes same-axis candidate crossings. No native, art, tangent/coplanar or between-pose guarantee.',actual_source_geometry_sha256=H(raw),actual_pose_records=r,actual_strict_crossing_count=sum(x['actual_strict_nonshared_crossings']for x in r),actual_candidate_ready=all(x['actual_strict_nonshared_crossings']==0 for x in r));(out/('source-proof.json'if proof['actual_candidate_ready']else'held-proof.json')).write_bytes(js(proof))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('cache',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();main(a.cache,a.out)
