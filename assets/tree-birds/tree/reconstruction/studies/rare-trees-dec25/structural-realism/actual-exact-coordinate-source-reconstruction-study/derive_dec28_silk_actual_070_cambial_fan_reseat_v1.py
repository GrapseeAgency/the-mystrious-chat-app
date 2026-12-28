"""Actual historical .070 station geometry repair, source-only candidate.

Subdivide only original upper welded fan, re-seat its new material ring
from exact old trunk angular rows at the historical .070 station. Original
vertices, root toes and old nonfan faces stay exact. New points collapse
back onto old fan edges by the original young growth scale reaching 1,
retaining the old mature surface as a planar subdivision. No organ clock
or biological cotyledon node assigned. Selected-date source gate only.
"""
from pathlib import Path
import hashlib,json,sys
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,hd,sha,sample,unit,hits
K=D.parent/'native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py'
need(K,'17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8')
from types import SimpleNamespace
def smooth(x):x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def faces2tris(faces,rot):
    t=[]
    for a in faces:
        q=a if rot==0 else a[1:]+a[:1]
        t.extend([q[0],q[j],q[j+1]]for j in range(1,len(q)-1))
    return np.asarray(t,dtype='i4')
def split(faces,n):
    # Existing actual source topology: 121 upper quads + one distal cap,
    # 143 original fan triangles, then all welded roof and root underside.
    assert len(faces[122:265])==143
    edges={};newfaces=[];fan_ids=[]
    for i,f in enumerate(faces):
        if not 122<=i<265:
            newfaces.append(f);continue
        assert len(f)==3 and all(x<11 or 132<=x<264 for x in f)
        assert any(x<11 for x in f) and any(x>=132 for x in f)
        for top in (True,False):
            poly=[]
            for a,b in zip(f,f[1:]+f[:1]):
                ina=(a<11)==top;inb=(b<11)==top
                if ina:poly.append(a)
                if ina!=inb:
                    e=tuple(sorted((a,b)))
                    if e not in edges:edges[e]=n+len(edges)
                    poly.append(edges[e])
            assert len(poly)in (3,4)
            fan_ids.append(len(newfaces));newfaces.append(poly)
    assert len(edges)==143
    return newfaces,edges,fan_ids
def load_inputs():
    p=need(D/'actual-silk-early-apical-bud-seat-safe-source-v2/actual-silk-early-apical-bud-seat-safe-arrays-v2.npz','c09686963d964dc45d2adfc61a5eb43cfa4724cf3089db1b60cdde769facce01')
    oldp=need(R/'structural-realism/persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz','2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a')
    footp=need(D.parent/'native-root-safe-trunk-cap-study/persian-v42-root-safe-trunk-cap-readable-patch.json','36c5e079065a2695d994eead7e4304e27678f7a8324716fe535c548a91bfb666')
    ap=need(R/'persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json','0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe')
    gp=need(D/'actual-silk-young-vertical-growth-field-v1.json','0292e27ec3a0583055c4a11907e1b8beba7ede6e9cbbfaa7342840f8c05588a2')
    F=json.loads(footp.read_bytes());A=json.loads(ap.read_bytes());G=json.loads(gp.read_bytes())
    a=A['leaf_anchor_witnesses'][0];assert a=={'axis':0,'station':.07,'first':1,'name':'Leaf 0000 • 000 axis actual station'}
    with np.load(oldp,allow_pickle=False)as z:dr=z['axis_0000_dates'];raw=z['axis_0000_rings'][:,0].copy()
    assert hd(raw)==F['actual_original_native_first_ring_payload_sha256']
    for r in F['actual_source_patch_rows']:
        j=r['source_stored_native_key_index'];assert int(dr[j])==r['source_stored_frame']and hd(raw[j])==r['exact_original_native_first_ring_float32_sha256'];raw[j,:,2]=np.asarray(r['actual_target_new_Z_m'],dtype='f4');assert hd(raw[j])==r['exact_target_native_first_ring_float32_sha256']
    assert hd(raw)==F['actual_target_native_first_ring_payload_sha256']
    with np.load(p,allow_pickle=False)as z:d=z['dates'];V=z['vertices'];flat=z['faces_flat'];off=z['face_offsets']
    F=[flat[x:y].tolist()for x,y in zip(off[:-1],off[1:])]
    return SimpleNamespace(d=d,V=V,F=F,dr=dr,raw=raw,field=G,actor=a,inputs={str(x.relative_to(R)):sha(x)for x in(p,oldp,footp,ap,gp)})
