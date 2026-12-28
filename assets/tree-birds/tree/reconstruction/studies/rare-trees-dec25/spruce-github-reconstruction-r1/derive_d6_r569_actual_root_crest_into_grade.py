from pathlib import Path
import sys,math,json,bisect,hashlib
import numpy as np
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path.insert(0,str(HERE));import derive_d6_r566_fresh_proximal_root_grade_descent as old
sys.path.insert(0,str(old.SRC));from architecture import build;from continuity_wood import blueprint,branch_geometry;from root_ground import grade
P=build('spruce');B=blueprint(P,'spruce');xs=[-100.,-40.,-20.,-12.,-8.,-6.,-4.8,-4.0]+[i*.12 for i in range(-32,33)]+[4.,4.8,6.,8.,12.,20.,40.,100.]
def grade_min(x,y):
 i=max(0,min(len(xs)-2,bisect.bisect_right(xs,x)-1));j=max(0,min(len(xs)-2,bisect.bisect_right(xs,y)-1));u=(x-xs[i])/(xs[i+1]-xs[i]);w=(y-xs[j])/(xs[j+1]-xs[j]);z=[grade(xs[i],xs[j]),grade(xs[i+1],xs[j]),grade(xs[i+1],xs[j+1]),grade(xs[i],xs[j+1])];d0=z[0]*(1-u)+z[1]*(u-w)+z[2]*w if u>=w else z[0]*(1-w)+z[2]*u+z[3]*(w-u);d1=z[0]*(1-u-w)+z[1]*u+z[3]*w if u+w<=1 else z[1]*(1-w)+z[2]*(u+w-1)+z[3]*(1-u);return min(d0,d1)
def candidate(v,F,side,age):
 q=v.reshape(-1,side,3);center=q.mean(1);distance=np.concatenate(([0.],np.cumsum(np.linalg.norm(np.diff(center,axis=0),axis=1))));span=distance[1];total=distance[-1];gap=np.array([[z-grade_min(x,y)for x,y,z in row]for row in q]);crest=gap.max(axis=1);gate=old.smooth((age-.73)/.12)*(1-old.smooth((age-8.)/11.5))
 if age<=.73 or age>=19.5 or span<1e-3:return v.copy(),{'status':'exact_bypass','original_tip_max_grade_m':float(crest[-1])}
 trans=np.asarray([old.smooth(t/(2.5*span))for t in distance]);desired=crest[0]*(1-trans)-.0015*trans;d=np.maximum(0.,crest-desired)*gate;d[0]=0.
 assert crest[-1]<-.0015 and d[-1]==0.
 olddesired=np.maximum(.0015,crest[0]*(1-trans));release=1-np.asarray([old.smooth((t-total*.72)/(total*.28))for t in distance]);d0=np.maximum(0.,crest-olddesired)*release*gate;d0[0]=d0[-1]=0.
 r=q.copy();r[:,:,2]-=d[:,None];W=r.reshape(-1,3);assert np.array_equal(W[:side],v[:side])and np.array_equal(W[-side:],v[-side:])and np.array_equal(W[:,:2],v[:,:2]);dots=[];ratios=[]
 for f in F:
  if len(f)!=4:continue
  a,b,c,z=f
  for i,j,k in ((a,b,c),(a,c,z),(a,b,z),(b,c,z)):
   u=np.cross(v[j]-v[i],v[k]-v[i]);w=np.cross(W[j]-W[i],W[k]-W[i]);nu=np.linalg.norm(u);nw=np.linalg.norm(w);assert min(nu,nw)>1e-14;dots.append(float(u@w/(nu*nw)));ratios.append(float(nw/nu))
 vo=old.signed_volume(v,F);vn=old.signed_volume(W,F);newgap=gap-d[:,None];priorgap=gap-d0[:,None];dist=np.linalg.norm(q[:,:,:2]-center[0,:2],axis=2);reach=lambda g,m:float(np.max(dist[g>m],initial=0.));status='candidate'if min(dots)>=.65 and min(ratios)>=.35 and max(ratios)<=1.9 and vo*vn>0 else 'held'
 return W if status=='candidate'else v.copy(),{'status':status,'actual_tip_grade_m':float(newgap[-1].max()),'additional_max_descent_m':float(np.max(d-d0)),'min_dot':min(dots),'min_area':min(ratios),'max_area':max(ratios),'prior_reach_2mm':reach(priorgap,.002),'new_reach_2mm':reach(newgap,.002),'prior_reach_quarter':reach(priorgap,.00025),'new_reach_quarter':reach(newgap,.00025),'old_volume':vo,'new_volume':vn,'candidate_sha256':hashlib.sha256(W.astype('<f8').tobytes()).hexdigest()if status=='candidate'else None}
rows=[]
for b in [z for z in P.axes if z.role=='root']:
 Q=branch_geometry(P,'spruce',B,b);V0=np.asarray(Q['thin']);V1=np.asarray(Q['full']);F=Q['faces'];o=np.asarray(P.xyz(b.id));pa=P.axes[b.parent]
 for age in (.85,2.8,6.2,10.2,19.5,34.2):
  ps=max(.000035,old.smooth((age-pa.birth)/pa.extension));scale=max(.000035,old.smooth((age-b.birth)/b.extension));x=np.clip(age/34.2,0,1);g=x*(.60+.40*x);v=(V0+(V1-V0)*g)*scale*ps+o*ps;W,r=candidate(v,F,Q['sides'],age);r.update(axis=b.id,age=age);rows.append(r)
print('summary',json.dumps({'sampled':len(rows),'candidate':sum(r['status']=='candidate'for r in rows),'held':sum(r['status']=='held'for r in rows),'f43':[(r['axis'],r['prior_reach_quarter'],r['new_reach_quarter'],r['new_reach_2mm'],r['actual_tip_grade_m'],r['candidate_sha256'])for r in rows if r['age']==2.8],'all_min_dot':min(r['min_dot']for r in rows if r['status']=='candidate'),'all_min_area':min(r['min_area']for r in rows if r['status']=='candidate'),'all_max_area':max(r['max_area']for r in rows if r['status']=='candidate'),'actual_rows_sha256':hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(',',':')).encode()).hexdigest()},sort_keys=True),flush=True)
