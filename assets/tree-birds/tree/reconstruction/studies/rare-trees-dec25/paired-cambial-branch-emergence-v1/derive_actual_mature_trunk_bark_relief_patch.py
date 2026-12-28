"""Distinct real geometric bark source candidate on actual mature lower trunk material band. Same original trunk skin/cambial nodes/attachment boundaries, fine connected radial relief mesh, stable irregular source material furrow network through actual mature age samples, not painted stripes. Original whole source/wood contact holds retained. No native or artistic acceptance."""
import argparse,hashlib,json,math
from pathlib import Path
from collections import Counter
import numpy as np
D=Path(__file__).resolve().parent;G=D.parent/'ginkgo-visible-root-taper-v4';K0=5;K1=15;SUB=6;TAU=2*math.pi

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual source pin '+p.name);return json.loads(p.read_bytes())
def dig(v,t):return hashlib.sha256(np.ascontiguousarray(v,dtype=t).tobytes()).hexdigest()
def smooth(x):t=np.clip(x,0,1);return t*t*(3-2*t)
def unit(v):n=np.linalg.norm(v,axis=-1,keepdims=True);need(np.all(n>1e-10),'actual local nondegenerate radial');return v/n

def topology(off,flat,ring):
 ns=ring.shape[1];lookup={int(v):(k,s)for k,row in enumerate(ring)for s,v in enumerate(row)if v>=0};cells={};orient=None
 for i in np.flatnonzero((np.diff(off)==4)&(np.maximum.reduceat(flat,off[:-1])<=max(lookup))):
  f=flat[off[i]:off[i+1]].tolist();r=[lookup[v]for v in f];ks=sorted(set(k for k,s in r));js=set(s for k,s in r)
  if len(ks)!=2 or ks[1]!=ks[0]+1 or not K0<=ks[0]<K1 or len(js)!=2:continue
  s0=next((s for s in js if (s+1)%ns in js),None)
  if s0 is None:continue
  k=ks[0];can=[int(ring[k,s0]),int(ring[k,(s0+1)%ns]),int(ring[k+1,(s0+1)%ns]),int(ring[k+1,s0])];need(-1 not in can,'actual complete source surface cell');same=any(f==can[t:]+can[:t]for t in range(4));rev=can[::-1];reverse=any(f==rev[t:]+rev[:t]for t in range(4));need(same!=reverse,'actual direct source face winding');flag=1 if same else -1
  if orient is None:orient=flag
  need(orient==flag,'actual source trunk ring winding consistent');cells[(k,s0)]=int(i)
 need(len(cells)==(K1-K0)*ns,'actual complete source lower trunk band, no root/branch aperture crossed')
 # periodic material coordinates; boundary retains coarse original
 # edges exactly, no T-junction with adjacent untouched source faces.
 uv=[];old=[];vi={};tris=[];parent=[];N=ns*SUB;L=(K1-K0)*SUB
 def v(u,t):
  t%=N;key=(u,t)
  if key not in vi:
   vi[key]=len(uv);uv.append(key);old.append(int(ring[K0+u//SUB,(t//SUB)%ns])if u%SUB==0 and t%SUB==0 else -1)
  return vi[key]
 def put(q,p):tris.append(tuple(q if orient==1 else q[::-1]));parent.append(p)
 for k in range(K0,K1):
  for s in range(ns):
   pid=cells[k,s];u0=(k-K0)*SUB;t0=s*SUB
   for r in range(SUB):
    u=u0+r
    if u==0:
     A=v(0,t0);B=v(0,t0+SUB);put((A,B,v(1,t0+SUB)),pid)
     for h in range(SUB,0,-1):put((A,v(1,t0+h),v(1,t0+h-1)),pid)
    elif u==L-1:
     E=v(L,t0);F=v(L,t0+SUB)
     for h in range(SUB):put((E,v(u,t0+h),v(u,t0+h+1)),pid)
     put((E,v(u,t0+SUB),F),pid)
    else:
     for h in range(SUB):
      A=v(u,t0+h);B=v(u,t0+h+1);C=v(u+1,t0+h+1);E=v(u+1,t0+h)
      if (u+h+s)%2:put((A,B,E),pid);put((B,C,E),pid)
      else:put((A,B,C),pid);put((A,C,E),pid)
 uv=np.asarray(uv,np.int32);old=np.asarray(old,np.int32);tris=np.asarray(tris,np.int32);parent=np.asarray(parent,np.int32);edges=Counter(tuple(sorted((int(a),int(b))))for t in tris for a,b in zip(t,np.roll(t,-1)));bound={e for e,c in edges.items()if c==1};need(all(c in (1,2)for c in edges.values())and len(bound)==2*ns and all(old[list(e)].min()>=0 for e in bound),'actual connected manifold patch boundary coarse exact original nodes');expect={tuple(sorted((int(ring[k,s]),int(ring[k,(s+1)%ns]))))for k in (K0,K1)for s in range(ns)};need({tuple(sorted(map(int,old[list(e)])))for e in bound}==expect,'actual replacement boundary equals exact old source ring edge pairs')
 return uv,old,tris,parent,cells

def surface(V,ring,uv):
 ns=ring.shape[1];u=K0+uv[:,0]/SUB;t=uv[:,1]/SUB;k=np.minimum(np.floor(u).astype(int),K1-1);s=np.floor(t).astype(int)%ns;f=u-k;g=t-np.floor(t);A=V[ring[k,s]].astype(float);B=V[ring[k,(s+1)%ns]].astype(float);C=V[ring[k+1,(s+1)%ns]].astype(float);E=V[ring[k+1,s]].astype(float);P=((1-f)*(1-g))[:,None]*A+((1-f)*g)[:,None]*B+(f*g)[:,None]*C+(f*(1-g))[:,None]*E;cent=np.asarray([V[row[row>=0]].astype(float).mean(0)for row in ring]);ct=(1-f)[:,None]*cent[k]+f[:,None]*cent[k+1];ax=unit(cent[k+1]-cent[k]);r0=P-ct;r0-=np.sum(r0*ax,axis=1)[:,None]*ax;rad=unit(r0);radius=np.linalg.norm(r0,axis=1);return P,rad,radius,ct,ax,k,s,f,g,cent

def network(sp,phase,adult_r):
 # One fixed material furrow network, actual source radius controls physical
 # pitch. Botanical morphology qualitative from USDA/Morton/IFAS; chosen
 # dimensions are explicitly source art candidate, not measured tree data.
 pitch=.034 if sp=='sweetgum' else .064;n=int(round(TAU*adult_r/pitch));n=max(16,min(82,n));rows=[]
 for i in range(n):
  a=TAU*i/n+.30*(TAU/n)*math.sin(2.3999632297*i+phase);b=phase+i*2.3999632297;rows.append({'material_azimuth':a,'phase':b,'relative_width':(.145+.07*(.5+.5*math.sin(b*1.7))) if sp=='sweetgum' else (.23+.10*(.5+.5*math.sin(b*1.7))),'relative_depth':.65+.35*(.5+.5*math.sin(b*2.3))})
 return {'pitch_m_candidate':pitch,'actual_furrow_trace_count':n,'pitch_rad':TAU/n,'trace_rows':rows,'species_design':'Narrow deep interlacing scaly longitudinal ridges'if sp=='sweetgum'else 'Shallow irregular light-grey longitudinal broad furrows'}

def raw(sp,theta,z,net):
 pitch=net['pitch_rad'];acc=np.zeros_like(theta,float);ridge=np.zeros_like(theta,float)
 for i,r in enumerate(net['trace_rows']):
  ph=r['phase'];# fixed source material irregular longitudinal wandering, not repeated equal lines
  a=r['material_azimuth']+pitch*(.24*np.sin(z*(2.1+.28*math.sin(ph))+ph)+.13*np.sin(z*(5.0+.43*math.cos(ph))+ph*.73))
  dist=np.abs((theta-a+math.pi)%TAU-math.pi)/pitch;wid=r['relative_width'];depth=r['relative_depth'];
  furrow=np.exp(-(dist/wid)**2.2);shoulder=np.exp(-((dist-.40)/(.19 if sp=='sweetgum' else .25))**2);ageplate=.72+.28*np.sin(z*(8.8+.75*math.sin(ph))+ph*1.3)**2 if sp=='sweetgum' else .88+.12*np.sin(z*4.1+ph)**2
  acc+=depth*furrow;ridge+=depth*shoulder*ageplate
  # Smaller material side fissure opens irregularly and tapers back into main groove.
  if i%4==int(sp=='ginkgo'):
   fork_phase=np.sin(z*(1.9+.34*math.sin(ph))+ph*1.21);open0=smooth((fork_phase-.25)/.65);side=a+pitch*.36*open0*np.sign(math.sin(ph));side_dist=np.abs((theta-side+math.pi)%TAU-math.pi)/pitch;acc+=.33*depth*open0*np.exp(-(side_dist/(wid*.68))**2)
 return (0.56*ridge-acc)

def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=('ginkgo','sweetgum'));p.add_argument('--workspace',type=Path,required=True);p.add_argument('--keys',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.keys.exists()and not a.out.exists(),'fresh distinct bark patch source only');W=a.workspace;sp=a.species
 if sp=='ginkgo':g=W/'ginkgo-dec28-v3-cache-cold';b='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a';tr=pin(G/'Ginkgo-Dec28-Actual-Mature-Source-Transport-Candidate.json','f33a95ffae7eef2144ea67a56b50b0a65f465ef2d1c150bcde017093d7000907');keys=W/'ginkgo-dec28-mature-material-candidate';refs=['https://mortonarb.org/plant-and-protect/trees-and-plants/ginkgo/','https://www.ucc.ie/en/tree-explorers/trees/a-z/ginkgobiloba/'];dep=.0125
 else:g=W/'sweetgum-dec28-cold-source'/'geometry';b='6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb';tr=pin(D/'Sweetgum-Dec28-Actual-Mature-Source-Transport-Candidate.json','b3a89ff3dfb5cd7bbc3f0efcd5f18b253f9b66c9621a94bd875bf21550bcd88c');keys=W/'sweetgum-dec28-mature-material-candidate';refs=['https://research.fs.usda.gov/feis/species-reviews/liqsty','https://ask.ifas.ufl.edu/publication/ST358','https://gardens.si.edu/collections/explore/object/ofeo-sg_2012-1401A'];dep=.031
 j=pin(g/'Reconstructed-Cambial-Source-Cache.json',b);need(not tr['actual_growth_structure_holds'],'actual older structural source transport, not global contact')
 def read(n,t=None):p=g/n;need(sha(p)==j['members'][n]['sha256'],'exact original source member');return np.fromfile(p,t)if t else json.loads(p.read_bytes())
 md=read('Source-Geometry-Metadata.json');dense=read('Dense-Vertex-Map.i32le','<i4');off=read('Face-Offsets.i32le','<i4');flat=read('Face-Indices.i32le','<i4');q=md['axes'][0];ring=dense[:q['rings']*q['sides']].reshape(q['rings'],q['sides']);need(np.all(ring[K0:K1+1]>=0),'actual lower trunk material band complete');uv,old,tri,parent,cells=topology(off,flat,ring);L,R=read('Original-Organ-Rows.json');allhost=np.asarray([r['host']for r in L+R]);need(len(tri)<40000,'bounded local refinement source triangles');need(not set(parent)&{7858,7859,9043,9044}if sp=='sweetgum' else True,'preserve old explicit original Sweetgum source faces')
 def load(row):
  age=row['age'];name=f'{sp.title()}-Dec28-Actual-Adult-Source-Transport-Age-{age:.3f}.f32le'.replace(f'{age:.3f}',f'{age:.3f}'.replace('.','p'));p=keys/name;need(sha(p)==row['actual_corrected_candidate_key_sha256'],'actual adult transported source key');return np.fromfile(p,'<f4').reshape(-1,3)
 adult=load(tr['actual_older_mother_rows'][-1]);base,rad,radius,ct,ax,k,s,f,g0,cent=surface(adult,ring,uv);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(cent,axis=0),axis=1))];adult_r=float(np.median(radius));net=network(sp,q['phase'],adult_r);theta=uv[:,1]/(SUB*q['sides'])*TAU;z=(1-f)*arc[k]+f*arc[k+1];raw0=raw(sp,theta,z,net);theta0=TAU*s/q['sides'];theta1=TAU*(s+1)/q['sides'];z0=arc[k];z1=arc[k+1];baseline=(1-f)*(1-g0)*raw(sp,theta0,z0,net)+(1-f)*g0*raw(sp,theta1,z0,net)+f*g0*raw(sp,theta1,z1,net)+f*(1-g0)*raw(sp,theta0,z1,net);res=(raw0-baseline)*smooth((uv[:,0]/SUB)/.65)*smooth(((K1-K0)-uv[:,0]/SUB)/.65);res[old>=0]=0.;res=np.clip(res,-1.0,.78)
 a.keys.mkdir(mode=0o700);members={}
 def write(n,v,t):p=a.keys/n;p.open('xb').write(np.ascontiguousarray(v,dtype=t).tobytes());h=sha(p);need(h==dig(v,t),'actual source patch member exact readback');members[n]={'bytes':p.stat().st_size,'sha256':h}
 write('Patch-Material-UV.i32le',uv,'<i4');write('Patch-Original-Dense-ID.i32le',old,'<i4');write('Patch-Explicit-Triangles.i32le',tri,'<i4');write('Patch-Original-Source-Face-ID.i32le',parent,'<i4');write('Patch-Fixed-Furrow-Relief-Parameter.f32le',res,'<f4');out=[];held=[]
 for row in tr['actual_older_mother_rows']:
  age=row['age']
  if age<=.46:continue
  V=load(row);P,rad,r,ct,ax,*_=surface(V,ring,uv);amp=dep*smooth((age-.46)/.44);delta=res*r*amp;X=np.asarray(P+rad*delta[:,None],'<f4');X[old>=0]=V[old[old>=0]];need(np.array_equal(X[old>=0],V[old[old>=0]]),'actual original source material points and attachment hosts exact')
  oldP=P.copy();oldP[old>=0]=V[old[old>=0]];A=oldP[tri];B=X[tri].astype(float);n0=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);n1=np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0]);ar0=np.linalg.norm(n0,axis=1);ar1=np.linalg.norm(n1,axis=1);dot=np.sum(n0*n1,axis=1)/(ar0*ar1);bad=np.flatnonzero((ar1<1e-11)|(dot<=.05));
  radial=np.linalg.norm((X.astype(float)-ct)-np.sum((X.astype(float)-ct)*ax,axis=1)[:,None]*ax,axis=1);need(np.all(radial>0),'actual positive bark cross-section radius');maxmod=float(np.max(np.abs(X.astype(float)-P)));mindot=float(dot.min());
  if len(bad):held.append({'age':age,'actual_bad_local_triangle_ids':bad.tolist()});
  name=f'Patch-Age-{age:.3f}'.replace('.','p')+'.f32le';write(name,X,'<f4');out.append({'age':age,'actual_stage_key_sha256':row['actual_corrected_candidate_key_sha256'],'actual_new_source_patch_sha256':dig(X,'<f4'),'actual_stage_relief_envelope':float(amp),'actual_max_radial_relief_m':float(np.max(np.abs(delta))),'actual_max_positive_crest_m':float(delta.max()),'actual_min_furrow_recession_m':float(delta.min()),'actual_local_triangle_normal_min_dot':mindot,'actual_min_triangle_area_m2':float(ar1.min()*.5),'actual_local_triangle_geometry_held_count':len(bad),'actual_min_original_grade_z_m':float(X[:,2].min()),'actual_original_source_vertices_exact_count':int((old>=0).sum())})
 result={'schema':'anuxeve.rare_trees.dec28.actual_mature_connected_trunk_bark_relief_patch','species':sp,'actual_original_lower_trunk_material_ring_range':[K0,K1],'actual_subdivisions_per_source_interval':SUB,'actual_complete_source_faces_replaced':len(cells),'actual_replacement_source_face_ids':sorted(cells.values()),'actual_boundary_original_ring_edge_count':2*q['sides'],'actual_original_dense_points_retained':int((old>=0).sum()),'actual_new_patch_material_points':int((old<0).sum()),'actual_patch_local_triangle_count':len(tri),'actual_original_organ_host_count':len(allhost),'actual_organ_hosts_on_patch_unchanged':int(np.isin(allhost,old[old>=0]).sum()),'actual_original_outside_geometry_unchanged':True,'actual_fixed_material_furrow_network':net,'actual_adult_median_source_radius_m':adult_r,'actual_references_qualitative_species_morphology_only':refs,'actual_art_candidate_depth_relative_radius':dep,'actual_members':members,'actual_stage_rows':out,'actual_local_triangle_geometry_holds':held,'scope':'Distinct geometry candidate: connected material-local lower trunk bark microrelief on exact original mature source skin, preserved existing dense nodes, old boundaries/root/branch apertures and source organs. Ten actual older mother positions, same material pattern mathematically age-scaled. Local triangle normal/area/radial positive proof only; no crossing full source, native, optics, full-life acceptance. Bark scale is an explicitly chosen candidate based on qualitative botanical morphology, not measured specimen.'};a.out.open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(tri),len(held),out[-1]['actual_max_radial_relief_m'],flush=True)
if __name__=='__main__':main()
