"""True annual Ginkgo long-shoot leaves: the nine distinct renewal IDs use
the actual original fan/petiole donors, real welded annual ring seat, local
radial outward direction and separate growth/season phase. Each leaf pivots
at its own actual physical seat; no leaf pops at full size or recycles last
year's ID. Actual local donor orientation is reconstructed from the saved
clock and actual source geometry. Full donor/wood and leaf-leaf audits separate."""
import argparse,json,math,sys
from pathlib import Path
import numpy as np
from ginkgo_tagged_terminal_annual_renewal_source_v3 import CACHE,CLOCK,TAG,sha,digest,need,prepare_geometry,keypos,layout,evaluate,wind,tip_repair,extension,unit,sm
from ginkgo_tagged_short_spur_cluster_seats_v4 import euler
PLAN='96ab967893f0970e37706e81e58b1b122a4f672c8874147f2ab6bd3b6d525bfc'
PROOF='97eb1e557973ca131d3fcb98f53fd8735076c33e94635a3513d02976baeed8cd'
def orient(Q,k,j,phase,t,slot):
 C=Q.mean(1);seat=Q[k,j].astype(float);T=unit(C[min(k+1,len(Q)-1)]-C[max(k-1,0)]);N=unit(seat-C[k]);N=unit(N-T*np.dot(N,T))
 # Long shoot leaf alternate azimuths come from actual five source ring
 # sides, not mirrored planar spray. Encourage distinct roughly radial
 # petiole directions, with slight proximal/downward leaf-specific pitch.
 vertical=np.array([0.,0.,1.]);D=unit(N+T*(.16+.10*math.sin(phase*9.))-vertical*(.10+.12*slot))
 theta=t*5.75+phase*12.;side=unit(np.cross(D,vertical));side=unit(np.cross(D,T)) if np.linalg.norm(side)<.5 else side
 D=unit(D+side*.105*math.sin(theta)+vertical*.09*math.sin(theta+.87));Z=unit(vertical-D*np.dot(vertical,D));X=unit(np.cross(D,Z));roll=(.14,-.21,.11)[slot]+.11*math.sin(theta+.4)
 # Column frame is proper orthogonal rotation; local +Y petiole starts
 # at origin, local +Z is leaf blade upper side. Mild torsion on own seat.
 U=X*math.cos(roll)-Z*math.sin(roll);W=X*math.sin(roll)+Z*math.cos(roll);R=np.column_stack((U,D,W))
 need(np.linalg.det(R)>.999999 and np.dot(D,N)>.60,'actual proper local outward leaf orientation')
 return seat,R,float(np.dot(D,N))
