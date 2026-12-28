"""Distinct provisional J. cuspidifolia fresh adult terminal panicle
donors and flattened capsular fruit. No historical or native claim."""
import json,sys,math,ast
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd,unit
def main(out):
 a=need(R/'cerrado-jacaranda-study/v2-publish-source/cerrado-jacaranda-native-v2-dry-living-crown.author.json','539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3');sp=need(R/'cerrado-jacaranda-study/specimen.json','03dfda00ed5fc1269b7255455e7bd1b78a3453370a2580f85f0e4a139c2620b3');J=json.loads(a.read_bytes());S=json.loads(sp.read_bytes());assert 'Provisional'in S['taxon_status']
 # Reuse only general exact closed tube/mesh helper, not Albizia
 # anatomy. All Jacaranda source geometry explicitly built below.
 hp=need(D/'compose_dec28_silk_fresh_mature_reproductive_donors_v2.py','ba8f0d57c91f440e1c7cbb100bae67df04a2713a209f006170180c7065b280dc');tree=ast.parse(hp.read_bytes());fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='main');cls=next(n for n in fn.body if isinstance(n,ast.ClassDef)and n.name=='Mesh');arr={};ns=dict(np=np,math=math,unit=unit,hd=hd,arr=arr);exec(compile(ast.Module(body=[cls],type_ignores=[]),str(hp),'exec'),ns);Mesh=ns['Mesh']
 flowers=[];pods=[]
 for k in range(6):
  N=14+k%4;stem=.125+.010*k;root=np.array([.004,.006,stem]);records=[]
  for j in range(N):
   rng=np.random.default_rng(184107+k*131+j*809);t=.22+.76*j/(N-1);a0=j*2.399963+k*.45;u=np.array([math.cos(a0),math.sin(a0),0.]);c=t*root;p=c+u*(.013+.030*math.sin(math.pi*t))+np.array([0.,0.,.008]);d=unit(u*(.55+.1*rng.random())+np.array([0,0,.72+.17*rng.random()]));L=.035+.016*rng.random();mouth=.010+.008*rng.random();cal=.003+.002*rng.random();records.append((c,p,d,L,mouth,cal))
  for stage in('bud','anthesis'):
   G=Mesh();G.tube([[0,0,0],root*.35,root*.75,root],[.0019,.0016,.0011,.00065],'panicle_primary',0,7)
   roots=[];ranges=[]
   for j,(c,p,d,L,mouth,cal)in enumerate(records):
    g0=len(G.groups);G.tube([c,c+(p-c)*.5+[0.,0.,.001],p],[.00085,.00057,.00045],'persistent_pedicel',0,6)
    # Five calyx lobes genuinely split down to base, narrow pointed and
    # reflexed (diagnostic J. cuspidifolia) rather than an inflated cup.
    x=unit(np.cross(d,[1.,0.,0.]))if abs(d[0])<.95 else unit(np.cross(d,[0.,1.,0.]));y=np.cross(d,x)
    for n in range(5):
     q=2*np.pi*n/5;u=math.cos(q)*x+math.sin(q)*y;w=np.cross(d,u);V=[p+u*.00045-w*.00025,p+u*.00045+w*.00025,p+d*.0015+u*.0011+w*.00065,p+d*cal*.48+u*.0023,p+d*.0015+u*.0011-w*.00065];th=.00007;U=np.asarray(V)+th*d;VV=np.concatenate((V,U));F=[(0,1,2),(0,2,4),(2,3,4),(5,7,6),(5,9,7),(7,9,8)];F.extend((i,(i+1)%5,(i+1)%5+5)for i in range(5));F.extend((i,(i+1)%5+5,i+5)for i in range(5));G.add(VV,F,1,'reflexed_calyx_lobe')
    if stage=='bud':
     G.tube([p,p+d*L*.13,p+d*L*.28,p+d*L*.34],[.0012,.00225,.0016,.00010],'closed_corolla_bud',2,10);ranges.append([g0,len(G.groups)]);continue
    # Curved narrow neck and genuinely hollow double-wall campanulate
    # corolla. Five asymmetrically lobed margins, continuous throat.
    M=30;ts=np.array([0,.09,.20,.38,.58,.77,.91,1.]);rad=mouth*.5*np.array([.19,.30,.24,.33,.48,.66,.88,1]);V=[]
    for inside in(0,1):
     for k0,t in enumerate(ts):
      C=p+d*L*t+x*(.0038*math.sin(math.pi*t));ang=np.arange(M)*2*np.pi/M;lob=(.04+.15*t**5)*np.cos(5*ang+.3*j);r=rad[k0]*(1+lob)-inside*.00020;lip=d[None,:]*(L*.07*np.cos(5*ang)[:,None]*t**8)
      V.extend((C+r[:,None]*(np.cos(ang)[:,None]*x+np.sin(ang)[:,None]*y)+lip).tolist())
    F=[];mat=[];nn=len(ts)*M
    for k0 in range(len(ts)-1):
     for q in range(M):
      w=(q+1)%M;a0=k0*M+q;b0=k0*M+w;c0=(k0+1)*M+q;d0=(k0+1)*M+w;F.extend(((a0,b0,d0),(a0,d0,c0),(a0+nn,d0+nn,b0+nn),(a0+nn,c0+nn,d0+nn)));mat.extend([3 if k0<5 else 4]*2+[5 if k0<5 else 4]*2)
    for k0 in(0,len(ts)-1):
     for q in range(M):
      w=(q+1)%M;a0=k0*M+q;b0=k0*M+w
      if k0==0:F.extend(((b0,a0,a0+nn),(b0,a0+nn,b0+nn)))
      else:F.extend(((a0,b0,b0+nn),(a0,b0+nn,a0+nn)))
      mat.extend([3,3])
    G.add(V,F,mat,'hollow_fused_five_lobed_corolla')
    # Didynamous fertile stamens: actual different filament lengths
    # from source species, single-theca anthers, long sterile staminode.
    start=p+d*.009
    for m in range(4):
     ang=2*np.pi*m/4;u=math.cos(ang)*x+math.sin(ang)*y;ll=.0255 if m<2 else .0205;tip=start+d*ll+u*.0018;G.tube([start+u*.0004,start+d*ll*.45+u*.0009,tip],[.00014,.00013,.00010],'fertile_filament',6,5);G.tube([tip-d*.001,tip,tip+d*.001],[.00045,.00065,.0004],'monothecate_anther',7,6)
    tip=start+d*.028+x*.0014;G.tube([start,start+d*.015,tip],[.00024,.00022,.00018],'actual_long_staminode',6,6)
    G.tube([p,p+d*.012,p+d*.026],[.0002,.00018,.00013],'style_and_stigma',6,6)
    ranges.append([g0,len(G.groups)])
   row=G.seal(f'panicle_{k}_{stage}');# exact group source faces for true selected fertilized pedicel later
   groupfaces=np.asarray([z[3:]for z in G.groups],dtype='i4');arr[f'panicle_{k}_{stage}_group_faces']=groupfaces;arr[f'panicle_{k}_{stage}_flower_group_ranges']=np.asarray(ranges,dtype='i4');arr[f'panicle_{k}_{stage}_ovary_points']=np.asarray([p+d*.002 for c,p,d,L,mouth,cal in records],dtype='f4')
   row.update(actual_floret_count=N,actual_stage=stage,actual_peduncle_length_m=stem);flowers.append(row)
 sites={}
 for row in J['fruit_anchor_witnesses']:sites.setdefault((row['axis'],row['station']),{})[str(bool(row['dry']))]=row
 assert len(sites)==160 and all(set(v)=={'True','False'}and v['True']['length_m']==v['False']['length_m']for v in sites.values());lens=sorted({v['True']['length_m']for v in sites.values()})
 for k,L in enumerate(lens):
  assert .049<=L<=.068;width=.038+.004*k;G=Mesh();N=25;M=21;V=[];F=[]
  for side in(1,-1):
   for u in np.linspace(0,1,N):
    pr=max(.035,math.sin(math.pi*u)**.60)*(1-.15*u)
    for q in np.linspace(-1,1,M):V.append([q*width*.5*pr+.0006*math.sin(math.pi*u),L*u,side*(.0007+.0038*math.sin(math.pi*u)**.64*math.sqrt(max(0,1-q*q)))])
  n=N*M
  for j in range(N-1):
   for q in range(M-1):
    a0=j*M+q;b0=a0+1;c0=(j+1)*M+q;d0=c0+1;F.extend(((a0,b0,d0),(a0,d0,c0),(a0+n,d0+n,b0+n),(a0+n,c0+n,d0+n)))
  edge=[*range(M)]+[j*M+M-1 for j in range(1,N)]+[(N-1)*M+q for q in range(M-2,-1,-1)]+[j*M for j in range(N-2,0,-1)]
  for a0,b0 in zip(edge,edge[1:]+edge[:1]):F.extend(((b0,a0,a0+n),(b0,a0+n,b0+n)))
  G.add(V,F,8,'one_flattened_woody_capsule_shell');G.tube([[0,-.003,0],[0,-.001,0],[0,0,0]],[.0008,.0006,.00045],'capsule_stalk',0,6);row=G.seal(f'capsule_{k}_single_closed');row.update(actual_exact_old_source_length_m=L,actual_species_capsule_width_m=width,actual_same_persistent_shell=True);pods.append(row)
 assert not out.exists();out.mkdir();p=out/'fresh-jac-mature-reproductive-donors.npz';np.savez_compressed(p,**arr);r=out/'fresh-jac-mature-reproductive-donors-receipt.json';r.write_text(json.dumps(dict(scope='Provisional Jacaranda cuspidifolia adult source geometry. Real diagnostic deeply split reflexed calyx, curved hollow lilac corolla and five lobes, didynamous mono-theca fertile stamens and long staminode, terminal panicle and separate actual visible bud/full flower. Single flattened smooth-shell capsule variant dimensions from exact old source and species range; no Albizia pod. Source closed topology/face areas only; physical distal contacts, mature capsule valve/seed release, phenology actual physical growth and native/optics separate.',source_hashes={str(q.relative_to(R)):sha(q)for q in(a,sp,hp)},botanical_sources=['https://www.scielo.br/j/bn/a/s97KmZMzn3tybqrjc78mX6v/?format=html&lang=en&ilang=en (species section 12)','https://www.worldfloraonline.org/taxon/wfo-0000778852','https://revistas.ufpr.br/revsbau/article/view/90109','https://www.infoteca.cnptia.embrapa.br/infoteca/bitstream/doc/1164063/1/Potencial-uso-arvores-nativas-2024.pdf#page=50'],actual_old_flower_anchors=len(J['flower_anchor_witnesses']),actual_old_unique_capsule_sites=len(sites),actual_source_pass=True,flower_rows=flowers,pod_rows=pods,actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in arr.items()}),indent=2)+'\n');print(sha(r),sha(p),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
