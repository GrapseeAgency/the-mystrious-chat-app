"""Fresh mature whole-canopy Albizia bipinnate donors from exact documented
artist source variant traits and species dimensions. Closed asymmetric
leaflet laminae, real primary and pinna rachis, no outline sprites."""
import json,sys,math
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd,unit,hits
from compose_dec28_silk_fresh_epigeal_to_alternate_juvenile_stages_v2 import pairs,K as CONTACT_KERNEL
def main(out):
 a=need(R/'persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json','0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe');sp=need(R/'persian-silk-tree/specimen.json','33ab9d24ab8fcbfc092c5dd90f73427e82f6cca03d02cd85b7dd24c75d473b67');J=json.loads(a.read_bytes());S=json.loads(sp.read_bytes());arr={};rows=[];held=[];Q={};exec(compile(CONTACT_KERNEL.read_bytes(),CONTACT_KERNEL.name,'exec'),Q)
 for i,T in enumerate(J['real_leaf_traits'][2:],2):
  rng=np.random.default_rng(20537+61*i);L=T['rachis_length_m'];P=T['pinna_pairs'];N=T['leaflet_pairs_per_pinna'];assert 8<=P<=11 and 19<=N<=24 and .24<=L<=.44
  v=[];f=[];mi=[];groups=[];attachments=[]
  def append(V,F,m,role):
   start=len(v);n=len(f);v.extend(np.asarray(V).tolist());f.extend((np.asarray(F,dtype='i4')+start).tolist());mi.extend([m]*len(F));groups.append((role,start,len(v),n,len(f)))
  def tube(C,r,role):
   C=np.asarray(C,dtype='f8');K=7;V=[];F=[]
   for j,c in enumerate(C):
    d=unit(C[min(j+1,len(C)-1)]-C[max(0,j-1)]);u=unit(np.cross(d,(0.,0.,1.)))if abs(d[2])<.95 else unit(np.cross(d,(1.,0.,0.)));w=np.cross(d,u);z=np.arange(K)*2*np.pi/K;V.extend((c+r[j]*(np.cos(z)[:,None]*u+np.sin(z)[:,None]*w)).tolist())
    if j:
     for k in range(K):q=(k+1)%K;F.extend(((j*K+k,(j-1)*K+k,(j-1)*K+q),(j*K+k,(j-1)*K+q,j*K+q)))
   b=len(V);V.append(C[0].tolist());F.extend((b,k,(k+1)%K)for k in range(K));c=len(V);V.append(C[-1].tolist());F.extend((c,(len(C)-1)*K+(k+1)%K,(len(C)-1)*K+k)for k in range(K));append(V,F,3,role)
  # True adult leaf dimensions and pinna/leaflet counts from archived
  # source witness. Subtle species leaflet profile asymmetry, physical
  # adaxial/abaxial lamina, central midrib relief, tapered base and tip.
  Cprimary=np.asarray([[0,0,0],[0,.002,.00015],[0,.006,.00035],[0,.008,.00055],[0,.012,.00085],[0,.12*L,.004],[0,.48*L,.010],[0,.79*L,.021],[0,L,.027]],dtype='f8');Rprimary=np.asarray([L*.006,.0022,.0025,.002,.0017,L*.0048,L*.0032,L*.002,L*.0009])
  tube(Cprimary,Rprimary,'primary_rachis')
  def station(C,r,s,coord):
   i=int(np.clip(np.searchsorted(coord,s,'right')-1,0,len(coord)-2));u=(s-coord[i])/(coord[i+1]-coord[i]);return C[i]*(1-u)+C[i+1]*u,float(r[i]*(1-u)+r[i+1]*u)
  # Species pulvinus to 8x5mm (UT Gibson), one craterlike extrafloral
  # nectary 2–2.5mm across touching the upper petiole. Physical crater
  # with closed basal tissue, not a decal or arbitrary green sphere.
  Nect=12;A0=np.arange(Nect)*2*np.pi/Nect;GV=[];GF=[]
  for j,(rad,z0)in enumerate(((.00083,.00125),(.00112,.00240),(.00073,.00265),(.00025,.00215))):
   GV.extend(np.column_stack((rad*np.cos(A0),.010+rad*np.sin(A0),np.full(Nect,z0))).tolist())
   if j:
    for q in range(Nect):k=(q+1)%Nect;GF.extend(((j*Nect+q,(j-1)*Nect+q,(j-1)*Nect+k),(j*Nect+q,(j-1)*Nect+k,j*Nect+k)))
  i0=len(GV);GV.append([0.,.010,.00120]);GF.extend((i0,q,(q+1)%Nect)for q in range(Nect));i0=len(GV);GV.append([0.,.010,.00212]);GF.extend((i0,3*Nect+(q+1)%Nect,3*Nect+q)for q in range(Nect));append(GV,GF,3,'extrafloral_nectary');attachments.append((len(groups)-1,0,'nectary to exact primary petiole'))
  for p in range(P):
   frac=.19+.75*p/(P-1);c,hostR=station(Cprimary,Rprimary,L*frac,Cprimary[:,1]);strength=(math.sin(math.pi*(.18+p*.78/P))**.75)*(1-.23*p/P)
   for side in(-1,1):
    theta=side*(1.17+.07*rng.random()+.07*math.sin(p*2.18));axis=unit(np.array([math.sin(theta),math.cos(theta),.035]));cross=unit(np.cross([0,0,1],axis));pin=L*.42*strength
    Cpin=np.asarray([c,c+.34*pin*axis+[0,0,.002],c+.68*pin*axis+[0,0,.004],c+pin*axis+[0,0,.005]],dtype='f8');Rpin=np.asarray([min(L*.0037,.65*hostR),L*.0026,L*.0017,L*.00065]);Rpin=np.minimum.accumulate(Rpin);tube(Cpin,Rpin,'pinna_rachis');pinid=len(groups)-1;attachments.append((pinid,0,'pinna to exact main rachis'))
    cp=(Cpin-c)@axis
    _,_,_,pa,pb=groups[pinid];ptri=np.asarray(v,dtype='f8')[np.asarray(f[pa:pb],dtype='i4')]
    for j in range(N):
     s=.105+j*.86/(N-1);base,pr=station(Cpin,Rpin,s*cp[-1],cp)
     for sign in(-1,1):
      k=sign*(-1 if side<0 else 1);direction=unit(.32*axis+k*cross);right=unit(np.cross(direction,[0,0,1]));up=unit(np.cross(right,direction));length=pin/(N+.8)*1.60*(1.13-.52*s+.14*math.sin(math.pi*s))*(.91+.17*rng.random());width=length*rng.uniform(.29,.39)
      # Source leaflet production dimensions are small (~millimetres).
      # Real taper in a short petiolule attached to actual pinna rachis.
      r0=min(L*.0013,length*.075,.80*pr);pet=max(length*.06,r0*.8)
      # Actual physical tiny leaf pulvinus sits at true pinna exterior
      # not inside the central stem. No arbitrary length/leaf density.
      ray=hits(ptri,base,direction);assert len(ray)%2 and ray[0]>0;root=base+direction*(ray[0]-.65*r0*.55);q0=root+direction*pet;tube([root,root+direction*(pet*.6),q0],[r0*.55,r0*.44,r0*.26],'leaflet_petiolule');petid=len(groups)-1;attachments.append((petid,pinid,'petiolule to actual pinna material'))
      q0=q0-direction*min(.10*pet,.7*r0*.26)
      K=5;C=3;V=[];F=[];asym=rng.uniform(.04,.12)*k;thick=min(.00011,length*.035);bend=length*rng.uniform(.035,.09)
      for zsign in(1,-1):
       for z in range(K):
        u=z/(K-1);profile=max(.045,math.sin(math.pi*u)**.77)*(1-.20*u)
        for q in range(C):
         t=2*q/(C-1)-1;# Eccentric straight leading edge, fuller truncate trailing
         # edge (real hatchet-shaped species leaflet, not symmetric oval).
         leading=(t*k<0);lead_profile=max(.045,min(1.,u/.14,(1-u)/.16));trail_profile=max(.045,min(1.,.35+u/.22,(1-u)/.32))*(1-.17*u)
         off=t*width*(.20*lead_profile if leading else .80*trail_profile);curv=bend*u*u+.065*width*profile*(1-abs(t))
         V.append(q0+direction*length*u+right*off+up*(curv+zsign*thick*.5*(.28+.72*profile)))
      n=K*C
      for z in range(K-1):
       for q in range(C-1):
        a0=z*C+q;b=a0+1;d=(z+1)*C+q;e=d+1;F.extend(((a0,b,e),(a0,e,d),(a0+n,e+n,b+n),(a0+n,d+n,e+n)))
      perimeter=[*range(C)]+[k*C+C-1 for k in range(1,K)]+[(K-1)*C+k for k in range(C-2,-1,-1)]+[k*C for k in range(K-2,0,-1)]
      for k,a0 in enumerate(perimeter):b=perimeter[(k+1)%len(perimeter)];F.extend(((b,a0,a0+n),(b,a0+n,b+n)))
      append(V,F,int((i+p+j)%5==0),'leaflet_lamina');attachments.append((len(groups)-1,petid,'lamina to actual petiolule'))
  V=np.asarray(v,dtype='f4');F=np.asarray(f,dtype='i4');M=np.asarray(mi,dtype='i4');E=np.sort(np.concatenate((F[:,[0,1]],F[:,[1,2]],F[:,[2,0]])),axis=1);_,count=np.unique(E,axis=0,return_counts=True);assert np.all(count==2)
  assert np.isfinite(V).all()and len(F)==len(M);areas=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)*.5;assert areas.min()>1e-12
  assert sum(x[0]=='leaflet_lamina'for x in groups)==P*2*N*2
  checks={};VV=V.astype('f8')
  for child,parent,role in attachments:
   _,_,_,a0,b0=groups[child];_,_,_,c0,d0=groups[parent];n0,h0=pairs(VV[F[a0:b0]],VV[F[c0:d0]],Q);x=checks.setdefault(role,[0,0,0]);x[0]+=1;x[1]+=n0;x[2]+=int(bool(len(h0)))
   if not len(h0):held.append([i,child,parent,role])

  tag=f'donor_{i}';arr[tag+'_vertices']=V;arr[tag+'_triangles']=F;arr[tag+'_material_indices']=M;arr[tag+'_group_ranges']=np.asarray([x[1:] for x in groups],dtype='i4');arr[tag+'_group_roles']=np.asarray([{'primary_rachis':0,'pinna_rachis':1,'leaflet_petiolule':2,'leaflet_lamina':3,'extrafloral_nectary':4}[x[0]]for x in groups],dtype='i1')
  rows.append(dict(variant=i,actual_prior_species_variant_traits=T,actual_fresh_donor_leaflet_count=P*2*N*2,actual_pinna_count=P*2,actual_closed_component_count=len(groups),actual_vertices=len(V),actual_triangles=len(F),actual_min_triangle_area_m2=float(areas.min()),actual_lamina_area_both_sides_m2=float(areas[M<2].sum()),actual_base_petiolar_radius_m=L*.006,actual_fresh_pulvinus_dimensions_m=[.008,.005],actual_fresh_extrafloral_nectary_diameter_m=.00224,actual_component_parent_material_contacts=checks,actual_donor_bounds_m=[V.min(0).tolist(),V.max(0).tolist()],actual_vertex_sha256=hd(V),actual_triangle_sha256=hd(F),actual_material_sha256=hd(M)))
 assert not out.exists();out.mkdir();a0=out/'fresh-silk-mature-bipinnate-leaf-donors.npz';np.savez_compressed(a0,**arr);r=out/'fresh-silk-mature-bipinnate-leaf-donors-receipt.json';r.write_text(json.dumps(dict(scope='New five compact complete closed adult bipinnate source leaf donors, anchored on exact formerly measured variant morphology counts/lengths. Botanical species asymmetrical leaflets, no old native mesh restoration. Source templates only; canopy physical actor seating and full distal neighbor geometry/optical acceptance separate.',source_hashes={str(p.relative_to(R)):sha(p)for p in(a,sp)},source_botanical_reference='https://w3.biosci.utexas.edu/prc/K12/pages/Albizia%20julibrissin.html (A.C. Gibson: adult pulvinus, craterlike nectary, eccentric cleaver leaflets)',actual_source_pass=not held,actual_component_parent_holds=held,actual_archive_sha256=sha(a0),actual_archive_bytes=a0.stat().st_size,actual_source_array_hashes={k:hd(v)for k,v in arr.items()},rows=rows),indent=2)+'\n');print(sha(r),sha(a0),len(held),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
