#!/usr/bin/env python3
"""Rebuild the original complete procedural wood deck, then replay surviving
exact indexed root refinements only if each pre/post coordinate hash matches.
Uses no Blender, native file, network, or historical native asset.

This is a recovery/source gate, not a native reopen or optical acceptance.
The old local leaf-transfer graphs and later unpublished revisions are not
part of this recovery.
"""
import argparse, hashlib, json, sys
from pathlib import Path
import numpy as np

REF = 'feec6fed69040ee585a6f072eb1e638821e55fb1'
BASES = {
 'rising-sun-redbud': ('revision-c3-9-true-root-collar-continuity','SOURCE-CHECKPOINT-C3-9.json'),
 'copper-beech': ('revision-c2-9-persistent-spray-wood-node-leaves','SOURCE-CHECKPOINT-C2-9.json'),
}
def h(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def f(x): return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def j(p): return json.loads(p.read_text())
def need(q,msg):
 if not q: raise ValueError(msg)
def verify_base(base, manifest):
 m=j(base/manifest)
 for n,r in m['files'].items():
  p=base/n
  need(p.is_file() and not p.is_symlink() and p.stat().st_size==r['bytes'] and h(p)==r['sha256'], 'source closure mismatch '+n)
 return m
def repo_root(species, root):
 return root/species
def actual_grade(cw,species):
 def grade(x,y):
  xx,yy=np.broadcast_arrays(x,y)
  return np.array([cw.ground_grade(species,a,b) for a,b in zip(xx.flat,yy.flat)]).reshape(xx.shape)
 return grade
def rebuild(sp,base):
 sys.path.insert(0,str(base/'src'))
 import cambial_wood as cw
 from true_host_seats import TrueHostSeats
 _,a=cw.grow_tree(sp);faces,meta,L=cw.wood_geom(a);frames=cw.wood_frames(a)
 state_cache={};states={k:cw.roots_at(a,k,state_cache) for k in frames}
 del state_cache
 q=j(base/'src/DISTAL-HOST-SEAT-POLICY.json')
 need(list(frames)==q['allSourceDates'],'source date mismatch')
 seats=TrueHostSeats(a,L,meta);target=set(q['selectedStrictDetachedAxes']);cache={}
 corrected={}
 for frame in frames:
  v=cw.wood_at(a,L,frame,states[frame],cache)
  need(f(v)==q['exactPriorWoodPoseHashes'][str(frame)],'base wood hash f'+str(frame))
  v,_=seats.wood_pose(v,states[frame],q['measuredSeatPolicy'],target,q['collisionDeflectionPolicy'])
  need(f(v)==q['exactCorrectedWoodPoseHashes'][str(frame)],'corrected seat hash f'+str(frame))
  corrected[frame]=v
 del cache
 if sp=='rising-sun-redbud':
  from root_continuity_author_source import RootPlateContinuity
  policy=j(base/'src/ROOT-PLATE-COLLAR-CONTINUITY-POLICY.json')
  surface=RootPlateContinuity(a,L,faces,corrected[282],policy['actualMatureRootPolicy'],policy['sourceRootRadiusMaturityThresholdFraction'],policy['actualMappedRootAxes'])
  for frame,x in corrected.items():
   need(f(x)==policy['exactC38PriorWoodPoseHashes'][str(frame)],'C3.8 source hash f'+str(frame))
   y,_=surface.apply(x,frame)
   need(f(y)==policy['exactCorrectedRootWoodPoseHashes'][str(frame)],'C3.9 root source hash f'+str(frame))
   corrected[frame]=y
 return cw,a,faces,meta,L,states,corrected
def src_dir(root,sp):
 if sp=='rising-sun-redbud': return root/sp/'revision-c3-10-1-aperture-root-crest'/'src'
 return root/sp/'revision-c2-11-1-physical-root-aperture-receipt-key-fix'/'src'
def apply_redbud(root,cw,a,faces,meta,L,states,corrected):
 q=src_dir(root,'rising-sun-redbud')
 pins={'root_crest_author.py':'754ba6ee93d15288fa2fc0a7d9e72fc404d6c93c9a4d6c41186c5a79c96d478c','root_plate_crest_candidate_v2.py':'02b0d49650fe348b9b8f6b6d6244bb7f47ce290cc46ba87034b47e9c8c95cecc','ROOT03-EXPOSED-CREST-POLICY.json':'c3ee32fe930ec1a58ebaaf418dcc3bfaeff1be41041ac293e4049f39e06604d5','leaf_mass_contact.py':'ed3a17e77c81ed09ba1a09b39c64e1cf2197d7e03cc78ac8594af36ef39f770a'}
 for n,x in pins.items():need(h(q/n)==x,'crest source mismatch '+n)
 sys.path.insert(0,str(q)); from root_crest_author import RootCrestAuthor
 policy=j(q/'ROOT03-EXPOSED-CREST-POLICY.json')
 from leaf_mass_contact import exact_terrain_grid, ActualPolarGround
 terrain,soil_faces,radii=exact_terrain_grid()
 need(f(terrain)==policy['actualOriginalSoilPositionSHA256'],'actual original Redbud terrain source float32 hash')
 crest=RootCrestAuthor(a,L,faces,corrected[282],ActualPolarGround(terrain,soil_faces,radii),policy)
 before=policy['actualAll35OldSourcePoseSHA256'];after=policy['actualAll35NewSourcePoseSHA256']
 records=[]; patched={};outside=crest.outside
 for frame,x in corrected.items():
  need(f(x)==before[str(frame)],'crest baseline hash f'+str(frame))
  y,weight,details=crest.apply(x,frame)
  need(f(y)==after[str(frame)],'crest new hash f'+str(frame))
  need(np.array_equal(x[outside],y[outside]),'crest outside change')
  changed=int((np.any(y!=x,axis=1)).sum())
  records.append({'frame':frame,'before':f(x),'after':f(y),'changed':changed,'weight':weight,'physical_measurements':details})
  patched[frame]=y
 from bark_axis_texture import bark_axis_coordinates
 bark,_=bark_axis_coordinates(a,L,patched[282])
 need(f(bark)==policy['actualNewMatureBarkAxisFieldSHA256'],'crest updated mature bark field')
 return patched, {'scope_vertices':int(len(crest.ids)),'outside_exact':int(outside.sum()),'mature_bark_field_sha256':f(bark),'exact_real_source_terrain_sha256':f(terrain),'record':records,'source_policy_sha256':pins['ROOT03-EXPOSED-CREST-POLICY.json']}
def apply_copper(root,cw,a,faces,meta,L,states,corrected):
 q=src_dir(root,'copper-beech')
 p=q/'PHYSICAL-ROOT-CONTINUITY-EXECUTION-POLICY.json';need(h(p)=='65e23145a80e0b91d4b8e0e8d22742eeb458547c1505f6c27d4942ff8ed2dbbf','Copper source policy')
 policy=j(p);coords=q/'ROOT-LOCAL-EXACT-PHYSICAL-COORDINATES.csv'
 need(h(coords)==policy['actualSparseLocalSourceCSVSHA256'],'Copper exact sparse source')
 dates=policy['actualOriginalDates'];ids=np.array(policy['actualSourceLocalOriginalVertexIndices'],dtype=int)
 deck=np.loadtxt(coords,dtype='<f4',delimiter=',',ndmin=2)
 need(deck.shape==(23,708*3) and f(deck)==policy['actualSparseSourceFloat32CoordinateSHA256'],'Copper source float32 payload')
 need(list(corrected)==dates and len(ids)==len(set(ids))==708,'Copper exact date/index scope')
 deck=deck.reshape(len(dates),len(ids),3)
 patched={};records=[]
 for i,(frame,x) in enumerate(corrected.items()):
  need(len(x)==policy['actualNativeSourceOriginalWoodPointCount'],'Copper old wood count')
  need(f(x)==policy['actualOriginalNativeWoodSourceSHA256ByDate'][str(frame)],'Copper old physical source hash f'+str(frame))
  y=x.copy();y[ids]=deck[i]
  outside=np.ones(len(x),bool);outside[ids]=False
  need(f(y)==policy['actualNewFullSourceGeometrySHA256ByDate'][str(frame)] and np.array_equal(x[outside],y[outside]),'Copper new physical source hash f'+str(frame))
  records.append({'frame':frame,'before':f(x),'after':f(y),'changed':int(np.any(x!=y,axis=1).sum())})
  patched[frame]=y
 return patched, {'scope_vertices':int(len(ids)),'outside_exact':int(outside.sum()),'record':records,'source_policy_sha256':h(p),'exact_sparse_source_sha256':h(coords)}
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=BASES);p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 need(not a.out.exists(),'fresh receipt only')
 sp=a.species;d,m=BASES[sp];base=a.root/sp/d;man=verify_base(base,m)
 cw,g,faces,meta,L,states,corrected=rebuild(sp,base)
 patched,receipt=(apply_redbud if sp=='rising-sun-redbud' else apply_copper)(a.root,cw,g,faces,meta,L,states,corrected)
 receipt.update({'kind':'pure exact source replay from immutable GitHub paths after local reset; not a historical native asset or a scene/visual claim','git_commit':REF,'species':sp,'base_file_count':len(man['files']),'base_manifest_sha256':h(base/m),'vertices':len(meta),'polygons':len(faces),'dates':list(patched),'numpy_version':np.__version__,'native_started':False,'native_scene_exact_bytes_recovered':False,'later_unpublished_source_restored':False,'original_topology_unchanged':True,'original_organ_owner_and_season_clock_source_unchanged':True})
 a.out.write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:v for k,v in receipt.items() if k!='record'},sort_keys=True))
if __name__=='__main__': main()
