"""Six actual new annual Ginkgo leaves: physically continuous drag-led fall
from exact fractional attached donor release, changing own leaf rotation,
variable windward flutter and arrested ground approach. Individual source
IDs and donor scale retained. Analytic floor candidate only; actual native
triangulated soil/root/crown clearance must independently replace it before
native or acceptance."""
import argparse,json,math,sys
from pathlib import Path
import numpy as np
from ginkgo_tagged_terminal_annual_renewal_source_v3 import sha,digest,need
from ginkgo_tagged_short_spur_cluster_seats_v4 import euler
P=Path(__file__).resolve().parent.parent/'paired-native-reconstructed-seasonal-landing-source-v1';sys.path.insert(0,str(P))
from actual_saved_clock_first_autumn_landing import rotation,grade,HESSIAN,max_edge
RELEASE='b3bab41a389e4e90d046169f2bd42fa4a04106123c7dcd21ab38e2c479c5acd7'
def sm(a,b,x):q=float(np.clip((x-a)/(b-a),0.,1.));return q*q*(3-2*q)
def quat(M):
 # Deterministic orthogonal matrix→quaternion without additional dependency.
 tr=float(np.trace(M));q=np.empty(4,float)
 if tr>0:
  z=math.sqrt(tr+1.)*2;q[:]=(z*.25,(M[2,1]-M[1,2])/z,(M[0,2]-M[2,0])/z,(M[1,0]-M[0,1])/z)
 else:
  i=int(np.argmax(np.diag(M)));j=(i+1)%3;k=(i+2)%3;z=math.sqrt(max(0.,1.+M[i,i]-M[j,j]-M[k,k]))*2;q[0]=(M[k,j]-M[j,k])/z;q[i+1]=z*.25;q[j+1]=(M[j,i]+M[i,j])/z;q[k+1]=(M[k,i]+M[i,k])/z
 return q/np.linalg.norm(q)
def mat(q):
 w,x,y,z=q/np.linalg.norm(q);return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def blend(A,B,t):
 if t<=0:return A.copy()
 if t>=1:return B.copy()
 q=quat(A);r=quat(B);d=float(np.dot(q,r))
 if d<0:r=-r;d=-d
 if d>.9995:return mat((1-t)*q+t*r)
 a=math.acos(np.clip(d,-1,1));return mat((math.sin((1-t)*a)*q+math.sin(t*a)*r)/math.sin(a))
