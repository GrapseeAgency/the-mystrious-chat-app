#!/usr/bin/env python3
"""Independent official NumPy replay of actual root03 intermediate taper
source after exact V10. All 35 physical shape keys, measured mature bark
field, true attached buried child apertures and original grass footprints.
No native launch or optical acceptance."""
import argparse,hashlib,json,sys,time,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','wood-csv','proof','out','grass-cache','grass-out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--proof-sha',required=True);a=p.parse_args();need(np.__version__=='1.24.3' and not a.out.exists() and not a.grass_out.exists() and H(a.proof)==a.proof_sha,'actual exact source proof official runtime and fresh output')
 q=J(a.proof);need(q['actualAllAffectedRestWindContactsAndNoNewEmergenceClear'] and q['actualAllAttachedBuriedRootChildAperturesAndOneHopFanExact'] and q['actualRoot03NoLivingOrganOwnership'] and not q['held'] and not q['nativeStarted'],'actual independent full root taper source gate')
 from build_root_clear_near_groundcover_source_v3 import model,occupancy
 from redbud_physical_bark_relief_source_v10_collar_candidate import PhysicalRelief
 from redbud_root03_crest_taper_source_v3_candidate import Root03Taper
 base,faces,terrain,grade,source,cell,radius,maxh,wind=model(types.SimpleNamespace(root=a.root,species='rising-sun-redbud',raw=a.raw,wood_csv=a.wood_csv))
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/actual-f282-native-primary-junction-audit-v1'))
 import cambial_wood as cw
 from root_collar_fairing import RootCollarGeometry
 from bark_axis_texture import bark_axis_coordinates
 sp,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);org=cw.org('rising-sun-redbud',sp,tree);G=RootCollarGeometry(tree,L,faces);T=G.T
 need(not any(r['owner']=='root/03' for rows in org.values() for r in rows),'actual original actor ownership none on selected root')
 p10=HERE/'REDBUD-PHYSICAL-BARK-RELIEF-SOURCE-V10-COLLAR-CANDIDATE.json';need(H(p10)==q['actualParentV10SourceProofSHA256']=='0dae6a148a2d722a1777c4f27a504d633b550b2886ac1deaac23658be7a784cd','actual previously exact V10 parent');P=J(p10);expected={r['frame']:r['new'] for r in P['newShapeKeyHashes']};V=PhysicalRelief(tree,L,org,base,cw);old={}
 for f,x in base.items():
  y,_=V.apply(x,f);need(F(y)==expected[f],'exact all actual proven V10 source keys');old[f]=y
 taper=Root03Taper(L,old,grade,T);p3=HERE/'REDBUD-ROOT03-CREST-TAPER-SOURCE-V3-CANDIDATE.json';need(H(p3)==q['actualParentRoot03TaperSourceProofSHA256']=='511f236d6ae15029c461cefa7f41b00c33e4da300cb793e2ec0bacfdf1a7af52','actual exact original taper input');p3j=J(p3);z0={r['frame']:r['new'] for r in p3j['newShapeKeyHashes']};taperdeck={}
 for f,x in old.items():
  y,_=taper.apply(x,f);need(F(y)==z0[f],'actual exact prior taper deck');taperdeck[f]=y
 old=taperdeck
 from redbud_root03_cambial_crest_natural_burial_age_source_v4_3 import NaturalCrestBurialAge
 sel=HERE/'REDBUD-ROOT03-CAMBIAL-CREST-NATURAL-BURIAL-SEARCH-V4-2.json';need(H(sel)==q['actualMatureCrestBurialSearchSHA256']=='7d76d06f384c32c6f5ef8166201e127d7c49355a79c1f610970ac373ed7a1db5','actual exact selected crest source')
 shape=NaturalCrestBurialAge(L,G,old,grade,J(sel)['actualSelected']);records=[];new={};changed=set();rows={r['frame']:r for r in q['newShapeKeyHashes']}
 for f,x in old.items():
  y,w=shape.apply(x,f);z=rows[f];ii=np.flatnonzero(np.any(x!=y,axis=1));need(F(x)==z['old'] and F(y)==z['new'] and len(ii)==z['actualChangedRows'] and np.array_equal(x[shape.protected],y[shape.protected]) and np.array_equal(x[shape.outside],y[shape.outside]),'actual exact new same-root taper key '+str(f));records.append({'frame':f,'old':F(x),'new':F(y),'actualChangedRows':len(ii)});new[f]=y;changed.update(map(int,ii))
 need(len(changed)==q['actualOnlySelectedUpperCrestVerticesChanged']==190 and np.count_nonzero((shape.B.metrics(old[282])[0]>0)&(shape.B.metrics(new[282])[0]<=0))==24,'actual exact selected physical geometry and all original buried child aperture scope')
 mature=new[282];oldattr,_=bark_axis_coordinates(tree,L,old[282]);a3=HERE/'REDBUD-ROOT03-CREST-TAPER-AXIS-V3-PROOF.json';need(H(a3)=='12ac0483dc51a92c81b87132b34f06db2fb8d582298f4a3893d7fb63bc2f52a8' and F(oldattr)==J(a3)['actualMatureLocalBarkAxisSHA256'],'actual exact prior mature bark field');attr,w=bark_axis_coordinates(tree,L,mature);need(attr.shape==mature.shape and np.isfinite(attr).all() and len(w)==len(L.sockets),'actual attached local complete measured mature root bark field')
 out={'kind':'Independent official bundled NumPy actual Redbud root03 natural crest burial all35 keys and mature axial material source, no native execution','actualNaturalCrestBurialSourceProofSHA256':H(a.proof),'actualOriginalRootTaperSourceProofSHA256':H(p3),'actualOriginalMatureLocalBarkAxisSHA256':F(oldattr),'actualIntentionallyNewlyBuriedRootPoints':24,'actualV10ParentSourceProofSHA256':H(p10),'actualAll35SourceKeysExact':True,'actualSourceKeyRecords':records,'actualOnlySelectedRoot03ShaftPointsChanged':len(changed),'actualAllOriginalOtherSourceGeometryExact':True,'actualAllAttachedChildApertureAndFanSourcePointsExact':True,'actualProtectedChildRootSourcePointCount':len(shape.protected),'actualMatureGeometrySHA256':F(mature),'actualMatureLocalBarkAxisSHA256':F(attr),'actualMatureBarkPointCount':len(attr),'actualSharedSocketCoordinateWitnesses':len(w),'actualNoLivingRootOrganOwnership':True,'nativeStarted':False,'wallSeconds':round(time.monotonic()-t,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('ACTUAL_REDBUD_ROOT03_NATURAL_BURIAL_AXIS_SOURCE',H(a.out),flush=True)
 grass=a.grass_cache/'ROOT-CLEAR-GROUNDCOVER-SOURCE.json';need(H(grass)=='bb60d7dcfd7e3d33dd7c016447f1652e7d4a63e5ef8f9f79e732ad5351e35fa1','exact original physical root-clear grass source text')
 g=J(grass);need(g['actual_all_blade_footprints_clear'] and g['actual_real_blades']==5200 and F(base[282])==g['actual_source_mature_wood_sha256'] and F(terrain)==g['actual_terrain_sha256'],'actual original same grass and soil source')
 for n,r in g['cache_files'].items():
  f=a.grass_cache/n;need(H(f)==r['sha256'] and f.stat().st_size==r['bytes'],'actual original generated grass numeric cache')
 blocked,extent,intervals,highest=occupancy(new,faces,terrain,cell,radius,maxh,wind);v=np.load(a.grass_cache/'blade-vertices.npy',allow_pickle=False);need(v.shape==(5200,7,3),'original exact 5200 individual grass sources')
 fail=[]
 for i,x in enumerate(v):
  lo=np.floor((x[:,:2].min(0)+extent)/cell).astype(int);hi=np.floor((x[:,:2].max(0)+extent)/cell).astype(int)
  if not(np.all(lo>=0) and np.all(hi<blocked.shape[0]) and not blocked[lo[0]:hi[0]+1,lo[1]:hi[1]+1].any()):fail.append(i)
 o={'kind':'Actual latest natural crest burial source independently checked against all original root-clear grass swept body AABB and wind bounds; no native render','physical_relief_source_proof_sha256':H(a.proof),'earlier_v10_physical_source_proof_sha256':H(p10),'original_grass_source_proof_sha256':H(grass),'actual_new_mature_wood_sha256':F(mature),'actual_old_terrain_sha256':F(terrain),'original_grass_blade_rows':len(v),'actual_original_grass_mesh_source_sha256':g['cache_files']['blade-vertices.npy']['sha256'],'actual_new_source_interval_witnesses':intervals,'actual_candidate_grass_blade_clearance_all_exact':not fail,'actual_new_intersecting_conservative_footprint_rows':fail,'nativeStarted':False,'wallSeconds':round(time.monotonic()-t,3)}
 a.grass_out.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n');print('ACTUAL_REDBUD_ROOT03_NATURAL_BURIAL_GRASS_COMPAT',H(a.grass_out),not fail,flush=True)
if __name__=='__main__':main()
