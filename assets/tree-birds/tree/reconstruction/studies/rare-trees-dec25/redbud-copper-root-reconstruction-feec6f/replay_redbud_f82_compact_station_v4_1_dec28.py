#!/usr/bin/env python3
"""Pinned cold C3.9 f82 original-index local replay of fixed-shaft saddle V4.1.
No Blender or native files. Preserves original topology/index enumeration, full
root age state and original wood arithmetic. Compares exact previously held
pair IDs plus all active finite local pairs touching the two saddle rings;
uncomputed aerial rows are NaN and excluded explicitly, never called clear.
Requires a root-coordinated source lane before execution; no execution here.
"""
from pathlib import Path
import argparse, ast, hashlib, inspect, json, sys
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
B=ROOT/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'
M=B.parent/'actual-f282-native-primary-junction-audit-v1'
PINS={
 B/'cambial_wood.py':'78ee28a7f3f4419933693d9e919f396cf5277a9d5473ec297ee340f162684b38',
 B/'plant_model.py':'a946771981e1dab924cdad04fc0969a81bce80a3234692e66e3047a4bb2056e3',
 B/'apical_growth.py':'acef106c6b35e322754a8da2d14c2747bb9ef17792c1db36548dbb841bbeb08c',
 B/'season_handoff.py':'98ef93a1fba0f090b97e29ef96bf9dd7913213443679a641af859204b0d900f5',
 B/'juvenile_node_coverage.py':'484ddf3450f9f168099e371d2418e3fa247c5704df6b0c6dc15ab63e1b74c54f',
 B/'fruit_node_continuity.py':'9a7527136735c84751e52e8446cdff1c58e4d990760b7ddf89e06653ab522c5c',
 B/'root_collar_fairing.py':'5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4',
 M/'primary_attachment_material.py':'76c5756a0b4044f911028dcd75f93301277064398dc94f9f4960c78e400d28e6',
 HERE/'redbud_cold_juvenile_cogrowth_aperture_preserving_v2_dec28.py':'ca34fc000a2d15690f61a4890577b97da05e455a1be49b184d55d23de80ca173',
 HERE/'redbud_juvenile_distal_primary_measured_growth_remap_v1_1_chord.py':'74f4eda89f9d1363407345dc54de62ed1ea73acf5b78d1ed9a24098fde939be0',
 HERE/'redbud_juvenile_cogrowth_monotone_age_envelope_v1_2.py':'8277ec277e048f41c373906646396c0db113bdfb7bb8748099a0f914cc2af790',
 HERE/'redbud_cold_f82_fixed_shaft_cambial_saddle_dec28_v4_1.py':'a73d940abc052d43fd315927400be23cbaf063edba242d9067ae54f9af245727',
 HERE/'REDBUD-COLD-COGROWTH-SELECTED-ARM00-00-CONTACT-DEC28-V2.json':'59448b94741338a6d31fcf10e44670342afc006cb9fca533ce2bc733afd19a46',
 HERE/'REDBUD-COLD-COGROWTH-APERTURE-PRESERVING-DEC28-V2.json':'b90c5a499d25004bd2cf28798b11b73008da24e644c2153cadf3b7f03f633bcd',
 HERE/'screen_redbud_cogrowth_selected_active_wood_contacts_v1_2_1_serialization.py':'450f8966bba935ce1b0ec28bb54d4e8fdbeb5b6079e963bcf141fc50aa67afe0'}
F=82;K='arm/00/00';PRIM=('arm/00','arm/01','arm/02','arm/03')
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(a,dtype):return hashlib.sha256(np.asarray(a,dtype=dtype).tobytes()).hexdigest()
def need(c,msg):
    if not c:raise RuntimeError(msg)

class CompactLayout(dict):pass

