"""Actual juvenile Eucalyptus opposite ovate leaf physical donor source.
Rebuild literal original direct juvenile prototype from preserved factory
code; propose distinct closed leaf with genuine cylindrical petiole,
thin ovate lamina, pointed drip tip and raised primary/secondary veins.
Original source length/seat/organ clocks remain unchanged by donor.
Not a native or artistic claim."""
import argparse,hashlib,json,math,collections
from pathlib import Path
import numpy as np
def H(x):return hashlib.sha256(x).hexdigest()
def J(x):return(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def old():
    V=[];n,k0=12,8
    for j in range(n):
        s=j/(n-1)
        if s<.12:w=.018
        else:w=.395*math.sin(math.pi*(s-.10)/.90)**.76
        for i in range(k0+1):
            d=2*i/k0-1.;x=w*d*(1.+.06*math.sin(s*4.2)*d);z=s+.018*s*abs(d)*math.sin(5*s);y=.048*math.sin(math.pi*s)*(1-d*d)-.035*s*s+.013*d*math.sin(s*6);V.append((x,y,z))
    F=[tuple((k0+1)*j+i+t for t in (0,1,k0+2,k0+1))for j in range(n-1)for i in range(k0)]
    return np.asarray(V,'<f4'),F
def sm(x):x=min(1,max(0,float(x)));return x*x*(3-2*x)
def width(s): 
    # Short slender petiole. Broad ovate lamina strongest around .48,
    # tapered pointed apex, unequal margins very slightly asymmetric.
    if s<=.142:return .0076*(1-.25*s/.142)
    q=(s-.142)/.858;value=.358*math.sin(math.pi*q)**.83*(1.12-.24*q)
    return max(.00075,value)
def physical():
    Z=np.unique(np.r_[np.linspace(0,.142,7),np.linspace(.142,1.,37),.99,.997]);n=len(Z);N=24;V=[];vein=[];petiole=[];F=[];roles=[]
    for j,s in enumerate(Z):
      t=np.clip((s-.142)/.858,0,1);w=width(s);blade=sm((s-.142)/.045);thickness=.0068*(1-blade)+blade*(.00115+.00075*math.sin(math.pi*t));basecurve=.028*math.sin(math.pi*t)-.032*t*t
      for k in range(N):
        th=math.tau*k/N;d=math.cos(th);side=math.sin(th);sx=w*d*(1+.045*math.sin(7*t+1.7)*d*blade);sy=basecurve+(1-d*d)*(.036*math.sin(math.pi*t))*blade
        # Slight real midrib, then alternating swept lateral vein ridges.
        primary=math.exp(-(d/.105)**2)*math.sin(math.pi*t)**.42*blade
        secondary=0.
        for i in range(1,9):
            f=(i-.55)/9.4;track=f+.095*abs(d)+.032*math.sin(2.4*math.pi*abs(d)+i*.7)
            secondary=max(secondary,math.exp(-((t-track)/.011)**2)*sm(abs(d)/.14)*sm((1-abs(d))/.14)*blade)
        micro=(.0022*primary+.00068*secondary)*abs(side)
        sy+=side*(thickness+micro)
        z=s;V.append((sx,sy,z));vein.append(max(primary,.55*secondary));petiole.append(1-blade)
    for j in range(n-1):
      for k in range(N):
        F.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k));roles.append(1 if Z[j]<.142 else 0)
    F.extend((tuple(range(N-1,-1,-1)),tuple((n-1)*N+k for k in range(N))));roles.extend((1,0))
    return np.asarray(V,'<f4'),F,np.asarray(vein,'<f4'),np.asarray(petiole,'<f4'),roles,Z
def main(factory,out):
    assert not out.exists();raw=factory.read_bytes();s=raw.decode();assert "w=(.395 if old else .325)*math.sin(math.pi*(s-.10)/.90)**.76" in s and "'Leaf · young opposite ovate blade'"in s
    prior,F0=old();v,f,vein,petiole,roles,Z=physical();assert len(v)==len(vein)==len(petiole) and len(f)==len(roles)
    edges=collections.defaultdict(list)
    for face in f:
        for a,b in zip(face,face[1:]+face[:1]):edges[tuple(sorted((a,b)))].append((a,b))
    assert all(len(e)==2 and e[0]==e[1][::-1]for e in edges.values())and len(v)-len(edges)+len(f)==2
    q=np.asarray([(a,b,c)for face in f for a,b,c in [(face[0],face[j],face[j+1])for j in range(1,len(face)-1)]],'i4');t=v[q].astype('f8');cross=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1);assert cross.min()>1e-12
    assert abs(v[:24].mean(0)).max()<1e-7 and v[:,2].min()==0 and v[:,2].max()==1 and np.ptp(v[:,0])<np.ptp(prior[:,0])
    data={'actual_original_juvenile_direct_prototype_vertices':prior.tolist(),'actual_original_juvenile_direct_prototype_faces':F0,'actual_new_physical_juvenile_vertices':v.tolist(),'actual_new_physical_juvenile_faces':f,'actual_source_real_vein_mask':vein.tolist(),'actual_source_petiole_mask':petiole.tolist(),'actual_source_face_roles':roles}
    out.mkdir(mode=0o700);b=J(data);(out/'actual-closed-juvenile-ovate-leaf-source.json').write_bytes(b)
    proof={'scope':'Actual original factory direct juvenile ovate leaf donor reconstruction with separate physical closed petiole/lamina, pointed tip, primary/secondary raised veins. Same local seat/normalized length, narrower mature width and original organ clocks untouched by source donor. No actual native/art acceptance.','actual_candidate_ready':True,'actual_preserved_factory_source_sha256':H(raw),'actual_original_direct_juvenile_prototype_sha256':H(prior.tobytes()),'actual_new_source_sha256':H(b),'actual_new_source_bytes':len(b),'actual_original_vertex_count':len(prior),'actual_original_face_count':len(F0),'actual_new_physical_vertex_count':len(v),'actual_new_physical_face_count':len(f),'actual_closed_oriented_euler':2,'actual_min_new_source_triangle_cross':float(cross.min()),'actual_original_width_per_actor_length':float(np.ptp(prior[:,0])),'actual_new_width_per_actor_length':float(np.ptp(v[:,0])),'actual_new_normalized_true_petiole_length':.142,'actual_source_root_seat_point_exact':True,'actual_original_direct_actor_birth_retirement_length_direction_source_not_changed':True,'actual_adult_prototype_source_not_changed':True,'actual_source_vein_max':float(vein.max()),'actual_new_clock_unchanged':True}
    (out/'source-proof.json').write_bytes(J(proof));print(json.dumps(proof,sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('factory',type=Path);a.add_argument('out',type=Path);q=a.parse_args();main(q.factory,q.out)