def candidate(E,f,edges):
    v=sample(E.d,E.V,f).astype('f4').astype('f8');n=len(v)
    raw=sample(E.dr,E.raw,f);top=v[:11];roof=v[132:264];q=.07*12
    target=(1-q)*raw+q*top;c=target.mean(0);axis=unit(top.mean(0)-raw.mean(0))
    # Material station fixes the new plane; old edge clipping is a
    # normalized axial cut of the actual existing upper-fan trajectory.
    alpha=(top.mean(0)[2]-c[2])/(top.mean(0)[2]-roof.mean(0)[2]);assert 0<alpha<1
    growth=next(r for r in E.field['rows']if r['frame']==f)['actual_aboveground_vertical_growth_scale'];fade=1-float(smooth((growth-.74)/.26))
    old=np.empty((n+len(edges),3));old[:n]=v;new=old.copy()
    for (a,b),i in edges.items():
        old[i]=(1-alpha)*v[a]+alpha*v[b]
        # Both original endpoints carry known circumferential material
        # position, so split-angle order remains continuous through zero.
        beta=(b-132)/12.;diff=(beta-a+5.5)%11.-5.5;ang=(a+alpha*diff)%11
        j=int(ang);u=ang-j;physical=(1-u)*target[j]+u*target[(j+1)%11]
        new[i]=(1-fade)*old[i]+fade*physical
    new[:n]=old[:n]
    plane=E.field['actual_fixed_initial_original_ground_plane_m']
    def affine(a):
        a=a.copy();a[...,2]=np.where(a[...,2]>plane,plane+(a[...,2]-plane)*growth,a[...,2]);return a
    o=affine(old);x=affine(new);center=affine(c);ax=unit(affine(top.mean(0))-affine(raw.mean(0)))
    return o,x,center,ax,growth,fade,alpha
def screen(old,new,t,changed,E):
    a=new[t];o=old[t];m=np.any(changed[t],axis=1)
    aa=np.flatnonzero(m);A=a[aa];lo=a.min(1);hi=a.max(1)
    if not len(A):return dict(narrow_pairs=0,new_pairs=0,examples=[])
    # Actual changed local AABB; untouched distal root mesh outside this
    # small region never enters narrow phase.
    jj=np.flatnonzero(np.all((hi>=A.min((0,1))-E['TOL'])&(lo<=A.max((0,1))+E['TOL']),axis=1))
    i,j=np.nonzero(np.all((A.min(1)[:,None]<=hi[jj][None]+E['TOL'])&(A.max(1)[:,None]>=lo[jj][None]-E['TOL']),axis=2))
    i=aa[i];j=jj[j];mask=(i!=j)&(~m[j]|(i<j))&~np.any(t[i,:,None]==t[j,None,:],axis=(1,2));i=i[mask];j=j[mask]
    hit=E['sat'](a[i],a[j]);i0=i[hit];j0=j[hit];was=E['sat'](o[i0],o[j0]);i1=i0[~was];j1=j0[~was]
    return dict(narrow_pairs=len(i),candidate_contacts=len(i0),new_pairs=len(i1),examples=[[int(x),int(y)]for x,y in zip(i1[:8],j1[:8])])
def main(out):
    assert not out.exists();E=load_inputs();F,edges,fan=split(E.F,len(E.V[0]));tf=[faces2tris(F,k)for k in (0,1)]
    k={};exec(compile(K.read_bytes(),K.name,'exec'),k)
    rows=[]
    for f in(1.,2.,15.,22.,43.5,70.,90.,115.,170.,221.):
        o,v,c,ax,g,fade,alpha=candidate(E,f,edges);changed=np.any(o!=v,axis=1)
        assert np.array_equal(o[:len(E.V[0])],v[:len(E.V[0])])
        x=unit(np.array([1.,0.,0.])-ax*ax[0]);y=unit(np.cross(ax,x));rayrows=[];screens=[];mins=[]
        for fan,t in enumerate(tf):
            tri=v[t];trio=o[t];cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);area=np.linalg.norm(cross,axis=1)*.5
            mask=np.any(changed[t],axis=1);mins.append(float(area[mask].min())if mask.any()else None)
            dd=(tri-c)@ax;tri=tri[(dd.min(1)<=1e-10)&(dd.max(1)>=-1e-10)]
            for angle in np.arange(16)*2*np.pi/16:
                rr=hits(tri,c,np.cos(angle)*x+np.sin(angle)*y);rayrows.append(dict(fan=fan,azimuth_deg=float(angle*180/np.pi),crossings=len(rr),exit_m=float(rr[0])if len(rr)else None))
            screens.append(screen(o,v,t,changed,k))
        inside=all(r['crossings']%2==1 for r in rayrows);lo=min(r['exit_m']for r in rayrows)if inside else None
        rows.append(dict(frame=f,old_vertex_rows_unchanged=len(E.V[0]),actual_inserted_material_vertices=len(edges),actual_changed_new_vertices=int(changed.sum()),correction_fade=fade,source_growth_scale=g,actual_old_fan_cut_fraction=alpha,actual_max_new_vertex_move_m=float(np.linalg.norm(v-o,axis=1).max()),actual_sampled_all_rays_inside=inside,actual_min_radial_exit_m=lo,maximum_open_first_pinnate_donor_scale_from_sampled_host_if_site_and_clock_valid=lo/(1.8*.00072)if inside else None,actual_min_changed_triangle_areas_m2=mins,local_source_contact_screen=screens,actual_mature_original_edge_interpolation_exact=bool(fade==0 and np.array_equal(o,v)),rays=rayrows))
        print(f,inside,lo,[x['new_pairs']for x in screens],flush=True)
    out.write_text(json.dumps(dict(scope='Actual .070 original leaf centerline seat defect, distinct early upper fan subdivision using exact original cambial station. All original vertices unchanged. Actual sampled source parity and local triangle SAT; full continuous motion, ground/old organ contacts, clock/material seat binding and native/art held.',inputs=E.inputs,source_actor=E.actor,original_fan_faces=143,new_fan_polygons=286,actual_new_vertices=len(edges),original_nonfan_faces_preserved=len(E.F)-143,rows=rows),indent=2)+'\n')
    print(sha(out),len(rows))
if __name__=='__main__':main(Path(sys.argv[1]))
