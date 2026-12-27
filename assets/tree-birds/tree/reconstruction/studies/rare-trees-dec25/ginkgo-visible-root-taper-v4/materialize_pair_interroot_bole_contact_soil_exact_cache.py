"""Exact pure source replay of new V472 G / V232 S physical terrain, from
independently actual source root/soil proofs. Local derived native cache
only, never substitute for readable source generator+manifest."""
import argparse,json,sys
from pathlib import Path
import numpy as np
from ginkgo_root_taper_v41_monotone import sha,digest,need
from ginkgo_v451_physical_root_soil_microterrain_source import makegrid,gradegrid
R=Path(__file__).resolve().parent.parent
def main():
 p=argparse.ArgumentParser();p.add_argument('--species',choices=('ginkgo','sweetgum'),required=True)
 for n in ('cache','root-layout','old-root','new-root','previous-soil','new-soil','out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--new-soil-sha',required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.new_soil)==a.new_soil_sha,'fresh actual exact source-derived terrain cache')
 if a.species=='ginkgo':
  from ginkgo_root_taper_v41_monotone import setup,transform
  from ginkgo_v46_rounded_root_shoulder_source import domains,correct
  from ginkgo_v47_gradual_root_grade_recession_source import recess
  from ginkgo_v471_recessed_root_variable_contact_soil_source import actual_bank,V41,V47
  from ginkgo_v472_actual_interroot_bole_contact_soil_source import pockets,V471
  OLD='e8dd21f1cff029a1ed1023a7219b99bf352f85e5d00151819597f5986c625416';ROOT=V47;LAYOUT=V41;PREV=V471;oldkey='source_v46_full_sha256';newkey='source_v47_full_sha256';prev_source_root_is_new=True;prior_bank=actual_bank
 else:
  sys.path.insert(0,str(R/'sweetgum-visible-root-taper-v2'));from root_taper_source import setup,transform
  from sweetgum_v22_rounded_root_shoulder_source import domains,correct
  from sweetgum_v231_gradual_root_grade_recession_source_after_v34 import recess
  from sweetgum_v221_rounded_root_variable_contact_soil_source import actual_bank as prior_bank,V21,V22
  from sweetgum_v232_actual_recessed_root_interroot_bole_contact_soil_source import pockets,V231,V221
  from ginkgo_v471_recessed_root_variable_contact_soil_source import actual_bank
  OLD=V22;ROOT=V231;LAYOUT=V21;PREV=V221;oldkey='source_v22_full_sha256';newkey='source_v23_full_sha256';prev_source_root_is_new=False
 for f,h in ((a.root_layout,LAYOUT),(a.old_root,OLD),(a.new_root,ROOT),(a.previous_soil,PREV)):need(sha(f)==h,'actual exact root/soil source proof '+f.name)
 layout=json.loads(a.root_layout.read_text());old=json.loads(a.old_root.read_text());new=json.loads(a.new_root.read_text());sp=json.loads(a.previous_soil.read_text());np0=json.loads(a.new_soil.read_text());need(not np0['held_new_possible_floating_or_unburied_tips']and len(np0['actual_39_source_root_terrain_bounds'])==39,'actual source root/soil strict 39-state proof')
 roots,ages,keys,used,tri,role,fids,rings=setup(a.cache);need(roots==layout['root_plan'],'actual exact original root source layout');tr,trids,_=domains(a.cache,roots,used);bt=tri[np.all(np.isin(used[tri],trids),axis=1)];need(len(bt)==np0['actual_source_low_bole_triangle_count'],'actual exact original low bole source triangle count')
 u=makegrid();X,Y,z=gradegrid(u);a.out.mkdir();members={}
 for i,(age,V)in enumerate(zip(ages,keys)):
  B=correct(transform(V,age,roots),age,roots,tr,trids);need(digest(B)==old['source_key_rows'][i][oldkey],'exact actual prior root key geometry');W=recess(B,age,roots);need(digest(W)==new['source_key_rows'][i][newkey],'exact new recessed root geometry');Q=W[used]
  oldbank,_,_=prior_bank(u,roots,rings,Q if prev_source_root_is_new else B[used],age);Z0=(z+oldbank).astype(np.float32);need(digest(np.stack((X,Y,Z0),axis=-1).astype(np.float32))==sp['actual_new_soil_shape_keys'][i]['actual_new_soil_xyz_sha256'],'exact actual old positive physical terrain source key')
  base,_,side=actual_bank(u,roots,rings,Q,age);rr=tr[0];center=W[rr[rr>=0]].astype(float).mean(0);h,_,_=pockets(u,roots,Q,bt,center,side,age,base);Z=(z+h).astype(np.float32);P=np.stack((X,Y,Z),axis=-1).astype(np.float32).reshape(-1,3);need(digest(P)==np0['actual_new_soil_shape_keys'][i]['actual_new_soil_xyz_sha256'],'actual exact new physical root+inter-root bole source terrain key')
  n=f'Actual-Interroot-Soil-Key-{i:02d}.f32le';p0=a.out/n;P.astype('<f4',copy=False).tofile(p0);members[n]={'sha256':sha(p0),'bytes':p0.stat().st_size,'shape':list(P.shape),'age':age};print(age,flush=True)
 n=len(u);f=np.asarray([(y*n+x,y*n+x+1,(y+1)*n+x+1,(y+1)*n+x)for y in range(n-1)for x in range(n-1)],np.int32);p0=a.out/'Actual-Interroot-Soil-Faces.i32le';f.astype('<i4',copy=False).tofile(p0);members[p0.name]={'sha256':sha(p0),'bytes':p0.stat().st_size,'shape':list(f.shape)}
 j={'schema':'anuxeve.'+a.species+'.actual-interroot-bole-contact-derived-physical-soil-cache','actual_new_root_source_sha256':ROOT,'actual_new_soil_source_sha256':a.new_soil_sha,'actual_previous_physical_soil_source_sha256':PREV,'actual_key_ages':ages,'members':members};f=a.out/'Actual-Interroot-Soil-Derived-Cache.json';f.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(f),len(members),flush=True)
if __name__=='__main__':main()
