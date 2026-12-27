#!/usr/bin/env python3
"""Independent exact official bundled NumPy V9 geometry and bark-axis/grass compatibility, no native."""
import argparse,hashlib,importlib.util,json,sys,time,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from copper_fagus_aerial_collar_local_contact_source_v9_subset import FagusCollarContactRemoval
from copper_beech_lower_bole_collar_source_v4_candidate import FagusLowerBoleCollar
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 tick=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','proof','out','grass-cache','grass-out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--proof-sha',required=True);a=p.parse_args();need(np.__version__=='1.24.3' and not a.out.exists() and not a.grass_out.exists() and H(a.proof)==a.proof_sha=='bae1ed86f41156385598d77305e879e8d33e495316e29ba218238342a3fbfe88','exact full V9 source proof and fresh output')
 q=J(a.proof);need(q['actualAllAffectedRestWindAndGradeClear'] and not q['held'] and q['actualHalfFrameSamples']==895 and q['actualSelectedTransitionVerticesChanged']==2,'actual passed full source V9')
 p4=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V4-CANDIDATE.json';need(H(p4)==q['actualParentV4SourceProofSHA256']=='45136eb5b9eaf26983469c263163035e3ff96ee04fa3ace59f923f7195726b56','actual V4 parent source');q4=J(p4)
 search=HERE/'COPPER-FAGUS-AERIAL-COLLAR-LOCAL-CONTACT-SEARCH-V6-1.json';need(H(search)==q['actualMatureSearchSourceProofSHA256'],'actual mature measured candidate');z=J(search)
 from build_root_clear_near_groundcover_source_v3 import model,occupancy
 base,faces,terrain,grade,par,cell,radius,maxh,wind=model(types.SimpleNamespace(root=a.root,species='copper-beech',raw=a.raw,wood_csv=None));need(H(par)==q4['actualParentFourSectorSourceProofSHA256'],'actual original four-sector source')
 import cambial_wood as cw
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);org=cw.org('copper-beech',sp,tree)
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'));from root_collar_fairing import RootCollarGeometry
 G=RootCollarGeometry(tree,L,faces);T=G.T;bad=np.unique(T[np.asarray(q4['actualV1V2ConflictTriangleIDs'],int)].ravel());protect=np.unique(T[np.isin(T,bad).any(1)].ravel())
 v4=FagusLowerBoleCollar(tree,L,org,base,cw,protect);old={};exp4={r['frame']:r for r in q4['newShapeKeyHashes']}
 for f,x in base.items():
  y,_=v4.apply(x,f);need(F(x)==exp4[f]['old'] and F(y)==exp4[f]['new'],'exact native V4 source pose');old[f]=y
 del base
 allowed={i for r in q['actualSubsetSteps'] if r['candidateRetained'] for i in r['vertices']};need(allowed=={213069,213049},'actual source two measured arm01 exact point scope');shape=FagusCollarContactRemoval(L,z,old,allowed);new={};changed=set();exp={r['frame']:r for r in q['newShapeKeyHashes']};rows=[]
 owner=np.concatenate([np.arange(b,b+n*len(t)) for k,(b,n,t) in L.items()]);need(not allowed&set(map(int,owner)),'all actual original owner ring/axes and roots exact')
 for f,x in old.items():
  y,_=shape.apply(x,f);ids=np.flatnonzero(np.any(x!=y,axis=1));changed.update(map(int,ids));need(F(x)==exp[f]['old'] and F(y)==exp[f]['new'] and len(ids)==exp[f]['actualChangedRows'] and np.array_equal(x[owner],y[owner]),'actual official full V9 source shape hashes and owners f'+str(f));new[f]=y;rows.append({'frame':f,'old':F(x),'new':F(y),'actualChangedRows':len(ids)})
 need(len(rows)==23 and changed==allowed,'all 23 exact source keys and two changed points only')
 ap=a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/bark_axis_texture.py';need(H(ap)=='d49c0289bcf18cf558f98eb17f4775601f9d47989f2edca3d977f0f4a99414a9','exact local bark coordinate source');spec=importlib.util.spec_from_file_location('actual_v9_axis',ap);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);v0,w0=m.bark_axis_coordinates(tree,L,old[282]);v1,w1=m.bark_axis_coordinates(tree,L,new[282]);need(len(w0)==len(w1)==len(L.sockets) and np.isfinite(v1).all(),'actual full bark coordinate coverage')
 a4=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-AXIS-V4-PROOF.json';need(H(a4)=='f32960c58f706e43258476f6052db0f031eca7a6f594664c6bdcf841ff65cde3' and F(v0)==J(a4)['actualNewMatureLocalBarkFieldSHA256'],'actual exact prior independent native local bark coordinate source')
 i=np.asarray(sorted(changed),int);out={'kind':'Independent official source V9 Fagus physical two-point arm01 collar correction, exact geometry/owners/bark axis, no native optics','actualPhysicalSourceProofSHA256':H(a.proof),'actualParentV4SourceProofSHA256':H(p4),'actualAll23OriginalSourceKeyHashesExact':True,'actualSourceKeyRecords':rows,'actualUniqueChangedVertices':len(changed),'actualChangedVertexIDs':i.tolist(),'actualMaximumMaturePhysicalDisplacementM':float(np.linalg.norm(new[282][i].astype(float)-old[282][i],axis=1).max()),'actualAllOriginalOwnerGeometryExact':True,'actualOriginalMatureGeometrySHA256':F(old[282]),'actualNewMatureGeometrySHA256':F(new[282]),'actualOriginalMatureLocalBarkFieldSHA256':F(v0),'actualNewMatureLocalBarkFieldSHA256':F(v1),'actualBarkMaterialPointCount':len(v1),'actualSharedSocketCoordinateWitnessCount':len(w1),'nativeStarted':False,'numpy':np.__version__,'wallSeconds':round(time.monotonic()-tick,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('ACTUAL_FAGUS_V9_OFFICIAL_AXIS',H(a.out),flush=True)
 grass=a.grass_cache/'ROOT-CLEAR-GROUNDCOVER-SOURCE.json';need(H(grass)=='6c0b8ccee3b4ffe96a188b8b750772c911861cc2e8c5ee842a3a56e061623922','actual original grass source');g=J(grass);need(F(terrain)==g['actual_terrain_sha256'] and g['actual_all_blade_footprints_clear'] and g['actual_real_blades']==7400,'actual original Fagus grass source')
 for n,r in g['cache_files'].items():need(H(a.grass_cache/n)==r['sha256'],'actual cache '+n)
 blocked,extent,intervals,highest=occupancy(new,faces,terrain,cell,radius,maxh,wind);v=np.load(a.grass_cache/'blade-vertices.npy',allow_pickle=False);need(v.shape==(7400,7,3),'actual original blade roster');fail=[]
 for j,x in enumerate(v):
  lo=np.floor((x[:,:2].min(0)+extent)/cell).astype(int);hi=np.floor((x[:,:2].max(0)+extent)/cell).astype(int)
  if not(np.all(lo>=0) and np.all(hi<blocked.shape[0]) and not blocked[lo[0]:hi[0]+1,lo[1]:hi[1]+1].any()):fail.append(j)
 g0={'kind':'Actual V9 Fagus source grass compatibility, independently replayed all 7400 grass blades; no native/optics','physical_relief_source_proof_sha256':H(a.proof),'original_grass_source_proof_sha256':H(grass),'actual_new_mature_wood_sha256':F(new[282]),'actual_old_terrain_sha256':F(terrain),'original_grass_blade_rows':len(v),'actual_original_grass_mesh_source_sha256':g['cache_files']['blade-vertices.npy']['sha256'],'actual_new_source_interval_witnesses':intervals,'actual_candidate_grass_blade_clearance_all_exact':not fail,'actual_new_intersecting_conservative_footprint_rows':fail,'nativeStarted':False,'wallSeconds':round(time.monotonic()-tick,3)}
 a.grass_out.write_text(json.dumps(g0,sort_keys=True,indent=2)+'\n');print('ACTUAL_FAGUS_V9_GRASS_COMPAT',H(a.grass_out),not fail,flush=True)
if __name__=='__main__':main()
