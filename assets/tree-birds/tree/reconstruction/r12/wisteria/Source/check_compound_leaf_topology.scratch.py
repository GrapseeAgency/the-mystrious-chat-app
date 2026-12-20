"""Offline tests on exact native evaluated leaf meshes; no Blender dependency."""
from collections import Counter,defaultdict
from hashlib import sha256
import json,sys,numpy as np
from pathlib import Path
PIN='5d6a9180b4b138d39ed05c45a6d2dd1711c43f7709436b1d57af33c7f6bbf955'
def h(p):return sha256(p.read_bytes()).hexdigest()
def area(v):
    return sum(float(np.linalg.norm(np.cross(v[i]-v[0],v[i+1]-v[0])))/2 for i in range(1,len(v)-1))
def components(fs):
    adj=defaultdict(set)
    for p in fs:
        for x,y in zip(p,p[1:]+p[:1]):adj[x].add(y);adj[y].add(x)
    c=[];unseen=set(adj)
    while unseen:
        current=min(unseen);q=[current];seen={current};unseen.remove(current)
        while q:
            for j in adj[q.pop()]&unseen:q.append(j);seen.add(j);unseen.remove(j)
        c.append(sorted(seen))
    return sorted(c)
def fs_key(p):return tuple(sorted(p))
def open_grid(indices,rings,k):
    x=np.asarray(indices).reshape((rings,k))
    return {fs_key((x[i,j],x[i,j+1],x[i+1,j+1],x[i+1,j])) for i in range(rings-1) for j in range(k-1)}
def capped_tube(indices,rings,k):
    x=np.asarray(indices).reshape((rings,k))
    return {fs_key((x[i,j],x[i,(j+1)%k],x[i+1,(j+1)%k],x[i+1,j])) for i in range(rings-1) for j in range(k)}|{fs_key(tuple(x[0])),fs_key(tuple(x[-1]))}
