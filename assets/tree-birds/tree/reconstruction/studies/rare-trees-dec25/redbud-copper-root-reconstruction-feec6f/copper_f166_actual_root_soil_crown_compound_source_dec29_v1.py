"""Coherent Copper Beech fixed f166 whole-source allocation, from exact
original 623 foliage actors+91 measured new rooted actors, actual six
root crest refinements and physical aggregate grade. Every old source
clock, donor, face index and material field retained. This is directly
consumable by native author/stock after root coordination, not an
independent native or global contact claim. Distinct local developmental
fold/scale source schedules retain each original new leaf clock, with
physical host/world replay beyond f166 explicitly held."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_f166_physical_root_soil_native_adapter_dec29_v1 import load,corrected_root_xyz,soil_arrays
from cercis_fagus_f166_actual_new_rooted_crown_allocation_dec29_v2 import load_allocation
from cercis_fagus_actual_lamina_two_sided_source_material_dec29_v1 import facet_slots,factor
D=Path(__file__).resolve().parent
P=('00d328a75d66aa3e1008952eeda6425cbb75fb23164d23f5b39b5ed367505664','7ae28ef179903b52461118bcac0d345f7d61bc7a872e483bda9a9496b8b57c94','6936eee514916f44ba7072ef4b2df0bc9db37b3acf48cb3bb8bcef2eff2360d3','fabe3d0a487dc2097ad1e49fe3d360728ab628fba25bfd1b01513d2909fd4933','91212d6d37b7735a94ee01ab8a3659b485cc74ef452dc7cb6550aa212d142468','06982532de899a8d4dc52727c5dce1b214aa7b0ee076dab917879c2adee7773a')
def smooth(u):
 u=np.clip(u,0.,1.);return u*u*(3-2*u)
def main():
 p=argparse.ArgumentParser()
 for k in ('source','receipt','crown','pose','roster','grass','root','strict0','strict1','soil','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and not a.out.with_suffix('.npz').exists() and tuple(H(getattr(a,k)) for k in ('source','receipt','crown','pose','roster','grass'))==P,'literal prior complete source material, roster and actual geometry')
 r=json.loads(a.receipt.read_text());q=load_allocation('copper-beech',a.crown);root,soil=load('copper-beech',a.root,a.strict0,a.strict1,a.soil)
 with np.load(a.source,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 need(r['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'complete original raw wood/terrain/native-ready actor source exact')
 with np.load(a.pose,allow_pickle=False) as z:w={k:z[k] for k in z.files}
 with np.load(a.grass,allow_pickle=False) as z:g={k:z[k] for k in z.files}
 original={k:F(v,v.dtype.str) for k,v in d.items()};new={}
 Y,changed=corrected_root_xyz(d['wood_original_ids'],d['wood_xyz'],root);need(len(changed)==720 and F(Y,'<f4')=='5ae1070f39259a6b706942a729f3224d745a99d52acc4ba1d851402104a2d576','exact six actual source root crest adjustment')
 new.update(actual_root_corrected_wood_xyz=Y,actual_root_changed_vertex_rows=np.asarray(changed,dtype='<i8'))
 SV,SF,SC=soil_arrays(soil);new.update(actual_soil_xyz=SV,actual_soil_offsets=np.r_[0,np.cumsum([len(v) for v in SF])].astype('<i8'),actual_soil_faces=np.concatenate(SF).astype('<i8'),actual_soil_tint=SC)
 for k,v in g.items():new['actual_original_habitat_'+k]=v
 roster=json.loads(a.roster.read_text());lookup={z['actualSourceRow']['newAppendGroupIndex']:j for j,z in enumerate(roster['actualAppendCandidates'])}
 rows=q['actualAppendRows'];need(len(rows)==91 and len(d['actor_group'])==623,'actual prior qualified 91 and original 623')
 M=np.asarray([x['actualSourcePoseMatrix'] for x in rows],dtype='<f8');W=np.asarray([x['actualRelativeFold'] for x in rows],dtype='<f8');I=np.asarray([x['index'] for x in rows],dtype='<i8');C=np.asarray([[x['actualOriginalGrowthClockFields'][k] for k in ('sourceBirth','sourceOpeningSpan','sourceExitSpan','sourceDrop','sourceEnd','sourceScale','sourceHostReach','sourceHostSeat')] for x in rows],dtype='<f8')
 world=w['new_source_world_xyz'][[lookup[i] for i in I]];need(all(F(v,'<f8')==x['actualWorldPoseSHA256'] for x,v in zip(rows,world)),'exact prior body strict real original world')
 new.update(actual_new_actor_original_group_index=I,actual_new_actor_matrix=M,actual_new_actor_fold=W,actual_new_actor_opening_tint=W.copy(),actual_new_actor_dry_tint=np.zeros(len(I),dtype='<f8'),actual_new_actor_growth_clocks=C,actual_new_actor_world_xyz=world)
 # Preserve real per-tissue material role across all original and new
 # donor instances, and the actual lower/upper opening age tint.
 slot=facet_slots(d['donor_material_tissue'])
 need(F(slot,'<i4')=='15988c7df867e24b9db8c4c3a4423f2e443190ebaaef8d6c25e5331d1f9e26b2','exact prior actual source material face role')
 new['actual_original_and_new_leaf_material_slots']=slot
 days=np.arange(159.,248.,.5);growth=[];fold=[];alpha=[]
 for x in rows:
  row=x['actualOriginalNewFixedSourceRow'];cl=x['actualOriginalGrowthClockFields'];u=smooth((days-cl['sourceBirth'])/cl['sourceOpeningSpan']);v=smooth((cl['sourceEnd']-days)/cl['sourceExitSpan']);sz=row['scale']*u*v
  k=np.flatnonzero(days==166.)[0];need(abs(sz[k]-cl['sourceScale'])<1e-14 and abs((1-u[k])-x['actualRelativeFold'])<1e-14,'actual original opening clocks exact at checked date')
  need(np.all(np.diff(sz[(days<=cl['sourceBirth']+cl['sourceOpeningSpan'])])>=-1e-14),'continuous source opening growth before completion')
  growth.append(sz);fold.append(1-u);alpha.append((days>=cl['sourceBirth'])&(days<cl['sourceEnd']))
 new.update(actual_local_source_half_dates=days,actual_local_source_scale=np.asarray(growth),actual_local_source_fold=np.asarray(fold),actual_local_original_clock_alive=np.asarray(alpha))
 need(original=={k:F(v,v.dtype.str) for k,v in d.items()} and set(d).isdisjoint(new),'old material/geometry/clocks exact; no replacement arrays')
 d.update(new);np.savez_compressed(a.out.with_suffix('.npz'),**d)
 q0={'kind':'Actual Copper Beech f166 coherent source allocation: 623 old+91 measured root-connected leaf actors, six root crest changes, actual rooted soil and existing grass, exact original donor and two-sided material role. Local growth clock source only, world/contact beyond f166 held. Native not launched.','actualSourcePins':P,'actualPriorDeepPetioleHoldSHA256':'16edb61e69daadb754d563d52a8eca40ccc69238578406665a6da6eb89baa319','actualOriginalArraySHA256':original,'actualAddedArraySHA256':{k:F(v,v.dtype.str) for k,v in new.items()},'actualRootChangedVertexCount':len(changed),'actualSoilVertices':len(SV),'actualSoilFaces':len(SF),'actualOriginalActorCount':623,'actualNewRootedActors':91,'actualCombinedActorCount':714,'actualOriginalActorAndWoodAndDonorPreserved':True,'actualSourceLocalHalfDateOpeningCount':len(days),'actualSourceLocalGrowthClocksOnlyNotNativeOrWorldContact':True,'actualActualOriginalDryLeafMaterialAndRetentionUnchanged':True,'actualContinuousContactBeyondF166Held':True,'nativeStarted':False,'artAccepted':False,'actualBundleSHA256':H(a.out.with_suffix('.npz'))}
 a.out.write_text(json.dumps(q0,sort_keys=True,indent=2)+'\n');print(H(a.out),q0['actualBundleSHA256'],len(changed),len(rows),len(SV))
if __name__=='__main__':main()