def flight(v,faces,rec):
 P=np.asarray(rec['actual_release_petiole_origin_m'],float);R=np.asarray(rec['actual_release_leaf_orientation_matrix'],float);scale=rec['actual_release_leaf_donor_scale'];phase=rec['actual_leaf_phase'];V0=np.asarray(rec['actual_release_initial_velocity_m_s'],float);need(digest(((v@R.T)*scale+P).astype(np.float32))==rec['actual_release_world_donor_sha256'],'actual exact last attached source donor mesh')
 outward=P[:2]/max(np.linalg.norm(P[:2]),1e-9);side=np.array([-outward[1],outward[0]]);wind=.57*outward+(.25*math.sin(phase*9.7))*side+np.array([.22,-.07]);tau=.19+.07*phase;vt=2.55+.37*phase;drag=.26+.06*phase
 # True source release point velocity at t=0; windward drift smoothly
 # accumulates, flutter zero displacement/slope at release.
 def raw(t):
  v0=V0*drag*(1-math.exp(-t/drag));d=wind*(t-drag*(1-math.exp(-t/drag)));s=(1-math.exp(-t/.22))**2*(.09+.04*phase);xy=P[:2]+v0[:2]+d+side*s*math.sin(6.7*t+phase*8.1);z=P[2]+V0[2]*tau*(1-math.exp(-t/tau))-vt*(t-tau*(1-math.exp(-t/tau)));return np.r_[xy,z]
 Land=rotation(.10*math.sin(phase*7.),.11*math.cos(phase*11.),math.tau*phase+math.atan2(outward[1],outward[0]));lv=(v@Land.T)*scale;edge=max_edge(v,faces)*scale;floor_bound=.5*HESSIAN*edge*edge+.00025
 def floor(xy,rel):p=rel[:,:2]+xy;return float(np.max(grade(p[:,0],p[:,1])-rel[:,2])+floor_bound)
 lo=.05;hi=3.;need(raw(hi)[2]<floor(raw(hi)[:2],lv),'actual nominal fall reaches analytic ground')
 for i in range(40):
  mid=.5*(lo+hi);q=raw(mid)
  if q[2]>floor(q[:2],lv):lo=mid
  else:hi=mid
 end=hi;landxy=raw(end)[:2];land=np.r_[landxy,floor(landxy,lv)];start=rec['actual_release_frame'];endframe=start+24*end
 def posed(t):
  x=t/end;base=rotation(.37*math.sin(5.7*t+phase*7),.68*math.sin(7.9*t+phase*3.1),math.tau*phase+4.1*t+.28*math.sin(5.3*t));rot=blend(R,base,sm(0.,.22,t));rot=blend(rot,Land,sm(.70,1.,x));p=raw(t);f=sm(.78,1.,x);p=(1-f)*p+f*land;rel=(v@rot.T)*scale;zmin=floor(p[:2],rel);p[2]=max(p[2],zmin)
  if t<=0:rot=R.copy();p=P.copy()
  if t>=end:rot=Land.copy();p=land.copy()
  W=(v@rot.T)*scale+p;return p,rot,W,float(np.min(W[:,2]-grade(W[:,0],W[:,1])))
 ts=[0.,end];ts.extend((f-start)/24. for f in np.arange(math.ceil(start*2)/2,math.floor(endframe*2)/2+.00001,.5)if f>start and f<endframe);ts=sorted(ts);rows=[]
 for t in ts:
  p,M,W,gap=posed(t);need(np.linalg.det(M)>.99999 and np.isfinite(W).all(),'actual continuous finite physical fall pose');need(t<=1e-10 or gap>=floor_bound-1e-8,'actual conservative analytic donor triangle ground margin')
  rows.append({'source_frame':start+24*t,'elapsed_s':t,'world_petiole_origin_m':p.tolist(),'leaf_orientation_matrix':M.tolist(),'leaf_euler_xyz':euler(M).tolist(),'actual_donor_world_sha256':digest(W.astype(np.float32)),'actual_analytic_floor_vertex_margin_m':gap})
 need(rows[0]['actual_donor_world_sha256']==rec['actual_release_world_donor_sha256'],'actual donor attachment→fall identity exact');need(rows[-1]['actual_analytic_floor_vertex_margin_m']>=floor_bound-1e-8,'actual analytic seat candidate')
 return {'stable_id':rec['stable_id'],'actual_release_frame':start,'candidate_analytic_ground_arrival_frame':endframe,'candidate_drag_fall_duration_s':end,'actual_frozen_donor_scale':scale,'actual_donor_variant':rec['actual_donor_variant'],'candidate_landing_origin_m':land.tolist(),'candidate_landing_rotation_matrix':Land.tolist(),'candidate_xy_travel_m':float(np.linalg.norm(land[:2]-P[:2])),'candidate_analytic_floor_triangle_margin_m':floor_bound,'actual_shape_pose_rows':rows}
def main():
 p=argparse.ArgumentParser()
 for n in ('stage','release','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.release)==RELEASE,'actual exact positive fractional release source')
 need(sha(a.stage/'botanical_geometry.py')=='28a00283b473f557006f3e994c641035f9fd81fb9d8f79e711765611333d0dc4','actual original fan/petiole source');sys.path.insert(0,str(a.stage));from botanical_geometry import lamina
 r=json.loads(a.release.read_text());rows=[]
 for x in r['actual_source_release_rows']:
  v,f,_=lamina('ginkgo',x['actual_donor_variant']);v=np.asarray(v,np.float32);need(digest(v)==x['actual_full_donor_vertex_sha256'],'actual exact release donor');rows.append(flight(v.astype(float),f,x))
 need(len(rows)==6 and len(r['actual_no_release_yet_rows'])==3,'actual six physically falling leaves and three still attached')
 j={'schema':'anuxeve.ginkgo.tagged-annual-leaf-v43-actual-detach-drag-flight-analytic-ground-candidate-source','actual_release_source_proof_sha256':RELEASE,'actual_six_falling_annual_leaf_candidates':rows,'actual_remaining_third_flush_leaves':r['actual_no_release_yet_rows'],'scope':'Actual six continuous individual detached original fan donor trajectories from exact physical attached release, drag-led fall and flutter to analytic floor candidate at every half-frame. Exact actual triangulated terrain, swept root/whole crown and donor crossing checks remain mandatory; not native-ready or artistic accepted.'};a.out.write_text(json.dumps(j,sort_keys=True,separators=(',',':'))+'\n');print(sha(a.out),[(x['stable_id'],x['candidate_drag_fall_duration_s'],x['candidate_xy_travel_m'])for x in rows],flush=True)
if __name__=='__main__':main()
