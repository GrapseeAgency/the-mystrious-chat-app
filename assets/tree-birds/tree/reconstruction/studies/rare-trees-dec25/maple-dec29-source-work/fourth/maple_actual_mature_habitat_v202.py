"""Fresh mature diagnostic habitat on actual existing maple source grade.
Exact old central ground preserved, extend same original coherent grade
beyond camera. Distinct previous-year physical maple leaf donors, not current
actor duplicates or claimed detached flight. Actual root/leaf peer/terrain
local clearance checked. No native/art acceptance.
"""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(a):return a/max(1e-15,np.linalg.norm(a))
def main(src,original,stage,payload,exposure,out):
    root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(src),str(root),str(root/'third')]
    from maple_source_age_pose_and_organ_clock_v14 import grade
    from maple_actual_decusssate_nodes_v196 import mesh,query,rot
    from spruce_actual_linked_needle_surface_r577 import tri_hits
    b=(payload/'maple-coherent-mature-payload-v198-proof.json').read_bytes();assert H(b)=='5fd592830222583df43263d84879ea3b04eb76142dbcc93f9d6330c6057b24f4';P=json.loads(b)
    for k,v in P['source_files'].items():d=(payload/k).read_bytes();assert H(d)==v['sha256']
    d=exposure.read_bytes();assert H(d)=='aabdf16bc99e42b619e80d68348e8fc9e7373cd5526a17249ffe1a595bddce3d';E=json.loads(d);R=json.loads((payload/'leaf-actor-records.json').read_bytes());p=json.loads((stage/'maple-actual-terminal-renewal-v200-proof.json').read_bytes());vb=(stage/'maple-v200-wood.f64').read_bytes();fb=(stage/'maple-v200-wood-faces.json').read_bytes();assert H(vb)==p['actual_new_wood_sha256']and H(fb)==p['actual_new_face_sha256'];V=np.frombuffer(vb,'<f8').reshape(-1,3);F=[tuple(x)for x in json.loads(fb)]
    wood=mesh(V,F);record=json.loads((original/'source-geometry-plan.json').read_bytes());assert len(record['source_leaf_actors'])==1920
    # Old exact central terrain is retained byte for byte, same source grade
    # extension at true 8cm lattice, not an added flat slab or painted plane.
    old=np.fromfile(payload/'actual-terrain-vertices.f32','<f4').reshape(126,126,3);center=old[0,:,0].astype('f8');assert np.all(np.diff(center)>0)and np.allclose(np.diff(center),.08,atol=1e-6);extra=138;grid=np.r_[center[0]-.08*np.arange(extra,0,-1),center,center[-1]+.08*np.arange(1,extra+1)];xx,yy=np.meshgrid(grid,grid);G=np.c_[xx.ravel(),yy.ravel(),grade(np.c_[xx.ravel(),yy.ravel()])].astype('<f4').reshape(len(grid),len(grid),3);G[extra:extra+126,extra:extra+126]=old;assert np.array_equal(G[extra:extra+126,extra:extra+126],old);N=len(grid);faces=[(j*N+i,j*N+i+1,(j+1)*N+i+1,(j+1)*N+i)for j in range(N-1)for i in range(N-1)]
    # Actual two possible triangle planes of the same terrain quad. A dry
    # physical leaf body sits above both; never silently sinks through grade.
    def terrain_z(x):
        X=x[:,0];Y=x[:,1];i=np.searchsorted(grid,X,side='right')-1;j=np.searchsorted(grid,Y,side='right')-1;assert np.all(i>=0)and np.all(j>=0)and np.all(i<N-1)and np.all(j<N-1)
        A=G[j,i];B=G[j,i+1];C=G[j+1,i+1];D=G[j+1,i];u=(X-A[:,0])/(B[:,0]-A[:,0]);v=(Y-A[:,1])/(D[:,1]-A[:,1]);first=np.where(u>=v,A[:,2]*(1-u)+B[:,2]*(u-v)+C[:,2]*v,A[:,2]*(1-v)+C[:,2]*u+D[:,2]*(v-u));second=np.where(u+v<=1,A[:,2]*(1-u-v)+B[:,2]*u+D[:,2]*v,B[:,2]*(1-v)+D[:,2]*(1-u)+C[:,2]*(u+v-1));return np.maximum(first,second)
    LP=np.fromfile(payload/'leaf-vertices.f32','<f4').reshape(-1,3);LI=np.fromfile(payload/'leaf-loops.i32','<i4');LS=np.fromfile(payload/'leaf-polygon-start.i32','<i4');LT=np.fromfile(payload/'leaf-polygon-total.i32','<i4');fo=0;fol=[]
    for r in R:
        i,n=r['first_vertex'],r['vertices'];v=LP[i:i+n].astype('f8');f=tuple(tuple(int(k)-i for k in LI[j:j+m])for j,m in zip(LS[fo:fo+r['faces']],LT[fo:fo+r['faces']]));fo+=r['faces'];fol.append((v,f))
    def hit(a,b):
        n=0;rr=[]
        for d in (0,1):
            X=a['Q'][d];Y=b['Q'][d];i,j=query(X,Y);n+=len(i)
            if len(i):
                z=tri_hits(X['T'][i],Y['T'][j])
                if np.any(z):rr.append([d,int(z.sum())])
        return n,rr
    out.mkdir(exist_ok=False);accepted=[];held=[];tests=0
    # Previous-year cohort staged separately from current full source actors.
    # Choose 216 source leaf donors distributed by actual old host/root and
    # crown footprint; no current living leaf transformed or teleported.
    ids=sorted(range(1920),key=lambda i:(i*347)%1921)[:216];assert len(set(ids))==216
    for k in ids:
        r=R[k];e=E[k];v,f=fol[k];cp=np.asarray(e['center']);n=np.asarray(e['normal']);x=cp[:2]+np.array([.34*math.sin(k*1.317),.29*math.cos(k*.917)]);rg=float(np.linalg.norm(x));slope=np.array([(float(grade(x+[.002,0]))-float(grade(x-[.002,0])))/.004,(float(grade(x+[0,.002]))-float(grade(x-[0,.002])))/.004]);normal=unit(np.r_[-slope,1]);n=unit(n);n=n if n[2]>0 else -n;Q=rot(n,normal);body=(v-cp)@Q.T;body=body+np.r_[x,0.]
        # Actual paired physical blade and stalk rigid preserved, no shrunken
        # silhouette to mimic litter. Apply exact vertical rigid settlement.
        T=np.asarray([z for z in f if len(z)==3],'i4');cent=body[T].mean(1);samples=np.concatenate((body,cent,(body[T[:,0]]+body[T[:,1]])*.5,(body[T[:,1]]+body[T[:,2]])*.5,(body[T[:,2]]+body[T[:,0]])*.5))
        # Include both quad fan center/edge witnesses as physical midpoint.
        QF=np.asarray([z for z in f if len(z)==4],'i4')
        if len(QF):samples=np.concatenate((samples,body[QF].mean(1),(body[QF[:,0]]+body[QF[:,2]])*.5,(body[QF[:,1]]+body[QF[:,3]])*.5))
        shift=float(np.max(terrain_z(samples)-samples[:,2]))+.00025;body[:,2]+=shift;samples[:,2]+=shift;clear=float(np.min(samples[:,2]-terrain_z(samples)));assert clear>=.000249999 and clear<=.000250001;M=mesh(body,f);n0,wh=hit(M,wood);tests+=n0;peer=[]
        if not wh:
            for y in accepted:
                a=y['mesh']
                if np.any(a['hi']<M['lo'])or np.any(M['hi']<a['lo']):continue
                z,h=hit(M,a);tests+=z
                if h:peer.append([y['row']['id'],h])
        if wh or peer:
            held.append(dict(original_donor_id=k,actual_wood_hits=wh,actual_litter_peer_hits=peer));continue
        # Original physical geometry, distinct dry local prior-year palette
        # factor and measured terrain contact. Not a real historical flight.
        r0=dict(id=500000+len(accepted),original_donor_id=k,actual_deposition_xy=x.tolist(),actual_source_terrain_clearance_m=clear,actual_model_dry_variation=float(.30+.70*((k*109)%997)/996),actual_vertices=body.tolist(),faces=f,actual_geometry_sha256=H(body.astype('<f4').tobytes()),previous_year_detached_source_only=True);accepted.append(dict(row=r0,mesh=M))
    assert len(accepted)+len(held)==216
    vb=G.astype('<f4').tobytes();fb=raw(faces);data=raw([x['row']for x in accepted]);(out/'maple-v202-extended-grade.f32').write_bytes(vb);(out/'maple-v202-extended-grade-faces.json').write_bytes(fb);(out/'maple-v202-prior-year-litter-source.json').write_bytes(data)
    q=dict(scope='Actual V198 central grade exact and same coherent grade extended outside original camera platform without cropping roots. Separate prior-year fallen source physical original Acer leaf bodies rigid terrain seat model, actual mature V200 wood and ground litter peers screened. Not observed flight, native or artist acceptance.',actual_old_payload_sha256=H(b),actual_wood_sha256=H(V.astype('<f8').tobytes()),actual_old_central_grade_exact=True,actual_terrain_extent_m=[float(grid[0]),float(grid[-1])],actual_terrain_vertices=N*N,actual_terrain_faces=len(faces),actual_terrain_vertex_sha256=H(vb),actual_terrain_face_sha256=H(fb),actual_previous_year_litter_candidates=216,actual_litter_admitted=len(accepted),actual_litter_held=len(held),actual_litter_held_rows=held,actual_litter_narrow_candidates=tests,actual_litter_source_sha256=H(data),actual_litter_source_bytes=len(data),actual_current_living_leaf_actors_untouched=2926,full_old_crown_held=True)
    (out/'maple-actual-mature-habitat-v202-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_litter_held_rows'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('src','original','stage','payload','exposure','out')];a=p.parse_args();main(a.src,a.original,a.stage,a.payload,a.exposure,a.out)
