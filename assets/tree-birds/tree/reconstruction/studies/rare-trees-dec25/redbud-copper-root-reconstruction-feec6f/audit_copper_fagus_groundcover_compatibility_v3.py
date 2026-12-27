#!/usr/bin/env python3
"""Recheck earlier exact 7400 root-clear grass source blades against
complete actual V3 lower-bole/branch-collar source deck. No native launch.
No grass/wood cache source edits or generated geometry acceptance claim."""
import argparse,hashlib,json,sys,time,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 start=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','grass-cache','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh source proof only')
 from build_root_clear_near_groundcover_source_v3 import model,occupancy
 from copper_beech_lower_bole_collar_source_v3 import FagusLowerBoleCollar
 proof=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V3.json';need(H(proof)=='e893175de3ceac11598e3bf0cb4a558a2621711bd4a73dea736c5f8de2d5c932','actual complete V3 physical contact proof')
 P=json.loads(proof.read_text());need(P['actualAllAffectedRestWindGradeAndContactClear'] and P['actualMaximumMaterialSeatErrorM']<=2e-7 and not P['held'],'actual complete new physical source proof')
 grass=a.grass_cache/'ROOT-CLEAR-GROUNDCOVER-SOURCE.json';need(H(grass)=='6c0b8ccee3b4ffe96a188b8b750772c911861cc2e8c5ee842a3a56e061623922','exact earlier root-clear grass source')
 G=json.loads(grass.read_text());need(G['actual_all_blade_footprints_clear'] and G['actual_real_blades']==7400,'actual earlier source grass proof')
 for name,row in G['cache_files'].items():
  q=a.grass_cache/name;need(q.is_file() and not q.is_symlink() and H(q)==row['sha256'] and q.stat().st_size==row['bytes'],'actual exact original numeric grass source cache')
 old,faces,terrain,grade,parent,cell,radius,maxh,wind=model(types.SimpleNamespace(root=a.root,species='copper-beech',raw=a.raw,wood_csv=None))
 need(H(parent)==P['actualParentFourSectorSourceProofSHA256'] and F(old[282])==G['actual_source_mature_wood_sha256'] and F(terrain)==G['actual_terrain_sha256'],'exact same earlier source parent geometry+terrain')
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'))
 import cambial_wood as cw
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);org=cw.org('copper-beech',sp,tree);
 from root_collar_fairing import RootCollarGeometry
 T=RootCollarGeometry(tree,L,faces).T;badverts=np.unique(T[np.asarray(P['actualV1V2ConflictTriangleIDs'],int)].ravel());protect=np.unique(T[np.isin(T,badverts).any(1)].ravel());need(len(protect)==P['actualConflictAndOneHopProtectedPoints'],'actual exact protected source contacts');shape=FagusLowerBoleCollar(tree,L,org,old,cw,protect);exp={r['frame']:r for r in P['newShapeKeyHashes']};new={};maximum=0.
 for f,x in old.items():
  y,_=shape.apply(x,f);need(F(x)==exp[f]['old'] and F(y)==exp[f]['new'],'exact proven new physical bark coordinate hash');new[f]=y;maximum=max(maximum,float(np.abs(y.astype(float)-x.astype(float)).max()))
 blocked,extent,intervals,highest=occupancy(new,faces,terrain,cell,radius,maxh,wind)
 v=np.load(a.grass_cache/'blade-vertices.npy',allow_pickle=False);need(v.shape==(7400,7,3),'actual original grass source geometry rows')
 failures=[]
 for i,x in enumerate(v):
  lo=np.floor((x[:,:2].min(0)+extent)/cell).astype(int);hi=np.floor((x[:,:2].max(0)+extent)/cell).astype(int)
  if not (np.all(lo>=0) and np.all(hi<blocked.shape[0]) and not blocked[lo[0]:hi[0]+1,lo[1]:hi[1]+1].any()):failures.append(i)
 out={'kind':'Pure independent earlier Fagus physical grass compatibility recheck against actual V3 selected lower-bole/collar mature source geometry and complete swept wood AABB/wind envelopes; native material/grass optical acceptance not implied','physical_relief_source_proof_sha256':H(proof),'original_grass_source_proof_sha256':H(grass),'actual_new_mature_wood_sha256':F(new[282]),'actual_old_terrain_sha256':F(terrain),'original_grass_blade_rows':len(v),'actual_original_grass_mesh_source_sha256':G['cache_files']['blade-vertices.npy']['sha256'],'maximum_absolute_original_key_vertex_coordinate_delta_m':maximum,'actual_new_source_interval_witnesses':intervals,'actual_candidate_grass_blade_clearance_all_exact':not failures,'actual_new_intersecting_conservative_footprint_rows':failures,'nativeStarted':False,'wallSeconds':round(time.monotonic()-start,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('COPPER_FAGUS_GRASS_COMPAT',H(a.out),not failures,flush=True)
if __name__=='__main__':main()