def subset_original_wood(cw,tree,L,selected,ids):
    # Modify only enumeration skip, retaining original enumerate indices and
    # all full original state, birth, references and bark phase. Not a new
    # geometric primitive. The full original pin gates this exact AST edit.
    fn=ast.parse(inspect.getsource(cw.wood_at));body=fn.body[0].body
    loop=[n for n in body if isinstance(n,ast.For) and isinstance(n.iter,ast.Call) and isinstance(n.iter.func,ast.Name) and n.iter.func.id=='enumerate']
    need(len(loop)==1,'exact factory axis enumeration changed')
    loop[0].body.insert(0,ast.parse('if k not in _SELECTED_ORIGINAL_AXES: continue').body[0])
    # Original allocation is on same Line as roots_at; insert after the
    # precise out assignment, retaining every original source expression.
    alloc=[i for i,n in enumerate(body) if isinstance(n,ast.Assign) and any(isinstance(v,ast.Name) and v.id=='out' for v in n.targets)]
    need(len(alloc)==1,'exact original factory allocation changed')
    body.insert(alloc[0]+1,ast.parse('out.fill(float("nan"))').body[0])
    ast.fix_missing_locations(fn);ns=dict(vars(cw));ns['_SELECTED_ORIGINAL_AXES']=set(selected)
    exec(compile(fn,cw.__file__,'exec'),ns)
    raw=ns['wood_at'](tree,L,F)
    outside=np.ones(L.vertex_count,bool);outside[ids]=False
    need(np.isfinite(raw[ids]).all() and np.isnan(raw[outside]).all(),'local source closure incomplete or outside computed')
    return raw[ids].copy()

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--permit',required=True);a=p.parse_args()
    need(a.permit=='ROOT_COORDINATED_REDBUD_F82_COMPACT_SOURCE_ONLY','root source lane coordination required')
    need(a.out.is_absolute() and not a.out.exists() and not a.out.with_suffix('.npz').exists(),'new absolute output required')
    for q,h in PINS.items():need(H(q)==h,f'exact pin missing/changed: {q}')
    sys.path.insert(0,str(B));sys.path.insert(0,str(M));sys.path.insert(0,str(HERE))
    import cambial_wood as cw
    from primary_attachment_material import ring,material_seat
    from root_collar_fairing import RootCollarGeometry,exact_sat
    from redbud_cold_juvenile_cogrowth_aperture_preserving_v2_dec28 import apply_wood
    from redbud_cold_f82_fixed_shaft_cambial_saddle_dec28_v4_1 import fixed_shaft_saddle
    witness=json.loads((HERE/'REDBUD-COLD-COGROWTH-SELECTED-ARM00-00-CONTACT-DEC28-V2.json').read_text())
    arith=json.loads((HERE/'REDBUD-COLD-COGROWTH-APERTURE-PRESERVING-DEC28-V2.json').read_text())['rows'][0]
    need(witness['frame']==F and witness['owner']==K and witness['candidateIntroducedPairs']==66 and arith['frame']==F,'exact held source witness')
    _,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree)
    need(L.vertex_count==99506 and len(faces)==93591,'exact published original topology counts')
    tf=[];T=[]
    for i,c in enumerate(faces):
        v=c[:-1]
        for j in range(1,len(v)-1):T.append((v[0],v[j],v[j+1]));tf.append(i)
    T=np.asarray(T,int);tf=np.asarray(tf,int);active=(np.asarray(L.face_start)[tf]<=F)&(F<np.asarray(L.face_end)[tf])
    pairs=np.unique(np.asarray(witness['candidateIntroducedPairIDs']+witness['priorIntroducedPairIDs'],int),axis=0)
    need(active[pairs].all(),'published original pair indices active')
    s=L.sockets[K];b,n,t=L[K];bd=np.asarray(s['boundary'],int);rr=np.asarray(s['transitionRings'],int)
    need(len(bd)==16 and rr.shape==(2,16),'exact published station row counts')
    station=np.r_[bd,rr.ravel(),np.arange(b,b+2*n)]
    # Include the true original local adjacency and all previous held pair
    # vertices. Also include the exact co-growth dependencies: full root/stem
    # source, all four primary shafts, and every direct primary child
    # (including dormant/future sockets for aperture_mask and material seats).
    station_faces=[i for i,v in enumerate(faces) if L.face_start[i]<=F<L.face_end[i] and np.isin(v[:-1],station).any()]
    must=np.unique(np.r_[station,T[pairs].ravel(),*[np.asarray(faces[i][:-1],int) for i in station_faces]])
    selected={str(meta[i][0]) for i in must}|{k0 for k0,v in tree.items() if v['root'] or k0=='stem' or k0 in PRIM or v['host'] in PRIM}
    for k0 in tuple(selected):
        v=tree[k0]['host']
        while v is not None:selected.add(v);v=tree[v]['host']
    ids=[]
    for k0 in tree:
        if k0 not in selected:continue
        q,m,u=L[k0];ids.extend(range(q,q+m*len(u)))
        if k0 in L.sockets:
            for tr in L.sockets[k0]['transitionRings']:ids.extend(tr)
    ids=np.asarray(sorted(set(ids)),int);ix=np.full(L.vertex_count,-1,int);ix[ids]=np.arange(len(ids))
    need((ix[must]>=0).all(),'missing exact required station rows')
    C=CompactLayout();C.sockets={};C.vertex_count=len(ids)
    for k0 in tree:
        if k0 not in selected:continue
        q,m,u=L[k0];new=ix[q:q+m*len(u)]
        need(np.array_equal(new,np.arange(new[0],new[0]+m*len(u))),'compact shaft index continuity')
        C[k0]=(int(new[0]),m,u)
        if k0 in L.sockets:
            h=L.sockets[k0];c0=ix[h['boundary']];c1=[ix[z] for z in h['transitionRings']]
            need((c0>=0).all() and all((z>=0).all() for z in c1),'required actual ancestor aperture is missing')
            C.sockets[k0]={**h,'boundary':c0.tolist(),'transitionRings':[z.tolist() for z in c1]}
    raw=subset_original_wood(cw,tree,L,selected,ids)
    y,rec,moved=apply_wood(tree,C,[meta[i] for i in ids],cw,raw,F,material_seat,ring)
    need(np.isfinite(y).all(),'exact compact co-growth source nonfinite')
    q=next(z for z in moved if z['child']==K);expected=next(z for z in arith['actualChildTransportRecords'] if z['child']==K)
    need(q['originalSourceMaterialEdge']==expected['originalSourceMaterialEdge']==14 and abs(q['actualSeatDeltaM']-expected['actualSeatDeltaM'])<1e-12,'actual prior material transfer scalar witness mismatch')
    # Keep original physical faces and clocks, with local vertex mapping;
    # prove no missed actual eligible face incident to the station.
    finite_faces=[i for i,v in enumerate(faces) if (ix[np.asarray(v[:-1],int)]>=0).all()]
    need(set(station_faces).issubset(finite_faces),'station adjacency closure incomplete')
    C.face_start=[L.face_start[i] for i in finite_faces];C.face_end=[L.face_end[i] for i in finite_faces]
    localfaces=[tuple(ix[np.asarray(faces[i][:-1],int)].tolist())+(faces[i][-1],) for i in finite_faces]
    G=RootCollarGeometry(tree,C,localfaces);z,record=fixed_shaft_saddle(tree,C,G,y,K,F)
    def exact_pair_hits(geo):
        r=ix[T[pairs]]
        return exact_sat(geo[r[:,0]].astype(float),geo[r[:,1]].astype(float))
    rawhit=exact_pair_hits(raw);oldhit=exact_pair_hits(y);newhit=exact_pair_hits(z)
    prior_ids={tuple(v) for v in witness['candidateIntroducedPairIDs']}
    selectedV2=set(map(tuple,pairs[oldhit & ~rawhit].tolist()))
    need(selectedV2==prior_ids,'exact held 66 pair identities fail local source parity')
    # Strict broadphase and SAT remain identical to original predicate;
    # all finite active triangles touching existing moved rings versus all
    # finite active triangles. Result explicitly excludes unavailable axes.
    finiteT=np.flatnonzero(active & (ix[T]>=0).all(1));originalT=T[finiteT];localT=ix[originalT]
    loc=np.flatnonzero(np.isin(originalT,rr.ravel()).any(1))
    src=HERE/'screen_redbud_cogrowth_selected_active_wood_contacts_v1_2_1_serialization.py'
    node=next(n for n in ast.parse(src.read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='pairscan')
    ns={'np':np};exec(compile(ast.Module(body=[node],type_ignores=[]),str(src),'exec'),ns);pairscan=ns['pairscan']
    def scan(geo):
        hits,broad=pairscan(localT,np.ones(len(localT),bool),loc,geo,exact_sat)
        return {tuple(sorted(map(int,finiteT[p]))) for p in hits},broad
    oldbase,br0=scan(raw);previous,br1=scan(y);corrected,br2=scan(z)
    outdata=a.out.with_suffix('.npz')
    np.savez_compressed(outdata,original_source_ids=ids.astype('<i8'),original_raw_xyz=raw,original_cogrowth_xyz=y,original_saddle_xyz=z,original_station_indices=station.astype('<i8'),original_triangle_ids=finiteT.astype('<i8'),original_triangle_vertex_ids=originalT.astype('<i8'),known_original_pair_ids=pairs.astype('<i8'),source_pair_hit=np.stack([rawhit,oldhit,newhit]))
    report={'kind':'Pinned cold exact-subset f82 source comparison, not whole-tree clearance or native reconstruction',
            'pins':{str(p.relative_to(ROOT)):h for p,h in PINS.items()},'sourceFrame':F,'selectedChild':K,
            'originalTotalRows':L.vertex_count,'computedRows':len(ids),'unavailableRows':L.vertex_count-len(ids),'selectedOriginalAxes':sorted(selected),'actualStationOriginalVertexIDs':station.tolist(),
            'actualKnown66PairParity':True,'actualKnownPairRosterCount':len(pairs),'actualPreviousIntroducedKnownPairs':len(selectedV2),'actualNewIntroducedKnownPairs':[list(v) for v in pairs[newhit&~rawhit]],
            'actualScannedFiniteActiveTriangles':len(finiteT),'actualTotalActiveTriangles':int(active.sum()),'actualMovedRingActiveTriangles':len(loc),'actualStrictLocalBroadphasePairs':[br0,br1,br2],
            'actualPreviousIntroducedFiniteRingPairIDs':[list(v) for v in sorted(previous-oldbase)],'actualNewIntroducedFiniteRingPairIDs':[list(v) for v in sorted(corrected-oldbase)],
            'actualNewAgainstPreviousFiniteRingPairIDs':[list(v) for v in sorted(corrected-previous)],
            'actualGeometrySHA256':{'raw':digest(raw,'<f4'),'cogrowth':digest(y,'<f4'),'saddle':digest(z,'<f4'),'originalRowIDs':digest(ids,'<i8')},
            'exactGlobalGeometryParityNotExecuted':True,'allUncomputedAerialContactHeld':True,'fullSweptClearance':False,'nativeStarted':False,'artAccepted':False,'saddleArithmetic':record,'rawNPZBytes':outdata.stat().st_size,'rawNPZSHA256':H(outdata)}
    a.out.write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print('REDBUD_COMPACT_SOURCE',H(a.out),len(ids),len(selectedV2),len(corrected-oldbase),flush=True)
if __name__=='__main__':main()
