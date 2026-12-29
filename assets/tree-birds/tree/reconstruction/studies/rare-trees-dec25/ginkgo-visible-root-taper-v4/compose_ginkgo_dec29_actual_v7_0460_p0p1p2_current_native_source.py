"""Actual later source camera and coherent native source for all747 current
source actor revisions. Prior P0 scoped physical contacts resolved; later
other partitions/whole artistic acceptance remain held. No native launch."""
import argparse,json,hashlib,itertools
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh coherent native current source');W=a.workspace
 src=pin(D/'Ginkgo-Dec29-Actual-V7-0460-Layered-Native-Source.json','5b4045f05d2d751da4797bd67cb73db66680ea48f8f20f2168b97e2af5b4add2')
 bank=pin(D/'Ginkgo-Dec29-Actual-V7-0460-P2-Radial-Current-Lineage-13-Source.json','21575888d93c56bedab27a88c899a4ce9e421dee265aaeb30a5383a25b7434a2')
 p0=pin(D/'Ginkgo-Dec29-Actual-V7-0460-Layered-Crown-Contacts-P0-D0.json','7fff9f569b9c122e1ad3c2af077667a72c9fbeef595418ddb410dd65161877e6')
 p1=pin(D/'Ginkgo-Dec29-Actual-V7-0460-Layered-Crown-Contacts-P0-D1.json','073b132591db0cdbce57158fb4ff2703759bc90fcc7efd482fa1bafa35702d5a')
 need(not bank['actual_known_remaining_wood_held_ids']and not bank['actual_known_remaining_peer_held_pairs']and p0['actual_target_ids']==p1['actual_target_ids'],'actual prior P0 and P1 scoped contact holds all resolved');p2=pin(D/'Ginkgo-Dec29-Actual-V7-0460-Curved-Current-Crown-Contacts-P1-D0.json','5df08faf581c4896fa16d8c3fac91cc1c519f3d7b8b841fd5f272dbcfbeaca3a');p3=pin(D/'Ginkgo-Dec29-Actual-V7-0460-Curved-Current-Crown-Contacts-P1-D1.json','835e296abc8ac7c4c2aa1d1dfc74b7401588b44d6ba79ad1fb7f83ac6eba2b6e');need(p2['actual_target_ids']==p3['actual_target_ids'],'actual exact P1 target source roster');p4=pin(D/'Ginkgo-Dec29-Actual-V7-0460-P0P1-Current-Crown-Contacts-P2-V2-D0.json','0b7f52f82c433a18c510c5c7463ff423a547c8da8b0f999c9405af2464708e5a');p5=pin(D/'Ginkgo-Dec29-Actual-V7-0460-P0P1-Current-Crown-Contacts-P2-V2-D1.json','2f9778c410176daea1fee005c8f64a4b1361439d0c8b0b96448b8f9e583eff67');need(p4['actual_target_ids']==p5['actual_target_ids']==bank['actual_current_partition_target_ids'],'actual exact P2 target source roster')
 r=W/'ginkgo-dec29-actual-v7-0460-layered-native-source';b=W/'ginkgo-dec29-actual-v7-0460-curved-material-donor-bank';p0v=r/'WoodVertices.f32le';need(sha(p0v)==src['members'][p0v.name]['sha256'],'actual original packed wood');V=np.fromfile(p0v,'<f4').reshape(-1,3)
 donors={};bounds=[]
 for q in bank['actual_donor_rows']:
  p=b/q['source_donor_key']/'Vertices.f64le';need(sha(p)==q['members'][p.name]['sha256'],'actual exact current donor geometry');donors[q['source_donor_key']]=np.fromfile(p,'<f8').reshape(-1,3)
 for q in bank['actual_current_actor_rows']:
  P=donors[q['actual_source_donor_key']]*q['actual_source_weight']@np.asarray(q['actual_source_rest_matrix']).T+V[q['actual_source_host']];need(dig(P)==q['actual_source_world_sha256'],'actual latest corrected current world exact');bounds.append([P.min(0),P.max(0)])
 B=np.asarray(bounds);need(len(B)==747,'actual all original current source actors');X=np.vstack((V,*[np.where(np.asarray(b)[None,:],B[:,1],B[:,0])for b in itertools.product((0,1),repeat=3)]))
 direction=np.array([2.8,-3.6,1.4]);direction/=np.linalg.norm(direction);right=np.cross(-direction,[0.,0.,1.]);right/=np.linalg.norm(right);up=np.cross(right,-direction);lens=52.;sensor=36.;tv=sensor/(2*lens);th=tv*360/540;fraction=.88
 center=(X.min(0)+X.max(0))*.5;R=X-center;x=R@right;y=R@up;z=R@direction;dist=float(np.max(np.maximum(z+np.abs(x)/(th*fraction),z+np.abs(y)/(tv*fraction))));loc=center+dist*direction;depth=dist-z;ndc=np.column_stack((x/(depth*th),y/(depth*tv)));need(np.min(depth)>0 and np.max(np.abs(ndc))<=fraction+1e-12,'actual current whole source no cropping')
 camera={'actual_camera_location_m':loc.tolist(),'actual_camera_target_m':center.tolist(),'actual_camera_lens_mm':lens,'actual_camera_sensor_height_mm':sensor,'actual_camera_sensor_fit':'VERTICAL','actual_conservative_normalized_screen_bounds_ppb':[np.floor(ndc.min(0)*1e9-1e-6).astype(np.int64).tolist(),np.ceil(ndc.max(0)*1e9+1e-6).astype(np.int64).tolist()]}
 out={'schema':'anuxeve.ginkgo.actual.0460.p0p1p2.corrected.current.native.source','actual_prior_packed_wood_source_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0460-Layered-Native-Source.json'),'actual_latest_actor_bank_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0460-P2-Radial-Current-Lineage-13-Source.json'),'actual_current_actor_count':747,'actual_original_p0_target_ids':p0['actual_target_ids'],'actual_original_p1_target_ids':p2['actual_target_ids'],'actual_original_p2_target_ids':p4['actual_target_ids'],'actual_individually_corrected_actor_ids':sorted(set(bank['actual_changed_actor_ids'])|set(bank['actual_earlier_29_corrected_actor_ids_preserved'])),'actual_current_local_source_contact_qualified_ids':sorted(set(p0['actual_target_ids'])|set(p2['actual_target_ids'])|set(p4['actual_target_ids'])|set(bank['actual_changed_actor_ids'])),'actual_current_source_camera':camera,'actual_all_body_bounds_sha256':dig(B),'scope':'Actual native-ready coherent current 747 source bodies, exact prior packed wood/yard/bark, branch/leaf clocks intact, 42 material corrections and earlier P0/P1/P2 scoped physical contacts resolved. All other later global wood/peer, full growth/wind and artistic acceptance held. No native launch.'}
 a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(out['actual_current_local_source_contact_qualified_ids']))
if __name__=='__main__':main()