def replay(cache,stage,clockfile,planfile,prooffile):
 need(sha(clockfile)==CLOCK and sha(planfile)==PLAN and sha(prooffile)==PROOF,'exact actual original annual renewal plan and saved source clock')
 cm=cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'exact original source');j=json.loads(cm.read_text());m=json.loads((cache/'Source-Geometry-Metadata.json').read_text());dense=np.fromfile(cache/'Dense-Vertex-Map.i32le',dtype='<i4');rings=dense[m['offset'][TAG]:m['offset'][TAG]+35].reshape(7,5);plan=json.loads(planfile.read_text());proof=json.loads(prooffile.read_text());need(plan['exact_original_terminal_ring_ids']==rings[-1].tolist() and proof['actual_plan_sha256']==PLAN,'actual original shared terminal ring')
 for f,h in (('botanical_geometry.py','28a00283b473f557006f3e994c641035f9fd81fb9d8f79e711765611333d0dc4'),('botanical_presets.py','5e93cdef93fb6f8a27ba070d703ded6cf38a36e5465bd84d9999993d8fef4d74')):
  need(sha(stage/f)==h,'actual original donor source file')
 sys.path.insert(0,str(stage));from botanical_presets import SPEC
 from botanical_geometry import lamina
 spec=SPEC['ginkgo'];clock=json.loads(clockfile.read_text())['actual_native_growth_season_fcurves'];ag=layout(clock['["Growth age"]']['actual_native_key_rows']);yr=layout(clock['["Season clock"]']['actual_native_key_rows']);frames=np.arange(1,641);ga=evaluate(ag,frames,0);ys=evaluate(yr,frames,0);ages=np.asarray(j['keyages'],float);nv=j['expected_source_counts'][0];keys=[]
 # Only the true 35 ring coordinates are needed here. Verify every actual
 # full source member SHA before reading its exact local indexed rows,
 # avoiding an unnecessary global crown/triangle scan in this pose phase.
 for n in ('Source-Geometry-Metadata.json','Dense-Vertex-Map.i32le'):
  need(sha(cache/n)==j['members'][n]['sha256'],'exact local pose source '+n)
 for a0 in ages:
  n='Wood-Age-'+format(a0,'.3f').replace('.','p')+'.f32le';need(sha(cache/n)==j['members'][n]['sha256'],'actual full original source shape key '+n);v0=np.memmap(cache/n,dtype='<f4',mode='r',shape=(nv,3));keys.append(np.array(v0[rings.ravel()],dtype=np.float32))
 local=np.arange(35,dtype=np.int32)
 actors={};donors={}
 for r in plan['actual_new_unique_leaf_rows']:
  k=r['stable_new_leaf_id']%10;variant=(3,2,1)[k];base=(.72,.81,.68)[k]*(1.-.05*(r['annual_extension_year']-1));v,f,_=lamina('ginkgo',variant);v=np.asarray(v,np.float32);donors[variant]=(v,f);actors[r['stable_new_leaf_id']]={**r,'actual_species_donor_variant':variant,'actual_mature_donor_scale':base,'actual_original_donor_vertex_sha256':digest(v),'actual_original_donor_faces':len(f)}
 allframes=[];mins=1.;maxerr=0.;activecount=0
 for frame,g,y in zip(frames,ga,ys):
  q=tip_repair(keypos(keys,ages,np.full(35,g),local).reshape(7,5,3),g).astype(np.float32);sects={};src=plan['actual_640_frame_renewal_source'][frame-1]
  for annual in (1,2,3):
   R,_,gr=extension(q,annual,y)
   if gr==0:break
   q=R.astype(np.float32);Q=wind(q.reshape(-1,3),g,frame/24,spec['height']).reshape(q.shape);expected=src['new_annual_sections'][annual-1];need(digest(Q)==expected['actual_world_new_shoot_geometry_sha256'],'actual annual shoot shared ring source exact');sects[annual]=(Q,gr)
  rows=[]
  for sid,r in actors.items():
   year=r['annual_extension_year'];phase=r['local_leaf_phase'];slot=sid%10;k=r['actual_new_ring'];j=r['actual_new_side'];p=float(y%1);fall=spec['fall_base']+phase*spec['fall_spread'];seat=[0.,0.,0.];R=np.eye(3);fac=0.;dot=None;pose=None
   if year in sects:
    Q,gr=sects[year];seat=Q[k,j].astype(float);enable=sm(r['actual_leaf_flush_after_extension_fraction'],r['actual_leaf_flush_after_extension_fraction']+.14,gr)
    # Original renewal source clock owns visibility. Leaf scales grow from
    # their actual birth fraction gradually; fall is separate from scaling.
    if int(math.floor(y))==year and p<fall and enable>.018:
     seat,R,dot=orient(Q,k,j,phase,frame/24,slot);fac=r['actual_mature_donor_scale']*enable;old=np.asarray(src['new_annual_sections'][year-1]['actual_attached_new_leaf_host_xyz'][slot]);maxerr=max(maxerr,float(np.linalg.norm(seat-old)));mins=min(mins,dot)
     D=((donors[r['actual_species_donor_variant']][0].astype(float)@R.T)*fac+seat).astype(np.float32);pose=digest(D);activecount+=1
   rows.append({'stable_id':sid,'active':fac>0,'actual_world_petiole_seat':np.asarray(seat,dtype=np.float32).tolist(),'actual_leaf_euler_xyz':euler(R).tolist(),'actual_leaf_orientation_matrix':R.tolist(),'actual_leaf_scale':fac,'actual_outward_petiole_dot':dot,'actual_donor_world_sha256':pose})
  need(sorted(r['stable_id']for r in rows if r['active'])==sorted(src['actual_attached_new_leaf_ids']),'actual exact source original annual leaf visibility clock')
  allframes.append({'frame':int(frame),'actual_growth_age':float(g),'actual_season_clock':float(y),'actual_leaf_rows':rows})
 need(maxerr<1e-7 and mins>.60 and activecount>0,'actual true attached source leaf seats and local outward orientation')
 return actors,allframes,{'actual_all_saved_source_frames':len(allframes),'actual_attached_annual_leaf_frame_witness_count':activecount,'actual_max_seat_error_m':maxerr,'actual_minimum_outward_petiole_dot':mins}
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','stage','clock','plan','proof','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh actual annual renewal leaf pose proof');actors,rows,stats=replay(a.cache,a.stage,a.clock,a.plan,a.proof);j={'schema':'anuxeve.ginkgo.tagged-terminal-renewal-v41-exact-local-annual-leaf-pose-source','actual_parent_annual_source_plan_sha256':PLAN,'actual_parent_annual_source_proof_sha256':PROOF,'actual_new_leaf_actor_rows':list(actors.values()),'actual_all_frame_leaf_poses':rows,**stats,'scope':'Nine real original-fan donors on distinct new annual growth ring seats. Exact source clock visibility, own fixed petiole origin and outward physical pose, gentle wind/flutter and growth. Full actual local donor/wood and leaf-leaf source and native optical acceptance pending.'};a.out.write_text(json.dumps(j,sort_keys=True,separators=(',',':'))+'\n');print(sha(a.out),stats,flush=True)
if __name__=='__main__':main()
