"""Distinct provisional Jacaranda cuspidifolia adult compound foliage.
Species-specific sessile acuminate asymmetrical pinnules and slightly
winged rachilla, not Albizia's separate pulvinus/nectary/short petiolule.
Exact old variant counts and source rachis lengths. Actual direct
parent-material attachment checks, compact fresh shared templates."""
import json,sys,math
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd,unit,hits
from compose_dec28_silk_fresh_epigeal_to_alternate_juvenile_stages_v2 import K
from integrate_dec28_silk_first_pinnate_actual_clock_neighbor_source_v2 import pairs
def main(out):
 a=need(R/'cerrado-jacaranda-study/v2-publish-source/cerrado-jacaranda-native-v2-dry-living-crown.author.json','539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3');sp=need(R/'cerrado-jacaranda-study/specimen.json','03dfda00ed5fc1269b7255455e7bd1b78a3453370a2580f85f0e4a139c2620b3');J=json.loads(a.read_bytes());S=json.loads(sp.read_bytes());assert 'Provisional' in S['taxon_status'];Q={};exec(compile(K.read_bytes(),K.name,'exec'),Q);arr={};rows=[];held=[]
 for i,T in enumerate(J['real_leaf_traits'][2:],2):
  rng=np.random.default_rng(184107+61*i);L=T['rachis_length_m'];P=T['pinna_pairs'];N=T['leaflet_pairs_per_pinna'];assert 8<=P<=10 and 10<=N<=15
  v=[];f=[];mi=[];groups=[];attach=[]
  def append(V,F,m,role):
   a0=len(v);b0=len(f);v.extend(np.asarray(V).tolist());f.extend((np.asarray(F,dtype='i4')+a0).tolist());mi.extend([m]*len(F)if np.isscalar(m)else m);groups.append((role,a0,len(v),b0,len(f)));return len(groups)-1
  def tube(C,r,role,wing=False):
   C=np.asarray(C,dtype='f8');M=8;V=[];F=[]
   for j,c in enumerate(C):
    d=unit(C[min(j+1,len(C)-1)]-C[max(0,j-1)]);u=unit(np.cross(d,[0.,0.,1.]))if abs(d[2])<.95 else unit(np.cross(d,[1.,0.,0.]));w=np.cross(d,u);z=np.arange(M)*2*np.pi/M
    # Slight bilateral rachilla wings physically integrated in cross-section.
    # No separate floating green sheets, no Albizia petiolule or gland.
    r0=np.full(M,r[j]);
    if wing:r0[[0,4]]+=min(.00045,.45*r[j])
    V.extend((c+r0[:,None]*(np.cos(z)[:,None]*u+np.sin(z)[:,None]*w)).tolist())
    if j:
     for k in range(M):q=(k+1)%M;F.extend(((j*M+k,(j-1)*M+k,(j-1)*M+q),(j*M+k,(j-1)*M+q,j*M+q)))
   b=len(V);V.append(C[0].tolist());F.extend((b,k,(k+1)%M)for k in range(M));b=len(V);V.append(C[-1].tolist());F.extend((b,(len(C)-1)*M+(k+1)%M,(len(C)-1)*M+k)for k in range(M))
   return append(V,F,3,role)
  def station(C,r,pos,coords):
   k=int(np.clip(np.searchsorted(coords,pos,'right')-1,0,len(C)-2));u=(pos-coords[k])/(coords[k+1]-coords[k]);return C[k]*(1-u)+C[k+1]*u,float(r[k]*(1-u)+r[k+1]*u)
  petiole=.022+.018*rng.random();C=np.asarray([[0.,0.,0.],[0.,petiole,.003],[0.,L*.45,.010],[0.,L*.75,.016],[0.,L,.023]]);r=np.asarray([L*.0055,L*.0041,L*.003,L*.0019,L*.0008]);tube(C,r,'primary_petiole_rachis')
  for p in range(P):
   frac=(petiole/L)+(1-petiole/L)*(.08+.84*p/(P-1));c,rr=station(C,r,frac*L,C[:,1]);strength=math.sin(math.pi*(.20+p*.72/P))**.76*(1-.19*p/P)
   for side in(-1,1):
    theta=side*(1.02+.10*rng.random()+.04*math.sin(p*2.1));axis=unit(np.array([math.sin(theta),math.cos(theta),.04]));w=unit(np.cross([0,0,1],axis));length=L*.43*strength
    pin=np.array([c,c+.34*length*axis+[0,0,.002],c+.68*length*axis+[0,0,.004],c+length*axis+[0,0,.005]]);pr=np.minimum.accumulate([min(.00135,.62*rr),L*.0028,L*.0017,L*.00065]);pid=tube(pin,pr,'slightly_winged_pinna_rachilla',True);attach.append((pid,0,'winged pinna to true primary rachis'))
    _,lo,hi,a0,b0=groups[pid];ptri=np.asarray(v[lo:hi],dtype='f8')[np.asarray(f[a0:b0],dtype='i4')-lo];coords=(pin-c)@axis
    for j in range(N):
     frac2=.09+j*.87/(N-1);base,parentR=station(pin,pr,frac2*coords[-1],coords)
     for sign in(-1,1):
      # True sessile opposite/subopposite narrow leaflets. Long acuminate
      # apex and asymmetric base, no Albizia's detached little joint.
      sign0=sign*(1 if side>0 else -1);direction=unit(.55*axis+sign0*w);right=unit(np.cross(direction,[0,0,1]));up=unit(np.cross(right,direction));profile=(.83+.21*math.sin(math.pi*frac2))*(1-.15*frac2);ll=(.015+.010*rng.random())*profile;ww=(.003+.003*rng.random())*profile;th=.00010
      h0=hits(ptri,base,direction);assert len(h0)%2 and h0[0]>0
      # Lamina basal tissue sits within actual pinna surface, with direct
      # finite contact at the narrow sessile base, not invisible connector.
      root=base+direction*(h0[0]-min(.00016,.30*parentR))
      rows0=9;cols=5;V=[];F=[];asym=sign0*rng.uniform(.08,.20);bend=ll*rng.uniform(.035,.075)
      for zsgn in(1,-1):
       for k in range(rows0):
        u=k/(rows0-1);u0=.16+.84*min(1.,u/.22) if u<.72 else max(.025,(1-u)/.28)**1.22;long=ll*u
        for q in range(cols):
         t=2*q/(cols-1)-1;off=ww*.5*u0*t*(1+asym*t);z=bend*u*u+ww*.045*u0*(1-abs(t))**2
         V.append(root+direction*long+right*off+up*(z+zsgn*th*.5*(.32+.68*u0)))
      n=rows0*cols
      for k in range(rows0-1):
       for q in range(cols-1):
        a0=k*cols+q;b0=a0+1;c0=(k+1)*cols+q;d0=c0+1;F.extend(((a0,b0,d0),(a0,d0,c0),(a0+n,d0+n,b0+n),(a0+n,c0+n,d0+n)))
      perimeter=[*range(cols)]+[k*cols+cols-1 for k in range(1,rows0)]+[(rows0-1)*cols+k for k in range(cols-2,-1,-1)]+[k*cols for k in range(rows0-2,0,-1)]
      for a0,b0 in zip(perimeter,perimeter[1:]+perimeter[:1]):F.extend(((b0,a0,a0+n),(b0,a0+n,b0+n)))
      # Source physical distinct upper and lower green material surfaces;
      # leaflets discolorous/light underside as same material anatomy.
      mat=[0 if q%4<2 else 1 for q in range((rows0-1)*(cols-1)*4)]+[1]*(len(F)-(rows0-1)*(cols-1)*4)
      lid=append(V,F,mat,'sessile_acuminate_leaflet');attach.append((lid,pid,'sessile leaflet to actual winged pinna'))
  V=np.asarray(v,dtype='f4');F=np.asarray(f,dtype='i4');M=np.asarray(mi,dtype='i4');VV=V.astype('f8');E=np.sort(np.concatenate((F[:,[0,1]],F[:,[1,2]],F[:,[2,0]])),axis=1);_,cnt=np.unique(E,axis=0,return_counts=True);assert np.all(cnt==2);areas=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)*.5;assert areas.min()>1e-13 and np.isfinite(V).all()
  check={};by={}
  for child,parent,role in attach:by.setdefault((parent,role),[]).append(child)
  for (parent,role),children in by.items():
   _,_,_,c0,d0=groups[parent];parts=[VV[F[groups[x][3]:min(groups[x][4],groups[x][3]+32) if role=='sessile leaflet to actual winged pinna'else groups[x][4]]]for x in children];off=np.r_[0,np.cumsum([len(x)for x in parts])];n0,h0=pairs(np.concatenate(parts),VV[F[c0:d0]],Q);which=set(np.searchsorted(off[1:],h0[:,0],side='right'));z=check.setdefault(role,[0,0,0]);z[0]+=len(children);z[1]+=n0;z[2]+=len(which)
   for k,child in enumerate(children):
    if k not in which:held.append([i,child,parent,role])
  tag=f'donor_{i}';arr[tag+'_vertices']=V;arr[tag+'_triangles']=F;arr[tag+'_material_indices']=M;arr[tag+'_group_ranges']=np.asarray([x[1:]for x in groups],dtype='i4');arr[tag+'_group_roles']=np.asarray([{'primary_petiole_rachis':0,'slightly_winged_pinna_rachilla':1,'sessile_acuminate_leaflet':2}[x[0]]for x in groups],dtype='i1')
  rows.append(dict(variant=i,actual_old_source_traits=T,actual_fresh_donor_leaflet_count=P*2*N*2,actual_fresh_pinna_count=P*2,actual_base_petiolar_radius_m=L*.0055,actual_primary_petiole_length_m=petiole,actual_vertices=len(V),actual_triangles=len(F),actual_direct_parent_checks=check,actual_direct_parent_basal_two_strip_screen_only=True,actual_bounds_m=[V.min(0).tolist(),V.max(0).tolist()],actual_vertex_sha256=hd(V),actual_face_sha256=hd(F)))
 assert not out.exists();out.mkdir();p=out/'fresh-jac-mature-sessile-winged-bipinnate-donors.npz';np.savez_compressed(p,**arr);r=out/'fresh-jac-mature-sessile-winged-bipinnate-donors-receipt.json';r.write_text(json.dumps(dict(scope='Provisional J. cuspidifolia only, distinct real sessile lanceolate long-acuminate pinnule and narrowly winged adult rachilla source; diagnostic species traits https://www.scielo.br/j/bn/a/s97KmZMzn3tybqrjc78mX6v/ and https://www.worldfloraonline.org/taxon/wfo-0000778852. Exact original variant lengths/counts and actual direct basal-two-strip parent material source contact screen for sessile leaflets, closed topology; distal interorgan not tested. No old native recovery, distal interorgan, art/native claim.',source_hashes={str(p.relative_to(R)):sha(p)for p in(a,sp)},actual_source_pass=not held,actual_held=held,actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in arr.items()},rows=rows),indent=2)+'\n');print(sha(r),sha(p),len(held),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