def analyze(record):
    native=np.asarray(record['vertices']); transform=np.asarray(record['object_transform'])
    w=native@transform[:3,:3].T+transform[:3,3]
    lam,veins=([list(face) for material,face in record['faces'] if material==k] for k in (0,1))
    mats=record['mesh_material_slots']; assert 'Chlorophyll' in mats[0] and 'Leaf midrib' in mats[1]
    blades=components(lam); stems=components(veins)
    stalk,=[s for s in stems if len(s)>21]
    ribs=[s for s in stems if len(s)==21]
    assert len(blades)==len(ribs) and all(len(b)==40 for b in blades)
    assert len(stalk)%5==0 and len(stalk)//5 in (12,13,14)
    assert set().union(capped_tube(stalk,len(stalk)//5,5),*(capped_tube(r,7,3) for r in ribs))=={fs_key(f) for f in veins}
    assert set().union(*(open_grid(b,8,5) for b in blades))=={fs_key(f) for f in lam}
    R=w[stalk].reshape((-1,5,3)).mean(1)
    Rloc=native[stalk].reshape((-1,5,3)).mean(1)
    raxis=Rloc[-1]-Rloc[0]
    rdist=float(np.linalg.norm(np.diff(R,axis=0),axis=1).sum())
    sections=defaultdict(list); out=[]
    for b,r in zip(blades,ribs):
        # Verify spatial agreement between the actual midrib and lamina. They are
        # separate mesh components rather than welded leaflets; indexing alone
        # does not establish their attachment.
        vv=w[b].reshape((8,5,3)); muc=w[r].reshape((7,3,3)).mean(1)
        lctx=native[r].reshape((7,3,3)).mean(1)
        link=np.linalg.norm(R-muc[0],axis=1); k=int(link.argmin())
        side=float(np.cross(raxis,lctx[-1]-lctx[0])[2])
        near=[float(np.linalg.norm(vv.reshape((-1,3))-p,axis=1).min()) for p in muc]
        lmid=vv[:,2,:]; pts=vv.reshape((-1,3))
        l=float(np.linalg.norm(np.diff(lmid,axis=0),axis=1).sum())
        widths=np.linalg.norm(vv[:,4,:]-vv[:,0,:],axis=1)
        maxw=float(widths.max()); peak=int(widths.argmax()); norm=widths/maxw
        full_area=sum(area(w[np.asarray(f)]) for f in lam if f[0] in set(b))
        # Lower test is shape-only: coarse native perimeter has seven segments
        # down each margin and one continuous widening then narrowing front.
        # Does not claim sap or material alpha was rendered into pixels.
        turns=[int(np.count_nonzero(np.diff(norm[:peak+1])<-.05)),int(np.count_nonzero(np.diff(norm[peak:])>.05))]
        margin_sides=[]
        for sideid in (0,4):
            outline=vv[:,sideid,:]
            d=np.diff(outline,axis=0); u=d/np.linalg.norm(d,axis=1)[:,None]
            turns_rad=np.arccos(np.clip(np.sum(u[1:]*u[:-1],axis=1),-1,1))
            margin_sides.append({'segments':len(d),'interior_max_direction_turn_deg':float(np.degrees(turns_rad).max()),
                'turns_over_50_deg':int((np.degrees(turns_rad)>50).sum())})
        lrow={'station':k,'signed_lateral_side':side,'root_to_rachis_mm':float(link[k])*1000,
              'mean_midrib_center_to_nearest_lamina_vertex_mm':float(np.mean(near))*1000,
              'native_lamina_vertices':len(b),'native_midrib_vertices':len(r),
              'tip_base_centerline_length_mm':1000*l,'full_edge_max_width_mm':1000*maxw,
              'length_width_ratio':l/maxw,'native_surface_area_mm2':full_area*1e6,
              'normalized_width_at_eight_rings':norm.tolist(),
              'one_widen_then_narrow_width_reverse_counts_over_5pct':turns,'margin_native_grid':margin_sides}
        sections[k].append(lrow);out.append(lrow)
    terminal=max(sections)
    paired=sorted(k for k in sections if k!=terminal)
    assert terminal==len(R)-2 and len(sections[terminal])==1 and len(paired)==(len(blades)-1)//2,(record['leaf'],terminal,len(R),[(k,len(z))for k,z in sections.items()])
    assert all(len(sections[k])==2 and sections[k][0]['signed_lateral_side']*sections[k][1]['signed_lateral_side']<0 for k in paired),record['leaf']
    # The terminal vein starts on the penultimate rachis ring and overlaps its
    # final short tapered sleeve. Its first segment is co-axial, not an extra side.
    assert out[-1] is sections[terminal][0]
    terminal_rib=native[ribs[-1]].reshape((7,3,3)).mean(1)
    dv=terminal_rib[1]-terminal_rib[0]
    tr=Rloc[-1]-Rloc[-2]
    angle=float(np.degrees(np.arccos(np.clip(dv@tr/(np.linalg.norm(dv)*np.linalg.norm(tr)),-1,1))))
    assert angle<.15 and dv@tr>0
    for g in out:assert g['root_to_rachis_mm']<.02
    axis_route=np.vstack((R, w[blades[-1]].reshape((8,5,3))[-1,2,:]))
    route_len=1000*float(np.linalg.norm(np.diff(axis_route,axis=0),axis=1).sum())
    return {'leaf':record['leaf'],'wood':record['locally_indexed_owning_wood'],'whole_leaf_route_length_mm':route_len,
        'petiole_and_rachis_length_mm':1000*rdist,'leaflet_count':len(blades),'opposite_pairs':len(paired),'single_terminal_lamina':True,
        'rachis_capped_five_vertex_rings':len(R),'leaflet_pair_station_indices':paired,'terminal_station':terminal,'terminal_vein_axial_alignment_degrees':angle,
        'minimum_surface_to_same_wood_mm':record['mesh_vertex_minimum_fifth_and_median_distance_to_same_wood_mm'][0],
        'kinematic_attachment_scope':'same named original shoot and visible original plant; distance is nearest actual mesh, not signed tissue/force',
        'lamina_material':mats[0],'midrib_material':mats[1],'evaluated_leaf_object_rgba':record['leaf_object_rgba'],
        'native_local_geometry_sha256':record['local_geometry_sha256'],'native_owning_wood_evaluated_sha256':record['same_wood_evaluated_world_geometry_sha256'],
        'native_leaflet_details':out}
def main():
    inp,dst=map(Path,sys.argv[1:]); assert h(inp)==PIN and not dst.exists()
    d=json.loads(inp.read_bytes()); results=[]
    for r in d['samples']:
        z=analyze(r);results.append(z)
        print(z['leaf'],z['leaflet_count'],z['opposite_pairs'],z['whole_leaf_route_length_mm'],max(a['root_to_rachis_mm'] for a in z['native_leaflet_details']),flush=True)
    with dst.open('x') as f:json.dump({'input_extraction_sha256':PIN,'master_sha256':d['source_master_sha256'],'frame':d['mature_green_native_frame'],
      'native_canopy_leaf_identifiers':d['authored_canopy_leaf_candidates'],'native_evaluated_leaf_and_wood_counts':d['evaluated_both_leaf_and_owning_wood_counts'],
      'no_render_save_or_edit':True,'records':results},f,indent=2,ensure_ascii=False,allow_nan=False)
if __name__=='__main__':main()
