"""Whole adult source reproductive donors: true sessile Albizia florets,
filament columns/individual stamens, visible preanthesis buds, and one
persistent actual paired pod identity with closed shell / split valves /
seeds. Physical selected states; no historical native or animation claim."""
import json,sys,math
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd,unit
def main(out):
 a=need(R/'persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json','0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe');J=json.loads(a.read_bytes());arr={};rows=[]
 class Mesh:
  def __init__(self):self.v=[];self.f=[];self.m=[];self.groups=[]
  def add(self,v,f,m,role):
   v=np.asarray(v,dtype='f8');F=np.asarray(f,dtype='i4');start=len(self.v);j=len(self.f);self.v.extend(v.tolist());self.f.extend((F+start).tolist());self.m.extend([m]*len(F)if np.isscalar(m)else m);self.groups.append([role,start,len(self.v),j,len(self.f)])
  def tube(self,C,r,role,mat,N=6):
   C=np.asarray(C,dtype='f8');V=[];F=[];M=[]
   for j,c in enumerate(C):
    d=unit(C[min(len(C)-1,j+1)]-C[max(0,j-1)]);u=unit(np.cross(d,[0,0,1]))if abs(d[2])<.95 else unit(np.cross(d,[1,0,0]));w=np.cross(d,u);ang=np.arange(N)*2*np.pi/N;V.extend((c+r[j]*(np.cos(ang)[:,None]*u+np.sin(ang)[:,None]*w)).tolist())
    if j:
     for k in range(N):q=(k+1)%N;F.extend(((j*N+k,(j-1)*N+k,(j-1)*N+q),(j*N+k,(j-1)*N+q,j*N+q)));M.extend([mat[j-1]if isinstance(mat,list)else mat]*2)
   q=len(V);V.append(C[0].tolist());F.extend((q,k,(k+1)%N)for k in range(N));M.extend([mat[0]if isinstance(mat,list)else mat]*N);q=len(V);V.append(C[-1].tolist());F.extend((q,(len(C)-1)*N+(k+1)%N,(len(C)-1)*N+k)for k in range(N));M.extend([mat[-1]if isinstance(mat,list)else mat]*N);self.add(V,F,M,role)
  def seal(self,tag):
   V=np.asarray(self.v,dtype='f4');F=np.asarray(self.f,dtype='i4');M=np.asarray(self.m,dtype='i4');E=np.sort(np.concatenate((F[:,[0,1]],F[:,[1,2]],F[:,[2,0]])),axis=1);_,cnt=np.unique(E,axis=0,return_counts=True);assert np.all(cnt==2);aa=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1);assert aa.min()>1e-14 and np.isfinite(V).all();arr[tag+'_vertices']=V;arr[tag+'_triangles']=F;arr[tag+'_material_indices']=M;return dict(tag=tag,vertices=len(V),triangles=len(F),actual_closed_component_count=len(self.groups),actual_min_face_area_m2=float(aa.min()*.5),actual_world_bounds_m=[V.min(0).tolist(),V.max(0).tolist()],actual_group_roles={x[0]:sum(y[0]==x[0]for y in self.groups)for x in self.groups},actual_vertices_sha256=hd(V),actual_triangles_sha256=hd(F))
 for k in range(6):
  rng=np.random.default_rng(20537+137*k);N=20+k;stem=.024+.005*k;root=np.array([0.,0.,stem]);bases=[]
  for n in range(N):
   frac=(n+.5)/N;a0=n*2.3999632297+k*.3;rad=.0044*math.sqrt(frac);base=root+np.array([rad*math.cos(a0),rad*math.sin(a0),.0045*math.sqrt(1-frac)])
   direction=unit(np.array([math.cos(a0)*(.10+.10*frac),math.sin(a0)*(.10+.10*frac),.98-.08*frac]));bases.append((base,direction))
  for stage in('bud','anthesis'):
   G=Mesh();G.tube([[0,0,0],[0,0,.003],[.0015,0,stem*.5],root],[.0005,.00075,.00052,.00042],'head_peduncle',0)
   # The small physical head axis and all actual sessile florets persist.
   G.tube([root-[0,0,.001],root,root+[0,0,.0046]],[.0017,.0037,.00055],'head_receptacle',0,9)
   filaments=0
   for n,(c,d)in enumerate(bases):
    rng=np.random.default_rng(20537+k*137+n*811)
    stem0=root+np.r_[.62*(c-root)[:2],.35*(c-root)[2]];G.tube([stem0,c],[.00045,.00048],'short_sessile_floret_support',0,5)
    nectar=n==0 and k%2==0;calyx=.0024+.0007*rng.random();corolla=(.011+.004*rng.random())if nectar else (.006+.002*rng.random())
    # Visible closed bud before anthesis, no artificial exposed pollen.
    if stage=='bud':
     G.tube([c,c+d*calyx*.6,c+d*calyx],[.0006,.00075,.00042],'calyx',0,5);bc=.0025+.0005*rng.random();G.tube([c+d*.0004,c+d*bc*.55,c+d*bc],[.00055,.00065,.00008],'closed_floret_bud',1,5);continue
    G.tube([c,c+d*calyx*.7,c+d*calyx],[.00065,.00075,.00045],'calyx',0,5);G.tube([c+d*.001,c+d*corolla*.65,c+d*corolla],[.00055,.00072,.0005],'corolla_tube',1,5)
    # The actual corolla has five lobes; short separate thin pointed
    # tissue tips, not huge petals surrounding the silk filaments.
    u=unit(np.cross(d,[0,0,1]))if abs(d[2])<.95 else unit(np.cross(d,[1,0,0]));w=np.cross(d,u)
    for j in range(5):
     a0=2*np.pi*j/5;v=math.cos(a0)*u+math.sin(a0)*w;G.tube([c+d*(corolla-.002)+v*.00035,c+d*corolla+v*.00065,c+d*(corolla+.0012)+v*.00085],[.00034,.00027,.000035],'corolla_lobe',1,5)
    col=.004+.006*rng.random();p0=c+d*(corolla*.56);tip=p0+d*col;G.tube([p0,p0+d*col*.56,tip],[.00035,.00035,.00035],'fused_filament_column',2,5)
    count=int(rng.integers(25 if nectar else 20,33));filaments+=count
    for j in range(count):
     ang=2*np.pi*j/count+rng.uniform(-.065,.065);r0=math.cos(ang)*u+math.sin(ang)*w;rad=unit(d*.91+r0*.40);length=.026+.012*rng.random();base=tip+r0*.00029;C=[]
     for t in(0,.18,.39,.61,.82,1):
      # Slender curved free stamen, actual white→pink segment pigments.
      C.append(base+rad*length*t+d*(.0014*math.sin(math.pi*t))-r0*(.0012*t*t))
     G.tube(C,[.000052,.000052,.000049,.000046,.000044,.000042],'free_stamen',[2,2,3,4,4],5)
     v=unit(C[-1]-C[-2]);G.tube([C[-1]-v*.00012,C[-1],C[-1]+v*.00013],[.000055,.00011,.000055],'tiny_dithecal_anther',5,5)
    st=.046+.006*rng.random();G.tube([c,c+d*st*.42,c+d*st*.8,c+d*st+u*.001],[.0001,.0001,.00009,.000065],'style',2,6)
   row=G.seal(f'flower_{k}_{stage}');bounds=np.asarray(row['actual_world_bounds_m']);span=np.ptp(bounds,axis=0)
   if stage=='anthesis':assert .039<=max(span[:2])<=.060,(k,span.tolist())
   else:assert max(span[:2])<=.012,(k,span.tolist())
   row.update(actual_source_head_horizontal_max_span_m=float(max(span[:2])),actual_sessile_floret_count=N,actual_individual_free_stamen_count=filaments,actual_peduncle_length_m=stem,actual_stage=stage);rows.append(row)
 # One actual physical pod identity per old paired axis/station, closed
 # green/dry single shell, then two valves and visible seed reserve.
 sites={}
 for f in J['fruit_anchor_witnesses']:
  key=(f['axis'],f['station']);sites.setdefault(key,{})[str(bool(f['dry']))]=f
 assert len(sites)==118 and all(set(v)=={'False','True'}and v['False']['length_m']==v['True']['length_m']for v in sites.values())
 lengths=sorted({v['False']['length_m']for v in sites.values()});podrows=[]
 for k,length in enumerate(lengths):
  count=7+k%3;width=.0205+.00055*k;seed_positions=np.linspace(.17,.87,count);N=25;Nc=15;shape=[]
  for x in np.linspace(0,1,N):
   profile=max(.04,math.sin(math.pi*x)**.45);z=.0011+.00075*max(math.exp(-((x-u)/.038)**2)for u in seed_positions);shape.append((x,profile,z))
  # Closed shell one identity, upper and lower physical surfaces.
  G=Mesh();V=[];F=[]
  for sign in(1,-1):
   for x,profile,z in shape:
    for q in np.linspace(-1,1,Nc):
     V.append([q*width*.5*profile+.0026*math.sin(math.pi*x),length*x,sign*z*math.sqrt(max(0,1-q*q))+.0013*math.sin(math.pi*x)])
  n=N*Nc
  for row in range(N-1):
   for q in range(Nc-1):
    a0=row*Nc+q;b0=a0+1;c=(row+1)*Nc+q;d0=c+1;F.extend(((a0,b0,d0),(a0,d0,c),(a0+n,d0+n,b0+n),(a0+n,c+n,d0+n)))
  edge=[*range(Nc)]+[z*Nc+Nc-1 for z in range(1,N)]+[(N-1)*Nc+k0 for k0 in range(Nc-2,-1,-1)]+[z*Nc for z in range(N-2,0,-1)]
  # Edges physically join with tiny wall spacing to keep a nondegenerate
  # closed thin shell, not two coincident green/dry surfaces.
  V=np.asarray(V);V[:n,2]+=.000035;V[n:,2]-=.000035
  for a0,b0 in zip(edge,edge[1:]+edge[:1]):F.extend(((b0,a0,a0+n),(b0,a0+n,b0+n)))
  G.add(V,F,6,'single_closed_legume_shell');G.tube([[0,-.002,0],[0,-.001,0],[0,0,0]],[.00075,.0006,.0005],'pod_stalk',0,6);row=G.seal(f'pod_{k}_single_closed');row.update(actual_length_m=length,actual_width_m=width,actual_seed_count=count,actual_green_dry_same_shell=True);podrows.append(row)
  # Fresh physical seed reserve at source shell interior; visible only
  # after valve opening in independently planned seasonal release.
  G=Mesh()
  for u in seed_positions:
   cy=length*u;cx=.0026*math.sin(math.pi*u);cz=.0013*math.sin(math.pi*u);ang=np.arange(12)*2*np.pi/12;V=[];F=[]
   for y in(-1.,-.71,0,.71,1.):
    prof=max(.05,math.sqrt(max(0,1-y*y)));V.extend(np.column_stack((cx+.0022*prof*np.cos(ang),np.full(12,cy+y*.0038),cz+.00075*prof*np.sin(ang))).tolist())
   for j in range(4):
    for i in range(12):w=(i+1)%12;F.extend(((j*12+i,j*12+w,(j+1)*12+w),(j*12+i,(j+1)*12+w,(j+1)*12+i)))
   b0=len(V);V.append([cx,cy-.00385,cz]);F.extend((b0,i,(i+1)%12)for i in range(12));b0=len(V);V.append([cx,cy+.00385,cz]);F.extend((b0,48+(i+1)%12,48+i)for i in range(12));G.add(V,F,7,'physical_flat_seed')
  row=G.seal(f'pod_{k}_seed_reserve');row.update(actual_seed_count=count,actual_seed_dimensions_m=[.0044,.0077,.0015]);podrows.append(row)
 assert not out.exists();out.mkdir();a0=out/'fresh-silk-mature-reproductive-donors.npz';np.savez_compressed(a0,**arr);r=out/'fresh-silk-mature-reproductive-donors-receipt.json';r.write_text(json.dumps(dict(scope='Actual species fresh adult flower donor geometry: 20..25 sessile florets per head, 20..32 stamens each, fused column and individual curved white-to-pink filaments, tiny anther, style; independent visible preanthesis bud and fully opened geometry. Same single closed pod per actual historical paired site, optional physical seeds held invisible until later true valve dehiscence. Source topology/face areas only, detailed organ collisions, native optics, transition and release physics not proven.',source_hashes={str(a.relative_to(R)):sha(a)},botanical_sources=['https://warcapps.usgs.gov/PlantID/Species/Details/2033','https://research.fs.usda.gov/download/treesearch/40123.pdf#page=9','https://w3.biosci.utexas.edu/prc/K12/pages/Albizia%20julibrissin.html'],actual_old_flower_anchor_count=len(J['flower_anchor_witnesses']),actual_old_green_dry_rows=len(J['fruit_anchor_witnesses']),actual_unique_persistent_pod_sites=len(sites),actual_physical_source_pass=True,flower_rows=rows,pod_rows=podrows,actual_archive_sha256=sha(a0),actual_archive_bytes=a0.stat().st_size,actual_array_hashes={k:hd(v)for k,v in arr.items()}),indent=2)+'\n');print(sha(r),sha(a0),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
