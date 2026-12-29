"""Original source branch geometry and exact sampled cross contact roles.
Read-only current-date path and free root ring centres, no contact rerun."""
import sys,json,hashlib,math
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
from plant_graph import graph,ArcPath
_,axes,sites=graph('rhododendron-arboreum')
def stations(a,m):
 p=ArcPath(a.points,a.radii);distance=max(x[0]for x in m['actual_ray_exits_m']);_,_,r=p.at(distance/p.length);u=(distance+1.5*r*m['actual_depth'])/p.length;arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.asarray(a.points),axis=0),axis=1))];f=m['actual_current_growth_front'];return p,[u]+[float(x/p.length)for x in arc if u<x/p.length<f-1e-10]+[f]
p=json.load(open(D/'floral-ap3-rhodo-parent71-crown-v1-f188-dec29-proof.json'));q=json.load(open(D/'floral-ap3-rhodo-parent8-crown-v10-f188-dec29-proof.json'))
rows={}
for aid,proof in [(2779,p),(10,q)]:
 a=axes[aid];m=next(x for x in proof['actual_new_axes']if x['original_axis']==aid);pa,uu=stations(a,m);pts=[];rr=[]
 for u in uu:
  P,t,r=pa.at(u);pts.append(list(P));rr.append(float(r*m['actual_depth']))
 rows[str(aid)]=dict(original_path_sha256=m['actual_original_path_sha256'],original_clock=m['original_clock'],stations=uu,centres=pts,radii=rr,front=m['actual_current_growth_front'],original_station=a.station)
a=rows['2779'];b=rows['10'];A=np.asarray(a['centres']);B=np.asarray(b['centres']);rows['2779']['distances_to_prior_axis10_centres_m']=np.linalg.norm(A[:,None]-B[None,:],axis=2).min(1).tolist()
rows['leaf2356']=dict(meta=p['actual_new_mounts']['leaf-2356'],original_axis=sites[2356]['axis'],original_point=sites[2356]['point'])
o=D/'floral-ap3-rhodo-axis2779-contact-source-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(rows,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),json.dumps(rows,default=list),flush=True)
