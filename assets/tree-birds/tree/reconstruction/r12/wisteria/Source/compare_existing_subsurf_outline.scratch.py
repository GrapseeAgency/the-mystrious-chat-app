from collections import Counter,defaultdict
import hashlib,json,sys,runpy
from pathlib import Path
import numpy as np
H=Path(__file__).parent
T=runpy.run_path(str(H/'check_compound_leaf_topology.scratch.py'))
def edges_boundary(faces,vs):
    ed=Counter(tuple(sorted((i,j)))for p in faces for i,j in zip(p,p[1:]+p[:1]) if i in vs and j in vs)
    adj=defaultdict(set)
    for (i,j),k in ed.items():
        if k==1:adj[i].add(j);adj[j].add(i)
    assert adj and all(len(x)==2 for x in adj.values())
    start=min(adj);loop=[start];next_one=min(adj[start])
    while next_one!=start:
        assert next_one not in loop
        prev=loop[-1];loop.append(next_one);nxt,=adj[next_one]-{prev};next_one=nxt
    assert len(loop)==len(adj)
    return loop
def planar_area(v):
    q=np.roll(v,-1,axis=0);return abs(float(np.sum(v[:,0]*q[:,1]-q[:,0]*v[:,1])))*.5
def main():
    p,dst=map(Path,sys.argv[1:]);z=json.loads(p.read_bytes());assert z['explicit_existing_stage_level_matched']>=0
    B=z['baseline']; S=z['native_existing_render_level_modifier_detached']
    tra=np.asarray(z['original_world_transform']);w=lambda v:np.asarray(v)@tra[:3,:3].T+tra[:3,3]
    V0=w(B['vertices']); V1=w(S['vertices']); F0=[f for k,f in B['faces']if k==0]; F1=[f for k,f in S['faces']if k==0]
    C0=T['components'](F0);C1=T['components'](F1);assert len(C0)==len(C1)==19
    xs=np.asarray([V0[v].mean(0)for v in C0]);ys=np.asarray([V1[v].mean(0)for v in C1])
    near=np.argmin(np.linalg.norm(xs[:,None,:]-ys[None,:,:],axis=2),axis=1)
    assert len(set(near))==len(near),'one-to-one leaflet spatial matching fails'
    base=C0[6];candidate=C1[near[6]]
    c0=xs[6]; _,_,axes=np.linalg.svd(V0[base]-c0,full_matrices=False)
    convert=lambda w:(w-c0)@axes[:2].T
    grid=convert(V0[base]).reshape((8,5,2)); Q=[convert(V0[edges_boundary(F0,set(base))]),convert(V1[edges_boundary(F1,set(candidate))])]
    a,b=grid[0,2],grid[7,2]; u=(b-a)/np.linalg.norm(b-a); normal=np.array([-u[1],u[0]])
    c=grid[3,4]; test_side=np.sign((c-a)@normal)
    station_min=float((grid[2,4]-a)@u)+.00001; station_max=float((grid[4,4]-a)@u)-.00001
    assert station_min<station_max
    stages=[]
    for q in Q:
        d=np.roll(q,-1,axis=0)-q;dr=d/np.linalg.norm(d,axis=1)[:,None]
        turns=np.degrees(np.arccos(np.clip(np.sum(np.roll(dr,1,axis=0)*dr,axis=1),-1,1)))
        long=(q-a)@u; side=(q-a)@normal
        cut=(station_min<long)&(long<station_max)&(side*test_side>0)
        assert cut.any()
        near=float(np.linalg.norm(q-c,axis=1).min())
        stages.append({'lamina_perimeter_segments':len(q),'local_corner_section_curve_vertices':int(np.sum(cut)),
          'largest_individual_outline_turn_degrees':float(turns[cut].max()),'nearest_point_to_raw_corner_mm':near*1e3,
          'measured_projected_lamina_area_mm2':planar_area(q)*1e6})
    assert stages[0]['largest_individual_outline_turn_degrees']>55
    result={'source_master_sha256':z['source_sha256'],'modifier_fixture_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
         'original_native_leaf':z['leaf'],'sampled_lamina_index_zero_based':6,
         'existing_native_render_level':z['explicit_existing_stage_level_matched'],'baseline_raw':stages[0],
         'same_native_existing_subsurf_detached_geometry':stages[1],
         'note':'Same baseline SVD plane and same longitudinal side window for both boundaries. Geometry evidence only; never rendered, no source modifier changes.'}
    with dst.open('x') as f:json.dump(result,f,indent=2)
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
